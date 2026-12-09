import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, interpolate, Easing, continueRender, delayRender} from 'remotion';

const XF = 3; // frames de fusão entre cortes (sem corte seco)
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.inOut(Easing.cubic);

const fontHandle = delayRender('font');
if (typeof document !== 'undefined') {
  const f = new FontFace('Caption', `url(${staticFile('fonts/caption.otf')})`) // fonte da marca (opcional): public/fonts/caption.otf;
  f.load().then((x) => { (document as any).fonts.add(x); continueRender(fontHandle); }).catch(() => continueRender(fontHandle));
}

// zoom contínuo e lento: aproxima do rosto e afasta, em onda suave ao longo do vídeo todo
const PUNCH = 0.07; // trechos do mesmo take alternam um leve punch-in para o corte não "pular"
const Seg: React.FC<{s: any; i: number; period: number}> = ({s, i, period}) => {
  const f = useCurrentFrame(); // relativo ao início da sequência (startF - XF)
  const t = f - XF;
  const wave = 0.5 - 0.5 * Math.cos((2 * Math.PI * (s.startF + t)) / period);
  const base = 1 + (s.sub % 2) * PUNCH + s.amp * wave;
  const zk = s.zk;
  const scale = zk ? base + (zk[4] - base) * interpolate(t, [zk[0], zk[1], zk[2], zk[3]], [0, 1, 1, 0.45], {...clamp, easing: Easing.inOut(Easing.sin)}) : base;
  const opacity = i === 0 || s.mode === 'cut' ? 1 : s.mode === 'late' ? (t >= XF ? 1 : 0) : interpolate(t, [-XF, 0], [0, 1], clamp);
  if (s.mode === 'hidden') return null;
  return (
    <AbsoluteFill style={{opacity}}>
      <OffthreadVideo muted src={staticFile(s.src)} startFrom={Math.max(0, s.inF - XF)}
        style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${scale})`, transformOrigin: s.face}} />
    </AbsoluteFill>
  );
};

const Broll: React.FC<{b: any}> = ({b}) => {
  const f = useCurrentFrame();
  const n = b.endF - b.startF;
  const opacity = Math.min(b.fadeIn ? interpolate(f, [0, b.fadeIn], [0, 1], clamp) : 1, b.fadeOut ? interpolate(f, [n - b.fadeOut, n], [1, 0], clamp) : 1);
  const scale = interpolate(f, [0, n], b.zoom, clamp);
  const st: React.CSSProperties = {width: '100%', height: '100%', objectFit: 'cover', objectPosition: b.pos, transform: `scale(${scale})`, transformOrigin: b.origin, filter: 'brightness(1.03) saturate(1.05)'};
  return (
    <AbsoluteFill style={{opacity}}>
      {b.video ? <OffthreadVideo muted src={staticFile(b.src)} style={st} /> : <Img src={staticFile(b.src)} style={st} />}
    </AbsoluteFill>
  );
};

const Cards: React.FC<{c: any}> = ({c}) => {
  const f = useCurrentFrame(); // relativo a c.startF
  const n = c.endF - c.startF;
  const out = interpolate(f, [n - 7, n], [1, 0], clamp);
  const W = c.w || 228, G = 18, total = c.items.length * W + (c.items.length - 1) * G;
  return (
    <div style={{position: 'absolute', top: c.top, left: c.left ?? (1080 - total) / 2, display: 'flex', gap: G, opacity: out}}>
      {c.items.map((it: any, i: number) => {
        const t = f - (it.atF - c.startF);
        const p = interpolate(t, [0, 9], [0, 1], {...clamp, easing: Easing.out(Easing.back(1.4))});
        const o = interpolate(t, [0, 5], [0, 1], clamp);
        return (
          <div key={i} style={{width: W, height: c.h || W * 1.25, borderRadius: 22, overflow: 'hidden', opacity: o, transform: `translateY(${(1 - p) * 40}px) scale(${0.85 + 0.15 * p})`,
            boxShadow: '0 10px 30px rgba(60,40,20,.28)', border: '5px solid #fff', boxSizing: 'border-box', backgroundColor: '#fff'}}>
            <Img src={staticFile(it.src)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
          </div>
        );
      })}
    </div>
  );
};

const Caption: React.FC<{c: any}> = ({c}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 3], [0, 1], clamp);
  const y = interpolate(f, [0, 5], [8, 0], {...clamp, easing: Easing.out(Easing.cubic)});
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: c.top || '70%', display: 'flex', justifyContent: 'center', opacity: o, transform: `translateY(${y}px)`}}>
      <div style={{maxWidth: 700, textAlign: 'center', fontFamily: "'Caption', 'Helvetica Neue', Arial, sans-serif", fontSize: 50, lineHeight: 1.12, color: '#fff', letterSpacing: 0.2,
        textShadow: '0 2px 12px rgba(0,0,0,.65), 0 0 4px rgba(0,0,0,.6)', textWrap: 'balance' as any}}>{c.text}</div>
    </div>
  );
};

export const Reel: React.FC<{d: any}> = ({d}) => {
  const frame = useCurrentFrame();
  const period = d.totalF / (Math.max(1, Math.round(d.totalF / 270)) + 0.5); // termina aproximado no CTA
  const speechEnd = d.segs[d.segs.length - 1].startF + d.segs[d.segs.length - 1].durF;
  const musicVol = (f: number) => d.musicVol * Math.min(interpolate(f, [0, 20], [0, 1], clamp), interpolate(f, [d.totalF - 24, d.totalF], [1, 0], clamp));
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {d.segs.map((s: any, i: number) => {
        const isLast = i === d.segs.length - 1;
        const tail = isLast ? d.totalF - (s.startF + s.durF) : XF;
        const avail = s.srcF - s.inF - s.durF;
        const dur = s.durF + XF + Math.max(0, Math.min(Math.max(tail, (s.holdF || 0) + XF), avail - 1));
        return (
          <Sequence key={i} from={s.startF - XF} durationInFrames={dur}>
            <Seg s={s} i={i} period={period} />
          </Sequence>
        );
      })}
      {d.segs.map((s: any, i: number) => (
        <Sequence key={'a' + i} from={s.startF} durationInFrames={s.durF}>
          <Audio src={staticFile(s.aud || s.src)} startFrom={s.inF} endAt={s.inF + s.durF}
            volume={(f) => Math.min(interpolate(f, [0, 2], [0, 1], clamp), interpolate(f, [s.durF - 2, s.durF], [1, 0], clamp))} />
        </Sequence>
      ))}
      {d.broll.map((b: any, i: number) => (
        <Sequence key={'b' + i} from={b.startF} durationInFrames={b.endF - b.startF}><Broll b={b} /></Sequence>
      ))}
      {(d.cards || []).map((c: any, i: number) => (
        <Sequence key={'k' + i} from={c.startF} durationInFrames={c.endF - c.startF}><Cards c={c} /></Sequence>
      ))}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 62%, rgba(0,0,0,.16) 100%)'}} />
      {d.caps.map((c: any, i: number) => (
        <Sequence key={'c' + i} from={c.startF} durationInFrames={Math.max(1, c.endF - c.startF)}><Caption c={c} /></Sequence>
      ))}
      <Audio src={staticFile(d.music)} loop volume={musicVol} />
    </AbsoluteFill>
  );
};
