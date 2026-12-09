# Enzima e verruga: fotos vindas das artes já aprovadas (carrosséis) + foto original 1027.
import cv2, csv, os, json
S = os.environ.get('SRC', '/tmp/claude-0/s/912527798790/scratchpad'); OUT = S + '/ad/out'
idx = {r['index']: r['path'] for r in csv.DictReader(open(S + '/proc/index.tsv'), delimiter='\t')}
def save(n, f, im, size): os.makedirs(f'{OUT}/{n}', exist_ok=True); cv2.imwrite(f'{OUT}/{n}/{f}.png', cv2.resize(im, size, interpolation=cv2.INTER_LANCZOS4))
# enzima: painéis da arte c4_7 (lateral), já sem rosto
a = cv2.imread(S + '/crono/c4_7.png'); n = 'AD 7 - Enzimas'
for k, x0 in (('a', 0), ('d', 540)):
    p = a[0:1090, x0:x0 + 540]; save(n, 'h_' + k, p[:, 52:488], (540, 1350)); save(n, 's_' + k, p[300:975, :], (1080, 1350))
# verruga: antes = foto 1027; depois = quadro do vídeo do carrossel (metade direita, acima do texto)
n = 'AD 8 - Remocao de verruga'; b = cv2.imread(idx['1027']); v = cv2.imread(S + '/ad/v/verr_full.png'); lx, ly = 922, 1116
save(n, 'h_a', b[ly - 623:ly - 623 + 799, lx - 160:lx + 160], (540, 1350)); save(n, 'h_d', v[0:918, 680:1047], (540, 1350))
save(n, 's_a', b[ly - 387:ly - 387 + 587, lx - 282:lx - 282 + 470], (1080, 1350)); save(n, 's_d', v[270:945, 540:1080], (1080, 1350))
ps = json.load(open(OUT + '/posts.json')); ps = [p for p in ps if not p['n'].startswith(('AD 7', 'AD 8'))] + [dict(n='AD 7 - Enzimas', lay='L'), dict(n=n, lay='L')]
json.dump(ps, open(OUT + '/posts.json', 'w'))
