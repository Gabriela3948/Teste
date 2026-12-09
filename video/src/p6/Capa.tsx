import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MapLines, rnd} from '../common/Fx';
import {Icon} from '../common/Icons';
import {BODY, K} from './id';

// Arte da capa do Reel "Cercas virtuais": a cerca, o veiculo saindo e o aviso do app.
// O titulo e a logo entram por cima, no Canva, no padrao das capas (branco + verde-menta).
const MINT = '#C6EBBE';
const X0 = 108, W = 864; // mesma margem do titulo e da logo nos modelos de capa
const FENCE: [number, number][] = [[300, 1190], [680, 890], [1150, 1340], [430, 1790]]; // desenho da cerca da tela real do app
const KF = 0.76, FX = 196, FY = 396;
const pts = FENCE.map(([x, y]) => [FX + (x - 300) * KF, FY + (y - 890) * KF] as [number, number]);
const A0: [number, number] = [468, 800];
const A1: [number, number] = [792, 486];
const TX = 0.66; // onde o caminho cruza a borda da cerca
const X: [number, number] = [A0[0] + (A1[0] - A0[0]) * TX, A0[1] + (A1[1] - A0[1]) * TX];

const STREETS = (() => {
  const r = rnd(41);
  const len = Math.hypot(A1[0] - A0[0], A1[1] - A0[1]);
  const a = [(A1[0] - A0[0]) / len, (A1[1] - A0[1]) / len];
  const b = [-a[1], a[0]];
  const out: {x1: number; y1: number; x2: number; y2: number; w: number}[] = [];
  for (let i = -9; i <= 9; i++) {
    const o = i * 94 + (i ? (r() - 0.5) * 34 : 0);
    out.push({x1: A0[0] + b[0] * o - a[0] * 1600, y1: A0[1] + b[1] * o - a[1] * 1600, x2: A0[0] + b[0] * o + a[0] * 1600, y2: A0[1] + b[1] * o + a[1] * 1600, w: i === 0 ? 13 : 3 + r() * 4});
  }
  for (let j = -11; j <= 11; j++) {
    const o = j * 122 + (r() - 0.5) * 46;
    out.push({x1: A0[0] + a[0] * o - b[0] * 1600, y1: A0[1] + a[1] * o - b[1] * 1600, x2: A0[0] + a[0] * o + b[0] * 1600, y2: A0[1] + a[1] * o + b[1] * 1600, w: j % 4 === 0 ? 9 : 3 + r() * 4});
  }
  return out;
})();

export const CapaCercasArte: React.FC = () => (
  <AbsoluteFill style={{background: K.night}}>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 92% 46% at 50% 38%, rgba(0,107,166,.95) 0%, rgba(0,82,128,.62) 32%, rgba(0,41,64,.34) 60%, rgba(4,7,13,0) 84%)'}} />
    <MapLines color="#fff" opacity={0.035} seed={17} />
    <AbsoluteFill style={{WebkitMaskImage: 'linear-gradient(180deg, transparent 180px, #000 380px, #000 960px, transparent 1220px)', maskImage: 'linear-gradient(180deg, transparent 180px, #000 380px, #000 960px, transparent 1220px)'}}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0}}>
        {STREETS.map((l, i) => <line key={i} x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} stroke="#fff" strokeOpacity={l.w > 8 ? 0.14 : 0.08} strokeWidth={l.w} strokeLinecap="round" />)}
      </svg>
    </AbsoluteFill>
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(2,4,8,.55) 0%, rgba(2,4,8,0) 22%, rgba(2,4,8,0) 60%, rgba(2,4,8,.72) 76%, rgba(2,4,8,.8) 100%)'}} />

    {/* a cerca, o rastro e o alerta no ponto em que o veiculo sai */}
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0}}>
      <polygon points={pts.map((p) => p.join(',')).join(' ')} fill={MINT} fillOpacity={0.15} />
      <polygon points={pts.map((p) => p.join(',')).join(' ')} fill="none" stroke={MINT} strokeWidth={9} strokeLinejoin="round" style={{filter: 'drop-shadow(0 0 14px rgba(198,235,190,.55))'}} />
      <line x1={A0[0]} y1={A0[1]} x2={X[0]} y2={X[1]} stroke={MINT} strokeWidth={8} strokeDasharray="4 20" strokeLinecap="round" />
      <line x1={X[0]} y1={X[1]} x2={A1[0]} y2={A1[1]} stroke={K.red} strokeWidth={8} strokeDasharray="4 20" strokeLinecap="round" />
      {[44, 84, 128].map((r, i) => <circle key={r} cx={X[0]} cy={X[1]} r={r} fill="none" stroke={K.red} strokeWidth={7} opacity={0.95 - i * 0.3} />)}
    </svg>
    <div style={{position: 'absolute', left: A1[0] - 60, top: A1[1] - 60, width: 120, height: 120, borderRadius: 60, background: '#fff', border: `9px solid ${K.red}`, boxSizing: 'border-box',
      display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 18px 40px rgba(0,0,0,.55)'}}>
      <Icon name="car" color={K.petrol} size={68} sw={2.2} />
    </div>

    {/* etiqueta do assunto */}
    <div style={{position: 'absolute', left: X0, top: 312, background: MINT, color: K.petrol, fontFamily: BODY, fontWeight: 800, fontSize: 30, lineHeight: 1, letterSpacing: 3, padding: '13px 22px', borderRadius: 9}}>CERCA VIRTUAL</div>

    {/* o aviso do app (texto igual ao da tela real) */}
    <div style={{position: 'absolute', left: X0, top: 1000, width: W, borderRadius: 30, background: '#fff', boxShadow: '0 34px 80px rgba(0,0,0,.6)', display: 'flex', alignItems: 'center', gap: 26, padding: '28px 30px', boxSizing: 'border-box'}}>
      <div style={{width: 104, height: 104, borderRadius: 26, background: '#FDE6E2', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
        <Icon name="pinoff" color={K.red} size={60} sw={2.2} />
      </div>
      <div style={{flex: 1}}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', fontFamily: BODY, fontSize: 23}}>
          <span style={{fontWeight: 800, letterSpacing: 2.2, color: K.mid}}>ALDEIA TRACKING</span>
          <span style={{fontWeight: 600, color: '#7B8D98'}}>agora</span>
        </div>
        <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 37, lineHeight: 1.2, color: K.petrol, marginTop: 8}}>O veículo MTZ-4258 saiu da cerca “Indústria”</div>
      </div>
    </div>
  </AbsoluteFill>
);
