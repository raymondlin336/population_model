"""Whole buildings (cleaned, joined) in every census tract that touches the circle, with rental registry counts attached."""
import json,re,sqlite3,struct,collections,glob,warnings; warnings.filterwarnings('ignore')
from shapely import wkb
from shapely.geometry import shape,Point,mapping
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree
from pyproj import Transformer
tr=lambda a,b:Transformer.from_crs(a,b,always_xy=True).transform
T,M,INV=tr(4326,32617),tr(3857,32617),tr(32617,4326)
Z=json.load(open('area.json',encoding='utf8')); C=transform(T,Point(*Z['centre'])); R=Z['radius']; circle=C.buffer(R,64)
def areas(n):
    o=[]
    for f in json.load(open(f'data/raw/{n}.json'))['features']:
        g=transform(T,shape(f['geometry'])).buffer(0)
        if g.intersection(circle).area>1: o.append((f['properties'],g))
    return o
ct=areas('ct'); zone=unary_union([g for _,g in ct]).buffer(1); x0,y0,x1,y1=transform(INV,zone).bounds
# city building shapes
import pickle
P=[];H=[];X=[];Y=[]
for g,av,mx,ed,sr in pickle.load(open('data/raw/shapes26.pkl','rb')):
    if g.area>45 and zone.contains(g.representative_point()): P.append(g); H.append(av); X.append(mx); Y.append(0 if sr=='Lidar-Derived' else 1)
print('shapes',len(P)); t=STRtree(P)
# property lots
db=sqlite3.connect('file:data/raw/pb.gpkg?mode=ro',uri=True); tab,col=db.execute('select table_name,column_name from gpkg_geometry_columns').fetchone(); L=[]
for (b,) in db.execute(f'select "{col}" from "{tab}"'):
    if not b: continue
    n={0:0,1:32,2:48,3:48,4:64}[(b[3]>>1)&7]
    if n:
        a=struct.unpack('<4d' if b[3]&1 else '>4d',b[8:40])
        if a[1]<x0 or a[0]>x1 or a[3]<y0 or a[2]>y1: continue
    L.append(transform(T,wkb.loads(b[8+n:])).buffer(0))
lt=STRtree(L); print('lots',len(L)); lot=[]; nl=[]
for p in P:
    o=max(((L[int(i)].intersection(p).area,int(i)) for i in lt.query(p,predicate='intersects')),default=(0,None)); lot.append(o[1] if o[0]>.3*p.area else None); nl.append(sum(L[int(i)].intersection(p).area>max(15,.05*p.area) for i in lt.query(p,predicate='intersects')))
# count each patch of ground once, at its tallest outline
cut={}
for i in sorted(range(len(P)),key=lambda i:(-H[i],-P[i].area)):
    hit=[P[int(j)] for j in t.query(P[i],predicate='intersects') if int(j) in cut]; cut[i]=P[i].difference(unary_union(hit)) if hit else P[i]
par=list(range(len(P)))
def f(i):
    while par[i]!=i: i=par[i]
    return i
for i,p in enumerate(P):
    for j in map(int,t.query(p.buffer(.5),predicate='intersects')):
        if j>i and ((lot[i] is not None and lot[i]==lot[j]) or p.intersection(P[j]).area>.5*min(p.area,P[j].area)): par[f(j)]=f(i)
grp=collections.defaultdict(list)
for i in range(len(P)): grp[f(i)].append(i)
B=[]
for m in grp.values():
    k=[i for i in m if cut[i].area>=15] or [max(m,key=lambda i:cut[i].area)]; big=max(k,key=lambda i:cut[i].area*H[i]); u=unary_union([P[i] for i in m])
    B.append({'g':u,'pt':P[big].representative_point(),'foot':sum(cut[i].area for i in k),'floor':sum(cut[i].area*max(1,round(H[i]/3)) for i in k),'h':max(H[i] for i in k),'addr':[],'rent':{},'place':set(),'newer':sum(cut[i].area*H[i]*Y[i] for i in k)>.5*sum(cut[i].area*H[i] for i in k),'lots':max(nl[i] for i in m),'pieces':[(cut[i],H[i],X[i]) for i in sorted(k,key=lambda i:-cut[i].area*H[i])],'touch':{f(int(j)) for i in m for j in t.query(P[i].buffer(.5),predicate='intersects')}-{f(m[0])}})
owner={i:n for n,m in enumerate(grp.values()) for i in m}
print('buildings',len(B),'ground check',round(unary_union(P).area),round(sum(b['foot'] for b in B)))
# addresses and rental registry
TY=dict(STREET='ST',AVENUE='AVE',AV='AVE',ROAD='RD',CRESCENT='CRES',CR='CRES',DRIVE='DR',BOULEVARD='BLVD',PLACE='PL',TERRACE='TER',GARDENS='GDNS',GDN='GDNS',EAST='E',WEST='W',TERR='TER',SQUARE='SQ',COURT='CRT',CT='CRT')
def norm(s):
    w=[TY.get(x,x) for x in re.sub(r'[^A-Z0-9 \-]','',s.upper()).split()]
    if not w: return ''
    m=re.match(r'(\d+)',w[0]); return ' '.join([m.group(1) if m else w[0]]+w[1:])
where={};PT={}
for fn in glob.glob('data/raw/addr*.json'):
    for a in json.load(open(fn)):
        g=a['geometry']; g=json.loads(g) if isinstance(g,str) else g; q=g['coordinates']; q=q[0] if g['type']=='MultiPoint' else q
        if not(x0-.001<q[0]<x1+.001 and y0-.001<q[1]<y1+.001): continue
        p=Point(T(*q[:2])); k=norm(a['ADDRESS_FULL']); PT[k]=p; i=t.query_nearest(p,max_distance=18,all_matches=False)
        if len(i):
            i=int(i[0]); where[k]=i; b=B[owner[i]]
            if a['ADDRESS_FULL'] not in b['addr']: b['addr'].append(a['ADDRESS_FULL'])
            if a['PLACE_NAME'] not in (None,'None',''): b['place'].add(a['PLACE_NAME'])
miss=[]; n=0
for x in json.load(open('data/raw/rental.json')):
    k=norm(str(x['SITE_ADDRESS'])); st=x['CONFIRMED_STOREYS'] or x['NO_OF_STOREYS']; u=x['CONFIRMED_UNITS'] or x['NO_OF_UNITS']
    if k not in PT or not st or not u or not zone.contains(PT[k]) or int(x['YEAR_BUILT'] or 0)>2026: continue
    n+=1; pt=PT[k]; ok=lambda i:abs(H[i]/3-st)<=max(1.5,.35*st)
    cand=[i for i in ([where[k]] if k in where else [])+sorted(map(int,t.query(pt,predicate='dwithin',distance=45)),key=lambda i:P[i].distance(pt)) if ok(i)]
    if cand: B[owner[cand[0]]]['rent'][x['RSN']]=[x['SITE_ADDRESS'],int(u)]
    else: miss.append((x['SITE_ADDRESS'],u,st))
print('registry rentals',n,'matched',n-len(miss),'missed',miss[:12])
out=[]
for n,b in enumerate(B,1):
    tract=next((a['CTUID'] for a,g in ct if g.contains(b['pt'])),None) or min(ct,key=lambda a:a[1].distance(b['pt']))[0]['CTUID']
    out.append({'id':n,'ct':tract,'in':circle.contains(b['pt']),'xy':[round(v,1) for v in(b['pt'].x,b['pt'].y)],'foot':round(b['foot'],1),'floor':round(b['floor'],1),'h':round(b['h'],1),'addr':'; '.join(b['addr'][:6]),'rent':sum(v[1] for v in b['rent'].values()) or None,'rent_n':len(b['rent']),'g':mapping(transform(INV,b['g'].simplify(.3)))})
json.dump(out,open('data/buildings.json','w'))
poly=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>4]
json.dump([{'id':n,'addr':b['addr'],'place':sorted(b['place']),'newer':bool(b['newer']),'lots':b['lots'],'touch':len(b['touch']),'pieces':[[round(p.area),round(h,1),round(x,1)] for p,h,x in b['pieces']],'shape':[[round(h,1),mapping(q.simplify(.4))] for p,h,x in b['pieces'] for q in poly(p)]} for n,b in enumerate(B,1)],open('data/pieces.json','w')); print('in circle',sum(b['in'] for b in out),'rentals in circle',sum(b['in'] and b['rent'] is not None for b in out))
