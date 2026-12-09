import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame} from 'remotion';
import {MapLines} from '../common/Fx';
import {Icon} from '../common/Icons';
import {BODY, K, TITLE} from './id';

export const CL = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
export const sp = (frame: number, at: number, cfg: {damping: number; stiffness: number; mass: number} = {damping: 14, stiffness: 170, mass: 0.6}) =>
  spring({frame: frame - at, fps: 30, config: cfg});
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
// saida da cena nos ultimos quadros
export const exitP = (frame: number, dur: number, n = 9) => interpolate(frame, [dur - n, dur], [0, 1], {...CL, easing: Easing.in(Easing.cubic)});
// valor por cena, com passagem suave em volta de cada corte
export const key = (frame: number, pts: [number, number][]) => {
  let v = pts[0][1];
  for (let i = 1; i < pts.length; i++) {
    v = lerp(v, pts[i][1], interpolate(frame, [pts[i][0] - 14, pts[i][0] + 14], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)}));
  }
  return v;
};

// fundo escuro das artes: quase preto com um clarao azul que muda de lugar a cada cena
export const Bg: React.FC<{gx: number; gy: number}> = ({gx, gy}) => {
  const frame = useCurrentFrame();
  const b = Math.sin(frame / 38) * 2.5;
  return (
    <AbsoluteFill style={{background: K.night}}>
      <AbsoluteFill style={{background: `radial-gradient(ellipse 95% 58% at ${gx + b}% ${gy}%, rgba(0,107,166,.92) 0%, rgba(0,82,128,.62) 30%, rgba(0,41,64,.34) 58%, rgba(4,7,13,0) 82%)`}} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse 80% 45% at ${100 - gx}% ${Math.max(8, gy - 48)}%, rgba(0,41,64,.75) 0%, rgba(4,7,13,0) 72%)`}} />
      <MapLines color="#fff" opacity={0.035} seed={17} shift={frame * 0.15} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(2,4,8,.5) 0%, rgba(2,4,8,0) 26%, rgba(2,4,8,0) 78%, rgba(2,4,8,.45) 100%)'}} />
    </AbsoluteFill>
  );
};

// titulo em D Sari, com o espacamento apertado das artes
export const T: React.FC<{size: number; weight?: number; color?: string; lh?: number; style?: React.CSSProperties; children: React.ReactNode}> = ({size, weight = 700, color = '#fff', lh = 1.04, style, children}) => (
  <div style={{fontFamily: TITLE, fontWeight: weight, fontSize: size, lineHeight: lh, letterSpacing: `${-0.022 * size}px`, color, whiteSpace: 'nowrap', ...style}}>{children}</div>
);

// etiqueta lima em caixa alta (como "DATA CENTER PROPRIO" nas artes)
export const Tag: React.FC<{children: React.ReactNode; size?: number; style?: React.CSSProperties}> = ({children, size = 24, style}) => (
  <div style={{display: 'inline-block', background: K.limeHi, color: K.petrol, fontFamily: BODY, fontWeight: 800, fontSize: size, lineHeight: 1, letterSpacing: size * 0.1, textTransform: 'uppercase',
    padding: `${size * 0.42}px ${size * 0.7}px`, borderRadius: 8, whiteSpace: 'nowrap', ...style}}>{children}</div>
);

// palavra ou linha que sobe por tras de uma mascara (com folga para acentos e aspas)
export const Up: React.FC<{at: number; children: React.ReactNode; style?: React.CSSProperties}> = ({at, children, style}) => {
  const frame = useCurrentFrame();
  const s = sp(frame, at, {damping: 16, stiffness: 170, mass: 0.6});
  return (
    <span style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'top', padding: '0.16em 0.07em 0.18em 0', margin: '-0.16em -0.07em -0.18em 0'}}>
      <span style={{display: 'inline-block', transform: `translateY(${interpolate(s, [0, 1], [130, 0])}%)`, ...style}}>{children}</span>
    </span>
  );
};

// celular com uma tela real do app dentro
export const bezel = (w: number) => Math.round(w * 0.022) + 2;
export const Phone: React.FC<{w: number; h: number; style?: React.CSSProperties; children: React.ReactNode}> = ({w, h, style, children}) => {
  const b = bezel(w);
  const r = w * 0.115;
  return (
    <div style={{position: 'absolute', width: w + 2 * b, height: h + 2 * b, borderRadius: r + b, background: 'linear-gradient(150deg, #323C4A 0%, #0B0F15 20%, #0B0F15 80%, #262F3B 100%)',
      boxShadow: '0 50px 110px rgba(0,0,0,.62), inset 0 0 0 2px rgba(255,255,255,.09)', ...style}}>
      <div style={{position: 'absolute', left: b, top: b, width: w, height: h, borderRadius: r, overflow: 'hidden', background: '#fff'}}>{children}</div>
      <div style={{position: 'absolute', left: b + w * 0.35, top: b + w * 0.026, width: w * 0.3, height: w * 0.086, borderRadius: w * 0.05, background: '#05070A'}} />
    </div>
  );
};

// linha de "ligacao de cliente" (abertura) que depois vira "avisado pelo app"
export const CallRow: React.FC<{top: number; day: string; inAt: number; ring?: boolean; done?: number}> = ({top, day, inAt, ring, done = 0}) => {
  const frame = useCurrentFrame();
  const a = sp(frame, inAt, {damping: 15, stiffness: 160, mass: 0.6});
  const t = frame - inAt;
  const shake = t > 0 && t < 26 && done < 0.5 ? Math.sin(t * 1.9) * 13 * Math.max(0, 1 - t / 26) : 0;
  const d = Math.min(1, Math.max(0, done));
  const pop = d > 0 && d < 1 ? Math.sin(d * Math.PI) * 0.035 : 0;
  return (
    <div style={{position: 'absolute', left: 70, top, width: 940, height: 148, borderRadius: 30, boxSizing: 'border-box', display: 'flex', alignItems: 'center', gap: 28, padding: '0 30px',
      background: `rgba(${lerp(255, 215, d)},${lerp(255, 242, d)},${lerp(255, 115, d)},${lerp(ring ? 0.1 : 0.07, 0.12, d)})`, border: `2px solid rgba(${ring || d > 0 ? '215,242,115' : '255,255,255'},${ring ? 0.75 : lerp(0.17, 0.6, d)})`,
      opacity: Math.min(1, a * 1.5), transform: `translateX(${interpolate(a, [0, 1], [70, 0])}px) scale(${1 + pop})`}}>
      {ring && done === 0 && [0, 1].map((k) => {
        const p = ((t + k * 14) % 28) / 28;
        return t > 4 ? <div key={k} style={{position: 'absolute', left: 30 + 46 - 46 * (1 + p * 0.9), top: 74 - 46 * (1 + p * 0.9), width: 92 * (1 + p * 0.9), height: 92 * (1 + p * 0.9), borderRadius: 30, border: `3px solid ${K.limeHi}`, opacity: (1 - p) * 0.55}} /> : null;
      })}
      <div style={{width: 92, height: 92, borderRadius: 24, flexShrink: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', background: d > 0.5 ? K.limeHi : 'rgba(215,242,115,.16)'}}>
        {d > 0.5
          ? <Icon name="check" color={K.petrol} size={58} sw={3} style={{transform: `scale(${interpolate(d, [0.5, 1], [0.4, 1])})`}} />
          : <Icon name="phone" color={K.limeHi} size={50} sw={2.1} style={{transform: `rotate(${shake}deg) scale(${interpolate(d, [0, 0.5], [1, 0.4])})`}} />}
      </div>
      <div style={{flex: 1, position: 'relative', height: 92}}>
        {[['Cliente ligando', 'para a central', 1 - d], ['Avisado pelo app', 'sem precisar ligar', d]].map(([t1, t2, o], i) => (
          <div key={i} style={{position: 'absolute', left: 0, top: 4, opacity: o as number, transform: `translateY(${i ? (1 - d) * 16 : -d * 16}px)`}}>
            <div style={{fontFamily: BODY, fontWeight: 700, fontSize: 41, lineHeight: 1.1, color: '#fff', whiteSpace: 'nowrap'}}>{t1}</div>
            <div style={{fontFamily: BODY, fontWeight: 500, fontSize: 27, lineHeight: 1.3, color: 'rgba(255,255,255,.64)', marginTop: 4, whiteSpace: 'nowrap'}}>{t2}</div>
          </div>
        ))}
      </div>
      <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 23, letterSpacing: 2.4, textTransform: 'uppercase', color: K.limeHi, border: '2px solid rgba(215,242,115,.6)', borderRadius: 24, padding: '8px 18px'}}>{day}</div>
    </div>
  );
};
