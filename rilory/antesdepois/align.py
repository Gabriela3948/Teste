# Alinha antes/depois pela mesma escala e ângulo usando 2 pontos de referência por foto. uso: python3 align.py
import cv2, csv, json, math, os, numpy as np
S = os.environ.get('SRC', '/tmp/claude-0/s/912527798790/scratchpad')
idx = {r['index']: r['path'] for r in csv.DictReader(open(S + '/proc/index.tsv'), delimiter='\t')}
OUT = S + '/ad/out'
HALF = {'E': (1080, 675), 'L': (540, 1350)}  # E = empilhado, L = lado a lado
# pontos (x, y) normalizados; m = onde fica o ponto médio no quadro; d = distância entre os pontos / largura do quadro
P = [
 dict(n='AD 1 - Botox feminino', lay='E', a=('0922', (.294, .428), (.546, .406)), d=('0960', (.394, .433), (.622, .430)), half=((.5, .66), .30), single=((.5, .42), .27)),
 dict(n='AD 2 - Botox masculino', lay='E', a=('0763', (.365, .464), (.646, .473)), d=('0823', (.283, .482), (.562, .481)), half=((.5, .72), .50), single=((.5, .70), .80)),
 dict(n='AD 3 - Preenchimento labial', lay='E', a=('0025', (.28, .46), (.60, .465)), d=('0052', (.26, .475), (.74, .47)), half=((.5, .52), .40), single=((.5, .52), .46)),
 dict(n='AD 4 - Capilar feminino', lay='E', a=('0896', (.22, .06), (.68, .06)), d=('0976', (.25, .05), (.70, .05)), half=((.5, .08), .50), single=((.5, .07), .50)),
 dict(n='AD 5 - Capilar masculino', lay='E', a=('0900', (.05, .10), (.88, .50)), d=('0997', (.03, .08), (.88, .47)), half=((.47, .50), .95), single=((.47, .36), .95)),
 dict(n='AD 6 - Botox sorriso', lay='E', a=('0149', (.320, .334), (.650, .339)), d=('0332', (.334, .398), (.652, .403)), half=((.5, .33), .33), single=((.5, .40), .30)),
 dict(n='AD 8 - Capilar cacheado', lay='E', a=('0091', (.28, .12), (.75, .12)), d=('0219', (.27, .14), (.77, .14)), half=((.5, .10), .47), single=((.5, .08), .47)),
]
def load(i):
    im = cv2.imread(idx[i]); return im
def warp(im, pa, pb, m, d, size, ang):
    h, w = im.shape[:2]; W, H = size
    a = np.array([pa[0] * w, pa[1] * h]); b = np.array([pb[0] * w, pb[1] * h])
    v = b - a; s = d * W / np.linalg.norm(v); rot = ang - math.atan2(v[1], v[0])
    c, sn = math.cos(rot) * s, math.sin(rot) * s
    M = np.array([[c, -sn, 0], [sn, c, 0]], float); mid = (a + b) / 2
    M[:, 2] = np.array([m[0] * W, m[1] * H]) - M[:, :2] @ mid
    inv = cv2.invertAffineTransform(M); cs = np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1]], float) @ inv.T
    ok = (cs[:, 0] >= -1).all() and (cs[:, 0] <= w + 1).all() and (cs[:, 1] >= -1).all() and (cs[:, 1] <= h + 1).all()
    return M, ok, s
for p in P:
    o = os.path.join(OUT, p['n']); os.makedirs(o, exist_ok=True)
    A, D = load(p['a'][0]), load(p['d'][0])
    h, w = A.shape[:2]; va = np.array([(p['a'][2][0] - p['a'][1][0]) * w, (p['a'][2][1] - p['a'][1][1]) * h]); ang = math.atan2(va[1], va[0])
    if abs(ang) < math.radians(8): ang = 0.0  # endireita quando o eixo é quase horizontal
    for key, size in (('h', HALF[p['lay']]), ('s', (1080, 1350))):
        m, d = p['half' if key == 'h' else 'single']
        for _ in range(60):
            ra = warp(A, p['a'][1], p['a'][2], m, d, size, ang); rd = warp(D, p['d'][1], p['d'][2], m, d, size, ang)
            if ra[1] and rd[1]: break
            d *= 1.03
        for k, im, r in (('a', A, ra), ('d', D, rd)):
            cv2.imwrite(os.path.join(o, f'{key}_{k}.png'), cv2.warpAffine(im, r[0], size, flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE))
        print(p['n'], key, 'd=%.2f' % d, 'ok' if ra[1] and rd[1] else 'SEM COBERTURA', 'escala a=%.2f d=%.2f' % (ra[2], rd[2]))
json.dump([dict(n=p['n'], lay=p['lay']) for p in P], open(OUT + '/posts.json', 'w'))
