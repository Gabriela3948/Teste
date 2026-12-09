import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {LightFlash, Sfx} from '../common/Fx';
import {Bg, CL, Tag, key, sp} from './Kit';
import {ROW_AT, S2_CUE, S3_CUE, S4_CUE, S5_CUE, S6_CUE, Scene1, Scene2, Scene3, Scene4, Scene5, Scene6} from './Scenes';
import {END, ENDLEN, NCUT, NPOS, S1, S2, S3, S4, S5, S6, TOTAL} from './id';

// cabecalho fixo: logo da Aldeia e, a partir da segunda cena, a logo do produto (Aldeia Tracking)
const Header: React.FC = () => {
  const frame = useCurrentFrame();
  const a = sp(frame, 0, {damping: 18, stiffness: 120, mass: 0.7});
  const tagOut = interpolate(frame, [S2 - 12, S2 - 4], [1, 0], CL);
  const sw = interpolate(frame, [S2 - 2, S2 + 8], [0, 1], CL);
  return (
    <>
      <Img src={staticFile('common/logo_ondark.png')} style={{position: 'absolute', left: 70, top: 150, height: 72, opacity: a}} />
      <div style={{position: 'absolute', right: 70, top: 166, opacity: tagOut * a}}><Tag>Cerca virtual</Tag></div>
      <Img src={staticFile('p6/logo_tracking.png')} style={{position: 'absolute', right: 70, top: 153, height: 66, opacity: sw}} />
    </>
  );
};

// "Cercas virtuais": video inteiro em motion, com narracao, na identidade das artes da Aldeia
export const ReelCercas: React.FC = () => {
  const frame = useCurrentFrame();
  const gx = key(frame, [[S1, 76], [S2, 80], [S3, 28], [S4, 24], [S5, 74], [S6, 50]]);
  const gy = key(frame, [[S1, 80], [S2, 34], [S3, 62], [S4, 66], [S5, 74], [S6, 82]]);
  // a trilha fica baixa sob a narracao e sobe na animacao final da logo
  const musicVol = (fr: number) => interpolate(fr, [0, 6, END - 8, END + 14, TOTAL - 14, TOTAL], [0, 0.17, 0.17, 0.8, 0.8, 0], CL);
  return (
    <AbsoluteFill style={{background: '#04070D'}}>
      <Bg gx={gx} gy={gy} />
      <Sequence from={S1} durationInFrames={S2 - S1}><Scene1 dur={S2 - S1} /></Sequence>
      <Sequence from={S2} durationInFrames={S3 - S2}><Scene2 dur={S3 - S2} /></Sequence>
      <Sequence from={S3} durationInFrames={S4 - S3}><Scene3 dur={S4 - S3} /></Sequence>
      <Sequence from={S4} durationInFrames={S5 - S4}><Scene4 dur={S5 - S4} /></Sequence>
      <Sequence from={S5} durationInFrames={S6 - S5}><Scene5 dur={S6 - S5} /></Sequence>
      <Sequence from={S6} durationInFrames={END - S6 + 8}><Scene6 /></Sequence>
      <Header />

      <LightFlash at={END} />
      <Sequence from={END} durationInFrames={ENDLEN}>
        <AbsoluteFill style={{background: '#141F52'}}><OffthreadVideo src={staticFile('p2/closing.mp4')} style={{width: '100%', height: '100%'}} /></AbsoluteFill>
      </Sequence>

      {/* narracao: cada frase entra logo depois do corte da sua cena */}
      {NPOS.map((p, i) => {
        const len = NCUT[i + 1] - NCUT[i];
        return (
          <Sequence key={`n${i}`} from={p} durationInFrames={len}>
            <Audio src={staticFile('p6/narr.wav')} startFrom={NCUT[i]} endAt={NCUT[i + 1]} volume={(fr) => interpolate(fr, [0, 2, len - 2, len], [0, 0.92, 0.92, 0], CL)} />
          </Sequence>
        );
      })}

      {/* efeitos sonoros */}
      {ROW_AT.map((c) => <Sfx key={`r${c}`} at={S1 + c} name="pop" vol={0.24} />)}
      <Sequence from={S1 + ROW_AT[0] + 2} durationInFrames={30}><Audio src={staticFile('p6/buzz.mp3')} volume={0.24} /></Sequence>
      <Sequence from={S1 + ROW_AT[2] + 2} durationInFrames={30}><Audio src={staticFile('p6/buzz.mp3')} volume={0.28} /></Sequence>

      <Sfx at={S2 - 3} name="whoosh" vol={0.26} />
      <Sfx at={S2 + S2_CUE.draw} name="sign" vol={0.2} />
      <Sfx at={S2 + S2_CUE.tag} name="pop" vol={0.3} />

      <Sfx at={S3 - 4} name="whoosh" vol={0.24} />
      <Sfx at={S3 + S3_CUE.cross} name="error" vol={0.34} />
      <Sfx at={S3 + S3_CUE.card} name="chime" vol={0.36} />
      <Sfx at={S3 + S3_CUE.tag} name="pop" vol={0.28} />

      <Sfx at={S4 - 3} name="whoosh" vol={0.26} />
      {S4_CUE.done.map((c) => <Sfx key={`d${c}`} at={S4 + c} name="tick" vol={0.38} />)}
      <Sfx at={S4 + S4_CUE.done[2] + 3} name="chime" vol={0.26} />

      <Sfx at={S5 - 3} name="whoosh" vol={0.26} />
      <Sfx at={S5 + S5_CUE.ring} name="pop" vol={0.3} />
      <Sfx at={S5 + S5_CUE.box} name="pop" vol={0.34} />

      <Sfx at={S6 - 3} name="whoosh" vol={0.26} />
      <Sfx at={S6 + S6_CUE.pill} name="pop" vol={0.4} />
      <Sfx at={END - 6} name="whoosh" vol={0.36} />

      <Audio src={staticFile('p6/music.mp3')} volume={musicVol} />
    </AbsoluteFill>
  );
};
