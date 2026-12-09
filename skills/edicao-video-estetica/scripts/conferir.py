#!/usr/bin/env python3
"""Confere um vídeo pronto: lista os cortes, mede silêncios na trilha de voz e gera uma folha de quadros (1 por segundo).
uso (na pasta do projeto): python3 conferir.py v1  -> imprime o relatório e salva out/v1_folha.png"""
import json,subprocess,sys
import numpy as np
v=sys.argv[1]; d=json.load(open(f'src/data/{v}.json')); sr=16000; fps=d['fps']
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(sr),'-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(np.float32)/32768
tl=np.zeros(int(d['totalF']/fps*sr)+sr); cache={}
for s in d['segs']:
    a=cache.setdefault(s['aud'],load('public/'+s['aud'])); x=a[int(s['inF']/fps*sr):int((s['inF']+s['durF'])/fps*sr)]; o=int(s['startF']/fps*sr); tl[o:o+len(x)]=x
last=d['segs'][-1]; tl=tl[:int((last['startF']+last['durF'])/fps*sr)]
k=len(tl)//160; e=20*np.log10(np.sqrt((tl[:k*160].reshape(k,160)**2).mean(1))+1e-7); thr=np.percentile(e,95)-22
g=[];st=None
for i,x in enumerate(e<thr):
    if x and st is None: st=i
    if not x and st is not None:
        if i-st>=25: g.append((round(st/100,2),round(i/100,2)))
        st=None
holds=[(round((s['startF']+s['durF'])/fps,2),round(s['holdF']/fps,2)) for s in d['segs'] if s.get('holdF')]
print(f"{v}: {d['totalF']/fps:.1f}s, {len(d['segs'])} trechos")
print(' cortes em (s):',[round(s['startF']/fps,2) for s in d['segs']])
print(' trechos só narrados:',[round(s['startF']/fps,2) for s in d['segs'] if s['mode']=='hidden'])
print(' respiros propositais (início, duração):',holds)
print(' silêncios >= 0,25 s na voz (fora os respiros, não deveria haver nenhum acima de ~0,4 s):',g)
print(' trechos curtos (< 1,2 s) com ela na tela:',[(round(s['startF']/fps,2),round(s['durF']/fps,2)) for s in d['segs'] if s['mode']!='hidden' and s['durF']<1.2*fps])
n=int(d['totalF']/fps)+1; cols=min(n,12); rows=-(-n//cols)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'out/{v}.mp4','-vf',f'fps=1,scale=150:-2,tile={cols}x{rows}','-frames:v','1',f'out/{v}_folha.png'])
print(f' folha de quadros: out/{v}_folha.png')
