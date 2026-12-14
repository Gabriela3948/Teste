import React from 'react';
import {AbsoluteFill, Composition, Sequence} from 'remotion';
import {OUTRO, Section, Timeline} from './Section';
import timeline from './timeline.json';

const tl = timeline as unknown as Record<'cartorio' | 'recepcao' | 'casal' | 'cartorio2' | 'recepcao2', Timeline>;
const OVERLAP = 30;
const video = {fps: 30, width: 1920, height: 1080};

const AfterMovie: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <Sequence from={tl.cartorio.dur - OVERLAP}>
      <Section tl={tl.recepcao} fadeIn={false} outro musicIn={OVERLAP} />
    </Sequence>
    <Sequence durationInFrames={tl.cartorio.dur}>
      <Section tl={tl.cartorio} intro fadeOutTo="transparent" musicOut={OVERLAP} />
    </Sequence>
  </AbsoluteFill>
);

export const Root: React.FC = () => (
  <>
    <Composition
      id="AfterMovie"
      component={AfterMovie}
      durationInFrames={tl.cartorio.dur - OVERLAP + tl.recepcao.dur + OUTRO}
      {...video}
    />
    <Composition
      id="Cartorio"
      component={() => <Section tl={tl.cartorio2} intro subtitle="Cartório · 12 · 12 · 2026" outro />}
      durationInFrames={tl.cartorio2.dur + OUTRO}
      {...video}
    />
    <Composition
      id="Recepcao"
      component={() => <Section tl={tl.recepcao2} intro subtitle="Recepção · 12 · 12 · 2026" outro />}
      durationInFrames={tl.recepcao2.dur + OUTRO}
      {...video}
    />
    <Composition
      id="Casal"
      component={() => <Section tl={tl.casal} outro />}
      durationInFrames={tl.casal.dur + OUTRO}
      {...video}
    />
  </>
);
