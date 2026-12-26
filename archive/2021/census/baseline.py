"""Spread census tract totals over land, footprints and floor area; check against small census areas and the rental registry."""
import json,csv,collections,statistics as st
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
T=Transformer.from_crs(4326,32617,always_xy=True).transform
C=transform(T,Point(-79.3985717,43.7067597)).buffer(1500,64)
L=lambda n:[(f['properties'],transform(T,shape(f['geometry'])).buffer(0)) for f in json.load(open(f'data/raw/{n}.json'))['features']]
B=json.load(open('data/buildings.json')); used={b['ct'] for b in B}; CT={a['CTUID']:(a,g) for a,g in L('ct') if a['CTUID'] in used}; DA=L('da')
tot=collections.defaultdict(lambda:[0,0])
for b in B: tot[b['ct']][0]+=b['foot']; tot[b['ct']][1]+=b['floor']
for b in B:
    a=CT[b['ct']][0]; p=Point(b['xy'])
    for k,w in (('foot',b['foot']/tot[b['ct']][0]),('floor',b['floor']/tot[b['ct']][1])): b['homes_'+k]=a['homes']*w; b['people_'+k]=a['people']*w
    b['da']=next((d['DAUID'] for d,g in DA if g.contains(p)),None)
for q in('homes','people'):
    for k in('foot','floor'): assert abs(sum(b[f'{q}_{k}'] for b in B)-sum(a[q] for a,_ in CT.values()))<1
W=('land','foot','floor'); NAME={'land':'Even over land','foot':'By footprint','floor':'By floor area'}
E={d['DAUID']:{(q,k):0 for q in('homes','people') for k in W} for d,_ in DA}
for d,g in DA:
    for a,c in CT.values():
        s=g.intersection(c).area/c.area
        for q in('homes','people'): E[d['DAUID']][q,'land']+=a[q]*s
for b in B:
    for q in('homes','people'):
        for k in('foot','floor'):
            if b['da']: E[b['da']][q,k]+=b[f'{q}_{k}']
S=[d for d,g in DA if g.intersection(C).area>=.5*g.area]; res={'small areas':len(S),'tracts':len(CT),'buildings in circle':sum(b['in'] for b in B)}
def area(S,ai=None):
    o={}
    for q in('homes','people'):
        real=[d[q] for d in S]
        for k in W+(('ai',) if ai else ()):
            e=[(ai[q].get(d['DAUID'],0) if k=='ai' else E[d['DAUID']][q,k]) for d in S]; m=[abs(x-y) for x,y in zip(e,real)]
            o[f'{q}, {NAME.get(k,"AI")}']={'avg miss':round(st.mean(m),1),'avg real':round(st.mean(real),1),'miss share':round(sum(m)/sum(real),3),'est total':round(sum(e)),'real total':round(sum(real))}
    return o
def rent(R,f): 
    r=[abs(f(b)-b['rent'])/b['rent'] for b in R]; return {'n':len(R),'median miss':round(st.median(r),3),'within 25%':sum(x<=.25 for x in r),'too low':sum(f(b)<b['rent'] for b in R)}
res['areas']=area(S); R=[b for b in B if b['in'] and b['rent']]; res['rentals']={NAME[k]:rent(R,lambda b:b['homes_'+k]) for k in('foot','floor')}
# plain look at what goes wrong: one tall and one low building kind
res['homes put in circle buildings with no address']=round(sum(b['homes_floor'] for b in B if b['in'] and not b['addr']))
# head to head with the AI, Davisville demo only
F=json.load(open('data/ai-davisville/final.json')); O=json.load(open('data/ai-davisville/score.json')); G=json.load(open('data/ai-davisville/groups.json')); geo={x['id']:transform(T,shape(x['g'])).buffer(0) for x in json.load(open('data/ai-davisville/geo.json'))}
D=[d for d,_ in DA if d['DAUID'] in O['AI']['by']]; res['head to head areas']=area(D,{'homes':O['AI']['by'],'people':O['pop']}); assert len(D)==10
from shapely.strtree import STRtree
gg=[transform(T,shape(b['g'])).buffer(0) for b in B]; t=STRtree(gg)
for g in G:
    i=t.query(geo[g['id']].representative_point(),predicate='intersects')
    if len(i): b=B[int(i[0])]; b['ai']=b.get('ai',0)+F[str(g['id'])]['homes']; b.setdefault('aireg',0); b['aireg']+=O['ren'].get(str(g['id']),0)
H=[b for b in B if b.get('aireg') and b['rent']]; print('AI rentals',len(O['ren']),'paired',len(H),'registry differs',[(b['addr'][:30],b['rent'],b['aireg']) for b in H if b['rent']!=b['aireg']])
H=[b for b in H if b['rent']==b['aireg']]; res['head to head rentals']={'AI':rent(H,lambda b:b['ai']),**{NAME[k]:rent(H,lambda b:b['homes_'+k]) for k in('foot','floor')}}
json.dump(res,open('census/results.json','w'),indent=1)
with open('census/estimates.csv','w',newline='',encoding='utf8') as f:
    w=csv.writer(f); w.writerow('id,address,census_tract,small_area,height_m,floor_area_m2,homes,people,homes_by_footprint,people_by_footprint,registry_homes'.split(','))
    for b in B:
        if b['in']: w.writerow([b['id'],b['addr'],b['ct'],b['da'],b['h'],round(b['floor']),round(b['homes_floor'],1),round(b['people_floor'],1),round(b['homes_foot'],1),round(b['people_foot'],1),b['rent'] or ''])
print(json.dumps(res,indent=1)); I=[b for b in B if b['in']]; print('circle homes',sum(b['homes_floor'] for b in I),'people',sum(b['people_floor'] for b in I)); print('no DA',sum(b['da'] is None for b in B))
for b in sorted(I,key=lambda b:-b['homes_floor'])[:14]: print(b['addr'][:44],b['h'],round(b['homes_floor']),'real',b['rent'])
hs=[b['homes_floor'] for b in I if b['floor']<350 and b['h']<12]; print('small house-like',len(hs),'median homes',st.median(hs))
print('1900 Yonge etc',[(b['addr'][:40],round(b['homes_floor']),round(b['people_floor'])) for b in B if any(z in b['addr'] for z in('1900 Yonge','1881 Yonge','1867 Yonge','2300 Yonge','150 Eglinton Ave E','90 Eglinton Ave E'))])
