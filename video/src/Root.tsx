import React from 'react';
import {Composition} from 'remotion';
import {Reel, TOTAL} from './Reel';
import {ReelPlataforma} from './p2/Reel';
import {TOTAL as TOTAL2} from './p2/timing';
import {ReelRedundancia} from './p3/Reel';
import {TOTAL as TOTAL3} from './p3/timing';
import {ReelFuturo} from './p4/Reel';
import {TOTAL as TOTAL4} from './p4/timing';
import {CapaMigracaoArte} from './p5/Capa';
import {ReelMigracao} from './p5/Reel';
import {TOTAL as TOTAL5} from './p5/timing';
import {CapaCercasArte, CapaCercasClara} from './p6/Capa';
import {ReelCercas} from './p6/Reel';
import {TOTAL as TOTAL6} from './p6/id';
import {CapaChat} from './p7/Capa';
import '@fontsource/montserrat/500.css';
import '@fontsource/montserrat/600.css';
import '@fontsource/montserrat/700.css';
import '@fontsource/montserrat/800.css';
import '@fontsource/poppins/400.css';
import '@fontsource/poppins/500.css';
import '@fontsource/poppins/600.css';
import '@fontsource/poppins/700.css';
import '@fontsource/noto-sans/400.css';
import '@fontsource/noto-sans/600.css';
import '@fontsource/noto-sans/700.css';
import '@fontsource/noto-sans/800.css';

export const Root: React.FC = () => (
  <>
  <Composition id="AldeiaFenatran" component={Reel} durationInFrames={TOTAL} fps={30} width={1080} height={1920} />
  <Composition id="AldeiaPlataforma" component={ReelPlataforma} durationInFrames={TOTAL2} fps={30} width={1080} height={1920} />
  <Composition id="AldeiaRedundancia" component={ReelRedundancia} durationInFrames={TOTAL3} fps={30} width={1080} height={1920} />
  <Composition id="AldeiaFuturo" component={ReelFuturo} durationInFrames={TOTAL4} fps={30} width={1080} height={1920} />
  <Composition id="AldeiaMigracao" component={ReelMigracao} durationInFrames={TOTAL5} fps={30} width={1080} height={1920} />
  <Composition id="CapaMigracaoArte" component={CapaMigracaoArte} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="AldeiaCercas" component={ReelCercas} durationInFrames={TOTAL6} fps={30} width={1080} height={1920} />
  <Composition id="CapaCercasArte" component={CapaCercasArte} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="CapaCercasClara" component={CapaCercasClara} durationInFrames={1} fps={30} width={1080} height={1920} />
  <Composition id="CapaChatEscura" component={CapaChat} durationInFrames={1} fps={30} width={1080} height={1920} defaultProps={{tom: 'escuro' as const}} />
  </>
);
