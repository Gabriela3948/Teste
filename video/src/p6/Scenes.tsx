import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, interpolateColors, staticFile, useCurrentFrame} from 'remotion';
import {rnd} from '../common/Fx';
import {Icon} from '../common/Icons';
import {MARK_BODY, MARK_W} from '../common/markPaths';
import {CallRow, CL, Phone, T, Tag, Up, bezel, exitP, lerp, sp} from './Kit';
import {BODY, K, W, wl} from './id';

const SOFT = 'rgba(255,255,255,.92)';

// ---------- Cena 1: toda semana, a mesma ligacao ----------
const DAYS = ['segunda', 'quarta', 'sexta'];
export const ROW_AT = [wl(W.semana), wl(W.mesma) - 3, wl(W.ligacao)];

export const Scene1: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const out = exitP(frame, dur, 7);
  return (
    <AbsoluteFill style={{opacity: 1 - out, transform: `translateY(${-out * 46}px)`}}>
      <div style={{position: 'absolute', left: 70, top: 300}}>
        <T size={54} weight={400} color={SOFT}><Up at={3}>Toda semana, a mesma ligação:</Up></T>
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
export const S2_CUE = {draw: wl(W.cerca), tag: wl(W.definida)};

export const Scene2: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const up = sp(frame, 4, {damping: 17, stiffness: 110, mass: 0.8});
  const rise = interpolate(up, [0, 1], [900, 0]);
  const out = exitP(frame, dur, 12);
  const draw = interpolate(frame, [S2_CUE.draw, S2_CUE.draw + 44], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const fill = interpolate(frame, [S2_CUE.draw + 36, S2_CUE.draw + 52], [0, 1], CL);
  const tag = sp(frame, S2_CUE.tag, {damping: 12, stiffness: 190, mass: 0.6});
  const L = fencePts(F2.k, F2.x0, F2.y0 + rise)[0];
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 70, top: 300, opacity: 1 - out}}>
        <T size={50} weight={400} color={SOFT}><Up at={4}>No Aldeia Tracking, a cerca virtual é</Up></T>
        <T size={106} style={{marginTop: 16}}>
          <div><Up at={wl(W.uma) - 2} style={{marginRight: '0.24em'}}>uma</Up><Up at={wl(W.area) - 2} style={{color: K.limeHi}}>área definida</Up></div>
          <div><Up at={wl(W.noMapa) - 2} style={{color: K.limeHi}}>no mapa.</Up></div>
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

// ---------- Cena 3: saiu da area, o cliente recebe o alerta na hora, direto no app ----------
const F3 = {k: 0.74, x0: 205, y0: 790};
const A0: [number, number] = [470, 1180];
const A1: [number, number] = [780, 880];
const TX = 0.679; // ponto do caminho em que o veiculo cruza a cerca
export const S3_CUE = {car: 3, go: 6, cross: 26, card: wl(W.alerta), tag: wl(W.direto)};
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
  const out = exitP(frame, dur, 8);
  const p = sp(frame, 0, {damping: 20, stiffness: 110, mass: 0.8});
  const k = lerp(F2.k, F3.k, p), x0 = lerp(F2.x0, F3.x0, p), y0 = lerp(F2.y0, F3.y0, p);
  // o veiculo anda com a cerca enquanto ela cresce e cruza a borda no quadro S3_CUE.cross
  const t = interpolate(frame, [S3_CUE.go, S3_CUE.go + 35], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const s0 = lerp(F2.k / F3.k, 1, p);
  const px = (x: number) => x0 + (x - F3.x0) * s0, py = (y: number) => y0 + (y - F3.y0) * s0;
  const cx = px(lerp(A0[0], A1[0], t)), cy = py(lerp(A0[1], A1[1], t));
  const X: [number, number] = [px(lerp(A0[0], A1[0], TX)), py(lerp(A0[1], A1[1], TX))];
  const O: [number, number] = [px(A0[0]), py(A0[1])];
  const car = sp(frame, S3_CUE.car, {damping: 11, stiffness: 200, mass: 0.6});
  const outside = frame >= S3_CUE.cross;
  const alert = interpolateColors(frame, [S3_CUE.cross - 2, S3_CUE.cross + 2, S3_CUE.cross + 22, S3_CUE.cross + 36], [K.limeHi, K.red, K.red, K.limeHi]);
  const card = sp(frame, S3_CUE.card, {damping: 14, stiffness: 150, mass: 0.7});
  const tag = sp(frame, S3_CUE.tag, {damping: 12, stiffness: 190, mass: 0.6});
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
        <T size={54} weight={400} color={SOFT}><Up at={5}>O veículo saiu da área?</Up></T>
        <T size={98} style={{marginTop: 18}}>
          <div><Up at={wl(W.seu) - 2}>Seu cliente recebe</Up></div>
          <div><Up at={wl(W.o) - 2} style={{marginRight: '0.22em'}}>o</Up><Up at={wl(W.o) - 1} style={{color: K.limeHi}}>alerta na hora.</Up></div>
        </T>
      </div>

      {/* rastro e veiculo */}
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0}}>
        <line x1={O[0]} y1={O[1]} x2={outside ? X[0] : cx} y2={outside ? X[1] : cy} stroke={K.limeHi} strokeWidth={7} strokeDasharray="4 18" strokeLinecap="round" opacity={car} />
        {outside && <line x1={X[0]} y1={X[1]} x2={cx} y2={cy} stroke={K.red} strokeWidth={7} strokeDasharray="4 18" strokeLinecap="round" />}
        {[0, 1, 2].map((i) => {
          const d = frame - S3_CUE.cross - i * 9;
          if (d < 0 || d > 34) return null;
          return <circle key={i} cx={X[0]} cy={X[1]} r={26 + d * 5.2} fill="none" stroke={K.red} strokeWidth={6} opacity={(1 - d / 34) * 0.9} />;
        })}
      </svg>
      <div style={{position: 'absolute', left: cx - 48, top: cy - 48, width: 96, height: 96, borderRadius: 48, background: '#fff', border: `7px solid ${outside ? K.red : K.limeHi}`, boxSizing: 'border-box',
        display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 16px 34px rgba(0,0,0,.5)', transform: `scale(${car * lerp(0.7, 1, p)})`}}>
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
            <span style={{fontWeight: 800, letterSpacing: 2.2, color: K.mid}}>ALDEIA TRACKING</span>
            <span style={{fontWeight: 600, color: '#7B8D98'}}>agora</span>
          </div>
          <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 35, lineHeight: 1.2, color: K.petrol, marginTop: 8}}>O veículo MTZ-4258 saiu da cerca “Indústria”</div>
        </div>
        <div style={{position: 'absolute', right: 28, top: -24, opacity: Math.min(1, tag * 1.6), transform: `scale(${interpolate(tag, [0, 1], [0.5, 1])}) rotate(${interpolate(tag, [0, 1], [-8, 0])}deg)`, transformOrigin: '100% 100%'}}>
          <Tag style={{boxShadow: '0 10px 24px rgba(0,0,0,.35)'}}>Direto no app</Tag>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Cena 4: o app avisa, o atendimento recebe menos ligacoes ----------
export const S4_CUE = {done: [wl(W.menos) + 6, wl(W.menos) + 18, wl(W.atendimento) + 1]};

export const Scene4: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const out = exitP(frame, dur);
  return (
    <AbsoluteFill style={{opacity: 1 - out, transform: `translateY(${-out * 46}px)`}}>
      <div style={{position: 'absolute', left: 70, top: 300}}>
        <T size={54} weight={400} color={SOFT}><Up at={3}>O app avisa o cliente.</Up></T>
        <T size={102} style={{marginTop: 18}}>
          <div><Up at={wl(W.menos) - 2} style={{color: K.limeHi}}>Menos ligações</Up></div>
          <div><Up at={wl(W.noSeu) - 2}>no seu atendimento.</Up></div>
        </T>
      </div>
      {DAYS.map((d, i) => <CallRow key={d} top={770 + i * 182} day={d} inAt={2 + i * 3} done={sp(frame, S4_CUE.done[i], {damping: 16, stiffness: 150, mass: 0.6})} />)}
    </AbsoluteFill>
  );
};

// ---------- Cena 5: o app tambem pode levar a marca da central (white label, contratado a parte) ----------
const B5 = bezel(750);
const P5 = {left: (1080 - 750 - 2 * B5) / 2, top: 756};
export const S5_CUE = {ring: wl(W.marca), box: wl(W.em), stress: wl(W.contratado)};

export const Scene5: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const out = exitP(frame, dur);
  const up = sp(frame, 3, {damping: 17, stiffness: 110, mass: 0.8});
  const top = P5.top + interpolate(up, [0, 1], [760, 0]);
  const ringIn = sp(frame, S5_CUE.ring, {damping: 12, stiffness: 190, mass: 0.6});
  const ring = 1 + Math.sin(Math.max(0, frame - S5_CUE.ring) / 5) * 0.05;
  const box = sp(frame, S5_CUE.box, {damping: 13, stiffness: 170, mass: 0.6});
  const sd = frame - S5_CUE.stress;
  const stress = sd >= 0 && sd < 14 ? Math.sin((sd / 14) * Math.PI) * 0.045 : 0;
  const src = staticFile('p6/app_home_long.png');
  return (
    <AbsoluteFill style={{opacity: 1 - out, transform: `translateY(${-out * 46}px)`}}>
      <div style={{position: 'absolute', left: 70, top: 300}}>
        <T size={54} weight={400} color={SOFT}><Up at={5}>O app também pode levar</Up></T>
        <T size={98} style={{marginTop: 16}}>
          <div><Up at={wl(W.aMarca) - 2} style={{marginRight: '0.22em'}}>a</Up><Up at={wl(W.aMarca) - 1} style={{color: K.limeHi}}>marca da</Up></div>
          <div><Up at={wl(W.sua) - 2} style={{color: K.limeHi}}>sua central.</Up></div>
        </T>
      </div>
      <Phone w={750} h={1626} style={{left: P5.left, top}}>
        <Img src={src} style={{position: 'absolute', left: 0, top: -215, width: 750}} />
        <div style={{position: 'absolute', left: 0, top: 0, width: 750, height: 215, overflow: 'hidden'}}>
          <Img src={src} style={{width: 750, display: 'block'}} />
        </div>
        {/* onde entra a marca da central */}
        <div style={{position: 'absolute', left: 516, top: 110, width: 116, height: 54, borderRadius: 16, border: `5px solid ${K.limeHi}`, boxSizing: 'border-box', opacity: Math.min(1, ringIn * 1.6), transform: `scale(${ringIn * ring})`}} />
        <div style={{position: 'absolute', right: 24, top: 200, opacity: Math.min(1, ringIn * 1.6), transform: `scale(${interpolate(ringIn, [0, 1], [0.5, 1])})`, transformOrigin: '70% 0%'}}>
          <svg width={30} height={18} viewBox="0 0 30 18" style={{position: 'absolute', right: 70, top: -15}}><path d="M15 0L30 18H0z" fill={K.limeHi} /></svg>
          <Tag size={25} style={{boxShadow: '0 10px 24px rgba(0,0,0,.35)'}}>Sua marca aqui</Tag>
        </div>
      </Phone>
      {/* o cuidado: white label e contratado a parte */}
      <div style={{position: 'absolute', left: 70, top: 610, background: K.limeHi, borderRadius: 14, padding: '20px 28px', boxShadow: '0 18px 44px rgba(0,0,0,.45)', display: 'flex', alignItems: 'center', gap: 16,
        fontFamily: BODY, fontWeight: 500, fontSize: 34, color: K.petrol, whiteSpace: 'nowrap', opacity: Math.min(1, box * 1.6), transform: `translateY(${interpolate(box, [0, 1], [30, 0])}px) scale(${interpolate(box, [0, 1], [0.9, 1]) + stress})`, transformOrigin: '0% 50%'}}>
        <span style={{fontWeight: 800}}>White label:</span>
        <span>serviço <b style={{fontWeight: 800}}>contratado à parte.</b></span>
      </div>
    </AbsoluteFill>
  );
};

// ---------- Cena 6: peca uma demonstracao pelo link da bio ----------
const S6S = 0.72;
const B6 = bezel(750 * S6S);
export const S6_CUE = {pill: wl(W.pelo)};

export const Scene6: React.FC = () => {
  const frame = useCurrentFrame();
  const up = sp(frame, 3, {damping: 18, stiffness: 100, mass: 0.9});
  const tri = interpolate(frame, [5, 46], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const pill = sp(frame, S6_CUE.pill, {damping: 11, stiffness: 180, mass: 0.6});
  const pulse = 1 + Math.sin(Math.max(0, frame - S6_CUE.pill) / 5) * 0.02;
  const SC = 3.1;
  return (
    <AbsoluteFill>
      {/* o triangulo da marca, em contorno, atras do celular */}
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0}}>
        <g transform={`translate(${540 - (MARK_W * SC) / 2 + 60} ${800 + (1 - up) * 240}) scale(${SC})`}>
          <path d={MARK_BODY} fill="rgba(0,107,166,.22)" />
          <path d={MARK_BODY} fill="none" stroke={K.limeHi} strokeOpacity={0.6} strokeWidth={1.1} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - tri} />
        </g>
      </svg>
      <div style={{position: 'absolute', left: 70, top: 300}}>
        <T size={116}>
          <div><Up at={wl(W.peca) - 2}>Peça uma</Up></div>
          <div><Up at={wl(W.demonstracao) - 2} style={{color: K.limeHi}}>demonstração</Up></div>
        </T>
      </div>
      <div style={{position: 'absolute', left: 70, top: 596, opacity: Math.min(1, pill * 1.6), transform: `scale(${interpolate(pill, [0, 1], [0.6, 1]) * pulse})`, transformOrigin: '0% 50%'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16, background: K.limeHi, borderRadius: 70, padding: '26px 46px 26px 40px', fontFamily: BODY, fontWeight: 800, fontSize: 46, color: K.petrol, whiteSpace: 'nowrap', boxShadow: '0 16px 40px rgba(0,0,0,.4)'}}>
          <svg width={50} height={50} viewBox="0 0 24 24" fill="none" stroke={K.petrol} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round"><path d="M10 14a4 4 0 0 0 5.700 0l3-3a4 4 0 0 0-5.700-5.700l-1 1" /><path d="M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1-1" /></svg>
          pelo link da bio
        </div>
      </div>
      <Phone w={750 * S6S} h={1624 * S6S} style={{left: (1080 - 750 * S6S - 2 * B6) / 2, top: 860 + interpolate(up, [0, 1], [700, 0]) - Math.sin(frame / 24) * 8}}>
        <Img src={staticFile('p6/app_inicio.png')} style={{width: 750 * S6S, height: 1624 * S6S, display: 'block'}} />
      </Phone>
    </AbsoluteFill>
  );
};
