#!/usr/bin/env python3
"""Remonta o video de referencia em 9:16 com os clipes de uma pasta.

Uso:
  python3 render.py PASTA_DOS_CLIPES [-o saida.mp4] [--plano plano.json]

Na primeira execucao cria plano.json (qual clipe entra em cada corte e de que
segundo ele parte). Edite esse arquivo e rode de novo para ajustar.
"""
import argparse, hashlib, json, os, random, re, subprocess, sys
import cv2, numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
TOTAL = 898            # quadros da referencia
FIM = 896              # a partir daqui, tela preta
EXT = ('.mp4', '.mov', '.m4v', '.avi', '.mkv', '.webm', '.mts', '.3gp')

# ---- linha do tempo medida na referencia (quadro inicial de cada corte) ----
INTRO_FIM = 229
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
try:
    JANELAS_BOAS = {k: v for k, v in json.load(open(os.path.join(AQUI, 'janelas.json'))).items() if k != '_'}
except FileNotFoundError:
    JANELAS_BOAS = {}
TEXTO = '2026'
VAO = 4      # espessura do filete escuro entre os pedacos do mosaico (px)
# Abertura: cada numero e montado por pedacos de video que aparecem de uma vez,
# um por batida. Medido na referencia: (x0, y0, x1, y1) em fracao da caixa do
# numero, na ordem em que aparecem; 'diag' e o pedaco inclinado do 2.
DIAG = [(.62, .37), (1.05, .53), (1.05, .9), (-.05, .9), (-.05, .55)]
PECAS = {
    '2': [(0, .15, .5, .41), (0, 0, 1, .15), (.5, .15, 1, .72), 'diag',
          (0, .67, .41, 1), (.41, .835, 1, 1)],
    '0': [(0, 0, 1, .19), (.5, .19, 1, .47), (.5, .47, 1, .81), (0, .81, 1, 1),
          (0, .515, .5, .81), (0, .19, .5, .515)],
    '6': [(0, 0, 1, .15), (.5, .15, 1, .30), (0, .15, .5, .29), (0, .29, 1, .605),
          (0, .605, .5, .79), (.5, .605, 1, .79), (0, .79, 1, 1)],
}
# quadro em que cada pedaco aparece, por numero
POPS = [[8, 13, 19, 23, 26, 31], [64, 69, 75, 78, 82, 86],
        [119, 124, 130, 134, 137, 142], [174, 180, 185, 189, 192, 195, 197]]


def glifo(c, w, h):
    """Desenha o numero no mesmo formato da referencia (mascara uint8 h x w)."""
    k = 4; Wd, Hd = w * k, h * k
    m = np.zeros((Hd, Wd), np.uint8)
    X = lambda f: int(round(f * Wd)); Y = lambda f: int(round(f * Hd))

    def estadio(img, x0, y0, x1, y1, val):
        x0, y0, x1, y1 = X(x0), Y(y0), X(x1), Y(y1); rad = (x1 - x0) // 2
        cv2.rectangle(img, (x0, y0 + rad), (x1, y1 - rad), val, -1)
        for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y1 - rad)):
            cv2.circle(img, (cx, cy), rad, val, -1)
    SL, SR = .415, .585
    if c == '0':
        estadio(m, 0, 0, 1, 1, 255); estadio(m, SL, .135, SR, .87, 0)
    elif c == '6':
        estadio(m, 0, 0, 1, 1, 255)
        estadio(m, SL, .135, SR, .40, 0)
        cv2.rectangle(m, (X(.5), Y(.29)), (Wd, Y(.365)), 0, -1)
        rr = int(Wd * .30); cx, cy = Wd - rr, Y(.365) + rr
        q = np.zeros_like(m); cv2.rectangle(q, (cx, Y(.365)), (Wd, cy), 255, -1)
        cv2.circle(q, (cx, cy), rr, 0, -1); m[q > 0] = 0
        estadio(m, SL, .51, SR, .87, 0)
    elif c == '2':
        top = np.zeros_like(m); estadio(top, 0, 0, 1, 1, 255); top[Y(.45):] = 0
        estadio(top, SL, .135, SR, .6, 0); top[Y(.41):, :X(SR)] = 0
        pts = np.array([(X(SR), Y(.36)), (X(SR), Y(.425)), (X(.30), Y(.52)), (0, Y(.655)), (0, Hd),
                        (Wd, Hd), (Wd, Y(.835)), (X(SL), Y(.835)), (X(SL), Y(.715)),
                        (X(.74), Y(.60)), (Wd, Y(.50)), (Wd, Y(.36))])
        cv2.fillPoly(m, [pts], 255); m |= top
        m = cv2.GaussianBlur(m, (0, 0), Wd * .035); m = ((m > 127) * 255).astype(np.uint8)
    else:
        raise ValueError('numero nao desenhado: ' + c)
    m = cv2.GaussianBlur(m, (0, 0), k * .6)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)


def pecas_abertura():
    """Lista de pecas do mosaico: posicao, mascara e quadro em que aparece."""
    dh = int(H * 0.40); dw = int(dh * 0.405); dw += dw % 2
    gx, gy = int(dw * .11), int(dh * .045)
    x0 = (W - 2 * dw - gx) // 2; y0 = (H - 2 * dh - gy) // 2
    out = []
    for i, c in enumerate(TEXTO):
        ox, oy = x0 + (i % 2) * (dw + gx), y0 + (i // 2) * (dh + gy)
        g = glifo(c, dw, dh).astype(np.float32) / 255
        for peca, pop in zip(PECAS[c], POPS[i]):
            sel = np.zeros((dh, dw), np.uint8); borda = None
            if peca == 'diag':
                pts = np.array([(int(a * dw), int(b * dh)) for a, b in DIAG], np.int32)
                cv2.fillPoly(sel, [pts], 1)
                bx0, by0, bx1, by1 = 0, int(.36 * dh), dw, int(.80 * dh)
                # filete escuro na borda de cima, separando do pedaco vizinho
                borda = cv2.dilate(sel, np.ones((2 * VAO + 1, 2 * VAO + 1), np.uint8))
                borda = (g * borda)[by0:by1, bx0:bx1, None]
            else:
                bx0, by0, bx1, by1 = (int(round(peca[0] * dw)), int(round(peca[1] * dh)),
                                      int(round(peca[2] * dw)), int(round(peca[3] * dh)))
                # filete escuro entre pedacos vizinhos (nao nas bordas externas do numero)
                v = VAO // 2
                sel[by0 + (v if by0 > 0 else 0):by1 - (v if by1 < dh else 0),
                    bx0 + (v if bx0 > 0 else 0):bx1 - (v if bx1 < dw else 0)] = 1
            out.append(dict(x=ox + bx0, y=oy + by0, w=bx1 - bx0, h=by1 - by0, pop=pop,
                            diag=peca == 'diag', borda=borda,
                            alpha=(g * sel)[by0:by1, bx0:bx1, None]))
    return out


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


def inicio_trecho(nome, dur_clipe, need):
    """Segundo de partida: centraliza o corte no trecho marcado em janelas.json (ou no meio)."""
    a, b = JANELAS_BOAS.get(os.path.basename(nome), (0.0, dur_clipe))
    b = min(b, dur_clipe)
    ini = a + (b - a - need) / 2
    return round(min(max(0.0, ini), max(0.0, dur_clipe - need)), 2)


def brilho(path, dur):
    """Luminosidade media do clipe (0-255), pelo ponto mais escuro de 3 amostras."""
    vals = []
    for f in (0.15, 0.5, 0.85):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{dur * f:.2f}', '-i', path, '-frames:v', '1',
                            '-vf', 'scale=32:32', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                           capture_output=True)
        if r.stdout:
            vals.append(np.frombuffer(r.stdout, np.uint8).mean())
    return min(vals) if vals else 0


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pasta')
    ap.add_argument('-o', '--saida', default=os.path.join(AQUI, 'saida', 'video_final.mp4'))
    ap.add_argument('--plano', default=os.path.join(AQUI, 'plano.json'))
    ap.add_argument('--permitir-reuso', action='store_true',
                    help='se faltarem clipes, usa outro trecho dos mais longos')
    ap.add_argument('--semente', type=int, default=7)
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
    # descarta duplicados: mesmo nome (ignorando " (1)", "_1", "copia") ou mesmo conteudo
    vistos = {}; unicos = []
    for p in arqs:
        base = re.sub(r'(\s*\(\d+\)|\s*-?\s*c[oó]pia|\s*copy)$', '',
                      os.path.splitext(os.path.basename(p))[0].lower()).strip()
        with open(p, 'rb') as fh:
            dig = hashlib.md5(fh.read(4 << 20)).hexdigest() + str(os.path.getsize(p))
        rep = vistos.get(('n', base)) or vistos.get(('c', dig))
        if rep and (('c', dig) in vistos or abs(info[rep][0] - info[p][0]) < 0.15):
            print('! duplicado, ignorado:', os.path.basename(p), '=', os.path.basename(rep))
            continue
        vistos[('n', base)] = p; vistos[('c', dig)] = p; unicos.append(p)
    arqs = unicos
    sl = slots()
    pecas = pecas_abertura(); n_mos = len(pecas)
    print(f'{len(arqs)} clipes lidos | {len(sl)} cortes no corpo | {n_mos} quadros no mosaico')
    falta = len(sl) - len(arqs)
    if falta > 0 and not a.permitir_reuso:
        sys.exit(f'Faltam clipes: preciso de {len(sl)} e achei {len(arqs)}.')

    if os.path.exists(a.plano) and not a.novo_plano:
        plano = json.load(open(a.plano))
    else:
        # corpo: um clipe diferente por corte, em ordem embaralhada (sempre a mesma)
        livres = list(arqs); random.Random(a.semente).shuffle(livres)
        reuso = sorted(arqs, key=lambda q: -info[q][0])[:max(falta, 0)]   # so se faltar clipe
        corpo = []
        for s in sl:
            need = (s['fim'] - s['ini']) / FPS
            p = next((q for q in livres if info[q][0] >= need), livres[0])
            livres.remove(p)
            d = info[p][0]
            ini = inicio_trecho(p, d, need)
            if p in reuso:      # trecho do comeco agora, trecho do fim na segunda vez
                ini = d * 0.12
            corpo.append(dict(n=s['n'], tempo=round(s['ini'] / FPS, 2), dur=round(need, 2),
                              tipo=s['tipo'], clipe=os.path.relpath(p, a.pasta), inicio=round(ini, 2)))
            if not livres and reuso:
                livres = reuso; reuso = []
                for q in livres:
                    info[q] = (info[q][0], info[q][1], True)
            elif len(info[p]) > 2:
                corpo[-1]['inicio'] = round(max(0.0, d * 0.75 - need), 2); corpo[-1]['REPETIDO'] = True
        # mosaico: clipes longos e claros (cena escura some dentro do numero)
        cand = [q for q in arqs if info[q][0] >= INTRO_FIM / FPS] or arqs
        if len(cand) < n_mos:
            cand = sorted(arqs, key=lambda q: -info[q][0])[:max(n_mos, len(cand))]
        longos = sorted(cand, key=lambda q: -brilho(q, info[q][0]))[:n_mos]
        random.Random(a.semente).shuffle(longos)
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
        d, tr = (info.get(src) or probe(src))[:2]
        dst = os.path.join(tmp, nome + '.mp4')
        ini = min(item.get('inicio', 0.0), max(0.0, d - dur)) if d >= dur else 0.0
        normaliza(src, dst, ini, min(dur, d) + 0.1, w, h, tr in ('smpte2084', 'arib-std-b67'))
        return dst

    print('preparando clipes...')
    for s, c in zip(sl, plano['corpo']):
        s['arq'] = prep(c, (s['fim'] - s['ini']) / FPS, W, H, f"c{s['n']:02d}")
    for k, t in enumerate(pecas):
        item = plano['mosaico'][k % len(plano['mosaico'])]
        if t['diag']:        # o video entra inclinado, como na referencia
            lado = int(np.hypot(t['w'], t['h'])); lado += lado % 2
            arq = prep(item, INTRO_FIM / FPS, lado, lado, f'm{k + 1:02d}')
        else:
            arq = prep(item, INTRO_FIM / FPS, t['w'] + t['w'] % 2, t['h'] + t['h'] % 2, f'm{k + 1:02d}')
        t['clip'] = Clipe(arq, loop=True)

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
            for t in pecas:
                q = t['clip'].prox()
                if f < t['pop'] or q is None:
                    continue
                if t['diag']:
                    L = q.shape[0]
                    M = cv2.getRotationMatrix2D((L / 2, L / 2), 35, 1.0)
                    q = cv2.warpAffine(q, M, (L, L))
                    q = q[(L - t['h']) // 2:(L - t['h']) // 2 + t['h'], (L - t['w']) // 2:(L - t['w']) // 2 + t['w']]
                else:
                    q = q[:t['h'], :t['w']]
                reg = fr[t['y']:t['y'] + t['h'], t['x']:t['x'] + t['w']]
                if t['borda'] is not None:
                    reg *= 1 - t['borda']
                reg[:] = reg * (1 - t['alpha']) + q * t['alpha']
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
