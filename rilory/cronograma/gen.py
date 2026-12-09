# Gera as operações de edição do cronograma no Canva (uma lista por página)
import json, re, os
SP='/tmp/claude-0/s/912527798790/scratchpad/crono/'
leg=open('/home/user/Teste/rilory/entrega/LEGENDAS.txt').read()
parts=re.split(r'\nVÍDEO \d — [^\n]*\n',leg)[1:]
VC=[p.strip() for p in parts]
AC={}
AC['c1']="""Muito prazer, eu sou a Rílory. 🤍

Sou esteticista e cosmetóloga, pós-graduada em injetáveis, e é aqui que eu divido o que vejo todos os dias no consultório: dúvidas reais, cuidados que funcionam e o que esperar de cada procedimento.

Comigo você não sai com um protocolo pronto. Antes de qualquer tratamento eu quero ouvir o que te incomoda, entender a sua rotina e explicar com calma o que faz sentido pro seu caso.

Arrasta pro lado pra me conhecer melhor e, se quiser conversar, agende sua avaliação pelo link da bio.

#esteticista #cosmetologa #esteticaavancada #autoestima #clinicadeestetica"""
AC['c3']="""Cabelo no ralo, na escova, no travesseiro. Quem está passando por isso sabe o quanto mexe com a gente. 🌱

O que quase ninguém conta é que tratamento capilar pede paciência: o fio tem um ciclo, e a mudança vem aos poucos. Por isso eu acompanho com fotos a cada sessão, pra você enxergar a evolução que no espelho do dia a dia passa despercebida.

Arrasta pro lado pra ver como eu conduzo o tratamento e alguns resultados daqui do consultório.

Quer entender o que está acontecendo com o seu cabelo? Agende sua avaliação pelo link da bio.

#quedadecabelo #tratamentocapilar #terapiacapilar #saudecapilar #clinicadeestetica"""
AC['c5']="""Aquela verruguinha que enrosca no colar, na alça da blusa ou na lâmina na hora de depilar. Você vai deixando pra depois, e ela continua ali.

Um pedido: não tente tirar em casa. Linha, tesoura e receita da internet podem causar sangramento, infecção e marca na pele. E nem toda bolinha é a mesma coisa, então o primeiro passo é sempre avaliar o que é. 🤍

Arrasta pro lado pra ver como eu faço a remoção aqui no consultório.

Quer tirar a sua com segurança? Agende sua avaliação pelo link da bio.

#verrugas #acrocordon #jatodeplasma #cuidadoscomapele #clinicadeestetica"""
AC['c4']="""Essa é uma das perguntas que eu mais ouço no consultório, então vamos alinhar a expectativa. 😉

Enzima não muda o número da balança. O que ela muda é a medida e o contorno daquela região que insiste em ficar. Por isso o resultado aparece mais na roupa e na fita métrica do que no peso.

Arrasta pro lado pra entender onde dá pra aplicar e ver alguns resultados daqui.

Ficou com dúvida se é pra você? Me chama no direct ou agende sua avaliação pelo link da bio.

#enzimas #gorduralocalizada #esteticacorporal #contornocorporal #clinicadeestetica"""
AC['c2']="""Medo de ficar com o rosto travado? É o receio de quase todo mundo que chega aqui querendo fazer botox pela primeira vez.

O resultado natural vem do planejamento. Cada rosto tem uma força muscular e um jeito de se expressar, então dose e pontos de aplicação são definidos pra você, não copiados de outra pessoa. A ideia é você continuar se reconhecendo no espelho, só com a expressão mais descansada. ✨

Arrasta pro lado pra ver como eu avalio e alguns antes e depois.

Quer saber como ficaria no seu rosto? Agende sua avaliação pelo link da bio.

#botox #toxinabotulinica #botoxfullface #rejuvenescimento #clinicadeestetica"""
AC['fb']="""Receber mensagens assim é o que dá sentido ao meu trabalho. 🤍

Mais do que o elogio, o que me marca é o que vem junto: a roupa que voltou a servir, a pele que melhorou, a vontade de se olhar no espelho de novo. Cada resultado começa com uma conversa sincera sobre o que te incomoda e o que dá pra fazer.

Obrigada a cada paciente que confia em mim.

Quer viver a sua transformação também? Agende sua avaliação pelo link da bio.

#feedback #resultados #autoestima #estetica #clinicadeestetica"""
VID=['VAHdNCDJ2tM','VAHdND-DHYw','VAHdNBneDkM','VAHdNNDOMcA','VAHdNHCKOSA','VAHdNAwlRcw','VAHdNPY7U10']
CAP=['MAHdNB8wcwc','MAHdNAzwRr4','MAHdNLv9G8E','MAHdNDX9kNc','MAHdNJpXUPg','MAHdNOoR5NA','MAHdNO7vuKI']
VN=['Enzimas para gordura localizada','Botox na ruga entre as sobrancelhas','Botox nas linhas da testa','Tratamento capilar para queda','Acrocórdon com jato de plasma','Enzima capilar masculina','Microagulhamento']
ART={'c1':[('image',x) for x in ['MAHdND1d0rM','MAHdNE_hwvo','MAHdNEbb9xI','MAHdNOXK1Ew']],
 'c3':[('image',x) for x in ['MAHdNJbH9mc','MAHdNGqW41I','MAHdNIViIiU','MAHdNCWOc9E','MAHdNGfpUck']],
 'c5':[('image','MAHdNHFrtXY'),('image','MAHdNKtSSio'),('image','MAHdNCa_Jmc'),('video','VAHdNJlHUMY'),('video','VAHdNGHVEBM')],
 'c4':[('image',x) for x in ['MAHdNEeUC7Q','MAHdNHRvEKg','MAHdNO7XvvA','MAHdNCXgVc8','MAHdNFWuZZg']],
 'c2':[('image',x) for x in ['MAHdNCcGc4o','MAHdNGeRlwI','MAHdNBga_so','MAHdNJPVgBw','MAHdND__0Tw']],
 'fb':[('image','MAHdNDllQDs')]}
AN={'c1':'Carrossel de apresentação','c3':'Carrossel queda de cabelo','c5':'Carrossel verruguinha','c4':'Carrossel enzima emagrece','c2':'Carrossel botox full face','fb':'Arte de feedbacks'}
# páginas: (indice, page_id, tipo, chave, frames, texto_legenda)
R=lambda i,pid,f,t,v:(i,pid,'R',v,[f],t)
PG=[R(6,'PB9PcT9tjp9q29j6','LBBLs1ZmWBpMFlmc','LBBp626lL6WnnzZR',0),
(7,'PBVZB5DVprRnkHLD','C','c1',['LBqGWvb2Fg9vDJsm','LBbKyyx95Qkn2qxn','LBNyDPds4GFThPwK','LBXsV44dFVjQP10w','LB24hHbPRyPhtHgN'],'LBTh3mtjkddzdvc4'),
R(8,'PBFcy8Fjjq5M9pYr','LBC9qXdbhWdvH5vQ','LBtGP19hM9H2npNK',1),
(9,'PBmwQN9H7L3WVH5m','C','c3',['LBZ5W8xMHcfBgswB','LBYsfJRZchJHpmzH','LB3Dv2RG02RTVZ7Z','LBTSFrgkW2WCPx5n','LBvrWRmzGyjk71bw'],'LBCsDfVzrSxNlyBm'),
R(10,'PBzqHGvK2TzP7BFK','LBhXXXkNDwlgMdpS','LBYF1v9JWfdxz9W8',2),
(11,'PB0T4TCSbLskvKHP','C','c5',['LB7FQd157tWN97PF','LBpM9ltwFN7s3YDg','LB59ycD3wGH3MvMx','LBw1pcKWrbRk0pyx','LBnyVZgflvlXRrv4'],'LBwCNBBHHrgWBd9S'),
R(12,'PBHphh8SDrRhDl46','LB6kH5vHRHcK717P','LB5538rQR0gsCRyy',3),
(13,'PBMK4nV9NhPJ9syv','C','c4',['LBxCFFgcllpR2C9c','LBJMGjmPb792w258','LB7mwnRRlPWw7ghg','LBKkspL3WBzB3ytd','LBVSNnnqK6113gB7'],'LBF6D6pSzjM3NGHw'),
R(14,'PBTzGKBQjFHgGClP','LBlQlrrnQMm2ZFRG','LBMDmM0KzC8smFxc',4),
(15,'PBpqwXdyVR9PT2Zp','C','c2',['LBTFs6n0dDs345kV','LBj1ZZlLVLShTtBq','LB98Zx7hc59dPv4Q','LBb9KDslRzPt4NHZ','LBvV8hXF48LdpL0t'],'LBq6t5dGJHWVlttW'),
R(16,'PBhvZvR61kZCKQq6','LB1pgNpQWKSmTp2P','LB6yDXs9YPyLk4Jr',5),
(17,'PB2k6HClj3fPDXkT','C','fb',['LBM7fv6zCXZJGb5W'],'LBlPPfddCf5pXDVW'),
R(18,'PBNdLWqZJ252XkbT','LBFs6DQGlcTP54Tt','LBMNW4br1XjFS1hd',6)]
out={}
for i,pid,typ,key,frames,t in PG:
    ops=[]
    if typ=='R':
        ops.append(dict(type='update_fill',locator_id=f'{pid}-{frames[0]}',asset_type='video',asset_id=VID[key],alt_text=f'Vídeo {key+1} - {VN[key]}'))
        ops.append(dict(type='replace_text',locator_id=f'{pid}-{t}',text=VC[key]))
    else:
        arts=ART[key]
        for n,f in enumerate(frames):
            if n<len(arts): ops.append(dict(type='update_fill',locator_id=f'{pid}-{f}',asset_type=arts[n][0],asset_id=arts[n][1],alt_text=f'{AN[key]} - {n+1}'))
            else: ops.append(dict(type='delete_element',locator_id=f'{pid}-{f}'))
        ops.append(dict(type='replace_text',locator_id=f'{pid}-{t}',text=AC[key]))
    out[i]=ops
# prévia do feed: mais recente no topo à esquerda
P5='PBTlLn4hc8CFGjNs'
grid={(48,294):'LBC7SJW91YzlFD6n',(48,391):'LBfWYlNJg1H2yx2B',(48,488):'LB3VCLMXgrRXj2VS',(171,294):'LB5sgbLHl5krwKS6',(171,391):'LBbRdYHqsB5ZhvfN',(171,488):'LBXmf0dyfsd1KSXl',
(294,294):'LBkbMgBnslWQ8dQJ',(294,391):'LBBRksfv9BNkdMNt',(294,488):'LBS22GBB443q5R1m',(417,294):'LBJqRHWtsPV9j6Tm',(417,391):'LBGrqX4pk1QVdJH4',(417,488):'LB5zVl1ym51NQBR5',
(540,294):'LBczjV7TKYkG345W',(540,391):'LBvDQdjZNBNxnSCj',(540,488):'LBCYQshj4gwVDdWK'}
posts=[]
for i,pid,typ,key,frames,t in PG:
    posts.append((CAP[key],f'Capa vídeo {key+1}') if typ=='R' else (ART[key][0][1],AN[key]))
cells=sorted(grid)  # por linha, depois coluna
ops=[]
for n,(aid,alt) in enumerate(reversed(posts)):
    ops.append(dict(type='update_fill',locator_id=f'{P5}-{grid[cells[n]]}',asset_type='image',asset_id=aid,alt_text=alt))
out[5]=ops
os.makedirs('ops',exist_ok=True)
for k,v in out.items(): open(f'ops/p{k}.json','w').write(json.dumps(v,ensure_ascii=False))
open('LEGENDAS ARTES.txt','w').write('LEGENDAS — ARTES DEZEMBRO DE 2026\n\n\n'+'\n\n\n'.join(f'{AN[k].upper()}\n\n{AC[k]}' for k in ['c1','c3','c5','c4','c2','fb'])+'\n')
print({k:len(json.dumps(v)) for k,v in out.items()})
