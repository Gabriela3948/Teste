import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {LightFlash, Sfx} from '../common/Fx';
import {Bg, CL, Tag, key, sp} from './Kit';
import {ROW_AT, S2_CUE, S3_CUE, S4B_CUE, S4_CUE, S5_CUE, Scene1, Scene2, Scene3, Scene4, Scene4B, Scene5} from './Scenes';
import {END, ENDLEN, S1, S2, S3, S4, S4B, S5, TOTAL} from './id';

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

// "Cercas virtuais": video inteiro em motion, sem narracao, na identidade das artes da Aldeia
export const ReelCercas: React.FC = () => {
  const frame = useCurrentFrame();
  const gx = key(frame, [[S1, 76], [S2, 80], [S3, 28], [S4, 74], [S4B, 24], [S5, 50]]);
  const gy = key(frame, [[S1, 80], [S2, 34], [S3, 62], [S4, 74], [S4B, 66], [S5, 82]]);
  const musicVol = (fr: number) => interpolate(fr, [0, 4, TOTAL - 12, TOTAL], [0, 0.9, 0.9, 0], CL);
  return (
    <AbsoluteFill style={{background: '#04070D'}}>
      <Bg gx={gx} gy={gy} />
      <Sequence from={S1} durationInFrames={S2 - S1}><Scene1 dur={S2 - S1} /></Sequence>
      <Sequence from={S2} durationInFrames={S3 - S2}><Scene2 dur={S3 - S2} /></Sequence>
      <Sequence from={S3} durationInFrames={S4 - S3}><Scene3 dur={S4 - S3} /></Sequence>
      <Sequence from={S4} durationInFrames={S4B - S4}><Scene4 dur={S4B - S4} /></Sequence>
      <Sequence from={S4B} durationInFrames={S5 - S4B}><Scene4B dur={S5 - S4B} /></Sequence>
      <Sequence from={S5} durationInFrames={END - S5 + 8}><Scene5 /></Sequence>
      <Header />

      <LightFlash at={END} />
      <Sequence from={END} durationInFrames={ENDLEN}>
        <AbsoluteFill style={{background: '#141F52'}}><OffthreadVideo src={staticFile('p2/closing.mp4')} style={{width: '100%', height: '100%'}} /></AbsoluteFill>
      </Sequence>

      {/* efeitos sonoros */}
      {ROW_AT.map((c) => <Sfx key={`r${c}`} at={S1 + c} name="pop" vol={0.32} />)}
      <Sequence from={S1 + ROW_AT[0] + 2} durationInFrames={30}><Audio src={staticFile('p6/buzz.mp3')} volume={0.42} /></Sequence>
      <Sequence from={S1 + ROW_AT[2] + 2} durationInFrames={30}><Audio src={staticFile('p6/buzz.mp3')} volume={0.5} /></Sequence>

      <Sfx at={S2 - 3} name="whoosh" vol={0.34} />
      <Sfx at={S2 + S2_CUE.draw} name="sign" vol={0.3} />
      <Sfx at={S2 + S2_CUE.tag} name="pop" vol={0.4} />

      <Sfx at={S3 - 4} name="whoosh" vol={0.3} />
      <Sfx at={S3 + S3_CUE.car} name="pop" vol={0.38} />
      <Sfx at={S3 + S3_CUE.cross} name="error" vol={0.5} />
      <Sfx at={S3 + S3_CUE.card} name="chime" vol={0.5} />

      <Sfx at={S4 - 3} name="whoosh" vol={0.34} />
      <Sfx at={S4 + S4_CUE.tag} name="pop" vol={0.4} />
      <Sfx at={S4 + S4_CUE.row} name="ping" vol={0.36} />

      <Sfx at={S4B - 3} name="whoosh" vol={0.3} />
      {S4B_CUE.done.map((c) => <Sfx key={`d${c}`} at={S4B + c} name="tick" vol={0.5} />)}
      <Sfx at={S4B + S4B_CUE.done[2] + 3} name="chime" vol={0.36} />

      <Sfx at={S5 - 3} name="whoosh" vol={0.34} />
      <Sfx at={S5 + S5_CUE.pill} name="pop" vol={0.5} />
      <Sfx at={END - 6} name="whoosh" vol={0.4} />

      <Audio src={staticFile('p6/music.mp3')} volume={musicVol} />
    </AbsoluteFill>
  );
};
