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
VOICE="highpass=f=80,equalizer=f=3500:t=q:w=1.2:g=1.5,acompressor=threshold=-18dB:ratio=2:attack=12:release=160"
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
    i=0
    while i<len(out)-1:  # trecho curtinho isolado junta com o seguinte (evita corte picado)
        if out[i][1]-out[i][0]<0.9 and out[i+1][0]-out[i][1]<1.0: out[i][1]=out[i+1][1]; del out[i+1]
        else: i+=1
    return out,thr
def voice(src,dst):
    """voz natural: só limpa grave, leve presença e compressão suave; volume fixo (sem processamento que 'robotiza')"""
    if os.path.exists(dst): return
    r=subprocess.run(['ffmpeg','-v','info','-i',src,'-vn','-af',VOICE+',loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr
    m=json.loads(r[r.rindex('{'):r.rindex('}')+1]); g=min(-15-float(m['input_i']),-1.5-float(m['input_tp']))
    run(['ffmpeg','-v','error','-y','-i',src,'-vn','-af',f'{VOICE},volume={g:.2f}dB,aresample=48000','-ac','2','-c:a','pcm_s16le',dst])
def facepos(px):
    """posição do rosto no take (para o zoom aproximar nele)"""
    import cv2
    cc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml'); cap=cv2.VideoCapture(px)
    n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fs=[]
    for k in range(1,8):
        cap.set(cv2.CAP_PROP_POS_FRAMES,int(n*k/8)); ok,fr=cap.read()
        if not ok: continue
        g=cv2.cvtColor(cv2.resize(fr,(540,960)),cv2.COLOR_BGR2GRAY)
        r=cc.detectMultiScale(g,1.1,6,minSize=(70,70))
        if len(r): x,y,w,h=max(r,key=lambda q:q[2]*q[3]); fs.append((x+w/2,y+h/2,w))
    if not fs: return '50% 36%',0.14
    x,y,w=[float(np.median([f[i] for f in fs])) for i in range(3)]
    return f'{x/5.4:.0f}% {y/9.6:.0f}%', (0.09 if w>230 else 0.13 if w>170 else 0.17)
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
def cap1(t): return t[:1].upper()+t[1:]
def find(ws,phrase,last=False):
    p=[norm(x) for x in phrase.split()]; n=[norm(w[2]) for w in ws]
    for i in range(len(n)-len(p)+1):
        if n[i:i+len(p)]==p: return i+len(p)-1 if last else i
    raise SystemExit(f'frase não encontrada: {phrase}')
def main(cfgp):
    cfg=json.load(open(cfgp)); vid=cfg['id']; pub=os.path.join(ROOT,'public',vid); os.makedirs(pub,exist_ok=True)
    GAP=cfg.get('gap',0.4); PRE=cfg.get('pre',0.04); POST=cfg.get('post',0.12); segs=[];caps=[];broll=[];T=0.0; takeinfo=[]; SS=[True]
    for ti,tk in enumerate(cfg['takes']):
        src=os.path.join(RAW,'VÍDEOS',tk['file']); px=os.path.join(pub,f't{ti}.mp4'); vproxy(src,px)
        d=dur(px); voice(src,os.path.join(pub,f't{ti}.wav'))
        tr=json.load(open(os.path.join(TR,tk['file'].replace('/','__')+'.json')))
        words=[w for s in tr['segs'] for w in s['w']]
        if 'from' in tk: words=[w for w in words if w[0]>=tk['from']]
        if 'to' in tk: words=[w for w in words if w[1]<=tk['to']]
        ws=align(words,tk['text']) if tk.get('text') else [[a,b,c.strip()] for a,b,c in words]
        e0=rms(src); ivs,thr=speech(e0,GAP,max(ws[0][0]+0.2,ws[0][1]-0.25),ws[-1][1]+0.1); hold={}
        groups=[[] for _ in ivs]
        for w in ws:  # cada palavra vai para o trecho de fala mais próximo
            mid=(w[0]+w[1])/2
            k=min(range(len(ivs)),key=lambda i:0 if ivs[i][0]<=mid<=ivs[i][1] else min(abs(mid-ivs[i][0]),abs(mid-ivs[i][1])))
            groups[k].append(w)
        for br in tk.get('breaks',[]):  # corte forçado depois de uma frase, com respiro (hold) para a cena
            w=ws[find(ws,br['after'],True)]
            k=next(i for i,g in enumerate(groups) if any(x is w for x in g)); g=groups[k]; j=next(i for i,x in enumerate(g) if x is w)
            if j==len(g)-1: hold[id(w)]=br.get('hold',0); continue
            lo=int((w[1]-0.18)*100); hi=int((g[j+1][0]+0.18)*100); m=lo+int(np.argmin(e0[lo:hi]))
            l=m
            while l>lo-30 and e0[l-1]<=thr: l-=1
            r=m
            while r<hi+30 and e0[r]<=thr: r+=1
            iv=ivs[k]; ivs[k:k+1]=[[iv[0],l/100],[r/100,iv[1]]]; groups[k:k+1]=[g[:j+1],g[j+1:]]; hold[id(w)]=br.get('hold',0)
        SS[0]=True
        fp,fa=(tk['face'],tk.get('amp',0.16)) if 'face' in tk else facepos(px)
        tmap=[]; sub=0
        pairs=[(iv,g) for iv,g in zip(ivs,groups) if g]
        for pi,(iv,g) in enumerate(pairs):
            s=max(0,iv[0]-PRE)
            # fim: última sílaba pode ser baixinha; procura com limiar mais sensível até o fim da palavra no whisper
            thr2=max(thr-8,np.percentile(e0,10)+6); lim=g[-1][1]+0.15
            if pi+1<len(pairs): lim=min(lim,pairs[pi+1][0][0]-0.05)
            j=int(iv[1]*100); last=j
            for q in range(j,min(len(e0),int(lim*100))):
                if e0[q]>thr2: last=q+1
            en=last/100+POST
            en=min(en,d-0.02)
            inF=round(s*FPS); nF=max(1,round((en-s)*FPS)); st=round(T*FPS); hF=round(hold.get(id(g[-1]),0)*FPS)
            seg=dict(src=f'{vid}/t{ti}.mp4',aud=f'{vid}/t{ti}.wav',take=ti,sub=sub,inF=inF,durF=nF,holdF=hF,startF=st,srcF=round(d*FPS),face=fp,amp=tk.get('amp',fa),mode='x')
            segs.append(seg); sub+=1; off=st/FPS-inF/FPS
            for c in chunk(g,cfg.get('maxc',30)):
                cs=max(st,round((c[0][0]+off)*FPS)); ce=min(st+nF,round((c[-1][1]+off)*FPS))
                txt=clean(' '.join(x[2] for x in c)); txt=cap1(txt) if SS[0] else txt
                txt=re.sub(r'([.!?] )(\w)',lambda m:m.group(1)+m.group(2).upper(),txt)
                SS[0]=bool(re.search(r'[.!?]$',c[-1][2]))
                caps.append(dict(startF=cs,endF=max(ce,cs+6),text=txt))
            tmap.append((g,off,seg)); T=(st+nF+hF)/FPS
        takeinfo.append((ws,tmap))
    def tl(ti,idx,end=False,snap=False):
        ws,tmap=takeinfo[ti]; w=ws[idx]
        for g,off,seg in tmap:
            if any(x is w for x in g):
                if snap and not end and g[0] is w: return seg['startF']/FPS,True
                if snap and end and g[-1] is w: return (seg['startF']+seg['durF']+seg['holdF'])/FPS,True
                t=(w[1] if end else w[0])+off
                return (t,False) if snap else t
    for ti,tk in enumerate(cfg['takes']):
        z=tk.get('zoom')
        if not z: continue
        ws=takeinfo[ti][0]; w=ws[find(ws,z['from'])]
        sg=next(sg_ for g,off,sg_ in takeinfo[ti][1] if any(x is w for x in g))
        k=[round(tl(ti,find(ws,z[q]))*FPS)-sg['startF'] for q in ('from','peak','hold')]
        sg['zk']=k+[sg['durF']+20,z.get('scale',1.7)]
    for i,c in enumerate(caps):  # legendas contíguas, sem sobreposição
        nxt=caps[i+1]['startF'] if i+1<len(caps) else round(T*FPS)
        c['endF']=min(nxt,max(c['endF']+4,c['startF']+12)) if nxt-c['endF']>8 else nxt
    ls=segs[-1]; total=round(T*FPS)+cfg.get('tailF',max(4,min(ls['srcF']-ls['inF']-ls['durF']-3,84))); raw=[]  # o último take segue até quase o fim (sorriso); raw=[]
    for bi,b in enumerate(cfg.get('broll',[])):
        ws=takeinfo[b['take']][0]
        s,sn=tl(b['take'],find(ws,b['from']),snap=True); en,en_sn=tl(b['take'],find(ws,b['to'],True),True,snap=True)
        if not en_sn: en+=b.get('pad',0.1)
        kind,name=b['src'].split(':',1); ext=os.path.splitext(name)[1].lower()
        sp={'stock':'STOCK','net':'BANCO DE IMAGENS NET','bank':'BANCO DE IMAGENS E VÍDEOS DE PROCEDIMENTOS','vid':'VÍDEOS'}[kind]
        srcp=os.path.join(RAW,sp,name); isv=ext in ('.mp4','.mov')
        dst=f'b{bi}.mp4'
        if not isv: raise SystemExit('b-roll em tela cheia deve ser vídeo (fotos só em cards): '+name)
        vproxy(srcp,os.path.join(pub,dst),ss=b.get('ss',0),t=en-s+0.8,audio=False,grade=b.get('grade',"eq=brightness=0.02:contrast=1.04:saturation=1.08"),cropx=b.get('cropx',0.5))
        raw.append((round(s*FPS),round(en*FPS),sn,en_sn))
        broll.append(dict(startF=round(s*FPS),endF=round(en*FPS),src=f'{vid}/{dst}',video=True,pos=b.get('pos','50% 50%'),origin=b.get('origin','50% 50%'),zoom=b.get('zoom',[1.04,1.12]),fadeIn=6,fadeOut=6))
    for sg in segs:  # trechos só de narração (cobertos por vídeo de apoio) não mostram o rosto
        a0=sg['startF']; a1=a0+sg['durF']+sg['holdF']
        if any(r[0]<=a0 and r[1]>=a1 for r in raw): sg['mode']='hidden'
        elif any(r[0]==a0 and r[2] for r in raw): sg['mode']='late'
    for (s0,e0_,sn,esn),b in zip(raw,broll):
        if sn:
            if s0<=0: b['fadeIn']=0
            else: b['startF']=s0-3
        if esn:
            b['endF']=e0_+3
            if any(r[0]==e0_ for r in raw): b['fadeOut']=0
            elif e0_>=round(T*FPS): b['fadeOut']=0; b['endF']=total
            else:
                for sg in segs:
                    if sg['startF']==e0_ and sg['mode']=='x': sg['mode']='cut'
    cards=[]
    for ci,c in enumerate(cfg.get('cards',[])):  # imagens em cards na parte de baixo, com ela na tela
        ws=takeinfo[c['take']][0]; items=[]
        for ii,it in enumerate(c['items']):
            kind,name=it['src'].split(':',1); dst=f'c{ci}_{ii}'+os.path.splitext(name)[1].lower()
            shutil.copy(os.path.join(RAW,{'stock':'STOCK','net':'BANCO DE IMAGENS NET','bank':'BANCO DE IMAGENS E VÍDEOS DE PROCEDIMENTOS','vid5':'VÍDEOS/TAKES SOLTOS/VÍDEO 5'}[kind],name),os.path.join(pub,dst))
            items.append(dict(atF=max(0,round(tl(c['take'],find(ws,it['at']))*FPS)-2),src=f'{vid}/{dst}'))
        endF=round((tl(c['take'],find(ws,c['until'],True),True)+c.get('hold',0.25))*FPS)
        cards.append(dict(startF=items[0]['atF'],endF=endF,items=items,top=c.get('top',1310),w=c.get('w',228),h=c.get('h'),left=c.get('left')))
        for cap in caps:
            if items[0]['atF']-10<=cap['startF']<endF: cap['top']=c.get('capTop','62.2%')
    mdst=os.path.join(pub,'music.m4a')
    if not os.path.exists(mdst): run(['ffmpeg','-v','error','-y','-i',os.path.join(MUSIC,cfg['music']),'-af','loudnorm=I=-16:TP=-1.5','-c:a','aac','-b:a','192k',mdst])
    out=dict(id=vid,fps=FPS,totalF=total,segs=segs,caps=caps,broll=broll,cards=cards,music=f'{vid}/music.m4a',musicVol=cfg.get('musicVol',0.27),origin=cfg.get('origin','50% 36%'))
    os.makedirs(os.path.join(ROOT,'src','data'),exist_ok=True)
    json.dump(out,open(os.path.join(ROOT,'src','data',vid+'.json'),'w'),ensure_ascii=False,indent=1)
    print(vid,'dur',round(total/FPS,1),'segs',len(segs),'caps',len(caps),'broll',len(broll))
    for c in caps: print(' ',c['startF'],c['endF'],c['text'])
main(sys.argv[1])
