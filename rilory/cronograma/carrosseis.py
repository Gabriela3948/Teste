# Gera as operações para mostrar TODAS as artes dos carrosséis (molduras menores, mesmo tamanho, uma fileira).
import json, os
L, R, TOP, H0, GAP = 216.23, 1812.0, 181.73, 391.68, 8
P = {
 'C3': dict(idx=7, pid='PBmwQN9H7L3WVH5m', nome='Carrossel queda de cabelo', frames=['LBZ5W8xMHcfBgswB','LBYsfJRZchJHpmzH','LB3Dv2RG02RTVZ7Z','LBTSFrgkW2WCPx5n','LBvrWRmzGyjk71bw'],
            novos=[('image','MAHdNKa5A2g'),('image','MAHdNMT4XuU'),('video','VAHdNKZ5LxU'),('video','VAHdNBuRU20'),('image','MAHdNI0idOk')]),
 'C5': dict(idx=11, pid='PB0T4TCSbLskvKHP', nome='Carrossel verruguinha', frames=['LB7FQd157tWN97PF','LBpM9ltwFN7s3YDg','LB59ycD3wGH3MvMx','LBw1pcKWrbRk0pyx','LBnyVZgflvlXRrv4'],
            novos=[('video','VAHdNHShUZc'),('video','VAHdNAof3xQ'),('image','MAHdNJ63_5o')]),
 'C4': dict(idx=13, pid='PBMK4nV9NhPJ9syv', nome='Carrossel enzima emagrece', frames=['LBxCFFgcllpR2C9c','LBJMGjmPb792w258','LB7mwnRRlPWw7ghg','LBKkspL3WBzB3ytd','LBVSNnnqK6113gB7'],
            novos=[('image','MAHdNFqHpyA'),('image','MAHdNAmKpqU'),('image','MAHdNBKSjVs')]),
 'C2': dict(idx=15, pid='PBpqwXdyVR9PT2Zp', nome='Carrossel botox full face', frames=['LBTFs6n0dDs345kV','LBj1ZZlLVLShTtBq','LB98Zx7hc59dPv4Q','LBb9KDslRzPt4NHZ','LBvV8hXF48LdpL0t'],
            novos=[('image','MAHdNElLhSo'),('image','MAHdNNaalZ0')]),
}
os.makedirs('ops4', exist_ok=True)
for k, p in P.items():
    n = 5 + len(p['novos']); w = (R - L - GAP * (n - 1)) / n; h = w * 1.25; top = TOP + (H0 - h) / 2
    a = []
    for i, f in enumerate(p['frames']):
        loc = p['pid'] + '-' + f
        a += [{'type': 'resize_element', 'locator_id': loc, 'width': round(w, 2), 'height': round(h, 2), 'preserve_aspect_ratio': False},
              {'type': 'position_element', 'locator_id': loc, 'top': round(top, 2), 'left': round(L + i * (w + GAP), 2)}]
    slots = []
    for j, (t, aid) in enumerate(p['novos']):
        i = 5 + j
        a.append({'type': 'insert_shape', 'page_id': p['pid'], 'top': round(top, 2), 'left': round(L + i * (w + GAP), 2), 'width': round(w, 2), 'height': round(h, 2),
                  'path': 'M0 0H64V80H0z', 'view_box_width': 64, 'view_box_height': 80, 'color': '#D9D9D9', 'corner_rounding': 23})
        slots.append({'left': round(L + i * (w + GAP), 2), 'asset_type': t, 'asset_id': aid, 'alt_text': f"{p['nome']} - {i + 1}"})
    json.dump({'page_index': p['idx'], 'page_id': p['pid'], 'step1_ops': a, 'new_slots': slots, 'w': round(w, 2), 'h': round(h, 2), 'top': round(top, 2)}, open(f'ops4/{k}.json', 'w'), ensure_ascii=False, indent=1)
    print(k, n, round(w), round(h), round(top))
