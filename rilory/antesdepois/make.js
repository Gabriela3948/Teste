// Monta os carrosséis de antes e depois (1080x1350) em tela inteira: 1 = antes+depois, 2 = antes, 3 = depois.
// uso: python3 align.py && python3 extras.py && node make.js
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
const S = process.env.SRC || '/tmp/claude-0/s/912527798790/scratchpad'; const IV = S + '/raw/IDENTIDADE VISUAL/'; const O = S + '/ad/out/';
const T = {'AD 1': ['Botox', 'linhas de expressão'], 'AD 2': ['Botox', 'masculino'], 'AD 3': ['Preenchimento', 'labial'], 'AD 4': ['Tratamento', 'capilar'], 'AD 5': ['Tratamento', 'capilar masculino'], 'AD 6': ['Preenchimento', 'de mento e lábios'], 'AD 7': ['Enzimas', 'gordura localizada'], 'AD 8': ['Remoção de verruga', 'jato de plasma']};
const b64 = (p) => fs.readFileSync(p).toString('base64'); const im = (n, f) => `url(data:image/png;base64,${b64(O + n + '/' + f + '.png')})`;
const css = `@font-face{font-family:TT;font-weight:300;src:url(data:font/otf;base64,${b64(IV + 'TT Commons Light.otf')})}
@font-face{font-family:TT;font-weight:600;src:url(data:font/otf;base64,${b64(IV + 'TT Commons DemiBold.otf')})}
*{margin:0;box-sizing:border-box} body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#7D6A58;font-family:TT;font-weight:300;color:#F8F4F1}
.ph{position:absolute;background-size:cover;background-position:center}
.tag{position:absolute;background:rgba(125,106,88,.86);font-weight:600;font-size:22px;letter-spacing:5px;padding:9px 16px 7px 21px;border-radius:8px}
.gap{position:absolute;background:#F8F4F1}
.ft{position:absolute;left:0;right:0;bottom:0;height:150px;background:linear-gradient(180deg,rgba(52,42,33,0),rgba(52,42,33,.72))}
.pr{position:absolute;left:36px;bottom:30px;font-size:27px}.pr b{font-weight:600}
.by{position:absolute;right:36px;bottom:33px;font-size:16px;letter-spacing:4px;opacity:.92}`;
const foot = (t) => `<div class="ft"></div><div class="pr">${t[0]} <b>${t[1]}</b></div><div class="by">DRA. RÍLORY GOULART</div>`;
const s1 = (p, t) => `<html><head><style>${css}</style></head><body>` + (p.lay === 'E'
  ? `<div class="ph" style="left:0;top:0;width:1080px;height:673px;background-image:${im(p.n, 'h_a')}"></div><div class="ph" style="left:0;top:677px;width:1080px;height:673px;background-image:${im(p.n, 'h_d')}"></div><div class="gap" style="left:0;top:673px;width:1080px;height:4px"></div><div class="tag" style="left:32px;top:32px">ANTES</div><div class="tag" style="left:32px;top:709px">DEPOIS</div>`
  : `<div class="ph" style="left:0;top:0;width:538px;height:1350px;background-image:${im(p.n, 'h_a')}"></div><div class="ph" style="left:542px;top:0;width:538px;height:1350px;background-image:${im(p.n, 'h_d')}"></div><div class="gap" style="left:538px;top:0;width:4px;height:1350px"></div><div class="tag" style="left:32px;top:32px">ANTES</div><div class="tag" style="left:574px;top:32px">DEPOIS</div>`) + foot(t) + '</body></html>';
const s23 = (p, t, k) => `<html><head><style>${css}</style></head><body><div class="ph" style="inset:0;background-image:${im(p.n, 's_' + k)}"></div><div class="tag" style="left:32px;top:32px">${k === 'a' ? 'ANTES' : 'DEPOIS'}</div>${foot(t)}</body></html>`;
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({viewport: {width: 1080, height: 1350}, deviceScaleFactor: 1});
  const out = path.join(__dirname, '..', 'entrega', 'ANTES E DEPOIS'); fs.rmSync(out, {recursive: true, force: true});
  for (const p of JSON.parse(fs.readFileSync(O + 'posts.json'))) { const t = T[p.n.slice(0, 4)]; const d = path.join(out, p.n); fs.mkdirSync(d, {recursive: true});
    for (const [i, h] of [[1, s1(p, t)], [2, s23(p, t, 'a')], [3, s23(p, t, 'd')]]) { await pg.setContent(h); await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(150); await pg.screenshot({path: path.join(d, i + '.png')}); } console.log(p.n); }
  await b.close();
})();
