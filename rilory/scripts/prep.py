#!/usr/bin/env python3
"""Prepara um vídeo: proxies tratados (cor/luz/áudio), cortes por fala, legendas e b-roll -> src/data/<id>.json
uso: prep.py videos/v1.json   (RAW=pasta com o material do Drive, TR=pasta das transcrições)"""
import json,os,sys,subprocess,re,unicodedata,difflib,shutil
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW=os.environ.get('RAW','/tmp/claude-0/s/912527798790/scratchpad/raw')
TR=os.environ.get('TR','/tmp/claude-0/s/912527798790/scratchpad/tr')
MUSIC=os.environ.get('MUSIC','/tmp/claude-0/s/912527798790/scratchpad/music')
FPS=30
GRADE="eq=brightness=0.035:contrast=1.07:saturation=1.16:gamma=1.05,unsharp=5:5:0.55:5:5:0.0"
VOICE=("highpass=f=90,afftdn=nr=16:nf=-40:tn=1,agate=threshold=0.010:ratio=2.5:range=0.3:attack=4:release=160,"
       "equalizer=f=240:t=q:w=1:g=-3,equalizer=f=3600:t=q:w=1.1:g=4,highshelf=f=9000:g=2.5,deesser=i=0.35,"
       "acompressor=threshold=-24dB:ratio=4:attack=6:release=110:makeup=4,alimiter=limit=0.89,"
       "loudnorm=I=-14:TP=-1.5:LRA=6,aresample=48000")
def run(c): subprocess.run(c,check=True)
def norm(s): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def vproxy(src,dst,ss=None,t=None,audio=True,grade=GRADE,cropx=0.5):
    if os.path.exists(dst): return
    c=['ffmpeg','-v','error','-y']
    if ss is not None: c+=['-ss',str(ss)]
    if t is not None: c+=['-t',str(t)]
    c+=['-i',src,'-vf',f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)*{cropx}:(ih-1920)/2,fps={FPS},{grade},format=yuv420p",
        '-c:v','libx264','-preset','veryfast','-crf','16','-g','15']
    c+=(['-af',VOICE,'-c:a','aac','-b:a','192k'] if audio else ['-an'])
    run(c+[dst])
def rms(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    a=np.frombuffer(raw,dtype=np.int16).astype(np.float32)/32768
    n=len(a)//160; e=np.sqrt((a[:n*160].reshape(n,160)**2).mean(1)+1e-12)
    return 20*np.log10(e)  # 10ms frames
def refine(e,ws,we):
    thr=max(np.percentile(e,10)+9,-42)
    a=max(0,int((ws-0.35)*100)); b=min(len(e),int((ws+0.12)*100))
    idx=[i for i in range(a,b) if e[i]>thr]
    # início: primeiro frame de voz contíguo até ws
    s=ws
    i=min(len(e)-1,int(ws*100))
    while i>a and e[i-1]>thr: i-=1
    s=min(ws,i/100)
    j=min(len(e)-1,int(we*100)); lim=min(len(e)-1,int((we+0.45)*100))
    while j<lim and e[j+1]>thr: j+=1
    return max(0,s-0.09), max(we,j/100)+0.16
def speech(e,gap,lo,hi):
    """intervalos onde há voz de fato (envelope), unindo pausas menores que gap"""
    thr=np.percentile(e,95)-19; iv=[]; st=None
    for i,x in enumerate(e>thr):
        if x and st is None: st=i
        if not x and st is not None: iv.append([st/100,i/100]); st=None
    if st is not None: iv.append([st/100,len(e)/100])
    m=[]
    for x in iv:
        if m and x[0]-m[-1][1]<0.12: m[-1][1]=x[1]
        else: m.append(x)
    m=[x for x in m if x[1]-x[0]>0.12 and x[1]>lo and x[0]<hi]
    out=[]
    for x in m:
        if out and x[0]-out[-1][1]<gap: out[-1][1]=x[1]
        else: out.append(x)
    return out
def align(words,text):
    """transfere tempos do whisper para o texto corrigido"""
    tw=text.split(); a=[norm(w[2]) for w in words]; b=[norm(w) for w in tw]
    out=[None]*len(tw)
    for tag,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if tag=='equal':
            for k in range(i2-i1): out[j1+k]=[words[i1+k][0],words[i1+k][1],tw[j1+k]]
        elif j2>j1:
            if i2>i1: s,e=words[i1][0],words[i2-1][1]
            else:
                s=words[i1-1][1] if i1>0 else words[0][0]; e=words[i1][0] if i1<len(words) else words[-1][1]
            st=(e-s)/(j2-j1)
            for k in range(j2-j1): out[j1+k]=[s+k*st,s+(k+1)*st,tw[j1+k]]
    return out
def chunk(ws,maxc=30):
    out=[];cur=[]
    for w in ws:
        t=' '.join(x[2] for x in cur+[w])
        if cur and (len(t)>maxc or re.search(r'[.!?]$',cur[-1][2]) or (len(' '.join(x[2] for x in cur))>14 and cur[-1][2].endswith(','))):
            out.append(cur);cur=[]
        cur.append(w)
    if cur: out.append(cur)
    STOP={'e','a','o','as','os','que','de','do','da','uma','um','à','ao','vai','pra','para','com','em','no','na','se','é','mais'}
    for i in range(len(out)-1):
        while len(out[i])>2 and out[i][-1][2].lower() in STOP: out[i+1].insert(0,out[i].pop())
    # evita legenda de 1 palavra curta no fim
    for i in range(len(out)-1,0,-1):
        if len(out[i])==1 and len(out[i][0][2])<7 and len(' '.join(x[2] for x in out[i-1]+out[i]))<=maxc+8 and not re.search(r'[.!?]$',out[i-1][-1][2]):
            out[i-1]+=out[i]; del out[i]
    return out
def clean(t):
    t=t.lower(); t=re.sub(r'[.,;:]+$','',t); return t
def find(ws,phrase,last=False):
    p=[norm(x) for x in phrase.split()]; n=[norm(w[2]) for w in ws]
    for i in range(len(n)-len(p)+1):
        if n[i:i+len(p)]==p: return i+len(p)-1 if last else i
    raise SystemExit(f'frase não encontrada: {phrase}')
def main(cfgp):
    cfg=json.load(open(cfgp)); vid=cfg['id']; pub=os.path.join(ROOT,'public',vid); os.makedirs(pub,exist_ok=True)
    GAP=cfg.get('gap',0.4); PRE=cfg.get('pre',0.04); POST=cfg.get('post',0.12); segs=[];caps=[];broll=[];T=0.0; takeinfo=[]
    for ti,tk in enumerate(cfg['takes']):
        src=os.path.join(RAW,'VÍDEOS',tk['file']); px=os.path.join(pub,f't{ti}.mp4'); vproxy(src,px)
        d=dur(px); e=rms(px)
        tr=json.load(open(os.path.join(TR,tk['file'].replace('/','__')+'.json')))
        words=[w for s in tr['segs'] for w in s['w']]
        if 'from' in tk: words=[w for w in words if w[0]>=tk['from']]
        if 'to' in tk: words=[w for w in words if w[1]<=tk['to']]
        ws=align(words,tk['text']) if tk.get('text') else [[a,b,c.strip()] for a,b,c in words]
        ivs=speech(rms(src),GAP,ws[0][0]+0.2,ws[-1][1]+0.1)
        groups=[[] for _ in ivs]
        for w in ws:  # cada palavra vai para o trecho de fala mais próximo
            mid=(w[0]+w[1])/2
            k=min(range(len(ivs)),key=lambda i:0 if ivs[i][0]<=mid<=ivs[i][1] else min(abs(mid-ivs[i][0]),abs(mid-ivs[i][1])))
            groups[k].append(w)
        tmap=[]; sub=0
        for iv,g in zip(ivs,groups):
            if not g: continue
            s=max(0,iv[0]-PRE); en=min(iv[1]+POST,d-0.02)
            inF=round(s*FPS); nF=max(1,round((en-s)*FPS)); st=round(T*FPS)
            segs.append(dict(src=f'{vid}/t{ti}.mp4',take=ti,sub=sub,inF=inF,durF=nF,startF=st,srcF=round(d*FPS),
                             face=tk.get('face',cfg.get('origin','50% 36%')),amp=tk.get('amp',0.16)))
            sub+=1; off=st/FPS-inF/FPS
            for c in chunk(g,cfg.get('maxc',30)):
                cs=max(st,round((c[0][0]+off)*FPS)); ce=min(st+nF,round((c[-1][1]+off)*FPS))
                caps.append(dict(startF=cs,endF=max(ce,cs+6),text=clean(' '.join(x[2] for x in c))))
            tmap.append((g,off)); T=(st+nF)/FPS
        takeinfo.append((ws,tmap))
    def tl(ti,idx,end=False):
        ws,tmap=takeinfo[ti]; w=ws[idx]
        for g,off in tmap:
            if any(x is w for x in g): return (w[1] if end else w[0])+off
    for i,c in enumerate(caps):  # legendas contíguas, sem sobreposição
        nxt=caps[i+1]['startF'] if i+1<len(caps) else round(T*FPS)
        c['startF']=max(0,c['startF']-1); c['endF']=min(nxt,max(c['endF']+4,c['startF']+12)) if nxt-c['endF']>8 else nxt
    for bi,b in enumerate(cfg.get('broll',[])):
        ws=takeinfo[b['take']][0]
        s=tl(b['take'],find(ws,b['from'])); en=tl(b['take'],find(ws,b['to'],True),True)+b.get('pad',0.1)
        kind,name=b['src'].split(':',1); ext=os.path.splitext(name)[1].lower()
        sp={'stock':'STOCK','net':'BANCO DE IMAGENS NET','bank':'BANCO DE IMAGENS E VÍDEOS DE PROCEDIMENTOS','vid':'VÍDEOS'}[kind]
        srcp=os.path.join(RAW,sp,name); isv=ext in ('.mp4','.mov')
        dst=f'b{bi}'+('.mp4' if isv else ext)
        if isv: vproxy(srcp,os.path.join(pub,dst),ss=b.get('ss',0),t=en-s+0.6,audio=False,grade=b.get('grade',"eq=brightness=0.02:contrast=1.04:saturation=1.08"),cropx=b.get('cropx',0.5))
        else: raise SystemExit('b-roll em tela cheia deve ser vídeo (fotos só em cards): '+name)
        broll.append(dict(startF=round(s*FPS),endF=round(en*FPS),src=f'{vid}/{dst}',video=isv,pos=b.get('pos','50% 50%'),zoom=b.get('zoom',[1.04,1.12])))
    cards=[]
    for ci,c in enumerate(cfg.get('cards',[])):  # imagens em cards na parte de baixo, com ela na tela
        ws=takeinfo[c['take']][0]; items=[]
        for ii,it in enumerate(c['items']):
            kind,name=it['src'].split(':',1); dst=f'c{ci}_{ii}'+os.path.splitext(name)[1].lower()
            shutil.copy(os.path.join(RAW,{'stock':'STOCK','net':'BANCO DE IMAGENS NET','bank':'BANCO DE IMAGENS E VÍDEOS DE PROCEDIMENTOS'}[kind],name),os.path.join(pub,dst))
            items.append(dict(atF=round(tl(c['take'],find(ws,it['at']))*FPS)-2,src=f'{vid}/{dst}'))
        endF=round((tl(c['take'],find(ws,c['until'],True),True)+c.get('hold',0.25))*FPS)
        cards.append(dict(startF=items[0]['atF'],endF=endF,items=items,top=c.get('top',1310)))
        for cap in caps:
            if items[0]['atF']-10<=cap['startF']<endF: cap['top']=c.get('capTop','62.2%')
    mdst=os.path.join(pub,'music.m4a')
    if not os.path.exists(mdst): run(['ffmpeg','-v','error','-y','-i',os.path.join(MUSIC,cfg['music']),'-af','loudnorm=I=-16:TP=-1.5','-c:a','aac','-b:a','192k',mdst])
    total=round(T*FPS)+cfg.get('tailF',4)
    out=dict(id=vid,fps=FPS,totalF=total,segs=segs,caps=caps,broll=broll,cards=cards,music=f'{vid}/music.m4a',musicVol=cfg.get('musicVol',0.15),origin=cfg.get('origin','50% 36%'))
    os.makedirs(os.path.join(ROOT,'src','data'),exist_ok=True)
    json.dump(out,open(os.path.join(ROOT,'src','data',vid+'.json'),'w'),ensure_ascii=False,indent=1)
    print(vid,'dur',round(total/FPS,1),'segs',len(segs),'caps',len(caps),'broll',len(broll))
    for c in caps: print(' ',c['startF'],c['endF'],c['text'])
main(sys.argv[1])
