"""Download satellite (Esri World Imagery) and elevation (Terrarium) tiles for the areas the video shows."""
import math, os, subprocess, sys
ROOT = os.path.join(os.path.dirname(__file__), '..', 'tiles')
AREAS = {  # name: (zoom, lon0, lon1, lat0, lat1)
    'world': (5, -180, 180, -85, 85),
    'brasil': (8, -58, -32, -30, -6),
    'bahia': (11, -39.9, -37.9, -14.1, -12.3),
    'goias': (11, -50.4, -47.0, -18.5, -15.0),
    'centro': (10, -53.6, -45.9, -19.6, -13.4),
    'china': (7, 100, 126, 12, 34),
    'norte': (8, -56, -40, -8, 2),
    'sul': (8, -59, -45, -35, -27),
}
def tx(lon, z): return int((lon + 180) / 360 * 2**z)
def ty(lat, z): return int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * 2**z)
def tile_range(z, lon0, lon1, lat0, lat1):
    n = 2**z
    return (max(0, tx(lon0, z)), min(n - 1, tx(lon1, z)), max(0, ty(lat1, z)), min(n - 1, ty(lat0, z)))
if __name__ == '__main__':
    lines = []
    for name, (z, *bbox) in AREAS.items():
        x0, x1, y0, y1 = tile_range(z, *bbox)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for kind, url in (('img', f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'),
                                  ('dem', f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png')):
                    out = os.path.join(ROOT, kind, str(z), f'{x}_{y}')
                    if not (os.path.exists(out) and os.path.getsize(out) > 500):
                        os.makedirs(os.path.dirname(out), exist_ok=True)
                        lines.append(f'{url} {out}')
    print(len(lines), 'tiles to fetch')
    p = subprocess.Popen(['xargs', '-P', '16', '-n', '2', 'sh', '-c', 'curl -sS -f --retry 4 -m 60 -o "$1" "$0" || echo FAIL $0'], stdin=subprocess.PIPE, text=True)
    p.communicate('\n'.join(lines))
