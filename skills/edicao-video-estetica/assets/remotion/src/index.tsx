import React from 'react';
import {registerRoot, Composition} from 'remotion';
import {Reel} from './Reel';
const ctx = (require as any).context('./data', false, /\.json$/);
const Root: React.FC = () => (
  <>
    {ctx.keys().map((k: string) => {
      const d = ctx(k);
      return <Composition key={d.id} id={d.id} component={Reel} durationInFrames={d.totalF} fps={d.fps} width={1080} height={1920} defaultProps={{d}} />;
    })}
  </>
);
registerRoot(Root);
