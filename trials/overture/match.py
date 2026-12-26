"""Match Overture places to buildings -> trials/overture/places.json. A listing with an address must match a building at that address within 80 m; without one it must sit on the building."""
import json,re,collections,random
from shapely.geometry import shape,Point
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer
T=Transformer.from_crs(4326,32617,always_xy=True).transform; J=lambda f:json.load(open(f,encoding='utf8'))
B={b['id']:b for b in J('data/buildings.json')}; X={p['id']:p for p in J('data/pieces.json')}; C={c['id']:c for c in J('ai/clues.json')}; K={r['id']:r for r in J('baseline/known.json')}; ids=list(B); P={i:transform(T,shape(B[i]['g'])).buffer(0) for i in ids}; t=STRtree([P[i] for i in ids])
TY=dict(STREET='ST',AVENUE='AVE',AV='AVE',ROAD='RD',CRESCENT='CRES',CR='CRES',DRIVE='DR',BOULEVARD='BLVD',PLACE='PL',TERRACE='TER',GARDENS='GDNS',GDN='GDNS',EAST='E',WEST='W',TERR='TER',SQUARE='SQ',COURT='CRT',CT='CRT',MOUNT='MT')
def norm(s):
    w=[TY.get(x,x) for x in re.sub(r'[^A-Z0-9 ]','',s.upper()).split()]
    if not w: return ''
    m=re.match(r'(\d+)',w[0]); w=[m.group(1) if m else w[0]]+w[1:]; e=next((k for k,x in enumerate(w) if k>1 and x in set(TY.values())-{'E','W','MT'}),None)
    return ' '.join(w[:e+1]+[x for x in w[e+1:e+2] if x in('E','W')]) if e else ' '.join(w)
where={norm(a):i for i in ids for a in X[i]['addr']}; bare=collections.defaultdict(set); [bare[re.sub(r' (E|W)$','',a)].add(i) for a,i in where.items()]
why=collections.Counter(); O=collections.defaultdict(list)
for r in J('data/raw/clues/overture.json'):
    n=(r['names'] or {}).get('primary') or ''; c=r.get('basic_category') or ''; p=Point(T(r['bbox']['xmin'],r['bbox']['ymin']))
    if r['confidence']<.6: why['low confidence']+=1; continue
    if r.get('operating_status')=='permanently_closed' or c in('park','historic_site','transportation_location','bus_station','parking'): why['closed, park or parking']+=1; continue
    a=((r['addresses'] or [{}])[0] or {}).get('freeform') or ''; a=re.sub(r'^(unit|suite|ste|apt|#)\s*[\w-]+[, ]+','',a.strip(),flags=re.I); a=re.sub(r'^#?\w+\s*-\s*(?=\d)','',a)
    i=None
    if re.match(r'\d',a):
        k=norm(a.split(',')[0]); i=where.get(k)
        if i is None and len(bare.get(re.sub(r' (E|W)$','',k),()))==1: i=next(iter(bare[re.sub(r' (E|W)$','',k)]))
        if i is None: why['address is not a building here']+=1; continue
        if P[i].distance(p)>80: why['address and map position disagree']+=1; continue
        why['matched by address']+=1
    else:
        q=t.query_nearest(p,max_distance=3,all_matches=False)
        if not len(q): why['no address, not on a building']+=1; continue
        i=ids[int(q[0])]; why['matched by position']+=1
    O[i].append((n.replace('|','/').replace(';',','),c or 'unknown'))
O={i:list(dict.fromkeys(v)) for i,v in O.items() if B[i]['in']}; json.dump(O,open('trials/overture/places.json','w',encoding='utf8'),ensure_ascii=False)
if __name__=='__main__':
    print(why.most_common()); print('buildings with Overture',len(O),'listings',sum(map(len,O.values()))); had={i for i in C if C[i]['biz'] or C[i]['lic'] or C[i]['place']}; print('already had any listing',len(had),'both',len(had&set(O)),'only Overture',len(set(O)-had),'only ours',len(had-set(O)))
    for lab,S in(('house-sized',[i for i in C if C[i]['small']]),('bigger',[i for i in C if not C[i]['small']])): print(lab,len(S),'with Overture',sum(i in O for i in S),'new',sum(i in O and i not in had for i in S))
    for u in('house','apartment','mixed','business','institution'): S=[i for i in C if K[i]['use']==u and not C[i]['small']]; print(u,len(S),'ours',sum(i in had for i in S),'Overture',sum(i in O for i in S))
    b=lambda n:re.sub('[^a-z0-9]','',n.lower())[:9]; h=tot=0
    for i in set(O)&set(C):
        o=[b(n) for n,_ in O[i]]
        for z in C[i]['biz'].split('; '):
            if z and not z.startswith('unnamed'): tot+=1; h+=b(z) in o
    print('our mapped names also found in Overture',h,'of',tot); random.seed(2); [print('  ',B[i]['addr'][:30],K[i]['use'],'| ours:',C[i]['biz'][:90],'| overture:',O[i][:5]) for i in random.sample([i for i in O if not C[i]['small']],9)]
    print('most listings',[(B[i]['addr'][:24],len(v)) for i,v in sorted(O.items(),key=lambda z:-len(z[1]))[:10]])
