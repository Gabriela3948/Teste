# Enzima: fotos vindas da arte já aprovada do carrossel.
import cv2, csv, os, json
S = os.environ.get('SRC', '/tmp/claude-0/s/912527798790/scratchpad'); OUT = S + '/ad/out'
idx = {r['index']: r['path'] for r in csv.DictReader(open(S + '/proc/index.tsv'), delimiter='\t')}
def save(n, f, im, size): os.makedirs(f'{OUT}/{n}', exist_ok=True); cv2.imwrite(f'{OUT}/{n}/{f}.png', cv2.resize(im, size, interpolation=cv2.INTER_LANCZOS4))
# enzima: painéis da arte c4_7 (lateral), já sem rosto
a = cv2.imread(S + '/crono/c4_7.png'); n = 'AD 7 - Enzimas'
for k, x0 in (('a', 0), ('d', 540)):
    p = a[0:1090, x0:x0 + 540]; save(n, 'h_' + k, p[:, 52:488], (540, 1350)); save(n, 's_' + k, p[300:975, :], (1080, 1350))
ps = json.load(open(OUT + '/posts.json')); ps = [p for p in ps if not p['n'].startswith('AD 7')] + [dict(n=n, lay='L')]
json.dump(ps, open(OUT + '/posts.json', 'w'))
