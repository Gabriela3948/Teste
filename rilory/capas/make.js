// Gera as capas 1080x1920 a partir de um quadro do vídeo + identidade visual. uso: node make.js
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
const S = process.env.SRC || '/tmp/claude-0/s/912527798790/scratchpad';
const IV = S + '/raw/IDENTIDADE VISUAL/';
const b64 = (p) => fs.readFileSync(p).toString('base64');
const C = [
  {n: 'CAPA 1 - Enzimas gordura localizada', img: 'v1_3.jpg', pos: '50% 0%', zoom: 1.0, pre: 'Aquela', h: ['GORDURA', 'LOCALIZADA'], pill: 'que <b>não sai</b> com dieta nem treino'},
  {n: 'CAPA 2 - Botox ruga entre as sobrancelhas', img: 'v2n_168.jpg', pos: '50% 0%', zoom: 1.0, pre: 'Vivem perguntando se você', h: ['ESTÁ BRAVA?'], pill: 'a culpa pode ser <b>dessa ruguinha</b>'},
  {n: 'CAPA 3 - Botox linhas da testa', img: 'v3_5.jpg', pos: '50% 0%', zoom: 1.0, pre: 'Aquela', h: ['RUGUINHA', 'NA TESTA'], pill: 'que <b>não some</b> nem com o rosto relaxado'},
  {n: 'CAPA 4 - Tratamento capilar queda', img: 'v4_3.jpg', pos: '50% 0%', zoom: 1.0, pre: 'Seu cabelo está', h: ['CAINDO', 'DEMAIS?'], pill: 'não espere <b>a fase passar</b>'},
  {n: 'CAPA 5 - Acrocordon jato de plasma', img: 'v5_4.jpg', pos: '50% 0%', zoom: 1.0, pre: 'Aquela bolinha de pele', h: ['TEM NOME'], pill: 'e dá pra tirar <b>sem corte e sem ponto</b>'},
  {n: 'CAPA 6 - Enzima capilar masculina', img: 'v6_1.jpg', pos: '50% 0%', zoom: 1.0, pre: 'Homem, a entrada está', h: ['AUMENTANDO?'], pill: 'conheça a <b>enzima capilar</b>'},
  {n: 'CAPA 7 - Microagulhamento', img: 'v7_2.jpg', pos: '50% 0%', zoom: 1.0, pre: 'Pele mais lisinha com', h: ['MICRO', 'AGULHAMENTO'], pill: 'linhas finas, <b>cicatrizes</b> e poros'},
];
const html = (c) => `<html><head><style>
@font-face{font-family:Roy;src:url(data:font/otf;base64,${b64(IV + 'Roylles.otf')})}
@font-face{font-family:TT;font-weight:300;src:url(data:font/otf;base64,${b64(IV + 'TT Commons Light.otf')})}
@font-face{font-family:TT;font-weight:600;src:url(data:font/otf;base64,${b64(IV + 'TT Commons DemiBold.otf')})}
*{margin:0;box-sizing:border-box} body{width:1080px;height:1920px;overflow:hidden;position:relative;background:#7D6A58;font-family:TT;font-weight:300}
.bg{position:absolute;inset:0;background:url(data:image/jpeg;base64,${b64(S + '/capas/' + c.img)}) ${c.pos}/cover;transform:scale(${c.zoom});transform-origin:${c.pos};filter:brightness(1.04) contrast(1.04) saturate(1.06)}
.g{position:absolute;inset:0;background:linear-gradient(180deg,rgba(60,48,38,.28) 0%,rgba(60,48,38,0) 16%,rgba(60,48,38,0) 44%,rgba(60,48,38,.80) 66%,rgba(52,42,33,.96) 100%)}
.logo{position:absolute;top:96px;left:0;right:0;display:flex;justify-content:center}
.logo div{width:120px;height:97px;overflow:hidden}.logo img{width:166px;margin-left:-23px;filter:brightness(0) invert(1);opacity:.92}
.t{position:absolute;left:70px;right:70px;top:1060px;height:440px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#F8F4F1;text-align:center}
.pre{font-size:50px;letter-spacing:.3px;margin-bottom:14px;opacity:.96}
.h{font-family:Roy;line-height:.98;white-space:nowrap}
.pill{margin-top:30px;background:#F8F4F1;color:#7D6A58;font-size:40px;padding:9px 30px 7px;border-radius:12px;white-space:nowrap}.pill b{font-weight:600}
.by{position:absolute;left:0;right:0;top:1548px;text-align:center;color:#D4BEA7;font-size:25px;letter-spacing:7px}
</style></head><body><div class="bg"></div><div class="g"></div>
<div class="logo"><div><img src="data:image/png;base64,${b64(IV + 'LOGOMARCA.png')}"></div></div>
<div class="t"><div class="pre">${c.pre}</div>${c.h.map((x) => `<div class="h">${x}</div>`).join('')}<div class="pill">${c.pill}</div></div>
<div class="by">DRA. RÍLORY GOULART</div>
<script>document.fonts.ready.then(()=>{let s=190;const hs=[...document.querySelectorAll('.h')];const fit=()=>hs.every(h=>h.scrollWidth<=810);hs.forEach(h=>h.style.fontSize=s+'px');while(!fit()&&s>60){s-=2;hs.forEach(h=>h.style.fontSize=s+'px')}s=Math.min(s,148);hs.forEach(h=>h.style.fontSize=s+'px');document.title='ok'})</script></body></html>`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: 1});
  const out = path.join(__dirname, '..', 'entrega', 'CAPAS');
  for (const c of C) { await p.setContent(html(c)); await p.waitForFunction(() => document.title === 'ok'); await p.waitForTimeout(150); await p.screenshot({path: path.join(out, c.n + '.png')}); console.log(c.n); }
  await b.close();
})();
