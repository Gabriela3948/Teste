import * as THREE from 'three';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
// which trip to render: index.html?trip=trip2 loads src/trip2.js (default: src/trip.js)
const TRIP = (new URLSearchParams(location.search).get('trip') || 'trip').replace(/[^\w-]/g, '');
const { CITIES, ROUTE, BEAT, INTRO, LEG, OUTRO } = await import(`./${TRIP}.js`);

const W = 1080, H = 1920, DEG = Math.PI / 180, EARTH_KM = 6371;
const BLUE = 0x2f86ff, BLUE_DARK = 0x0a3fa8;

// ---------- helpers ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const easeInOut = (t) => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const ramp = (t, a, b) => clamp((t - a) / (b - a));
const v3 = (lon, lat, r = 1) => new THREE.Vector3(
  r * Math.cos(lat * DEG) * Math.cos(lon * DEG), r * Math.sin(lat * DEG), -r * Math.cos(lat * DEG) * Math.sin(lon * DEG));
const kmBetween = (a, b) => Math.round(v3(a.lon, a.lat).angleTo(v3(b.lon, b.lat)) * EARTH_KM);
const fmt = (n) => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '<i></i>');
const FLAGS = {
  br: `<svg class="flag" viewBox="0 0 38 27"><rect width="38" height="27" fill="#1a9b3c"/><path d="M19 3.2 34.5 13.5 19 23.8 3.5 13.5z" fill="#ffd400"/><circle cx="19" cy="13.5" r="6.1" fill="#1b3fa0"/><path d="M13.2 12.2c4-.9 8.300 0 11.700 2.600" stroke="#fff" stroke-width="1.1" fill="none"/></svg>`,
  cn: `<svg class="flag" viewBox="0 0 38 27"><rect width="38" height="27" fill="#de2910"/><path fill="#ffde00" d="M8 3.6l1.5 4.5h4.700l-3.800 2.800 1.400 4.500L8 12.600l-3.800 2.800 1.400-4.500-3.800-2.800h4.700z"/><circle cx="16.5" cy="3.800" r="1.200" fill="#ffde00"/><circle cx="19.500" cy="7" r="1.200" fill="#ffde00"/><circle cx="19.500" cy="11.500" r="1.200" fill="#ffde00"/><circle cx="16.500" cy="14.700" r="1.200" fill="#ffde00"/></svg>`,
};
const flagOf = (c) => FLAGS[c.flag || 'br'];
const regionFlag = (name) => flagOf(Object.values(CITIES).find((c) => c.region === name) || {});
const VEHICLES = {
  plane: `<svg viewBox="-50 -50 100 100"><path fill="#fff" d="M0-46c4 0 6 6 6 13v15l38 23v9L6 3v22l11 9v7L0 36l-17 5v-7l11-9V3l-38 11V5l38-23v-15c0-7 2-13 6-13z"/></svg>`,
  car: `<svg viewBox="-50 -50 100 100"><rect x="-19" y="-38" width="38" height="76" rx="13" fill="#d8322c"/><rect x="-23" y="-24" width="5" height="14" rx="2" fill="#222"/><rect x="18" y="-24" width="5" height="14" rx="2" fill="#222"/><rect x="-23" y="14" width="5" height="14" rx="2" fill="#222"/><rect x="18" y="14" width="5" height="14" rx="2" fill="#222"/><path d="M-14-14h28l-3 12h-22z" fill="#2a3340"/><rect x="-12" y="0" width="24" height="20" rx="4" fill="#8a5a3a"/><path d="M-12-33h9M3-33h9" stroke="#ffe9a8" stroke-width="4" stroke-linecap="round"/></svg>`,
  boat: `<svg viewBox="-50 -50 100 100"><path fill="#f4f6f8" d="M0-44c12 12 17 28 17 46v30c0 6-5 10-17 10s-17-4-17-10V2c0-18 5-34 17-46z"/><path fill="#b9773f" d="M0-30c8 10 11 21 11 33v24H-11V3c0-12 3-23 11-33z"/><rect x="-8" y="2" width="16" height="17" rx="3" fill="#fff"/><path d="M-24 38q24 16 48 0" stroke="#fff" stroke-opacity=".7" stroke-width="3" fill="none"/></svg>`,
};

// ---------- timeline ----------
const legs = [];
for (let i = 1; i < ROUTE.length; i++) {
  const from = CITIES[ROUTE[i - 1][0]], to = CITIES[ROUTE[i][0]];
  const beats = ROUTE[i][3] || LEG / BEAT;
  const t0 = legs.length ? legs[legs.length - 1].end : INTRO;
  legs.push({ i: i - 1, from, to, fromKey: ROUTE[i - 1][0], toKey: ROUTE[i][0], vehicle: ROUTE[i][1], bend: ROUTE[i][2],
    t0, dep: t0 + (beats >= 3 ? 0.45 : beats >= 2 ? 0.15 : 0.04) * BEAT, arr: t0 + (beats >= 3 ? beats - 1 : beats * 0.72) * BEAT, end: t0 + beats * BEAT, km: kmBetween(from, to) });
}
const T_OUT = legs[legs.length - 1].end;
export const DURATION = T_OUT + OUTRO;
const TOTAL_KM = legs.reduce((s, l) => s + l.km, 0);

// LineMaterial draws garbage for segments entirely behind the camera (close-ups): drop those.
function lineMat(opts) {
  const m = new LineMaterial(opts); m.resolution.set(W, H);
  const i = m.vertexShader.lastIndexOf('}');
  m.vertexShader = m.vertexShader.slice(0, i) + '\n if (start.z > 0.0 && end.z > 0.0) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);\n}';
  return m;
}

// ---------- three.js scene ----------
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.setClearColor(0x111111);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, W / H, 0.001, 30);

const loader = new THREE.TextureLoader();
const load = (url) => new Promise((res, rej) => loader.load(url, (t) => {
  t.anisotropy = renderer.capabilities.getMaxAnisotropy(); t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter; res(t); }, undefined, rej));

// higher-resolution texture patches laid over the world map, coarse to fine: [name, lon0, lon1, lat0, lat1]
const PATCHES = [['brasil', -58, -32, -30, -6], ['china', 100, 126, 12, 34], ['norte', -56, -40, -8, 2], ['sul', -59, -45, -35, -27], ['centro', -53.6, -45.9, -19.6, -13.4],
  ['bahia', -39.9, -37.9, -14.1, -12.3], ['goias', -50.4, -47.0, -18.5, -15.0]];
const patchGLSL = (n) => `
  { vec2 p = (ll - uBox${n}.xz) / (uBox${n}.yw - uBox${n}.xz);
    vec2 e = min(p, 1.0 - p);
    float a = smoothstep(0.0, 0.05, min(e.x, e.y));
    if (a > 0.0) col = mix(col, texture2D(uTex${n}, p).rgb, a); }`;

async function buildGlobe() {
  const [world, ...tex] = await Promise.all(['world', ...PATCHES.map((p) => p[0])].map((n) => load(`./assets/${n}.jpg`)));
  const uniforms = { uWorld: { value: world } };
  PATCHES.forEach((p, n) => { uniforms['uTex' + n] = { value: tex[n] }; uniforms['uBox' + n] = { value: new THREE.Vector4(p[1], p[2], p[3], p[4]) }; });
  const mat = new THREE.ShaderMaterial({
    uniforms,
    vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){ vUv = uv; vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix * normal);
        vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform sampler2D uWorld; ${PATCHES.map((p, n) => `uniform sampler2D uTex${n}; uniform vec4 uBox${n};`).join(' ')} varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){
        vec3 col = texture2D(uWorld, vUv).rgb;
        vec2 ll = vec2((vUv.x - 0.5) * 360.0, (vUv.y - 0.5) * 180.0);
        ${PATCHES.map((p, n) => patchGLSL(n)).join('')}
        float f = 1.0 - max(dot(normalize(vN), normalize(vV)), 0.0);
        col = mix(col, vec3(0.30, 0.58, 1.0), pow(f, 3.0) * 0.55);   // atmosphere haze towards the limb
        col *= 1.0 - pow(f, 7.0) * 0.6;
        gl_FragColor = vec4(col, 1.0); }`,
  });
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(1, 360, 180), mat));
  // soft glow behind the globe
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(1.045, 96, 48), new THREE.ShaderMaterial({
    side: THREE.BackSide, transparent: true, depthWrite: false,
    vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `varying vec3 vN; varying vec3 vV; void main(){ float f = max(dot(normalize(vN), -normalize(vV)), 0.0); gl_FragColor = vec4(0.16, 0.42, 0.95, pow(f, 2.2) * 0.9 * smoothstep(0.0, 0.25, f)); }`,
  })));
}

// ---------- region (state) highlights ----------
const regions = {};
async function buildRegions() {
  const data = await (await fetch('./assets/states.json')).json();
  for (const [name, polys] of Object.entries(data)) {
    const group = new THREE.Group();
    const fillMat = new THREE.MeshBasicMaterial({ color: 0xa9c9e6, transparent: true, opacity: 0, depthTest: false, side: THREE.DoubleSide });
    const borderMat = lineMat({ color: 0x3f9bff, linewidth: 4, transparent: true, opacity: 0, depthTest: false });
    for (const poly of [polys.reduce((a, b) => (b.length > a.length ? b : a))]) {   // mainland only
      const shape = new THREE.Shape(poly.map(([x, y]) => new THREE.Vector2(x, y)));
      const g = new THREE.ShapeGeometry(shape);
      const pos = g.attributes.position;
      for (let k = 0; k < pos.count; k++) { const p = v3(pos.getX(k), pos.getY(k), 1.0008); pos.setXYZ(k, p.x, p.y, p.z); }
      const fill = new THREE.Mesh(g, fillMat); fill.renderOrder = 1; group.add(fill);
      const lg = new LineGeometry(); lg.setPositions(poly.concat([poly[0]]).flatMap(([x, y]) => v3(x, y, 1.001).toArray()));
      const line = new Line2(lg, borderMat); line.renderOrder = 2; group.add(line);
    }
    scene.add(group);
    regions[name] = { group, fillMat, lineMat: borderMat };
  }
}

// ---------- routes ----------
const SEG = 220;
function buildRoutes() {
  for (const leg of legs) {
    const A = v3(leg.from.lon, leg.from.lat), B = v3(leg.to.lon, leg.to.lat);
    const side = new THREE.Vector3().crossVectors(A, B).normalize();
    const ang = A.angleTo(B);
    leg.point = (u, r = 1.0016) => {
      const p = A.clone().multiplyScalar(Math.sin((1 - u) * ang)).addScaledVector(B, Math.sin(u * ang)).normalize();
      return p.addScaledVector(side, leg.bend * ang * Math.sin(Math.PI * u)).normalize().multiplyScalar(r);
    };
    leg.lines = [[BLUE_DARK, 11, 0.6, 1.0013], [BLUE, 6.5, 1, 1.0016]].map(([color, linewidth, opacity, r], n) => {
      const pts = []; for (let k = 0; k <= SEG; k++) pts.push(...leg.point(k / SEG, r).toArray());
      const g = new LineGeometry(); g.setPositions(pts);
      const m = lineMat({ color, linewidth, transparent: true, opacity, depthWrite: false });
      const l = new Line2(g, m); l.renderOrder = 3 + n; l.visible = false; scene.add(l); return l;
    });
  }
}

// ---------- DOM overlay ----------
const $ = (id) => document.getElementById(id);
const cityEls = {};
function buildUI() {
  for (const [key, c] of Object.entries(CITIES)) {
    const el = document.createElement('div'); el.className = 'city';
    el.innerHTML = `<div class="ring"></div><div class="dot"></div><div class="pill">${flagOf(c)}<span>${c.name}</span></div>`;
    $('cities').appendChild(el);
    cityEls[key] = { el, ring: el.querySelector('.ring'), pill: el.querySelector('.pill'), pos: v3(c.lon, c.lat, 1.0016), shown: 0 };
  }
}

// ---------- camera path ----------
// keyframes: t, lon, lat, dist (earth radii from the target), pitch, heading, off (0..1 = globe pushed up for the end card)
const keys = [];
function buildCamera() {
  const g = CITIES[ROUTE[0][0]];
  const dFor = (km) => clamp(km / EARTH_KM * 1.25, 0.038, 2.8);
  keys.push({ t: 0, lon: g.lon + 3, lat: g.lat + 6, d: 1.5, pitch: 4, head: 0, off: 0 });
  keys.push({ t: INTRO * 0.98, lon: g.lon, lat: g.lat, d: Math.min(dFor(legs[0].km) * 0.62, 0.2), pitch: 45, head: -4, off: 0 });
  legs.forEach((leg, i) => {
    const d = dFor(leg.km), sgn = i % 2 ? 1 : -1;
    const mid = leg.point(0.5).normalize();
    const mlat = Math.asin(mid.y) / DEG, mlon = Math.atan2(-mid.z, mid.x) / DEG;
    keys.push({ t: leg.dep, lon: leg.from.lon, lat: leg.from.lat, d: keys[keys.length - 1].d, pitch: 45, head: keys[keys.length - 1].head, off: 0 });
    keys.push({ t: (leg.dep + leg.arr) / 2, lon: mlon, lat: mlat, d, pitch: 40, head: sgn * 2, off: 0 });
    keys.push({ t: leg.arr, lon: leg.to.lon, lat: leg.to.lat, d: Math.min(d * 0.7, 0.3), pitch: 45, head: sgn * 7, off: 0 });
    keys.push({ t: leg.end, lon: leg.to.lon, lat: leg.to.lat, d: Math.min(d * 0.62, 0.27), pitch: 46, head: sgn * 5, off: 0 });
  });
  keys.push({ t: T_OUT + 0.9, lon: -46, lat: -17, d: 1.3, pitch: 12, head: 0, off: 0.25 });
  keys.push({ t: T_OUT + 2.5, lon: -45, lat: -15, d: 4.5, pitch: 0, head: 0, off: 1 });
  keys.push({ t: DURATION + 0.5, lon: -41, lat: -15, d: 4.75, pitch: 0, head: 0, off: 1 });
  keys.forEach((k) => { k.ld = Math.log(k.d); });
}
function camAt(t) {
  let i = 0; while (i < keys.length - 2 && t > keys[i + 1].t) i++;
  const k0 = keys[Math.max(i - 1, 0)], k1 = keys[i], k2 = keys[i + 1], k3 = keys[Math.min(i + 2, keys.length - 1)];
  const u = clamp((t - k1.t) / (k2.t - k1.t)), u2 = u * u, u3 = u2 * u;
  const out = {};
  for (const ch of ['lon', 'lat', 'ld', 'pitch', 'head', 'off']) {
    const dt = k2.t - k1.t;
    let m1 = (k2[ch] - k0[ch]) / Math.max(k2.t - k0.t, 1e-6) * dt, m2 = (k3[ch] - k1[ch]) / Math.max(k3.t - k1.t, 1e-6) * dt;
    const dlt = k2[ch] - k1[ch];   // keep it from overshooting past a keyframe
    if (dlt === 0) { m1 = 0; m2 = 0; } else { m1 = clamp(m1 / dlt, 0, 3) * dlt; m2 = clamp(m2 / dlt, 0, 3) * dlt; }
    out[ch] = (2 * u3 - 3 * u2 + 1) * k1[ch] + (u3 - 2 * u2 + u) * m1 + (-2 * u3 + 3 * u2) * k2[ch] + (u3 - u2) * m2;
  }
  return out;
}
function applyCamera(t) {
  const c = camAt(t), d = Math.exp(c.ld);
  c.pitch *= 1 - smooth(ramp(d, 0.35, 1.3));   // far from the ground: look straight down at the globe
  const T = v3(c.lon, c.lat);
  const east = new THREE.Vector3(-Math.sin(c.lon * DEG), 0, -Math.cos(c.lon * DEG));
  const north = new THREE.Vector3().crossVectors(T, east);
  const nh = north.multiplyScalar(Math.cos(c.head * DEG)).addScaledVector(east, Math.sin(c.head * DEG));
  camera.position.copy(T).addScaledVector(T, d * Math.cos(c.pitch * DEG)).addScaledVector(nh, -d * Math.sin(c.pitch * DEG));
  camera.up.copy(nh); camera.lookAt(T);
  camera.near = Math.max(d * 0.03, 0.0005); camera.far = d + 3;
  camera.setViewOffset(W, H, 0, c.off * H * 0.083, W, H);
  camera.updateProjectionMatrix(); camera.updateMatrixWorld(true);
  return c;
}
const project = (p) => { const q = p.clone().project(camera); return { x: (q.x + 1) / 2 * W, y: (1 - q.y) / 2 * H }; };
const facing = (p) => p.clone().normalize().dot(camera.position.clone().sub(p).normalize());

// ---------- one frame ----------
let lastRegion = null;
function frame(t) {
  applyCamera(t);
  const out = ramp(t, T_OUT, T_OUT + 1.2);           // 0 during the trip, 1 on the end card
  const cur = legs.find((l) => t >= l.t0 && t < l.end) || (t < INTRO ? null : legs[legs.length - 1]);
  const fly = cur ? easeInOut(ramp(t, cur.dep, cur.arr)) : 0;

  // route lines
  for (const leg of legs) {
    const u = t >= leg.arr ? 1 : (leg === cur ? fly : 0);
    for (const l of leg.lines) { l.visible = u > 0.002; l.geometry.instanceCount = Math.max(1, Math.round(u * SEG)); }
  }

  // which region is lit: the destination's, from mid-flight on
  const active = {};
  if (t < legs[0].t0) active[legs[0].from.region] = smooth(ramp(t, INTRO * 0.45, INTRO));
  for (const leg of legs) {
    const a = smooth(ramp(t, leg.dep + (leg.arr - leg.dep) * 0.45, leg.arr)), keep = 1 - a;
    if (t >= leg.t0 && t < leg.end + 1e-6 || (leg === legs[legs.length - 1] && t >= leg.end)) {
      if (leg.from.region === leg.to.region) active[leg.to.region] = 1;
      else { active[leg.from.region] = keep; active[leg.to.region] = a; }
    }
  }
  for (const [name, r] of Object.entries(regions)) {
    const a = (active[name] || 0) * (1 - out);
    r.group.visible = a > 0.003; r.fillMat.opacity = a * 0.24; r.lineMat.opacity = a * 0.95;
  }

  // city labels
  const visited = new Map();   // key -> [opacity, priority]
  visited.set(legs[0].fromKey, [smooth(ramp(t, INTRO * 0.3, INTRO * 0.75)), 0]);
  for (const leg of legs) {
    if (t < leg.dep) break;
    const a = t >= leg.arr ? 1 : 0.6 * smooth(ramp(t, leg.dep, lerp(leg.dep, leg.arr, 0.35))) + 0.4 * smooth(ramp(t, lerp(leg.dep, leg.arr, 0.8), leg.arr));
    visited.set(leg.toKey, [Math.max(a, visited.has(leg.toKey) ? 1 : 0), leg.i + 1]);
    if (visited.has(leg.fromKey)) visited.get(leg.fromKey)[1] = leg.i + 0.5;
  }
  const placed = [];
  const order = [...visited.entries()].sort((a, b) => b[1][1] - a[1][1]);
  for (const [key, c] of Object.entries(cityEls)) if (!visited.has(key)) c.el.style.opacity = 0;
  for (const [key, [alpha]] of order) {
    const c = cityEls[key], s = project(c.pos), dist = camera.position.distanceTo(c.pos);
    const scale = dist < 0.45 ? 1 : Math.max(0.36, Math.pow(0.45 / dist, 0.5));
    const front = smooth(ramp(facing(c.pos), 0.02, 0.15));
    const w = c.pill.offsetWidth * scale, h = c.pill.offsetHeight * scale;
    const box = { x0: s.x - w / 2, x1: s.x + w / 2, y0: s.y - 20 * scale - h, y1: s.y - 20 * scale };
    const hit = placed.some((b) => box.x0 < b.x1 + 6 && box.x1 > b.x0 - 6 && box.y0 < b.y1 + 4 && box.y1 > b.y0 - 4);
    if (!hit) placed.push(box);
    c.shown = clamp(c.shown + (hit ? -0.22 : 0.22));       // quick fade when labels would collide
    c.el.style.transform = `translate(${s.x.toFixed(2)}px,${s.y.toFixed(2)}px) scale(${scale.toFixed(4)})`;
    c.el.style.opacity = (alpha * front).toFixed(3);
    c.pill.style.opacity = c.shown.toFixed(3);
    // arrival pulse
    const arrLeg = [...legs].reverse().find((l) => l.toKey === key && t >= l.arr);
    const pt = arrLeg ? (t - arrLeg.arr) : (key === legs[0].fromKey ? t - INTRO * 0.6 : -1);
    const pu = pt >= 0 ? (pt % 0.62) / 0.62 : -1, on = pt >= 0 && pt < 1.24;
    c.ring.style.opacity = on ? (1 - pu) * 0.95 : 0;
    const size = 16 + easeOut(pu) * 52; c.ring.style.width = c.ring.style.height = size + 'px';
  }

  // vehicle
  const veh = $('vehicle');
  if (cur && t >= cur.dep && t < cur.arr + 0.12) {
    const raw = ramp(t, cur.dep, cur.arr);
    const a = project(cur.point(fly)), b = project(cur.point(Math.min(fly + 0.01, 1))), b0 = project(cur.point(Math.max(fly - 0.01, 0)));
    const angle = Math.atan2(b.x - b0.x, -(b.y - b0.y)) / DEG;
    const lift = Math.sin(Math.PI * raw);
    const size = cur.vehicle === 'plane' ? 0.7 + 0.6 * lift : (cur.vehicle === 'car' ? 1.0 : 0.8) + 0.15 * lift;
    if (veh.dataset.kind !== cur.vehicle) { veh.innerHTML = VEHICLES[cur.vehicle]; veh.dataset.kind = cur.vehicle; }
    veh.style.transform = `translate(${a.x.toFixed(2)}px,${a.y.toFixed(2)}px) rotate(${angle.toFixed(2)}deg) scale(${size.toFixed(3)})`;
    veh.style.opacity = Math.min(ramp(raw, 0, 0.08), 1 - ramp(t, cur.arr, cur.arr + 0.12));
  } else veh.style.opacity = 0;

  // "+ km" of the hop that just ended
  const kmEl = $('legkm'), kl = cur && t >= cur.arr - 0.05 ? cur : legs.find((l) => t >= l.end && t < l.end + 0.5 * BEAT);
  if (kl && out === 0) {
    const n = Math.round(kl.km * easeOut(ramp(t, kl.arr - 0.05, kl.arr + 0.3)));
    kmEl.innerHTML = `+${fmt(n)}<small>km</small>`;
    kmEl.style.opacity = Math.min(ramp(t, kl.arr - 0.05, kl.arr + 0.15), 1 - ramp(t, kl.end + 0.15, kl.end + 0.5 * BEAT)) * 0.95;
  } else kmEl.style.opacity = 0;

  // region name at the bottom: wipes out to the right, next one wipes in
  const changes = [{ t: INTRO * 0.35, name: legs[0].from.region }];
  for (const leg of legs) if (leg.to.region !== leg.from.region) changes.push({ t: lerp(leg.dep, leg.arr, 0.5), name: leg.to.region });
  let ci = 0; while (ci < changes.length - 1 && t >= changes[ci + 1].t - 0.22) ci++;
  const ch = changes[ci], nxt = changes[ci + 1];
  const reg = $('region').firstElementChild;
  if (lastRegion !== ch.name) { reg.innerHTML = `${regionFlag(ch.name)}<span>${ch.name}</span>`; lastRegion = ch.name; }
  const wipeIn = smooth(ramp(t, ch.t, ch.t + 0.34)), wipeOut = nxt ? smooth(ramp(t, nxt.t - 0.22, nxt.t)) : 0;
  reg.style.clipPath = `inset(-20px ${((1 - wipeIn) * 100).toFixed(2)}% -20px ${(wipeOut * 100).toFixed(2)}%)`;
  reg.style.opacity = (Math.min(1, wipeIn * 1.6) * (1 - wipeOut * 0.6) * (1 - ramp(t, T_OUT, T_OUT + 0.5))).toFixed(3);

  // end card: total distance
  const tot = $('total'), ta = ramp(t, T_OUT + 1.9, T_OUT + 2.5);
  tot.style.opacity = ta;
  tot.innerHTML = `${fmt(TOTAL_KM * lerp(0.9, 1, easeOut(ramp(t, T_OUT + 1.9, T_OUT + 3.3))))}<small>KM</small>`;

  renderer.render(scene, camera);
}

// ---------- boot ----------
buildUI(); buildRoutes(); buildCamera();
await Promise.all([buildGlobe(), buildRegions(), document.fonts.ready]);
window.DURATION = DURATION;
window.renderAt = (t) => { frame(t); };
frame(0);
window.READY = true;

// Opened by hand (no ?render): play in real time with the music.
if (!location.search.includes('render')) {
  const audio = new Audio('./assets/music.m4a');
  const stage = $('stage'); const fit = () => { const s = Math.min(innerWidth / W, innerHeight / H); stage.style.transform = `scale(${s})`; stage.style.transformOrigin = '0 0'; };
  fit(); addEventListener('resize', fit);
  let start = performance.now();
  const loop = () => { const t = (performance.now() - start) / 1000; frame(Math.min(t, DURATION)); if (t < DURATION + 1.5) requestAnimationFrame(loop); else { start = performance.now(); audio.currentTime = 0; requestAnimationFrame(loop); } };
  addEventListener('click', () => { start = performance.now(); audio.currentTime = 0; audio.play(); }, { once: false });
  requestAnimationFrame(loop);
}
