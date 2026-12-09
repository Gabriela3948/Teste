#!/usr/bin/env python3
"""Transcreve todos os vídeos de RAW com tempo por palavra (faster-whisper) -> TR/<caminho com __>.json
uso: RAW=/pasta/material TR=/pasta/transcricoes python3 transcrever.py [subpasta]
O áudio é decodificado pelo ffmpeg (mais robusto que deixar a biblioteca abrir o arquivo)."""
import os,sys,json,subprocess,glob
import numpy as np
os.environ.setdefault('HF_HUB_DISABLE_XET','1')
from faster_whisper import WhisperModel
RAW=os.environ.get('RAW','raw'); TR=os.environ.get('TR','tr'); os.makedirs(TR,exist_ok=True)
base=os.path.join(RAW,sys.argv[1]) if len(sys.argv)>1 else RAW
m=WhisperModel(os.environ.get('WHISPER','medium'),device='cpu',compute_type='int8',cpu_threads=4)
fs=sorted(p for p in glob.glob(base+'/**/*',recursive=True) if p.lower().endswith(('.mov','.mp4','.m4v')))
for p in fs:
    rel=os.path.relpath(p,RAW); o=os.path.join(TR,rel.replace('/','__')+'.json')
    if os.path.exists(o): continue
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    a=np.frombuffer(raw,dtype=np.int16).astype(np.float32)/32768
    S=[]
    if len(a)>=8000:
        segs,_=m.transcribe(a,language=os.environ.get('LANG_WHISPER','pt'),word_timestamps=True,vad_filter=True,condition_on_previous_text=False)
        S=[{'s':s.start,'e':s.end,'t':s.text,'w':[[w.start,w.end,w.word] for w in s.words]} for s in segs]
    json.dump({'file':rel,'dur':len(a)/16000,'segs':S},open(o,'w'),ensure_ascii=False)
    print(f"{rel} ({len(a)/16000:.1f}s): {' '.join(s['t'].strip() for s in S)[:200]}",flush=True)
print('DONE')
