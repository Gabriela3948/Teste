"""Turn the downloaded tiles into the equirectangular textures the globe uses:
satellite land with exaggerated hill-shading, and a stylised bright-blue ocean shaded by depth."""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from fetch_tiles import AREAS, tile_range
BASE = os.path.join(os.path.dirname(__file__), '..')
OUT = {'world': 8192, 'brasil': 8192, 'bahia': 4096, 'goias': 4096, 'centro': 5632, 'china': 4096, 'norte': 5120, 'sul': 4608}  # output width in px

def mosaic(kind, name):
    z, *bbox = AREAS[name]
    x0, x1, y0, y1 = tile_range(z, *bbox)
    m = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256, 3), np.uint8)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            t = Image.open(f'{BASE}/tiles/{kind}/{z}/{x}_{y}').convert('RGB')
            m[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = np.asarray(t)
    return m, z, x0, y0

def to_equirect(m, z, x0, y0, bbox, w):
    lon0, lon1, lat0, lat1 = bbox
    h = int(round(w * (lat1 - lat0) / (lon1 - lon0)))
    n = 2**z * 256
    lons = lon0 + (np.arange(w) + .5) / w * (lon1 - lon0)
    lats = lat1 - (np.arange(h) + .5) / h * (lat1 - lat0)
    lats = np.clip(lats, -85.05, 85.05)
    px = np.clip(((lons + 180) / 360 * n - x0 * 256).astype(int), 0, m.shape[1] - 1)
    py = np.clip(((1 - np.arcsinh(np.tan(np.radians(lats))) / np.pi) / 2 * n - y0 * 256).astype(int), 0, m.shape[0] - 1)
    return m[py][:, px]

def blur(a, r):
    """Separable gaussian blur."""
    if r <= 0: return a
    k = int(r * 3) + 1
    x = np.arange(-k, k + 1); g = np.exp(-x * x / (2 * r * r)); g /= g.sum()
    out = np.zeros_like(a, dtype=np.float32)
    p = np.pad(a, ((k, k), (0, 0)), mode='edge')
    for i, wgt in enumerate(g): out += wgt * p[i:i + a.shape[0]]
    p = np.pad(out, ((0, 0), (k, k)), mode='edge'); out = np.zeros_like(out)
    for i, wgt in enumerate(g): out += wgt * p[:, i:i + a.shape[1]]
    return out

def build(name):
    bbox = AREAS[name][1:]
    w = OUT[name]
    img = to_equirect(*mosaic('img', name), bbox, w).astype(np.float32) / 255
    d = to_equirect(*mosaic('dem', name), bbox, w).astype(np.float32)
    elev = d[..., 0] * 256 + d[..., 1] + d[..., 2] / 256 - 32768
    h = img.shape[0]
    sea_elev = elev
    if name == 'bahia':   # sea depth from the coarser Brazil tiles, so the ocean matches the layer underneath
        d8 = to_equirect(*mosaic('dem', 'brasil'), bbox, w).astype(np.float32)
        sea_elev = blur(d8[..., 0] * 256 + d8[..., 1] + d8[..., 2] / 256 - 32768, 8)
    lat = (bbox[3] - (np.arange(h) + .5) / h * (bbox[3] - bbox[2]))[:, None]
    mpp = (bbox[1] - bbox[0]) / w * 111320  # metres per pixel (north-south)
    # hill-shade, light from the north-west, strongly exaggerated like the reference
    es = blur(elev, 1.2)
    gy, gx = np.gradient(es)
    exag = {'world': 28, 'brasil': 9, 'bahia': 5, 'goias': 5, 'centro': 6, 'china': 14, 'norte': 9, 'sul': 9}[name]
    gx = gx / (mpp * np.cos(np.radians(lat))) * exag; gy = gy / mpp * exag
    nrm = np.sqrt(gx * gx + gy * gy + 1)
    shade = (-gx * -0.55 + -gy * -0.55 + 0.63) / nrm / 0.63   # 1.0 on flat ground
    shade = np.clip(shade, 0.35, 1.7)
    # land: saturate + brighten the satellite image
    g = img.mean(-1, keepdims=True)
    land = np.clip((g + (img - g) * 1.12) * 0.98 * np.array([0.93, 1.0, 0.95]) + 0.01, 0, 1)
    land = np.clip(land * (0.25 + 0.75 * shade[..., None]), 0, 1)
    # ocean: vivid blue, darker with depth, faint relief of the sea floor
    depth = np.clip(-sea_elev, 0, 7000)
    t = np.clip(depth / 4500, 0, 1) ** 0.6
    shallow = np.array([0.16, 0.50, 0.90]); deep = np.array([0.03, 0.22, 0.56])
    sea = shallow + (deep - shallow) * t[..., None]
    sea = sea * (0.8 + 0.2 * np.clip(shade, 0.6, 1.4)[..., None])
    sea = shallow + (deep - shallow) * t[..., None]
    if name == 'bahia':   # close-up: let some of the real water show through
        sea = sea * 0.85 + img * np.array([0.5, 0.8, 1.3]) * 0.15 + 0.01
    mask = blur((elev > 0.5).astype(np.float32), 0.8)[..., None]
    if name == 'world':   # polar ice is "below sea level" nowhere, but keep sea ice bright from imagery
        ice = (g[..., 0] > 0.75) & (np.abs(lat) > 60)
        mask = np.maximum(mask, ice.astype(np.float32)[..., None])
    out = np.clip(land * mask + sea * (1 - mask), 0, 1)
    rgb = (out * 255).astype(np.uint8)
    if name == 'world':
        pad = (w // 2 - h) // 2   # tiles stop at 85 degrees: stretch the last rows over the poles
        top = rgb[:1].mean(1, keepdims=True).astype(np.uint8); bot = rgb[-1:].mean(1, keepdims=True).astype(np.uint8)
        rgb = np.vstack([np.tile(top, (pad, w, 1)), rgb, np.tile(bot, (w // 2 - h - pad, w, 1))])
        Image.fromarray(rgb).save(f'{BASE}/assets/{name}.jpg', quality=90)
    else:  # edges are feathered in the shader
        Image.fromarray(rgb).save(f'{BASE}/assets/{name}.jpg', quality=90)
    print(name, rgb.shape)

def states():
    if not os.path.exists(f'{BASE}/assets/states.geojson'): return   # Natural Earth admin-1 (10m) geojson; states.json is already built
    gj = json.load(open(f'{BASE}/assets/states.geojson'))
    want = {'BR-GO': 'Goiás', 'BR-BA': 'Bahia', 'BR-RJ': 'Rio de Janeiro', 'BR-SP': 'São Paulo', 'BR-DF': 'Distrito Federal', 'BR-MG': 'Minas Gerais', 'BR-MS': 'Mato Grosso do Sul',
            'BR-MT': 'Mato Grosso', 'BR-AL': 'Alagoas', 'CN-GD': 'China', 'BR-PA': 'Pará', 'BR-RS': 'Rio Grande do Sul'}
    out = {}
    for f in gj['features']:
        code = f['properties'].get('iso_3166_2')
        if code in want:
            g = f['geometry']
            polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
            polys = [[[round(x, 3), round(y, 3)] for x, y in p[0]] for p in polys if len(p[0]) > 8]
            out[want[code]] = polys
    json.dump(out, open(f'{BASE}/assets/states.json', 'w'))
    print({k: [len(p) for p in v] for k, v in out.items()})

if __name__ == '__main__':
    for n in sys.argv[1:] or ['world', 'brasil', 'bahia', 'goias', 'centro', 'china', 'norte', 'sul']: build(n)
    states()
