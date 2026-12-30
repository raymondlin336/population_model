"""Join the AI answers, grade them by ai/Rules.md and ai/Setup-0.0.2.md, save ai/estimates.csv, ai/results.json."""
import os,json,csv,sys,glob,collections,statistics as st,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import labels
T=Transformer.from_crs(4326,32617,always_xy=True).transform; J=lambda f:json.load(open(f,encoding='utf8')); src=sys.argv[1] if len(sys.argv)>1 else 'ai/answers'
B={b['id']:b for b in J('data/buildings.json')}; K={r['id']:r for r in J('baseline/known.json')}; clue={c['id']:c for c in J('ai/clues.json')}
WHY=dict(D='Detached house size on a residential address',S='Looks like a semi-detached house or one of a pair',R='Looks like one house in a row',X='Looks like a house split into several homes',W='Looks like a small walk-up apartment building',T='Shop-like building on a main street',B='Too small, or has no address, so probably a garage or outbuilding',N='Looks like a newer or oversized house',U='Unusual or unclear building')
MIX=dict(H=[100,0,0,0,0],A=[100,0,0,0,0],M=[60,40,0,0,0],S=[0,100,0,0,0],O=[0,0,100,0,0],I=[0,0,0,100,0],G=[0,0,0,0,100]); CF=dict(h='high',m='medium',l='low')
A={};bad=[]
for f in sorted(glob.glob(src+'/*.csv')):
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):
        i=int(r['id']); n=lambda k:float(r[k])
        try:
            a={'homes':n('homes'),'lo':n('homes_low'),'hi':n('homes_high'),'people':n('residents'),'jobs':n('jobs')}
            if 'use' in r: a.update(s=MIX[r['use'].strip()],conf=CF[r['confidence'].strip()],why=WHY[r['reason'].strip()],sheet='small')
            else: a.update(s=[n(k) for k in('homes_pct','shops_pct','office_pct','institution_pct','other_pct')],conf=r['confidence'].strip(),why=r['why'].strip(),sheet='full',occ=n('occupied_pct'))
            assert abs(sum(a['s'])-100)<.6 and a['lo']<=a['homes']<=a['hi'] and a['conf'] in CF.values() and i not in A
            A[i]=a
        except Exception as e: bad.append((f[-10:],i,repr(e)[:50],list(r.values())[:12]))
miss=[i for i in clue if i not in A]; print('answers',len(A),'missing',len(miss),miss[:10],'bad rows',len(bad),bad[:8]); assert set(A)<=set(clue)
ADDR={p['id']:len(p['addr']) for p in J('data/pieces.json')}
for i,a in A.items():
    q=(a['s'],a['homes'],ADDR[i],B[i]['h'],B[i]['floor']); a['use']=labels.use(*q,a['jobs']); a['use001']=labels.use(*q); a['wlo'],a['whi']=labels.wider(a['homes'],a['lo'],a['hi'])
    a['rec'],a['renamed']=labels.record(K[i],clue[i],ADDR[i],B[i]['h'])
KG=labels.group
R={'setup':'0.0.2','n':len(A),'missing':len(miss),'totals':{k:round(sum(a[k] for a in A.values())) for k in('homes','people','jobs')}}
# 1 main use
pairs=lambda r,u:[(i,KG(r(i)),KG(A[i][u])) for i in A if K[i]['use']]; P=pairs(lambda i:A[i]['rec'],'use'); G=('house','apartment','business or mixed','institution'); ok=lambda v:sum(x==y for _,x,y in v)/len(v) if v else None
def useres(P): return {'n':len(P),'right':ok(P),'balanced':st.mean(ok([p for p in P if p[1]==g]) for g in G),'each':{g:[sum(x==g==y for _,x,y in P),sum(x==g for _,x,_ in P)] for g in G}}
R['use']=useres(P); R['use, 0.0.1']=useres(pairs(lambda i:K[i]['use'],'use001')); R['use, records not renamed']=useres(pairs(lambda i:K[i]['use'],'use')); R['records renamed']=collections.Counter(a['renamed'] for a in A.values() if a['renamed']); R['workplaces renamed']=sum(a['use']=='industry' for a in A.values()); R['use, not house-sized']=useres([p for p in P if A[p[0]]['sheet']=='full']); R['confused']=collections.Counter(f'{x} called {y}' for _,x,y in P if x!=y).most_common(9)
R['confidence']={c:[sum(x==y for i,x,y in P if A[i]['conf']==c),sum(A[i]['conf']==c for i,_,_ in P)] for c in('high','medium','low')}; R['confidence, not house-sized']={c:[sum(x==y for i,x,y in P if A[i]['conf']==c and A[i]['sheet']=='full'),sum(A[i]['conf']==c and A[i]['sheet']=='full' for i,_,_ in P)] for c in('high','medium','low')}
# 2 counted homes
H=[i for i in A if K[i]['homes'] and K[i]['homes_source']!='house type on permit' and not K[i]['shape_outdated']]; size=lambda i:B[i]['floor']/90; old=lambda i:round(size(i)) if B[i]['h']>=13 else 1 # old: until 0.0.1, one home in anything under 13 m, which was unfair to the formula
def hr(f,H=H): m=[abs(f(i)-K[i]['homes'])/K[i]['homes'] for i in H]; return {'n':len(H),'median miss':st.median(m),'within 25%':sum(x<=.25 for x in m),'too low':sum(f(i)<K[i]['homes'] for i in H),'est total':round(sum(f(i) for i in H)),'real total':sum(K[i]['homes'] for i in H)}
M={'AI':lambda i:A[i]['homes'],'floor area / 90':size,'floor area / 90, one home under 13 m':old}; R['counted homes']={k:hr(f) for k,f in M.items()}; R['range holds']=[sum(A[i]['wlo']<=K[i]['homes']<=A[i]['whi'] for i in H),len(H)]; R["range holds, AI's own"]=[sum(A[i]['lo']<=K[i]['homes']<=A[i]['hi'] for i in H),len(H)]
F=[i for i in H if B[i]['floor']/K[i]['homes']<labels.CROWDED]; R['doubtful counts']={'n':len(F),'homes on record':sum(K[i]['homes'] for i in F),'list':[(B[i]['addr'][:30],round(A[i]['homes']),K[i]['homes'],round(B[i]['floor']/K[i]['homes'])) for i in F],'without them':{k:hr(f,[i for i in H if i not in F]) for k,f in M.items()}}
# 3 census areas almost wholly covered
DA=[(f['properties'],transform(T,shape(f['geometry'])).buffer(0)) for f in J('data/raw/da.json')['features']]; w=collections.defaultdict(lambda:[0,0]); da={}
for b in B.values():
    d=next((d['DAUID'] for d,g in DA if g.contains(Point(b['xy']))),None); da[b['id']]=d; w[d][0]+=b['floor']; w[d][1]+=b['floor']*(b['id'] in A)
S=[d for d,_ in DA if w[d['DAUID']][0] and w[d['DAUID']][1]>=.98*w[d['DAUID']][0]]
def ar(q,f): 
    e=collections.defaultdict(float); [e.__setitem__(da[i],e[da[i]]+f(i)) for i in A]; v=[(e[d['DAUID']],d[q]) for d in S]; return {'miss share':sum(abs(x-y) for x,y in v)/sum(y for _,y in v),'est total':round(sum(x for x,_ in v)),'real total':sum(y for _,y in v),'total off':sum(x for x,_ in v)/sum(y for _,y in v)-1}
R['areas']={'n':len(S),'homes':{k:ar('homes',f) for k,f in M.items()},'people':{'AI':ar('people',lambda i:A[i]['people'])}}
# 4 jobs in the City plan area named in area.json, City survey 2025
ZJ=json.load(open('area.json',encoding='utf8'))['jobs']
pl=J('data/raw/area/plan.json'); q=pl[0]['geometry']; nb=transform(T,shape(json.loads(q) if isinstance(q,str) else q)).buffer(0); NB=[i for i,b in B.items() if nb.contains(Point(b['xy']))]; IN=[i for i in NB if i in A]
sp=collections.Counter()
for i in IN:
    v=A[i]['s'][1:4]; t=sum(v)
    for k,x in zip(('shops','office','institution'),v): sp[k]+=A[i]['jobs']*(x/t if t else 0)
    if not t: sp['none']+=A[i]['jobs']
R['jobs']={'est':round(sum(A[i]['jobs'] for i in IN)),'city':ZJ['total'],'year':2025,'floor covered':sum(B[i]['floor'] for i in IN)/sum(B[i]['floor'] for i in NB),'split':dict(sp),'city split':{k:ZJ[k] for k in('office','shops','institution')}}
# rough check: 2011 neighbourhood counts raised by citywide growth (ai/fetch_jobs.py)
R['jobs']['whole circle']=R['totals']['jobs']; R['jobs rough']=[]
for o in J('data/raw/area/jobs2011.json'):
    q=transform(T,shape(o['geometry'])).buffer(0); I=[i for i in A if q.contains(Point(B[i]['xy']))]
    R['jobs rough'].append({'name':o['name'],'inside':o['inside'],'est':round(sum(A[i]['jobs'] for i in I)),'2011':round(o['jobs2011']),'scaled':round(o['jobs2011']*o['growth']),'in plan area':round(sum(A[i]['jobs'] for i in I if i in set(IN)))})
# unfinished: homes planned but nobody there; checked against closed new-building permits and registries, which only list buildings in use
U=[i for i in A if A[i].get('occ')==0 and A[i]['homes']>=5 and A[i]['people']==0]; R['unfinished']={'n':len(U),'homes':sum(A[i]['homes'] for i in U),'but on a rental registry':[B[i]['addr'][:30] for i in U if 'rental' in str(K[i]['homes_source'])],'list':[(B[i]['addr'][:28],A[i]['homes']) for i in U]}
R['homes in use']=sum(A[i]['homes']*(A[i]['occ']/100) for i in A if 'occ' in A[i])
R['area ids']=[d['DAUID'] for d in S]
rnd=lambda x:round(x,4) if isinstance(x,float) else {k:rnd(v) for k,v in x.items()} if isinstance(x,dict) else [rnd(v) for v in x] if isinstance(x,(list,tuple)) else x
json.dump(rnd(R),open('ai/results.json','w'),indent=1); json.dump({'A':A,'da':da},open('data/ai.json','w'))
with open('ai/estimates.csv','w',newline='',encoding='utf8') as f:
    c=csv.writer(f); c.writerow('id,address,use,homes_pct,shops_pct,office_pct,institution_pct,other_pct,homes,ai_homes_low,ai_homes_high,shown_low,shown_high,people,jobs,confidence,why'.split(','))
    for i,a in sorted(A.items()): c.writerow([i,B[i]['addr'],a['use'],*a['s'],a['homes'],a['lo'],a['hi'],a['wlo'],a['whi'],a['people'],a['jobs'],a['conf'],a['why']])
print(json.dumps({k:v for k,v in rnd(R).items() if k!='area ids'},indent=1)); print('da fields',list(DA[0][0]))
z=sorted(H,key=lambda i:-abs(A[i]['homes']-K[i]['homes']))[:10]; print('worst homes',[(B[i]['addr'][:26],A[i]['homes'],K[i]['homes'],K[i]['homes_source']) for i in z])
