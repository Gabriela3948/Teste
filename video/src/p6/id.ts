// Identidade das artes da Aldeia (dezembro/26): titulos em D Sari, apoio em Montserrat, fundo escuro com degrade azul e destaque em lima.
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';

export const K = {
  petrol: '#042539', mid: '#1B455C', limeHi: '#D7F273', lime: '#B6D150', green: '#93B417',
  off: '#EEF3ED', white: '#FFFFFF', night: '#04070D', blue1: '#002940', blue2: '#006BA6', red: '#F0503A',
};
export const TITLE = 'D Sari';
export const BODY = 'Montserrat';

// 120 BPM: 15 quadros por tempo. As cenas trocam em cima dos tempos da trilha.
export const BEAT = 15;
export const S1 = 0;
export const S2 = 6 * BEAT;
export const S3 = 14 * BEAT;
export const S4 = 26 * BEAT;
export const S4B = 34 * BEAT;
export const S5 = 40 * BEAT;
export const END = 47 * BEAT; // entra o encerramento padrao
export const ENDLEN = 180;
export const TOTAL = END + ENDLEN;

// a D Sari vem da pasta de fontes da agencia no Drive (fica fora do repositorio)
const FACES: [string, string][] = [['300', 'Light'], ['400', 'Regular'], ['600', 'SemiBold'], ['700', 'Bold'], ['800', 'Heavy']];
if (typeof document !== 'undefined') {
  const h = delayRender('Fonte D Sari');
  Promise.all(
    FACES.map(([w, n]) => new FontFace(TITLE, `url(${staticFile(`fonts/dsari/DSari-${n}.ttf`)})`, {weight: w}).load().then((f) => {
      document.fonts.add(f);
    })),
  )
    .then(() => continueRender(h))
    .catch((e) => cancelRender(e));
}
