"""Write demo/data.js from the baseline, the AI estimates and the city shapes. Coordinates are metres from the centre in area.json. Run from the area's folder; outside the main folder it also copies the page there."""
import json,os,shutil,collections,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import shape,Point,LineString,Polygon
from shapely.ops import transform
from pyproj import Transformer
T=Transformer.from_crs(4326,32617,always_xy=True).transform; J=lambda f:json.load(open(f,encoding='utf8')); Z=J('area.json'); RR=Z['radius']; s0=transform(T,Point(*Z['centre'])); X,Y=s0.x,s0.y
r1=lambda v:round(v,1); ring=lambda r:[r1(v) for x,y in list(r.coords)[:-1] for v in (x-X,y-Y)]; line=lambda l:[r1(v) for x,y in l.coords for v in (x-X,y-Y)]; it=lambda v:int(v) if float(v).is_integer() else v
B={b['id']:b for b in J('data/buildings.json')}; P={p['id']:p for p in J('data/pieces.json')}; K={k['id']:k for k in J('baseline/known.json')}; Q=J('data/ai.json'); C={c['id']:c for c in J('ai/clues.json')}; R=J('ai/results.json')
disc=s0.buffer(RR,64); DA=[(f['properties'],transform(T,shape(f['geometry'])).buffer(0)) for f in J('data/raw/da.json')['features']]; DA=[(d,g) for d,g in DA if g.intersection(disc).area>=.5*g.area]; ix={d['DAUID']:i for i,(d,_) in enumerate(DA)}; full=set(R['area ids'])
g=[];b=[];ctx=[];tot=collections.defaultdict(lambda:[0,0])
for i,x in B.items():
    if x['in']:
        a=Q['A'][str(i)]; k=K[i];
        if a['renamed']=='townhouse': # the permits were compared with "apartment"; now that the record is a house, those that agreed differ and the other way round
            k=dict(k); f,o=[[z for z in k[q].split('; ') if z] for q in('sources_for','sources_against')]; p='building permits'; f,o=[z for z in f if z!=p]+[p]*(p in o),[z for z in o if z!=p]+[p]*(p in f); k['sources_for'],k['sources_against']='; '.join(f),'; '.join(o)
        c=C[i]; d=Q['da'].get(str(i)); tot[d][0]+=a['homes']; tot[d][1]+=a['people']; n=len(g)
        v={'i':i,'a':'; '.join(x['addr'].split('; ')[:4]),'near':c['near'],'u':a['use'],'s':a['s'],'n':it(a['homes']),'lo':it(a['wlo']),'hi':it(a['whi']),'r':it(a['people']),'j':it(a['jobs']),'c':a['conf'][0],'uf':1 if a.get('occ')==0 and a['homes']>=5 and a['people']==0 else None,'w':a['why'],'std':1 if a['sheet']=='small' else None,'m':round(x['floor']),'h':x['h'],'biz':'; '.join(z for z in c['biz'].split('; ') if z and not z.startswith('unnamed'))[:260],'lic':c['lic'][:200],'d':ix.get(d),
           'ku':a['rec'],'rn':a['renamed'],'dc':1 if k['homes'] and k['homes_source']!='house type on permit' and not k['shape_outdated'] and x['floor']/k['homes']<45 else None,'us':k['use_source'],'uy':k['use_year'],'kh':k['homes'],'hs':k['homes_source'],'hy':k['homes_year'],'ck':k['checked'] or None,'sf':k['sources_for'] or None,'sx':k['sources_against'] or None,'pc':k['part_count'] or None,'kc':[[int(n),s] for n,s in(q.split(' ',1) for q in k['all_counts'].split('; '))] if len({q.split(' ')[0] for q in k['all_counts'].split('; ')})>1 else None,'old':k['shape_outdated'] or None}
        g.append({q:z for q,z in v.items() if z not in('',None)})
        for h,s in P[i]['shape']:
            p=shape(s); e={'g':n,'h':max(3,h),'p':ring(p.exterior)}; q=[ring(z) for z in p.interiors if z.length>12]
            if q: e['q']=q
            b.append(e)
    elif Point(x['xy']).distance(s0)<RR+300:
        for h,s in P[i]['shape']:
            p=shape(s)
            if p.area>45: ctx.append([max(3,h)]+ring(p.simplify(.8).exterior))
W={'primary':14,'secondary':12,'tertiary':10,'residential':8,'unclassified':8,'service':3.5,'living_street':6,'pedestrian':3}; big=s0.buffer(RR+400)
roads=[];green=[];rail=[]
for e in J('data/raw/clues/roads.json'):
    t=e.get('tags',{}); l=e.get('geometry',[])
    if e['type']!='way' or len(l)<2: continue
    l=transform(T,LineString([(q['lon'],q['lat']) for q in l])).simplify(.5)
    if t.get('leisure') in('park','garden') or t.get('landuse') in('cemetery','recreation_ground','grass'):
        if len(l.coords)>3:
            z=Polygon(l).buffer(0).intersection(big); green+=[ring(q.simplify(1).exterior) for q in getattr(z,'geoms',[z]) if q.geom_type=='Polygon' and q.area>200]
    elif t.get('railway')=='subway': rail.append([1 if 'Line 1' in t.get('name','') else 2 if 'Line 2' in t.get('name','') else 0]+line(l))
    elif t.get('highway') in W and l.intersects(big): roads.append([W[t['highway']],t.get('name','') if W[t['highway']]>=8 else '']+line(l))
areas=[]
for d,p in DA:
    c=p.representative_point(); q=max(getattr(p,'geoms',[p]),key=lambda z:z.area); areas.append({'p':ring(q.simplify(1).exterior),'homes':it(d['homes']),'pop':it(d['people']),'ai':round(tot[d['DAUID']][0]),'aip':round(tot[d['DAUID']][1]),'cx':r1(c.x-X),'cy':r1(c.y-Y),'f':int(d['DAUID'] in full)})
R.pop('area ids'); R['unfinished'].pop('list'); R['doubtful counts'].pop('list'); f='demo/data.js'; os.makedirs('demo',exist_ok=True)
home=os.path.dirname(os.path.abspath(__file__))
if not os.path.samefile(home,'demo'):
    [shutil.copy(home+'/'+q,'demo') for q in('three.min.js','OrbitControls.js')]; open('demo/index.html','w',encoding='utf8').write(open(home+'/index.html',encoding='utf8').read().replace('Yonge and Eglinton',Z['name']).replace('every building?</title>','every building? '+Z['name']+'</title>'))
open(f,'w',encoding='utf8').write('// Built by demo/export.py\nwindow.LN='+json.dumps({'g':g,'b':b,'ctx':ctx,'roads':roads,'green':green,'rail':rail,'areas':areas,'R':R,'Z':{'name':Z['name'],'km':RR/1000,**Z['demo']}},separators=(',',':'),ensure_ascii=False)+';\n'); print(len(g),'buildings',len(b),'pieces',len(ctx),'context',len(roads),'roads',len(rail),'rail',os.path.getsize(f)//1000,'KB'); print(sorted({r[1] for r in roads if r[0]>=12}))
