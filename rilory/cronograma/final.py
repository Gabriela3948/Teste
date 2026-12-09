# Ordem final: feedbacks em 16/12; prévia do feed só com molduras preenchidas; capa Dez/Jan
import json,re,os
d=json.load(open('/tmp/claude-0/s/912527798790/scratchpad/crono/rd3.txt'))
print('TX',d['transaction']['transaction_id'])
pages=d['design_content']['pages']
def txt(e): return ''.join(r['characters'] for r in e.get('textRegions',[]))
def flat(els):
    for e in els:
        yield e
        yield from flat(e.get('children',[]))
ORD=['C1','V1','C3','V2','FB','V3','C5','V4','C4','V5','C2','V6','V7']
DAT=['04/12','09/12','11/12','14/12','16/12','18/12','21/12','23/12','25/12','28/12','30/12','01/01','04/01']
PID={'C1':'PBVZB5DVprRnkHLD','V1':'PB9PcT9tjp9q29j6','C3':'PBmwQN9H7L3WVH5m','V2':'PBFcy8Fjjq5M9pYr','C5':'PB0T4TCSbLskvKHP','V3':'PBzqHGvK2TzP7BFK','C4':'PBMK4nV9NhPJ9syv','V4':'PBHphh8SDrRhDl46','C2':'PBpqwXdyVR9PT2Zp','V5':'PBTzGKBQjFHgGClP','FB':'PB2k6HClj3fPDXkT','V6':'PBhvZvR61kZCKQq6','V7':'PBNdLWqZJ252XkbT'}
PREV={'C1':('MAHdND1d0rM','Carrossel de apresentação'),'V1':('MAHdNB8wcwc','Capa vídeo 1'),'C3':('MAHdNJbH9mc','Carrossel queda de cabelo'),'V2':('MAHdNAzwRr4','Capa vídeo 2'),'C5':('MAHdNHFrtXY','Carrossel verruguinha'),'V3':('MAHdNLv9G8E','Capa vídeo 3'),'C4':('MAHdNEeUC7Q','Carrossel enzima emagrece'),'V4':('MAHdNDX9kNc','Capa vídeo 4'),'C2':('MAHdNCcGc4o','Carrossel botox full face'),'V5':('MAHdNJpXUPg','Capa vídeo 5'),'FB':('MAHdNDllQDs','Arte de feedbacks'),'V6':('MAHdNOoR5NA','Capa vídeo 6'),'V7':('MAHdNO7vuKI','Capa vídeo 7')}
ids=[p['id'] for p in pages]
print('ordem ok:', ids[5:18]==[PID[k] for k in ORD], len(ids))
out={}
for i,(k,dt) in enumerate(zip(ORD,DAT)):
    p=pages[5+i]
    for e in flat(p['elements']):
        if e['type']=='text' and re.fullmatch(r'\d\d/\d\d ?',txt(e)):
            t=txt(e); new=dt+(' ' if t.endswith(' ') else '')
            if t!=new: out[6+i]=[dict(type='replace_text',locator_id=e['locator_id'],text=new)]
# datas importantes (pág. 3)
p=pages[2]; m={'01/04':'24/12 - Véspera de Natal','03/04':'25/12 - Natal','05/04':'31/12 - Véspera de Ano-Novo'}
out[3]=[dict(type='replace_text',locator_id=e['locator_id'],text=m[txt(e)[:5]]) for e in flat(p['elements']) if e['type']=='text' and txt(e)[:5] in m]
# capa
out[1]=[dict(type='replace_text',locator_id=e['locator_id'],text='Dez/Jan') for e in flat(pages[0]['elements']) if e['type']=='text' and txt(e).strip()=='Dezembro']
# prévia (pág. 5)
p=pages[4]; assert p['id']=='PBTlLn4hc8CFGjNs'
fr=sorted([e for e in p['elements'] if e['type']=='shape' and e['width']<100],key=lambda e:(round(e['top']),round(e['left'])))
print('molduras',len(fr))
ops=[]
for e,k in zip(fr,reversed(ORD)):
    cur=e['paths'][0]['fill'].get('media',{}).get('mediaId')
    if cur!=PREV[k][0]: ops.append(dict(type='update_fill',locator_id=e['locator_id'],asset_type='image',asset_id=PREV[k][0],alt_text=PREV[k][1]))
for e in fr[13:]: ops.append(dict(type='delete_element',locator_id=e['locator_id']))
out[5]=ops
os.makedirs('ops3',exist_ok=True)
for k,v in sorted(out.items()):
    json.dump(v,open(f'ops3/p{k}.json','w'),ensure_ascii=False); print(k,len(v),[o.get('text') for o in v if 'text' in o])
