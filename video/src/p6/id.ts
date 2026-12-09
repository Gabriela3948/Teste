// Identidade das artes da Aldeia (dezembro/26): titulos em D Sari, apoio em Montserrat, fundo escuro com degrade azul e destaque em lima.
import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';

export const K = {
  petrol: '#042539', mid: '#1B455C', limeHi: '#D7F273', lime: '#B6D150', green: '#93B417',
  off: '#EEF3ED', white: '#FFFFFF', night: '#04070D', blue1: '#002940', blue2: '#006BA6', red: '#F0503A',
};
export const TITLE = 'D Sari';
export const BODY = 'Montserrat';

// 120 BPM: 15 quadros por tempo. As cenas seguem as frases da narracao e trocam em cima de tempos ou meios tempos da trilha.
export const S1 = 0;
export const S2 = 143; // "No Aldeia Tracking, a cerca virtual e uma area definida no mapa."
export const S3 = 263; // "Saiu dela? Seu cliente recebe o alerta na hora, direto no app."
export const S4 = 390; // "Sao menos ligacoes no seu atendimento."
export const S5 = 473; // "O app tambem pode levar a marca da sua central, em um servico contratado a parte."
export const S6 = 608; // "Peca uma demonstracao pelo link da bio."
export const END = 690; // entra o encerramento padrao
export const ENDLEN = 180;
export const TOTAL = END + ENDLEN;
export const SCENES = [S1, S2, S3, S4, S5, S6];

// Narracao: um arquivo so, cortado no meio das pausas entre as frases (quadros do audio).
// Cada frase comeca 6 quadros depois do corte da cena.
export const NCUT = [0, 138, 253, 375, 442, 570, 636];
const ONSET = [2.4, 143.4, 256.9, 379.1, 446.9, 573.9]; // quadro do audio em que a fala de cada frase comeca
export const NPOS = SCENES.map((s, i) => Math.round(s + 6 - (ONSET[i] - NCUT[i])));
// inicio de cada palavra no audio (segundos)
const WSTART = [
  0.08, 0.4, 1.04, 1.28, 1.68, 2.721, 2.961, 3.201, 3.481, 3.681, 3.881, // Toda semana, a mesma ligacao: meu carro ainda esta onde deixei?
  4.801, 4.961, 5.281, 5.841, 6.001, 6.321, 6.761, 6.881, 7.041, 7.321, 7.841, 8.081, // No Aldeia Tracking, a cerca virtual e uma area definida no mapa.
  8.641, 9.094, 9.601, 9.921, 10.241, 10.508, 10.561, 10.961, 11.281, 11.734, 12.001, 12.161, // Saiu dela? Seu cliente recebe o alerta na hora, direto no app.
  12.694, 12.961, 13.201, 13.721, 13.801, 13.921, // Sao menos ligacoes no seu atendimento.
  14.934, 15.041, 15.334, 15.561, 15.761, 16.041, 16.161, 16.521, 16.601, 16.801, 17.281, 17.401, 17.561, 17.961, 18.401, 18.481, // O app tambem pode levar a marca da sua central, em um servico contratado a parte.
  19.121, 19.361, 19.521, 20.161, 20.441, 20.641, 20.841, // Peca uma demonstracao pelo link da bio.
];
const seg = (i: number) => (i <= 10 ? 0 : i <= 22 ? 1 : i <= 34 ? 2 : i <= 40 ? 3 : i <= 56 ? 4 : 5);
// quadro (dentro da cena) em que a palavra i comeca a ser falada
export const wl = (i: number) => Math.round(NPOS[seg(i)] + WSTART[i] * 30 - NCUT[seg(i)]) - SCENES[seg(i)];
// indice das palavras usadas como deixa
export const W = {
  semana: 1, mesma: 3, ligacao: 4, meu: 5,
  cerca: 15, uma: 18, area: 19, definida: 20, noMapa: 21,
  saiu: 23, seu: 25, o: 28, alerta: 29, direto: 32,
  menos: 36, noSeu: 38, atendimento: 40,
  aMarca: 46, marca: 47, sua: 49, em: 51, contratado: 54,
  peca: 57, demonstracao: 59, pelo: 60,
};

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
