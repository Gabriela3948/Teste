import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {CaixaApoio, Chamada, FundoCapa, PAL, Selo, Tom, TrianguloPlay} from '../common/CapaArte';

// Capa do Reel "Conheca o Aldeia Chat no seu WhatsApp". Mesmo conteudo e layout da capa clara publicada, em versao escura.
const POP = 'Poppins';
const b = (t: string) => <span style={{fontWeight: 700}}>{t}</span>;

// logo: a versao para fundo escuro no verde-limao da Aldeia (o PDF original vem em verde-menta: p7/logo_chat_ondark.png)
export const CapaChat: React.FC<{tom?: Tom; logo?: string}> = ({tom = 'escuro', logo = 'p7/logo_chat_ondark_lima.png'}) => {
  const pal = PAL[tom];
  return (
    <AbsoluteFill>
      <FundoCapa tom={tom} />
      <TrianguloPlay pal={pal} id="triChat" />

      {tom === 'escuro' && <Img src={staticFile(logo)} style={{position: 'absolute', left: 81, top: 309, height: 132}} />}
      {/* o selo fica antes do canto em que a grade do perfil poe o icone de Reels */}
      <Selo pal={pal} font={POP} style={{right: 180, top: 343}}>EM BREVE</Selo>

      <Chamada pal={pal} font={POP} style={{left: 97, top: 566}}>ATENDIMENTO INTELIGENTE</Chamada>
      <div style={{position: 'absolute', left: 0, top: 0, fontFamily: POP, color: pal.ink, whiteSpace: 'nowrap'}}>
        <div style={{position: 'absolute', left: 95, top: 669, fontWeight: 400, fontSize: 93.5, lineHeight: 1, letterSpacing: -0.5}}>Conheça o</div>
        <div style={{position: 'absolute', left: 92, top: 789, fontWeight: 700, fontSize: 149, lineHeight: 1, letterSpacing: -1.5, color: pal.hl}}>Aldeia Chat</div>
        <div style={{position: 'absolute', left: 96, top: 962, fontWeight: 700, fontSize: 97, lineHeight: 1, letterSpacing: -0.5}}>no seu WhatsApp</div>
      </div>

      <CaixaApoio pal={pal} font={POP} style={{left: 97, top: 1108, width: 643, height: 290}}>
        <div>Agentes que {b('atendem')}</div>
        <div>{b('e resolvem')} tudo</div>
        <div>{b('sem intervenção')}.</div>
      </CaixaApoio>
    </AbsoluteFill>
  );
};
