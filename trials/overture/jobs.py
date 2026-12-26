"""Jobs in the Yonge-Eglinton plan area against the City's 2025 survey, with and without Overture."""
import json,csv,glob,collections,sys
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
T=Transformer.from_crs(4326,32617,always_xy=True).transform; J=lambda f:json.load(open(f,encoding='utf8')); B={b['id']:b for b in J('data/buildings.json')}; M={int(k):v for k,v in J('data/ai.json')['A'].items()}
q=J('data/raw/area/plan.json')[0]['geometry']; g=transform(T,shape(json.loads(q) if isinstance(q,str) else q)).buffer(0); IN=[i for i in M if g.contains(Point(B[i]['xy']))]; CITY={'office':20530,'shops':8220,'institution':3080}; out={}
def load(d):
    A={}
    for f in glob.glob(d+'/part*.csv'):
        for r in csv.DictReader(open(f,encoding='utf-8-sig')): A[int(r['id'])]={'jobs':float(r['jobs']),'s':[float(r[k]) for k in('homes_pct','shops_pct','office_pct','institution_pct','other_pct')]}
    return A
W,O=load('trials/overture/with'),load('trials/overture/without')
for n,A in(('main run',{}),('without',O),('with',W)):
    c=collections.Counter()
    for i in IN:
        a=A.get(i,M[i]); v=a['s'][1:4]; t=sum(v); c['total']+=a['jobs']
        for k,x in zip(('shops','office','institution'),v): c[k]+=a['jobs']*x/t if t else 0
        if not t: c['homes only']+=a['jobs']
    out[n]={k:round(v) for k,v in c.items()}; print(n,out[n],'total off',f"{c['total']/31950-1:+.1%}",{k:f'{c[k]/v-1:+.0%}' for k,v in CITY.items()})
print('buildings with listings in the area',sum(i in W for i in IN)); d=sorted((i for i in IN if i in W),key=lambda i:-abs(W[i]['jobs']-O[i]['jobs']))[:14]; [print('  ',B[i]['addr'][:36],'jobs without',O[i]['jobs'],'with',W[i]['jobs'],'office',O[i]['s'][2],W[i]['s'][2],'shops',O[i]['s'][1],W[i]['s'][1]) for i in d]
json.dump(out,open('trials/overture/jobs.json','w'),indent=1)
