"""Clue sheets for the Overture trial, 5 parts, with and without the listings."""
import json,random,os,sys,collections
Q=sys.argv[1]; J=lambda f:json.load(open(f,encoding='utf8')); O={int(k):v for k,v in J('trials/overture/places.json').items()}; C={c['id']:c for c in J('ai/clues.json')}
head=open('ai/sheets/full1.txt',encoding='utf8').readline().rstrip('\n'); b=open('ai/Brief.md',encoding='utf8').read().split('## Answers for a `small` sheet')[0]
row=lambda r:'|'.join(str(v) for v in(r['id'],' + '.join(f'{a} x {h} ({x})' for a,h,x in r['pieces'][:12]),r['lots'],r['touch'],r['addr'],r['near'],r['place'],r['biz'],r['lic'],'drawings' if r['newer'] else 'scan',r['open']))
def lst(v):
    s=f"{len(v)}: "+'; '.join(f'{n} ({c})' for n,c in v[:25])
    if len(v)>25: s+=' and '+str(len(v)-25)+' more: '+', '.join(f'{k} {n}' for k,n in collections.Counter(c for _,c in v[25:]).most_common(12))
    return s.replace('|','/').replace('\n',' ')
P="""
## The extra listings
The last column holds listings from Overture Maps: how many, then names with their kind. They were gathered automatically. Some are out of date, listed twice under different names, or individual people such as agents, dentists or lawyers who share one office. Some are home businesses registered at a house or a flat, with no shop or office there. So a listing is a hint, not proof, and the number of listings is not the number of firms.
"""
ids=sorted(set(O)&set(C)); random.seed(9); random.shuffle(ids); n=5
for lab in('with','without'):
    d=f'{Q}/{lab}'; os.makedirs(d,exist_ok=True); open(d+'/Brief.md','w',encoding='utf8').write(b+(P if lab=='with' else ''))
    for k in range(n):
        with open(f'{d}/part{k+1}.txt','w',encoding='utf8') as f:
            f.write(head+('|overture_listings' if lab=='with' else '')+'\n'); [f.write(row(C[i])+('|'+lst(O[i]) if lab=='with' else '')+'\n') for i in ids[k::n]]
print('buildings',len(ids),[len(ids[k::n]) for k in range(n)])
