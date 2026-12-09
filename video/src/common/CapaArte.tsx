import React from 'react';
import {AbsoluteFill} from 'remotion';
import {MapLines} from './Fx';

// Capa de Reel em arte (sem foto): logo, selo, chamada, titulo, caixa de apoio e o triangulo com o play no canto.
// O conteudo fica na faixa central 3:4 (y 240 a 1680), que e o recorte da grade do perfil.
export type Tom = 'claro' | 'escuro';
export type Pal = {
  ink: string; hl: string; label: string; pillBg: string; pillTx: string; box: string; boxTx: string;
  tri: [string, string]; circ: string; play: string; ring: string; shadow: string;
};
export const PAL: Record<Tom, Pal> = {
  claro: {
    ink: '#15202B', hl: '#80A038', label: '#80A038', pillBg: '#14202C', pillTx: '#B8D060', box: '#B8D060', boxTx: '#15202B',
    tri: ['#305068', '#305068'], circ: '#102030', play: '#B4D060', ring: 'rgba(180,208,96,.75)', shadow: '0 14px 30px rgba(21,32,43,.16)',
  },
  escuro: {
    ink: '#FFFFFF', hl: '#B0F7B6', label: '#B0F7B6', pillBg: '#B0F7B6', pillTx: '#06202E', box: '#B0F7B6', boxTx: '#06202E',
    tri: ['#0B6398', '#063A5C'], circ: '#04121C', play: '#B0F7B6', ring: 'rgba(176,247,182,.7)', shadow: '0 22px 50px rgba(0,0,0,.45)',
  },
};

export const FundoCapa: React.FC<{tom: Tom}> = ({tom}) =>
  tom === 'claro' ? (
    <AbsoluteFill style={{background: '#EBF0EC'}}>
      <MapLines color="#E0E5E2" opacity={1} seed={23} />
    </AbsoluteFill>
  ) : (
    <AbsoluteFill style={{background: '#04070D'}}>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 105% 52% at 22% 44%, rgba(0,107,166,.78) 0%, rgba(0,82,128,.5) 30%, rgba(0,41,64,.3) 58%, rgba(4,7,13,0) 82%)'}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 34% at 96% 12%, rgba(0,41,64,.8) 0%, rgba(4,7,13,0) 74%)'}} />
      <MapLines color="#fff" opacity={0.035} seed={23} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(2,4,8,.55) 0%, rgba(2,4,8,0) 22%, rgba(2,4,8,0) 80%, rgba(2,4,8,.4) 100%)'}} />
    </AbsoluteFill>
  );

// triangulo do canto inferior direito com o botao de play
export const TrianguloPlay: React.FC<{pal: Pal; id: string}> = ({pal, id}) => (
  <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0}}>
    <defs>
      <linearGradient id={id} x1="0.2" y1="0.1" x2="0.9" y2="1">
        <stop offset="0" stopColor={pal.tri[0]} />
        <stop offset="1" stopColor={pal.tri[1]} />
      </linearGradient>
    </defs>
    <polygon points="1080,1079 1080,1920 326,1920" fill={`url(#${id})`} />
    <circle cx={900} cy={1498} r={118} fill="none" stroke={pal.ring} strokeWidth={2.5} />
    <circle cx={900} cy={1498} r={93} fill={pal.circ} />
    <path d="M871 1461 L871 1537 L937 1499 Z" fill={pal.play} stroke={pal.play} strokeWidth={7} strokeLinejoin="round" />
  </svg>
);

export const Selo: React.FC<{pal: Pal; font: string; children: React.ReactNode; style?: React.CSSProperties}> = ({pal, font, children, style}) => (
  <div style={{position: 'absolute', height: 65, borderRadius: 33, background: pal.pillBg, color: pal.pillTx, display: 'flex', alignItems: 'center', padding: '0 19px 0 32px', boxSizing: 'border-box',
    fontFamily: font, fontWeight: 700, fontSize: 29, letterSpacing: 13, whiteSpace: 'nowrap', ...style}}>{children}</div>
);

export const Chamada: React.FC<{pal: Pal; font: string; children: React.ReactNode; style?: React.CSSProperties}> = ({pal, font, children, style}) => (
  <div style={{position: 'absolute', fontFamily: font, fontWeight: 500, fontSize: 31, lineHeight: 1, letterSpacing: 6.3, color: pal.label, whiteSpace: 'nowrap', ...style}}>{children}</div>
);

export const CaixaApoio: React.FC<{pal: Pal; font: string; children: React.ReactNode; style?: React.CSSProperties}> = ({pal, font, children, style}) => (
  <div style={{position: 'absolute', borderRadius: 16, background: pal.box, boxShadow: pal.shadow, boxSizing: 'border-box', padding: '50px 30px 0 53px',
    fontFamily: font, fontWeight: 400, fontSize: 46, lineHeight: '64px', color: pal.boxTx, ...style}}>{children}</div>
);
