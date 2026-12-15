// Renders the animation frame by frame in headless Chromium and muxes it with the music.
//   node render.mjs                -> out/video.mp4
//   node render.mjs --trip trip2   -> out/trip2.mp4 (uses src/trip2.js)
//   node render.mjs --still 3.2    -> out/still_3.20.png (single frame, for checking)
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');   // works with a global or local install
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const TRIP = process.argv.includes('--trip') ? process.argv[process.argv.indexOf('--trip') + 1] : 'trip';   // src/<trip>.js
const FPS = 30, W = 1080, H = 1920;
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.m4a': 'audio/mp4' };
const server = http.createServer((req, res) => {
  const file = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]).replace(/^\/$/, '/index.html'));
  if (!file.startsWith(ROOT) || !fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
}).listen(0);
const port = server.address().port;
fs.mkdirSync(path.join(ROOT, 'out'), { recursive: true });

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
page.on('console', (m) => { if (m.type() === 'error') console.log('[page]', m.text()); });
page.on('pageerror', (e) => console.log('[page error]', e.message));
await page.goto(`http://localhost:${port}/index.html?render&trip=${TRIP}`);
await page.waitForFunction('window.READY === true', null, { timeout: 180000 });
const duration = await page.evaluate('window.DURATION');
const stage = page.locator('#stage');

const stills = process.argv.includes('--still') ? process.argv.slice(process.argv.indexOf('--still') + 1).map(Number).filter((n) => !isNaN(n)) : null;
if (stills) {
  for (const t of stills) {
    await page.evaluate((t) => window.renderAt(t), t);
    await stage.screenshot({ path: path.join(ROOT, 'out', `still_${t.toFixed(2)}.png`) });
  }
} else {
  const total = Math.round(duration * FPS);
  const out = path.join(ROOT, 'out', TRIP === 'trip' ? 'video.mp4' : `${TRIP}.mp4`);
  const fade = 2.2;
  // Videos longer than the track loop it: cut on a whole number of beats (75 x 0.60372 s) so the rhythm carries over.
  let music = ['-i', path.join(ROOT, 'assets', 'music.m4a')];
  if (duration > 45.4) {
    const loop = path.join(ROOT, 'out', 'music_loop.wav');
    spawnSync('ffmpeg', ['-y', '-v', 'error', '-i', path.join(ROOT, 'assets', 'music.m4a'), '-af',
      'atrim=0:45.279,afade=t=in:d=0.006,afade=t=out:st=45.273:d=0.006', loop], { stdio: 'inherit' });
    music = ['-stream_loop', '-1', '-i', loop];
  }
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    ...music,
    '-map', '0:v', '-map', '1:a', '-t', duration.toFixed(3),
    '-af', `afade=t=out:st=${(duration - fade).toFixed(3)}:d=${fade}`,
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-maxrate', duration > 60 ? '4.5M' : '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = 0; f < total; f++) {
    await page.evaluate((t) => window.renderAt(t), f / FPS);
    const buf = await stage.screenshot({ type: 'jpeg', quality: 97 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (f % 60 === 0) console.log(`frame ${f}/${total}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  console.log('wrote', out);
}
await browser.close(); server.close();
