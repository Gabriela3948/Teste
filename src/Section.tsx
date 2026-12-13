import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Freeze,
  OffthreadVideo,
  Sequence,
  cancelRender,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
} from 'remotion';

const serif = 'Cormorant Titulo';
const sans = 'Montserrat Titulo';

const loadFont = (family: string, file: string) => {
  if (typeof document === 'undefined') {
    return;
  }
  const handle = delayRender(`fonte ${family}`);
  const face = new FontFace(family, `url(${staticFile(file)}) format('woff2')`);
  face
    .load()
    .then(() => {
      document.fonts.add(face);
      continueRender(handle);
    })
    .catch((err) => cancelRender(err));
};
loadFont(serif, 'fonts/cormorant-italic-500.woff2');
loadFont(sans, 'fonts/montserrat-400.woff2');

export type Shot = {file: string; from: number; dur: number; vol: number; xf: number};
export type Voice = {file: string; from: number; dur: number};
export type Timeline = {shots: Shot[]; vos: Voice[]; music: string; dur: number};

export const OUTRO = 90;
export const COUPLE = 'Henrique & Andrisa';
export const DATE = '12 · 12 · 2026';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Names: React.FC<{small?: string; size?: number}> = ({small = DATE, size = 104}) => (
  <AbsoluteFill
    style={{
      justifyContent: 'center',
      alignItems: 'center',
      color: 'white',
      textShadow: '0 2px 24px rgba(0,0,0,0.55)',
    }}
  >
    <div style={{fontFamily: serif, fontSize: size, lineHeight: 1}}>{COUPLE}</div>
    <div
      style={{
        fontFamily: sans,
        fontSize: size * 0.21,
        letterSpacing: size * 0.09,
        marginTop: size * 0.32,
        textTransform: 'uppercase',
      }}
    >
      {small}
    </div>
  </AbsoluteFill>
);

const Clip: React.FC<{shot: Shot; prev?: Shot}> = ({shot, prev}) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, shot.dur], [1.0, 1.035]);
  const opacity = shot.xf ? interpolate(frame, [0, shot.xf], [0, 1], clamp) : 1;
  return (
    <AbsoluteFill style={{backgroundColor: 'black'}}>
      {shot.xf && prev && frame < shot.xf ? (
        <AbsoluteFill style={{transform: 'scale(1.035)'}}>
          <Freeze frame={prev.dur - 1}>
            <OffthreadVideo src={staticFile(prev.file)} muted />
          </Freeze>
        </AbsoluteFill>
      ) : null}
      <AbsoluteFill style={{transform: `scale(${scale})`, opacity}}>
        <OffthreadVideo src={staticFile(shot.file)} volume={shot.vol} muted={shot.vol === 0} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Section: React.FC<{
  tl: Timeline;
  intro?: boolean; // titulo de abertura sobre os primeiros takes
  fadeIn?: boolean; // abre do preto
  outro?: boolean; // cartela final com os nomes
  fadeOutTo?: 'black' | 'transparent';
  subtitle?: string;
  musicIn?: number; // quadros de entrada da trilha
  musicOut?: number; // quadros de saida da trilha (padrao: junto com a imagem)
}> = ({tl, intro, fadeIn = true, outro, fadeOutTo = 'black', subtitle, musicIn = 30, musicOut}) => {
  const frame = useCurrentFrame();
  const total = tl.dur + (outro ? OUTRO : 0);
  const FADE = 30;

  const musicVolume = (f: number) => {
    let v = 0.8;
    for (const vo of tl.vos) {
      const d = interpolate(
        f,
        [vo.from - 12, vo.from, vo.from + vo.dur, vo.from + vo.dur + 18],
        [1, 0.2, 0.2, 1],
        clamp,
      );
      v = Math.min(v, 0.8 * d);
    }
    const edgeIn = interpolate(f, [0, musicIn], [0, 1], clamp);
    const edgeOut = musicOut
      ? interpolate(f, [total - musicOut, total], [1, 0], clamp)
      : interpolate(f, [total - (outro ? OUTRO : 45), total - 2], [1, 0], clamp);
    return v * edgeIn * edgeOut;
  };

  const inOpacity = fadeIn ? interpolate(frame, [0, 18], [0, 1], clamp) : 1;
  const videoEnd = outro ? tl.dur : total;
  const outOpacity = interpolate(frame, [videoEnd - FADE, videoEnd], [1, 0], clamp);
  const titleOpacity = interpolate(frame, [12, 36, 100, 130], [0, 1, 1, 0], clamp);
  const outroOpacity = !outro ? 0 : interpolate(frame, [tl.dur - 6, tl.dur + 22, total - 22, total - 2], [0, 1, 1, 0], clamp);

  return (
    <AbsoluteFill style={{backgroundColor: fadeOutTo === 'black' ? 'black' : undefined}}>
      <AbsoluteFill style={{opacity: Math.min(inOpacity, outOpacity)}}>
        {tl.shots.map((s, i) => (
          <Sequence key={s.file} from={s.from} durationInFrames={s.dur} premountFor={30}>
            <Clip shot={s} prev={tl.shots[i - 1]} />
          </Sequence>
        ))}
        {intro ? (
          <AbsoluteFill style={{opacity: titleOpacity, backgroundColor: 'rgba(0,0,0,0.18)'}}>
            <Names small={subtitle} />
          </AbsoluteFill>
        ) : null}
      </AbsoluteFill>
      {outro ? (
        <AbsoluteFill style={{opacity: outroOpacity}}>
          <Names size={84} />
        </AbsoluteFill>
      ) : null}
      <Audio src={staticFile(tl.music)} volume={musicVolume} />
      {tl.vos.map((v) => (
        <Sequence key={v.file} from={v.from} durationInFrames={v.dur}>
          <Audio src={staticFile(v.file)} volume={1} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
