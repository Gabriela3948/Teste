import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, interpolateColors, staticFile, useCurrentFrame} from 'remotion';
import {rnd} from '../common/Fx';
import {Icon} from '../common/Icons';
import {MARK_BODY, MARK_H, MARK_W} from '../common/markPaths';
import {CallRow, CL, Phone, T, Tag, Up, bezel, exitP, lerp, sp} from './Kit';
import {BODY, K} from './id';

const SOFT = 'rgba(255,255,255,.92)';

// ---------- Cena 1: toda semana, a mesma ligacao ----------
const DAYS = ['segunda', 'quarta', 'sexta'];
export const ROW_AT = [18, 33, 48];

export const Scene1: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const out = exitP(frame, dur);
  return (
    <AbsoluteFill style={{opacity: 1 - out, transform: `translateY(${-out * 46}px)`}}>
      <div style={{position: 'absolute', left: 70, top: 300}}>
        <T size={54} weight={400} color={SOFT}><Up at={2}>Toda semana, a mesma ligação:</Up></T>
        <T size={124} style={{marginTop: 20}}>
          <div><Up at={6}>“Meu carro</Up></div>
          <div><Up at={10}>ainda está</Up></div>
          <div><Up at={14} style={{color: K.limeHi}}>onde deixei?”</Up></div>
        </T>
      </div>
      {DAYS.map((d, i) => <CallRow key={d} top={880 + i * 186} day={d} inAt={ROW_AT[i]} ring={i === 2} />)}
    </AbsoluteFill>
  );
};

// ---------- a cerca: mesmo desenho da tela real do app (pontos em pixels da captura do mapa) ----------
const FENCE: [number, number][] = [[300, 1190], [680, 890], [1150, 1340], [430, 1790]];
const fencePts = (k: number, x0: number, y0: number) => FENCE.map(([x, y]) => [x0 + (x - 300) * k, y0 + (y - 890) * k] as [number, number]);

const FenceShape: React.FC<{k: number; x0: number; y0: number; draw?: number; fill?: number; stroke?: number; color?: string}> = ({k, x0, y0, draw = 1, fill = 0.12, stroke = 7, color = K.limeHi}) => {
  const pts = fencePts(k, x0, y0).map((p) => p.join(',')).join(' ');
  return (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
      <polygon points={pts} fill={color} fillOpacity={fill} />
      <polygon points={pts} fill="none" stroke={color} strokeWidth={stroke} strokeLinejoin="round" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw}
        style={{filter: 'drop-shadow(0 0 12px rgba(215,242,115,.5))'}} />
    </svg>
  );
};

// ---------- Cena 2: a cerca virtual e uma area definida no mapa (tela real do Aldeia Tracking) ----------
const MAP_S = 632 / 1500;
const P2 = {w: 632, h: Math.round(3248 * MAP_S), left: (1080 - 632 - 2 * bezel(632)) / 2, top: 650};
const F2 = {k: MAP_S, x0: P2.left + bezel(632) + 300 * MAP_S, y0: P2.top + bezel(632) + 890 * MAP_S};
export const S2_CUE = {draw: 40, tag: 70};

export const Scene2: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const up = sp(frame, 5, {damping: 17, stiffness: 110, mass: 0.8});
  const rise = interpolate(up, [0, 1], [900, 0]);
  const out = exitP(frame, dur, 12);
  const draw = interpolate(frame, [S2_CUE.draw, S2_CUE.draw + 32], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const fill = interpolate(frame, [S2_CUE.draw + 26, S2_CUE.draw + 42], [0, 1], CL);
  const tag = sp(frame, S2_CUE.tag, {damping: 12, stiffness: 190, mass: 0.6});
  const L = fencePts(F2.k, F2.x0, F2.y0 + rise)[0];
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 70, top: 300, opacity: 1 - out}}>
        <T size={50} weight={400} color={SOFT}><Up at={3}>No Aldeia Tracking, a cerca virtual é</Up></T>
        <T size={106} style={{marginTop: 16}}>
          <div><Up at={8} style={{marginRight: '0.24em'}}>uma</Up><Up at={11} style={{color: K.limeHi}}>área definida</Up></div>
          <div><Up at={15} style={{color: K.limeHi}}>no mapa.</Up></div>
        </T>
      </div>
      <Phone w={P2.w} h={P2.h} style={{left: P2.left, top: P2.top + rise + out * 560, opacity: 1 - out}}>
        <Img src={staticFile('p6/app_mapa.jpg')} style={{width: P2.w, height: P2.h, display: 'block'}} />
      </Phone>
      <FenceShape k={F2.k} x0={F2.x0} y0={F2.y0 + rise} draw={draw} fill={0.3 * fill} stroke={7} />
      <div style={{position: 'absolute', left: L[0] - 108, top: L[1] - 32, width: 64, height: 64, borderRadius: 32, background: K.limeHi, display: 'flex', alignItems: 'center', justifyContent: 'center',
        boxShadow: '0 10px 24px rgba(0,0,0,.4)', opacity: (1 - out) * Math.min(1, tag * 1.6), transform: `scale(${tag}) translateX(${Math.sin(Math.max(0, frame - S2_CUE.tag) / 5) * 5}px)`}}>
        <Icon name="arrowr" color={K.petrol} size={38} sw={2.8} />
      </div>
      <div style={{position: 'absolute', left: 70, top: L[1] - 104, opacity: (1 - out) * Math.min(1, tag * 1.6), transform: `scale(${interpolate(tag, [0, 1], [0.6, 1])})`, transformOrigin: '0% 100%'}}>
        <Tag style={{boxShadow: '0 10px 24px rgba(0,0,0,.4)'}}>Área definida</Tag>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Cena 3: saiu da area, o cliente recebe o alerta na hora ----------
const F3 = {k: 0.74, x0: 205, y0: 790};
const A0: [number, number] = [470, 1180];
const A1: [number, number] = [780, 880];
const TX = 0.679; // ponto do caminho em que o veiculo cruza a cerca
export const S3_CUE = {car: 22, go: 44, cross: 90, card: 100};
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

export const Scene3: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const out = exitP(frame, dur);
  const p = sp(frame, 0, {damping: 20, stiffness: 90, mass: 0.9});
  const k = lerp(F2.k, F3.k, p), x0 = lerp(F2.x0, F3.x0, p), y0 = lerp(F2.y0, F3.y0, p);
  const t = interpolate(frame, [S3_CUE.go, S3_CUE.go + 81], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const cx = lerp(A0[0], A1[0], t), cy = lerp(A0[1], A1[1], t);
  const X: [number, number] = [lerp(A0[0], A1[0], TX), lerp(A0[1], A1[1], TX)];
  const car = sp(frame, S3_CUE.car, {damping: 11, stiffness: 200, mass: 0.6});
  const outside = frame >= S3_CUE.cross;
  const alert = interpolateColors(frame, [S3_CUE.cross - 2, S3_CUE.cross + 2, S3_CUE.cross + 16, S3_CUE.cross + 30], [K.limeHi, K.red, K.red, K.limeHi]);
  const card = sp(frame, S3_CUE.card, {damping: 14, stiffness: 150, mass: 0.7});
  return (
    <AbsoluteFill style={{opacity: 1 - out}}>
      {/* ruas */}
      <AbsoluteFill style={{opacity: p, WebkitMaskImage: 'linear-gradient(180deg, transparent 600px, #000 760px, #000 1480px, transparent 1800px)', maskImage: 'linear-gradient(180deg, transparent 600px, #000 760px, #000 1480px, transparent 1800px)'}}>
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0, transform: `scale(${lerp(1.08, 1, p)})`, transformOrigin: '50% 60%'}}>
          {STREETS.map((l, i) => <line key={i} x1={l.x1} y1={l.y1} x2={l.x2} y2={l.y2} stroke="#fff" strokeOpacity={l.w > 8 ? 0.13 : 0.075} strokeWidth={l.w} strokeLinecap="round" />)}
        </svg>
      </AbsoluteFill>
      <FenceShape k={k} x0={x0} y0={y0} fill={0.13} stroke={lerp(7, 8, p)} color={alert} />

      <div style={{position: 'absolute', left: 70, top: 300}}>
        <T size={54} weight={400} color={SOFT}><Up at={6}>O veículo saiu da área?</Up></T>
        <T size={98} style={{marginTop: 18}}>
          <div><Up at={56}>Seu cliente recebe</Up></div>
          <div><Up at={S3_CUE.cross} style={{marginRight: '0.22em'}}>o</Up><Up at={S3_CUE.cross + 1} style={{color: K.limeHi}}>alerta na hora.</Up></div>
        </T>
      </div>

      {/* rastro e veiculo */}
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0}}>
        <line x1={A0[0]} y1={A0[1]} x2={outside ? X[0] : cx} y2={outside ? X[1] : cy} stroke={K.limeHi} strokeWidth={7} strokeDasharray="4 18" strokeLinecap="round" />
        {outside && <line x1={X[0]} y1={X[1]} x2={cx} y2={cy} stroke={K.red} strokeWidth={7} strokeDasharray="4 18" strokeLinecap="round" />}
        {[0, 1, 2].map((i) => {
          const d = frame - S3_CUE.cross - i * 9;
          if (d < 0 || d > 34) return null;
          return <circle key={i} cx={X[0]} cy={X[1]} r={26 + d * 5.2} fill="none" stroke={K.red} strokeWidth={6} opacity={(1 - d / 34) * 0.9} />;
        })}
      </svg>
      <div style={{position: 'absolute', left: cx - 48, top: cy - 48, width: 96, height: 96, borderRadius: 48, background: '#fff', border: `7px solid ${outside ? K.red : K.limeHi}`, boxSizing: 'border-box',
        display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 16px 34px rgba(0,0,0,.5)', transform: `scale(${car})`}}>
        <Icon name="car" color={K.petrol} size={54} sw={2.2} />
      </div>

      {/* o aviso que chega no celular do cliente (texto igual ao da tela real do app) */}
      <div style={{position: 'absolute', left: 70, top: 1378, width: 940, borderRadius: 28, background: '#fff', boxShadow: '0 30px 70px rgba(0,0,0,.55)', display: 'flex', alignItems: 'center', gap: 26, padding: '26px 30px', boxSizing: 'border-box',
        opacity: Math.min(1, card * 1.6), transform: `translateY(${interpolate(card, [0, 1], [90, 0])}px) scale(${interpolate(card, [0, 1], [0.94, 1])})`}}>
        <div style={{width: 96, height: 96, borderRadius: 24, background: '#FDE6E2', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
          <Icon name="pinoff" color={K.red} size={56} sw={2.2} />
        </div>
        <div style={{flex: 1}}>
          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', fontFamily: BODY, fontSize: 22}}>
            <span style={{fontWeight: 800, letterSpacing: 2.2, color: K.mid}}>APP DA SUA CENTRAL</span>
            <span style={{fontWeight: 600, color: '#7B8D98'}}>agora</span>
          </div>
          <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 35, lineHeight: 1.2, color: K.petrol, marginTop: 8}}>O veículo MTZ-4258 saiu da cerca “Indústria”</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Cena 4: direto no app, com a marca da sua central (tela inicial real, rolando ate os avisos) ----------
const B4 = bezel(750);
const P4 = {left: (1080 - 750 - 2 * B4) / 2, top: 664};
export const S4_CUE = {tag: 30, scroll: 50, row: 82};

export const Scene4: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const out = exitP(frame, dur);
  const up = sp(frame, 3, {damping: 17, stiffness: 110, mass: 0.8});
  const top = P4.top + interpolate(up, [0, 1], [760, 0]);
  const scroll = interpolate(frame, [S4_CUE.scroll, S4_CUE.scroll + 28], [215, 500], {...CL, easing: Easing.inOut(Easing.cubic)});
  const tag = sp(frame, S4_CUE.tag, {damping: 12, stiffness: 190, mass: 0.6});
  const ring = 1 + Math.sin(Math.max(0, frame - S4_CUE.tag) / 5) * 0.05;
  const row = sp(frame, S4_CUE.row, {damping: 13, stiffness: 170, mass: 0.6});
  const src = staticFile('p6/app_home_long.png');
  return (
    <AbsoluteFill style={{opacity: 1 - out, transform: `translateY(${-out * 46}px)`}}>
      <div style={{position: 'absolute', left: 70, top: 300}}>
        <T size={54} weight={400} color={SOFT}><Up at={3}>Direto no app,</Up></T>
        <T size={98} style={{marginTop: 16}}>
          <div><Up at={8} style={{marginRight: '0.22em'}}>com a</Up><Up at={11} style={{color: K.limeHi}}>marca da</Up></div>
          <div><Up at={15} style={{color: K.limeHi}}>sua central.</Up></div>
        </T>
      </div>
      <Phone w={750} h={1626} style={{left: P4.left, top}}>
        <Img src={src} style={{position: 'absolute', left: 0, top: -scroll, width: 750}} />
        {/* destaque do aviso de cerca na lista real */}
        <div style={{position: 'absolute', left: 38, top: 1180 - scroll, width: 674, height: 162, borderRadius: 18, border: `6px solid ${K.limeHi}`, background: 'rgba(215,242,115,.16)', boxSizing: 'border-box',
          opacity: Math.min(1, row * 1.6), transform: `scale(${interpolate(row, [0, 1], [1.08, 1])})`, boxShadow: '0 0 0 2000px rgba(4,37,57,0)'}} />
        <div style={{position: 'absolute', left: 0, top: 0, width: 750, height: 215, overflow: 'hidden', boxShadow: scroll > 220 ? '0 10px 24px rgba(0,0,0,.22)' : undefined}}>
          <Img src={src} style={{width: 750, display: 'block'}} />
        </div>
        {/* onde entra a marca da central */}
        <div style={{position: 'absolute', left: 516, top: 110, width: 116, height: 54, borderRadius: 16, border: `5px solid ${K.limeHi}`, boxSizing: 'border-box', opacity: Math.min(1, tag * 1.6), transform: `scale(${tag * ring})`}} />
      </Phone>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0, opacity: Math.min(1, tag * 1.6)}}>
        <path d={`M ${P4.left + B4 + 545} ${top - 14} L ${P4.left + B4 + 545} ${top + B4 + 100}`} stroke={K.limeHi} strokeWidth={5} strokeLinecap="round" strokeDasharray="2 12" />
      </svg>
      <div style={{position: 'absolute', right: 1080 - (P4.left + 750 + 2 * B4), top: top - 62, opacity: Math.min(1, tag * 1.6), transform: `scale(${interpolate(tag, [0, 1], [0.6, 1])})`, transformOrigin: '100% 100%'}}>
        <Tag style={{boxShadow: '0 10px 24px rgba(0,0,0,.4)'}}>Sua marca aqui</Tag>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Cena 4B: o app avisa, o atendimento recebe menos ligacoes ----------
export const S4B_CUE = {done: [26, 38, 50]};

export const Scene4B: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const out = exitP(frame, dur);
  return (
    <AbsoluteFill style={{opacity: 1 - out, transform: `translateY(${-out * 46}px)`}}>
      <div style={{position: 'absolute', left: 70, top: 300}}>
        <T size={54} weight={400} color={SOFT}><Up at={3}>O app avisa o cliente.</Up></T>
        <T size={102} style={{marginTop: 18}}>
          <div><Up at={8} style={{color: K.limeHi}}>Menos ligações</Up></div>
          <div><Up at={12}>no seu atendimento.</Up></div>
        </T>
      </div>
      {DAYS.map((d, i) => <CallRow key={d} top={770 + i * 182} day={d} inAt={4 + i * 4} done={sp(frame, S4B_CUE.done[i], {damping: 16, stiffness: 150, mass: 0.6})} />)}
    </AbsoluteFill>
  );
};

// ---------- Cena 5: quer ver o app com a sua marca? ----------
const S5S = 0.72;
const B5 = bezel(750 * S5S);
export const S5_CUE = {pill: 30};

export const Scene5: React.FC = () => {
  const frame = useCurrentFrame();
  const up = sp(frame, 4, {damping: 18, stiffness: 100, mass: 0.9});
  const tri = interpolate(frame, [6, 50], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const pill = sp(frame, S5_CUE.pill, {damping: 11, stiffness: 180, mass: 0.6});
  const pulse = 1 + Math.sin(Math.max(0, frame - S5_CUE.pill) / 5) * 0.018;
  const SC = 3.1;
  return (
    <AbsoluteFill>
      {/* o triangulo da marca, em contorno, atras do celular */}
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0}}>
        <g transform={`translate(${540 - (MARK_W * SC) / 2 + 60} ${740 + (1 - up) * 240}) scale(${SC})`}>
          <path d={MARK_BODY} fill="rgba(0,107,166,.22)" />
          <path d={MARK_BODY} fill="none" stroke={K.limeHi} strokeOpacity={0.6} strokeWidth={1.1} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - tri} />
        </g>
      </svg>
      <div style={{position: 'absolute', left: 70, top: 300}}>
        <T size={62} weight={400} color={SOFT}><Up at={3}>Quer ver o app</Up></T>
        <T size={106} style={{marginTop: 14}}><Up at={8} style={{color: K.limeHi}}>com a sua marca?</Up></T>
      </div>
      <div style={{position: 'absolute', left: 70, top: 548, opacity: Math.min(1, pill * 1.6), transform: `scale(${interpolate(pill, [0, 1], [0.6, 1]) * pulse})`, transformOrigin: '0% 50%'}}>
        <div style={{display: 'inline-block', background: K.limeHi, borderRadius: 60, padding: '24px 40px', fontFamily: BODY, fontWeight: 700, fontSize: 35, color: K.petrol, whiteSpace: 'nowrap', boxShadow: '0 16px 40px rgba(0,0,0,.4)'}}>
          Peça uma demonstração pelo link da bio.
        </div>
      </div>
      <Phone w={750 * S5S} h={1624 * S5S} style={{left: (1080 - 750 * S5S - 2 * B5) / 2, top: 800 + interpolate(up, [0, 1], [700, 0]) - Math.sin(frame / 24) * 8}}>
        <Img src={staticFile('p6/app_inicio.png')} style={{width: 750 * S5S, height: 1624 * S5S, display: 'block'}} />
      </Phone>
    </AbsoluteFill>
  );
};

// usado pelo MARK_H para manter o import (altura do simbolo, se precisar reposicionar)
export const MARK_RATIO = MARK_W / MARK_H;
