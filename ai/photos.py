"""List Mapillary photos in the circle (no pictures downloaded) -> data/raw/clues/photos.json, and count buildings with a usable view.
The token is read from access_token.txt and sent only to Mapillary, in a header."""
import urllib.request,urllib.parse,urllib.error,json,collections,time,math,concurrent.futures as cf,statistics as st
from shapely.geometry import shape,Point,LineString
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer
t=open('access_token.txt',encoding='utf-8-sig').read().strip(); T=Transformer.from_crs(4326,32617,always_xy=True).transform; I=Transformer.from_crs(32617,4326,always_xy=True).transform; c=Point(T(-79.3985717,43.7067597))
def get(b,depth=0):
    u='https://graph.mapillary.com/images?'+urllib.parse.urlencode({'fields':'id,captured_at,compass_angle,computed_compass_angle,geometry,computed_geometry,is_pano,creator','bbox':','.join(f'{v:.6f}' for v in b),'limit':2000})
    for k in range(3):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'Authorization':'OAuth '+t,'User-Agent':'research-script'}),timeout=25))['data']; break
        except urllib.error.HTTPError as e:
            if e.code in(400,401,403): return [('error',e.code,e.read()[:200].decode().replace(t,'***'))]
            d=None
        except Exception: d=None
    if d is None: return [('failed',b)]
    if len(d)>=2000 and depth<3:
        x=(b[0]+b[2])/2; y=(b[1]+b[3])/2; return sum((get(q,depth+1) for q in((b[0],b[1],x,y),(x,b[1],b[2],y),(b[0],y,x,b[3]),(x,y,b[2],b[3]))),[])
    return d
if __name__=='__main__':
    p=get((-79.3990,43.7060,-79.3970,43.7075)); print('test',len(p),p[:1] if p and isinstance(p[0],tuple) else 'ok',flush=True)
    if p and isinstance(p[0],tuple) and p[0][0]=='error': raise SystemExit
    S=250; cells=[(c.x+i*S,c.y+j*S) for i in range(-7,7) for j in range(-7,7) if Point(c.x+(i+.5)*S,c.y+(j+.5)*S).distance(c)<1700]
    with cf.ThreadPoolExecutor(8) as e: R=list(e.map(lambda q:get((*I(*q),*I(q[0]+S,q[1]+S))),cells))
    bad=[x for r in R for x in r if isinstance(x,tuple)]; D={x['id']:x for r in R for x in r if isinstance(x,dict)}; json.dump(list(D.values()),open('data/raw/clues/photos.json','w')); print('cells',len(cells),'failed',len(bad),bad[:2],'photos',len(D))
    print('years',sorted(collections.Counter(time.gmtime(x['captured_at']/1000).tm_year for x in D.values()).items())); print('360 photos',sum(bool(x.get('is_pano')) for x in D.values()))
    B=json.load(open('data/buildings.json')); K={r['id']:r for r in json.load(open('baseline/known.json'))}; P=[transform(T,shape(b['g'])).buffer(0) for b in B]; tr=STRtree(P); seen=collections.defaultdict(list)
    for x in D.values():
        y=time.gmtime(x['captured_at']/1000).tm_year; g=x.get('computed_geometry') or x.get('geometry')
        if y<2021 or not g: continue
        q=Point(T(*g['coordinates'])); a=x.get('computed_compass_angle',x.get('compass_angle'))
        for i in tr.query(q,predicate='dwithin',distance=40):
            i=int(i); n=P[i].boundary.interpolate(P[i].boundary.project(q)); d=q.distance(n)
            if d<4: continue
            if not x.get('is_pano'):
                if a is None: continue
                w=math.degrees(math.atan2(n.x-q.x,n.y-q.y))
                if abs((w-a+180)%360-180)>35: continue
            seen[i].append((y,d,x['id'],q))
    ok={}
    for i,v in seen.items(): # nearest recent photos with nothing in the way
        for y,d,k,q in sorted(v,key=lambda z:(-z[0],z[1]))[:12]:
            n=P[i].boundary.interpolate(P[i].boundary.project(q)); l=LineString([q,n])
            if not any(int(j)!=i and P[int(j)].intersection(l).length>.5 for j in tr.query(l)): ok[B[i]['id']]=(y,round(d),k); break
    inn=[b for b in B if b['in']]; f=lambda n,S:print(n,len(S),'with a clear recent photo',sum(b['id'] in ok for b in S),f"{sum(b['id'] in ok for b in S)/len(S):.0%}")
    f('all',inn); f('large, over 1500 m2',[b for b in inn if b['floor']>1500]); f('main-street or not house-sized',[b for b in inn if b['floor']>450]); f('homes we can grade',[b for b in inn if K[b['id']]['homes'] and K[b['id']]['homes_source']!='house type on permit' and not K[b['id']]['shape_outdated']])
    print('year of best photo',sorted(collections.Counter(v[0] for v in ok.values()).items())); json.dump(ok,open('data/raw/clues/photo_for.json','w'))
