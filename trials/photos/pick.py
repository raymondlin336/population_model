"""Pick the best Mapillary photo for each building with a recorded use (not house-sized) and list it in trials/photos/pick.json."""
import json,math,time,collections
from shapely.geometry import shape,Point,LineString
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer
T=Transformer.from_crs(4326,32617,always_xy=True).transform; D=json.load(open('data/raw/clues/photos.json')); B=json.load(open('data/buildings.json')); K={r['id']:r for r in json.load(open('baseline/known.json'))}; new={p['id']:p['newer'] for p in json.load(open('data/pieces.json'))}
P=[transform(T,shape(b['g'])).buffer(0) for b in B]; tr=STRtree(P); by=collections.defaultdict(list)
for x in D:
    g=x.get('computed_geometry') or x.get('geometry'); a=x.get('computed_compass_angle',x.get('compass_angle'))
    if not g or a is None and not x.get('is_pano'): continue
    q=Point(T(*g['coordinates'])); y=time.gmtime(x['captured_at']/1000).tm_year
    for i in tr.query(q,predicate='dwithin',distance=40):
        i=int(i); b=B[i]
        if not b['in'] or not K[b['id']]['use'] or b['floor']<=450 or new[b['id']] and y<2024: continue
        n=P[i].boundary.interpolate(P[i].boundary.project(q)); d=q.distance(n)
        if d<4: continue
        o=None if a is None else (math.degrees(math.atan2(n.x-q.x,n.y-q.y))-a+180)%360-180
        if not x.get('is_pano') and abs(o)>35: continue
        if x.get('is_pano') and o is None: continue
        by[i].append((abs(o)*(0 if x.get('is_pano') else 1)/35+abs(d-18)/22+(2026-y)*.12,x['id'],y,round(d),round(o),bool(x.get('is_pano')),(x.get('creator') or {}).get('username',''),q,n))
R=[]
for i,v in by.items():
    for s,k,y,d,o,p,c,q,n in sorted(v,key=lambda z:z[0])[:25]:
        l=LineString([q,n])
        if not any(int(j)!=i and P[int(j)].intersection(l).length>.5 for j in tr.query(l)): R.append(dict(id=B[i]['id'],photo=k,year=y,dist=d,off=o,pano=p,by=c)); break
json.dump(R,open('trials/photos/pick.json','w')); print('buildings',len(R),'different photos',len({r['photo'] for r in R}),'360',sum(r['pano'] for r in R),'years',sorted(collections.Counter(r['year'] for r in R).items())); print('uses',collections.Counter(K[r['id']]['use'] for r in R)); print('off-centre over 20 deg',sum(abs(r['off'])>20 for r in R if not r['pano']))
