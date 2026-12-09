// Gera os carrosséis de antes e depois (1080x1350): 1 = antes+depois juntos, 2 = antes, 3 = depois. uso: node make.js
const {chromium} = require('playwright'); const fs = require('fs'); const path = require('path');
const S = process.env.SRC || '/tmp/claude-0/s/912527798790/scratchpad';
const IV = S + '/raw/IDENTIDADE VISUAL/';
const idx = Object.fromEntries(fs.readFileSync(S + '/proc/index.tsv', 'utf8').split('\n').slice(1).filter(Boolean).map((l) => l.split('\t').slice(0, 2)));
const b64 = (p) => fs.readFileSync(p).toString('base64');
// f = [fx, fy, zoom] ponto de foco do recorte; lay A = empilhado, C = cartões lado a lado
const P = [
  {n: 'AD 1 - Botox testa', lay: 'A', t: 'Botox', s: 'linhas da testa', a: ['0924', [.5, .27, 1.2], [.5, .40, 1]], d: ['0962', [.5, .31, 1.2], [.5, .42, 1]]},
  {n: 'AD 2 - Labios', lay: 'A', t: 'Preenchimento', s: 'labial', a: ['0025', [.42, .44, 1.7], [.42, .42, 1.25]], d: ['0052', [.48, .47, 1.15], [.48, .45, 1]]},
  {n: 'AD 3 - Capilar entradas', lay: 'C', t: 'Tratamento', s: 'capilar', a: ['0900', [.5, .42, 1], [.5, .45, 1]], d: ['0997', [.5, .42, 1], [.5, .45, 1]]},
  {n: 'AD 4 - Botox masculino', lay: 'A', t: 'Botox', s: 'masculino', a: ['0763', [.5, .34, 1.1], [.5, .40, 1]], d: ['0823', [.5, .30, 1.1], [.5, .40, 1]]},
  {n: 'AD 5 - Perfil mento e labios', lay: 'C', t: 'Preenchimento', s: 'de mento e lábios', a: ['0772', [.62, .5, 1.1], [.6, .5, 1]], d: ['0800', [.62, .5, 1.1], [.6, .5, 1]]},
  {n: 'AD 6 - Capilar topo', lay: 'C', t: 'Tratamento', s: 'capilar', a: ['0466', [.5, .5, 1], [.5, .5, 1]], d: ['0818', [.5, .5, 1], [.5, .5, 1]]},
];
const css = () => `
@font-face{font-family:Roy;src:url(data:font/otf;base64,${b64(IV + 'Roylles.otf')})}
@font-face{font-family:TT;font-weight:300;src:url(data:font/otf;base64,${b64(IV + 'TT Commons Light.otf')})}
@font-face{font-family:TT;font-weight:600;src:url(data:font/otf;base64,${b64(IV + 'TT Commons DemiBold.otf')})}
*{margin:0;box-sizing:border-box} body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#F8F4F1;font-family:TT;font-weight:300;color:#F8F4F1}
.ph{position:absolute;overflow:hidden;background:#D4BEA7}.ph img{position:absolute;filter:brightness(1.03) contrast(1.03)}
.sh{position:absolute;inset:0;background:linear-gradient(90deg,rgba(52,42,33,.62) 0%,rgba(52,42,33,.18) 42%,rgba(52,42,33,0) 62%)}
.shb{position:absolute;inset:0;background:linear-gradient(180deg,rgba(52,42,33,.35) 0%,rgba(52,42,33,0) 18%,rgba(52,42,33,0) 62%,rgba(52,42,33,.78) 100%)}
.by{position:absolute;left:0;right:0;top:44px;text-align:center;font-size:22px;letter-spacing:6px;z-index:5}
.lb{position:absolute;left:76px;z-index:5}.lb .w{font-family:Roy;font-size:104px;line-height:1}.lb .p{font-size:40px;line-height:1.1;margin-top:10px}.lb .p b{font-weight:600}
.logo{position:absolute;z-index:5;width:86px;height:70px;overflow:hidden}.logo img{width:119px;margin-left:-16px}
.w1{filter:brightness(0) invert(1);opacity:.92}
.line{position:absolute;left:0;right:0;height:6px;background:#F8F4F1;z-index:4}
.dark{color:#7D6A58}`;
const img = (id, f, cls = '') => `<img class="${cls}" data-f="${f.join(',')}" src="data:image/jpeg;base64,${b64(idx[id])}">`;
const logo = (st, white) => `<div class="logo" style="${st}"><img ${white ? 'class="w1"' : ''} src="data:image/png;base64,${b64(IV + 'LOGOMARCA.png')}"></div>`;
const fitJs = `<script>Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode().catch(()=>0))]).then(()=>{document.querySelectorAll('.ph img').forEach(i=>{const [fx,fy,z]=i.dataset.f.split(',').map(Number);const b=i.parentElement.getBoundingClientRect();const s=Math.max(b.width/i.naturalWidth,b.height/i.naturalHeight)*z;const w=i.naturalWidth*s,h=i.naturalHeight*s;let l=b.width/2-fx*w,t=b.height/2-fy*h;l=Math.min(0,Math.max(b.width-w,l));t=Math.min(0,Math.max(b.height-h,t));i.style.cssText+=';width:'+w+'px;height:'+h+'px;left:'+l+'px;top:'+t+'px'});document.title='ok'})</script>`;
const sub = (p) => `<div class="p">${p.t} <b>${p.s}</b></div>`;
const slide1 = (p) => p.lay === 'A' ? `<html><head><style>${css()}</style></head><body>
<div class="ph" style="left:0;top:0;width:1080px;height:675px">${img(p.a[0], p.a[1])}<div class="sh"></div></div>
<div class="ph" style="left:0;top:675px;width:1080px;height:675px">${img(p.d[0], p.d[1])}<div class="sh"></div></div>
<div class="line" style="top:672px"></div><div class="by">DRA. RÍLORY GOULART</div>
<div class="lb" style="top:400px"><div class="w">Antes</div>${sub(p)}</div>
<div class="lb" style="top:1010px"><div class="w">Depois</div>${sub(p)}</div>
${logo('left:76px;top:1218px', true)}${fitJs}</body></html>`
: `<html><head><style>${css()}</style></head><body class="dark">
<div class="by" style="top:70px">DRA. RÍLORY GOULART</div>
<div style="position:absolute;left:0;right:0;top:140px;text-align:center"><div style="font-family:Roy;font-size:96px;line-height:1">Antes e Depois</div><div style="font-size:42px;margin-top:14px">${p.t} <b style="font-weight:600">${p.s}</b></div></div>
<div class="ph" style="left:60px;top:370px;width:470px;height:720px;border-radius:26px">${img(p.a[0], p.a[1])}</div>
<div class="ph" style="left:550px;top:370px;width:470px;height:720px;border-radius:26px">${img(p.d[0], p.d[1])}</div>
<div style="position:absolute;left:60px;width:470px;top:1112px;text-align:center;font-family:Roy;font-size:58px">Antes</div>
<div style="position:absolute;left:550px;width:470px;top:1112px;text-align:center;font-family:Roy;font-size:58px">Depois</div>
<div style="position:absolute;left:0;right:0;top:1226px;display:flex;justify-content:center">${logo('position:static', false)}</div>${fitJs}</body></html>`;
const single = (p, k) => { const x = k === 'a' ? p.a : p.d; return `<html><head><style>${css()}</style></head><body>
<div class="ph" style="inset:0">${img(x[0], x[2])}<div class="shb"></div></div><div class="by">DRA. RÍLORY GOULART</div>
<div class="lb" style="top:1090px"><div class="w">${k === 'a' ? 'Antes' : 'Depois'}</div>${sub(p)}</div>
${logo('right:76px;top:1204px', true)}${fitJs}</body></html>`; };
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({viewport: {width: 1080, height: 1350}, deviceScaleFactor: 1});
  const out = path.join(__dirname, '..', 'entrega', 'ANTES E DEPOIS');
  const only = process.argv[2];
  for (const p of P) { if (only && !p.n.includes(only)) continue;
    const d = path.join(out, p.n); fs.mkdirSync(d, {recursive: true});
    for (const [i, h] of [[1, slide1(p)], [2, single(p, 'a')], [3, single(p, 'd')]]) { await pg.setContent(h); await pg.waitForFunction(() => document.title === 'ok'); await pg.waitForTimeout(120); await pg.screenshot({path: path.join(d, `${i}.png`)}); }
    console.log(p.n); }
  await b.close();
})();
