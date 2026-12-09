# Datas e ordem final do cronograma (apresentação já postada em 04/12; depois seg/qua/sex a partir de 09/12)
import json,os
CAP_NOVA="""Prazer, eu sou a Rílory Goulart ✨

Sou esteticista e cosmetóloga, pós-graduada em injetáveis, e especializada em terapia capilar, cefalometria e intercorrências na estética.

Hoje cuido de botox full face, tratamento capilar, enzimas para gordura localizada e remoção de verrugas com jato de plasma.

Me conta nos comentários: qual desses procedimentos você tem vontade de fazer? 👇

#rilorygoulart #esteticista #harmonizacaofacial #esteticaavancada #injetaveis"""
# (pagina, page_id, id do texto da data, data, sufixo, asset da prévia, alt)
P=[(6,'PBVZB5DVprRnkHLD','LBgZDzl98J2yPqHh','04/12','','MAHdND1d0rM','Carrossel de apresentação'),
(7,'PB9PcT9tjp9q29j6','LBxbYsm7W9mzqfYJ','09/12',' ','MAHdNB8wcwc','Capa vídeo 1'),
(8,'PBmwQN9H7L3WVH5m','LBf0Vz3nr1ZMkbtp','11/12','','MAHdNJbH9mc','Carrossel queda de cabelo'),
(9,'PBFcy8Fjjq5M9pYr','LBTsSWyrx2KP1TJl','14/12',' ','MAHdNAzwRr4','Capa vídeo 2'),
(10,'PB0T4TCSbLskvKHP','LB2MtCqbCsCPhV8h','16/12','','MAHdNHFrtXY','Carrossel verruguinha'),
(11,'PBzqHGvK2TzP7BFK','LBhLBTBk8zyYvxtf','18/12',' ','MAHdNLv9G8E','Capa vídeo 3'),
(12,'PBMK4nV9NhPJ9syv','LBlzRn2ZDBZmyrgN','21/12','','MAHdNEeUC7Q','Carrossel enzima emagrece'),
(13,'PBHphh8SDrRhDl46','LBT7bJP0SMWRRsGC','23/12',' ','MAHdNDX9kNc','Capa vídeo 4'),
(14,'PBpqwXdyVR9PT2Zp','LBRcX25Tg5jPZQzj','25/12','','MAHdNCcGc4o','Carrossel botox full face'),
(15,'PBTzGKBQjFHgGClP','LBbWnGGDKcjDlgNx','28/12',' ','MAHdNJpXUPg','Capa vídeo 5'),
(16,'PB2k6HClj3fPDXkT','LB7w6QNzlswS5M9W','30/12',' ','MAHdNDllQDs','Arte de feedbacks'),
(17,'PBhvZvR61kZCKQq6','LBtqR4wjBTj5c74K','01/01',' ','MAHdNOoR5NA','Capa vídeo 6'),
(18,'PBNdLWqZJ252XkbT','LBbFv5L4y3dZDxJs','04/01',' ','MAHdNO7vuKI','Capa vídeo 7')]
os.makedirs('ops2',exist_ok=True)
for n,pid,t,d,suf,_,_ in P:
    ops=[dict(type='replace_text',locator_id=f'{pid}-{t}',text=d+suf)]
    if n==6: ops.append(dict(type='replace_text',locator_id=f'{pid}-LBTh3mtjkddzdvc4',text=CAP_NOVA))
    json.dump(ops,open(f'ops2/p{n}.json','w'),ensure_ascii=False)
G='PBTlLn4hc8CFGjNs'
cells=['LBC7SJW91YzlFD6n','LBfWYlNJg1H2yx2B','LB3VCLMXgrRXj2VS','LB5sgbLHl5krwKS6','LBbRdYHqsB5ZhvfN','LBXmf0dyfsd1KSXl','LBkbMgBnslWQ8dQJ','LBBRksfv9BNkdMNt','LBS22GBB443q5R1m','LBJqRHWtsPV9j6Tm','LBGrqX4pk1QVdJH4','LB5zVl1ym51NQBR5','LBczjV7TKYkG345W']
ops=[dict(type='update_fill',locator_id=f'{G}-{c}',asset_type='image',asset_id=p[5],alt_text=p[6]) for c,p in zip(cells,reversed(P))]
json.dump(ops,open('ops2/p5.json','w'),ensure_ascii=False)
T='PBt3xH4pljhWWLbw'
json.dump([dict(type='replace_text',locator_id=f'{T}-LBKPhmbDWmht6CNz',text='24/12 - Véspera de Natal'),dict(type='replace_text',locator_id=f'{T}-LB6lS0LZ9H0Fkhtq',text='25/12 - Natal'),dict(type='replace_text',locator_id=f'{T}-LBXz2P1gFkC8KckY',text='31/12 - Véspera de Ano-Novo')],open('ops2/p3.json','w'),ensure_ascii=False)
print(sorted(os.listdir('ops2')))
