#!/usr/bin/env python3
"""Remonta o video de referencia em 9:16 com os clipes de uma pasta.

Uso:
  python3 render.py PASTA_DOS_CLIPES [-o saida.mp4] [--plano plano.json] [--texto 2026]

Na primeira execucao cria plano.json (qual clipe entra em cada corte e de que
segundo ele parte). Edite esse arquivo e rode de novo para ajustar.
"""
import argparse, json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
TOTAL = 898            # quadros da referencia
FIM = 896              # a partir daqui, tela preta
EXT = ('.mp4', '.mov', '.m4v', '.avi', '.mkv', '.webm', '.mts', '.3gp')

# ---- linha do tempo medida na referencia (quadro inicial de cada corte) ----
INTRO_FIM = 229
REVEAL = [5, 62, 117, 172]   # quadro em que cada numero comeca a ser desenhado
REVEAL_DUR = 26
CORTES = [229, 234, 241, 248, 252, 257, 265, 271, 278, 290, 296,   # rajada 1
          304,                                                     # fundo pop-up A
          342, 347, 354, 358,                                      # rajada 2
          363,                                                     # fundo pop-up B
          401, 408, 413,                                           # rajada 3
          417,                                                     # fundo das janelas crescentes
          451, 462, 478, 492, 505, 517, 533, 547, 560, 575, 588, 603, 616,
          630, 644, 659, 673, 686, 701, 714, 728, 740, 756, 769, 784, 796,
          811, 824, 839, 851, 866, 880]
# janelas: (quadro em que aparece, quadro em que some, escala, x0, y0) em fracao da tela
S = 0.377
JANELAS = [
    (312, 342, S, 0.599, 0.042), (320, 342, S, 0.383, 0.256),
    (327, 342, S, 0.182, 0.435), (333, 342, S, 0.022, 0.613),
    (368, 401, S, 0.035, 0.582), (375, 401, S, 0.230, 0.361),
    (382, 401, S, 0.423, 0.203), (388, 401, S, 0.597, 0.052),
    (423, 451, 0.55, None, None), (430, 451, 0.66, None, None),
    (437, 451, 0.81, None, None),
]
FLASH = {448: .25, 449: .5, 450: .75, 451: 1, 452: .85, 453: .68, 454: .5, 455: .3, 456: .12}
N_MOSAICO = [6, 7, 6, 7]
LAYOUT = {
    6: [(0, 0, 1, .2), (0, .2, .5, .3), (.5, .2, .5, .3), (0, .5, 1, .22),
        (0, .72, .5, .28), (.5, .72, .5, .28)],
    7: [(0, 0, .5, .18), (.5, 0, .5, .18), (0, .18, .5, .3), (.5, .18, .5, .3),
        (0, .48, .5, .32), (.5, .48, .5, .32), (0, .8, 1, .2)],
}


def slots():
    """Lista de espacos de video do corpo: (id, inicio, fim, tipo)."""
    out = []
    for i, a in enumerate(CORTES):
        b = CORTES[i + 1] if i + 1 < len(CORTES) else FIM
        out.append(dict(ini=a, fim=b, tipo='corte'))
    for a, b, *_ in JANELAS:
        out.append(dict(ini=a, fim=b, tipo='janela'))
    out.sort(key=lambda s: s['ini'])
    for n, s in enumerate(out, 1):
        s['n'] = n
    return out


def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=color_transfer:format=duration', '-of', 'json', path],
                       capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        return float(j['format']['duration']), (j['streams'][0].get('color_transfer') or '')
    except Exception:
        return None, ''


def normaliza(src, dst, inicio, dur, w, h, hdr):
    """Recorta o trecho, preenche a tela 9:16 (corte central) e fixa 30 fps."""
    vf = []
    if hdr:
        vf.append('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,'
                  'tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p')
    vf += [f'scale={w}:{h}:force_original_aspect_ratio=increase', f'crop={w}:{h}',
           f'fps={FPS}', 'setsar=1']
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{inicio:.3f}', '-i', src, '-t', f'{dur:.3f}',
           '-an', '-vf', ','.join(vf), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12',
           '-pix_fmt', 'yuv420p', dst]
    subprocess.run(cmd, check=True)


class Clipe:
    def __init__(self, path, loop=False):
        self.cap = cv2.VideoCapture(path); self.path = path; self.loop = loop; self.ultimo = None

    def prox(self):
        ok, f = self.cap.read()
        if not ok and self.loop:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0); ok, f = self.cap.read()
        if ok:
            self.ultimo = f
        return self.ultimo


def mascaras_texto(texto):
    """Mascara de cada caractere (duas linhas) + mapa de 'escrita' para o efeito de entrada."""
    linhas = [texto[:len(texto) // 2], texto[len(texto) // 2:]] if len(texto) > 2 else [texto]
    alt = int(H * 0.40) if len(linhas) > 1 else int(H * 0.5)
    font = ImageFont.truetype(os.path.join(AQUI, 'fonts', 'BebasNeue-Regular.ttf'), 100)
    # ajusta o tamanho para a altura do digito e para caber na largura
    b = font.getbbox('0'); tam = int(100 * alt / (b[3] - b[1]))
    maior = max(linhas, key=len)
    while True:
        font = ImageFont.truetype(os.path.join(AQUI, 'fonts', 'BebasNeue-Regular.ttf'), tam)
        esp = int(tam * 0.045)
        larg = sum(font.getbbox(c)[2] - font.getbbox(c)[0] for c in maior) + esp * (len(maior) - 1)
        if larg <= W * 0.86:
            break
        tam = int(tam * 0.97)
    hh = font.getbbox('0')[3] - font.getbbox('0')[1]
    vao = int(hh * 0.07)
    y = (H - (hh * len(linhas) + vao * (len(linhas) - 1))) // 2
    res = []
    for ln in linhas:
        ws = [font.getbbox(c) for c in ln]
        larg = sum(b[2] - b[0] for b in ws) + esp * (len(ln) - 1)
        x = (W - larg) // 2
        for c, b in zip(ln, ws):
            im = Image.new('L', (W, H), 0)
            ImageDraw.Draw(im).text((x - b[0], y - b[1]), c, font=font, fill=255)
            m = np.array(im)
            ys, xs = np.where(m > 0)
            box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
            res.append(dict(masc=m, box=box, ordem=ordem_escrita(m, box, c)))
            x += b[2] - b[0] + esp
        y += hh + vao
    return res


def ordem_escrita(m, box, c):
    """Distancia ao longo do traco a partir do ponto onde a 'caneta' comeca (0..1)."""
    k = 4
    x0, y0, x1, y1 = box
    sm = cv2.resize(m[y0:y1, x0:x1], ((x1 - x0) // k, (y1 - y0) // k), interpolation=cv2.INTER_AREA) > 127
    hh, ww = sm.shape
    ys, xs = np.where(sm)
    if c in '23':                       # comeca na ponta esquerda do arco de cima
        cand = [(y, x) for y, x in zip(ys, xs) if y < hh * 0.35]
        seed = min(cand, key=lambda p: (p[1], -p[0]))
    elif c in '0oO8':                   # comeca no topo e gira no sentido horario
        seed = (ys.min(), ww // 2)
        sm[:hh // 2, ww // 2 - 1] = False
    elif c in '6':                      # comeca na ponta de cima, a direita
        cand = [(y, x) for y, x in zip(ys, xs) if y < hh * 0.4]
        seed = max(cand, key=lambda p: (p[1], p[0]))
    else:                               # padrao: de cima para baixo
        seed = (ys.min(), xs[ys.argmin()])
    seed = min(zip(ys, xs), key=lambda p: (p[0] - seed[0]) ** 2 + (p[1] - seed[1]) ** 2) if not sm[seed] else seed
    dist = np.full(sm.shape, -1, np.int32); dist[seed] = 0
    fila = [seed]
    while fila:
        nova = []
        for y, x in fila:
            d = dist[y, x] + 1
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                yy, xx = y + dy, x + dx
                if 0 <= yy < hh and 0 <= xx < ww and sm[yy, xx] and dist[yy, xx] < 0:
                    dist[yy, xx] = d; nova.append((yy, xx))
        fila = nova
    d = dist.astype(np.float32); mx = d.max()
    d[d < 0] = mx
    d = cv2.resize(d / mx, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    full = np.ones((H, W), np.float32)
    full[y0:y1, x0:x1] = d
    return full


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pasta')
    ap.add_argument('-o', '--saida', default=os.path.join(AQUI, 'saida', 'video_final.mp4'))
    ap.add_argument('--plano', default=os.path.join(AQUI, 'plano.json'))
    ap.add_argument('--texto', default='2026')
    ap.add_argument('--novo-plano', action='store_true', help='ignora o plano.json existente')
    a = ap.parse_args()

    arqs = sorted(os.path.join(dp, f) for dp, _, fs in os.walk(a.pasta) for f in fs
                  if f.lower().endswith(EXT))
    info = {}
    for p in arqs:
        d, tr = probe(p)
        if d and d > 0.3:
            info[p] = (d, tr)
        else:
            print('! ignorado (nao consegui ler):', p)
    arqs = [p for p in arqs if p in info]
    sl = slots()
    n_mos = sum(N_MOSAICO[i % 4] for i in range(len(a.texto)))
    print(f'{len(arqs)} clipes lidos | {len(sl)} cortes no corpo | {n_mos} quadros no mosaico')
    if len(arqs) < len(sl):
        sys.exit(f'Faltam clipes: preciso de {len(sl)} e achei {len(arqs)}.')

    if os.path.exists(a.plano) and not a.novo_plano:
        plano = json.load(open(a.plano))
    else:
        # corpo: um clipe diferente por corte; os cortes longos ficam com os clipes que aguentam
        livres = list(arqs); corpo = []
        for s in sl:
            need = (s['fim'] - s['ini']) / FPS
            p = next((q for q in livres if info[q][0] >= need), livres[0])
            livres.remove(p)
            ini = max(0.0, (info[p][0] - need) / 2)
            corpo.append(dict(n=s['n'], tempo=round(s['ini'] / FPS, 2), dur=round(need, 2),
                              tipo=s['tipo'], clipe=os.path.relpath(p, a.pasta), inicio=round(ini, 2)))
        longos = sorted(arqs, key=lambda q: -info[q][0])[:n_mos]
        longos.sort()
        mos = [dict(clipe=os.path.relpath(p, a.pasta), inicio=0.0) for p in longos]
        plano = dict(corpo=corpo, mosaico=mos)
        json.dump(plano, open(a.plano, 'w'), indent=1, ensure_ascii=False)
        print('plano salvo em', a.plano)
    usados = [c['clipe'] for c in plano['corpo']]
    rep = {u for u in usados if usados.count(u) > 1}
    if rep:
        print('! ATENCAO, clipes repetidos no corpo:', sorted(rep))

    tmp = os.path.join(AQUI, 'tmp'); os.makedirs(tmp, exist_ok=True)
    os.makedirs(os.path.dirname(a.saida), exist_ok=True)

    def prep(item, dur, w, h, nome):
        src = os.path.join(a.pasta, item['clipe'])
        d, tr = info.get(src) or probe(src)
        dst = os.path.join(tmp, nome + '.mp4')
        ini = min(item.get('inicio', 0.0), max(0.0, d - dur)) if d >= dur else 0.0
        normaliza(src, dst, ini, min(dur, d) + 0.1, w, h, tr in ('smpte2084', 'arib-std-b67'))
        return dst

    print('preparando clipes...')
    for s, c in zip(sl, plano['corpo']):
        s['arq'] = prep(c, (s['fim'] - s['ini']) / FPS, W, H, f"c{s['n']:02d}")
    txt = mascaras_texto(a.texto)
    tiles = []; k = 0
    for i, t in enumerate(txt):
        n = N_MOSAICO[i % 4]
        x0, y0, x1, y1 = t['box']
        for fx, fy, fw, fh in LAYOUT[n]:
            item = plano['mosaico'][k % len(plano['mosaico'])]; k += 1
            tx, ty = int(x0 + fx * (x1 - x0)), int(y0 + fy * (y1 - y0))
            tw, th = int(np.ceil(fw * (x1 - x0))), int(np.ceil(fh * (y1 - y0)))
            tw += tw % 2; th += th % 2
            arq = prep(item, INTRO_FIM / FPS, tw, th, f'm{k:02d}')
            tiles.append(dict(dig=i, x=tx, y=ty, w=tw, h=th, clip=Clipe(arq, loop=True)))

    enc = subprocess.Popen(
        ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
         '-r', str(FPS), '-i', '-', '-i', os.path.join(AQUI, 'ref', 'audio.m4a'),
         '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
         '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709',
         '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', '-shortest', a.saida],
        stdin=subprocess.PIPE)
    cortes = [s for s in sl if s['tipo'] == 'corte']
    jan = [dict(s, esc=j[2], x=j[3], y=j[4]) for s, j in
           zip([s for s in sl if s['tipo'] == 'janela'], sorted(JANELAS))]
    abertos = {}
    print('renderizando...')
    for f in range(TOTAL):
        if f < INTRO_FIM:
            fr = np.zeros((H, W, 3), np.float32)
            mosaico = np.zeros((H, W, 3), np.uint8)
            for t in tiles:
                q = t['clip'].prox()
                if q is not None:
                    hh = min(t['h'], H - t['y']); ww = min(t['w'], W - t['x'])
                    mosaico[t['y']:t['y'] + hh, t['x']:t['x'] + ww] = q[:hh, :ww]
            for i, t in enumerate(txt):
                p = (f - REVEAL[i % 4] - (i // 4) * 0) / REVEAL_DUR
                if p <= 0:
                    continue
                p = min(p, 1.0); p = 1 - (1 - p) ** 2          # desacelera no fim
                vis = np.clip((p * 1.08 - t['ordem']) / 0.06, 0, 1) if p < 1 else 1.0
                alpha = (t['masc'].astype(np.float32) / 255) * vis
                fr += mosaico * alpha[..., None]
            fr = np.clip(fr, 0, 255).astype(np.uint8)
        elif f >= FIM:
            fr = np.zeros((H, W, 3), np.uint8)
        else:
            s = max((c for c in cortes if c['ini'] <= f), key=lambda c: c['ini'])
            if s['n'] not in abertos:
                abertos[s['n']] = Clipe(s['arq'])
            fr = abertos[s['n']].prox().copy()
            for j in jan:
                if j['ini'] <= f < j['fim']:
                    if j['n'] not in abertos:
                        abertos[j['n']] = Clipe(j['arq'])
                    q = abertos[j['n']].prox()
                    pw, ph = int(W * j['esc']), int(H * j['esc'])
                    q = cv2.resize(q, (pw, ph), interpolation=cv2.INTER_AREA)
                    x = (W - pw) // 2 if j['x'] is None else int(W * j['x'])
                    y = (H - ph) // 2 if j['y'] is None else int(H * j['y'])
                    fr[y:y + ph, x:x + pw] = q
            if f in FLASH:
                k = FLASH[f]
                fr = (fr * (1 - k) + 255 * k).astype(np.uint8)
        enc.stdin.write(np.ascontiguousarray(fr).tobytes())
        if f % 150 == 0:
            print(f'  {f}/{TOTAL}')
    enc.stdin.close(); enc.wait()
    print('pronto:', a.saida)


if __name__ == '__main__':
    main()
