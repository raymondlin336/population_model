"""Write demo/data.js from the baseline, the AI estimates and the city shapes. Coordinates are metres from Eglinton station."""
import json,os,collections,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import shape,Point,LineString,Polygon
from shapely.ops import transform
from pyproj import Transformer
T=Transformer.from_crs(4326,32617,always_xy=True).transform; J=lambda f:json.load(open(f,encoding='utf8')); s0=transform(T,Point(-79.3985717,43.7067597)); X,Y=s0.x,s0.y
r1=lambda v:round(v,1); ring=lambda r:[r1(v) for x,y in list(r.coords)[:-1] for v in (x-X,y-Y)]; line=lambda l:[r1(v) for x,y in l.coords for v in (x-X,y-Y)]; it=lambda v:int(v) if float(v).is_integer() else v
B={b['id']:b for b in J('data/buildings.json')}; P={p['id']:p for p in J('data/pieces.json')}; K={k['id']:k for k in J('baseline/known.json')}; Q=J('data/ai.json'); C={c['id']:c for c in J('ai/clues.json')}; R=J('ai/results.json')
disc=s0.buffer(1500,64); DA=[(f['properties'],transform(T,shape(f['geometry'])).buffer(0)) for f in J('data/raw/da.json')['features']]; DA=[(d,g) for d,g in DA if g.intersection(disc).area>=.5*g.area]; ix={d['DAUID']:i for i,(d,_) in enumerate(DA)}; full=set(R['area ids'])
g=[];b=[];ctx=[];tot=collections.defaultdict(lambda:[0,0])
for i,x in B.items():
    if x['in']:
        a=Q['A'][str(i)]; k=K[i]; c=C[i]; d=Q['da'].get(str(i)); tot[d][0]+=a['homes']; tot[d][1]+=a['people']; n=len(g)
        v={'i':i,'a':'; '.join(x['addr'].split('; ')[:4]),'near':c['near'],'u':a['use'],'s':a['s'],'n':it(a['homes']),'lo':it(a['lo']),'hi':it(a['hi']),'r':it(a['people']),'j':it(a['jobs']),'c':a['conf'][0],'w':a['why'],'m':round(x['floor']),'h':x['h'],'biz':'; '.join(z for z in c['biz'].split('; ') if z and not z.startswith('unnamed'))[:260],'lic':c['lic'][:200],'d':ix.get(d),
           'ku':k['use'],'us':k['use_source'],'uy':k['use_year'],'kh':k['homes'],'hs':k['homes_source'],'hy':k['homes_year'],'pt':k['permit_types'],'old':k['shape_outdated'] or None}
        g.append({q:z for q,z in v.items() if z not in('',None)})
        for h,s in P[i]['shape']:
            p=shape(s); e={'g':n,'h':max(3,h),'p':ring(p.exterior)}; q=[ring(z) for z in p.interiors if z.length>12]
            if q: e['q']=q
            b.append(e)
    elif Point(x['xy']).distance(s0)<1800:
        for h,s in P[i]['shape']:
            p=shape(s)
            if p.area>45: ctx.append([max(3,h)]+ring(p.simplify(.8).exterior))
W={'primary':14,'secondary':12,'tertiary':10,'residential':8,'unclassified':8,'service':3.5,'living_street':6,'pedestrian':3}; big=s0.buffer(1900)
roads=[];green=[];rail=[]
for e in J('data/raw/clues/roads.json'):
    t=e.get('tags',{}); l=e.get('geometry',[])
    if e['type']!='way' or len(l)<2: continue
    l=transform(T,LineString([(q['lon'],q['lat']) for q in l])).simplify(.5)
    if t.get('leisure') in('park','garden') or t.get('landuse') in('cemetery','recreation_ground','grass'):
        if len(l.coords)>3:
            z=Polygon(l).buffer(0).intersection(big); green+=[ring(q.simplify(1).exterior) for q in getattr(z,'geoms',[z]) if q.geom_type=='Polygon' and q.area>200]
    elif t.get('railway')=='subway': rail.append([1 if 'Line 1' in t.get('name','') else 0]+line(l))
    elif t.get('highway') in W and l.intersects(big): roads.append([W[t['highway']],t.get('name','') if W[t['highway']]>=8 else '']+line(l))
areas=[]
for d,p in DA:
    c=p.representative_point(); q=max(getattr(p,'geoms',[p]),key=lambda z:z.area); areas.append({'p':ring(q.simplify(1).exterior),'homes':it(d['homes']),'pop':it(d['people']),'ai':round(tot[d['DAUID']][0]),'aip':round(tot[d['DAUID']][1]),'cx':r1(c.x-X),'cy':r1(c.y-Y),'f':int(d['DAUID'] in full)})
R.pop('area ids'); f='demo/data.js'
open(f,'w',encoding='utf8').write('// Built by demo/export.py\nwindow.LN='+json.dumps({'g':g,'b':b,'ctx':ctx,'roads':roads,'green':green,'rail':rail,'areas':areas,'R':R},separators=(',',':'),ensure_ascii=False)+';\n'); print(len(g),'buildings',len(b),'pieces',len(ctx),'context',len(roads),'roads',len(rail),'rail',os.path.getsize(f)//1000,'KB'); print(sorted({r[1] for r in roads if r[0]>=12}))
