"""One up-to-date set of building shapes: the City's December 2025 model, plus buildings that are new in the December 2026 model.
The 2026 file gives a whole building its highest point, so new towers get the true height of each part from the 2026 3D file.
Needs data/raw/m25.zip, m26.zip and the unpacked 3D file (folder given as argument). Writes data/raw/shapes26.pkl."""
import sys,struct,math,collections,pickle,json,warnings; warnings.filterwarnings('ignore')
import numpy as np,shapefile,pyogrio
from shapely.geometry import shape,Point,Polygon
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree
from pyproj import Transformer
G3=sys.argv[1]; F=Transformer.from_crs(4326,3857,always_xy=True).transform; M=Transformer.from_crs(3857,32617,always_xy=True).transform; IM=Transformer.from_crs(32617,3857,always_xy=True).transform; T=Transformer.from_crs(4326,32617,always_xy=True).transform
Z=json.load(open('area.json',encoding='utf8')); C=Point(T(*Z['centre'])); RR=Z['radius']; box=[*F(*Z['box'][:2]),*F(*Z['box'][2:])]
wide=[*F(*Z['wide'][:2]),*F(*Z['wide'][2:])]; r=shapefile.Reader('data/raw/m25.zip'); N=[]
for s in r.iterShapes(bbox=wide):
    g=transform(M,shape(s.__geo_interface__)).buffer(0)
    if g.area>45: d=r.record(s.oid); N.append([g,max(0,d['AVG_HEIGHT']),max(0,d['MAX_HEIGHT']),'2025',d['HEIGHT_SRC']])
r=shapefile.Reader('data/raw/m26.zip'); by=collections.defaultdict(list)
for s in r.iterShapes(bbox=box):
    d=r.record(s.oid); g=transform(lambda x,y,z=None:M(x,y),shape(s.__geo_interface__)).buffer(0)
    if g.area>.5: by[d['buildingid']].append((g,d['source'],d['bldgheight'] or 0,d['tile']))
new=[]
for i,v in by.items():
    g=unary_union([x[0] for x in v]).buffer(.05).buffer(-.05)
    if g.area>45 and g.representative_point().distance(C)<RR+300: new.append((g,v[0][1],max(x[2] for x in v),v[0][3]))
print('2025 shapes',len(N),'2026 buildings',len(new)); t=STRtree([n[0] for n in N]); drop=set(); add=[]; tall=[]; cnt=collections.Counter()
for g,src,z,tile in new:
    q=[int(k) for k in t.query(g,predicate='intersects')]; q=[k for k in q if N[k][0].intersection(g).area>.3*min(g.area,N[k][0].area)]
    if not q:
        if z<5 and g.area<150: cnt['skipped sheds and garages']+=1; continue
        kind='new outline'
    else:
        a=max(N[k][1] for k in q); m=max(max(N[k][1:3]) for k in q)
        if not(z>m*1.3+3): continue
        kind='replaced, clearly taller'; drop|={k for k in q if N[k][0].intersection(g).area>.5*N[k][0].area}
    cnt[kind,src]+=1
    if src=='City Planning' or z>15: tall.append((g,z,tile,kind,q))
    else: add.append([g,round(z/1.38,2),z,'2026','City model 2026']) # house heights are peaks in 2026, averages in 2025; the typical ratio is 1.38
print(cnt)
def triangles(b):
    def rd(o):
        e='<' if b[o]==1 else '>'; ty=struct.unpack(e+'I',b[o+1:o+5])[0]; dim=3 if (ty&0x80000000 or 1000<=ty%0x10000000<2000) else 2; n=struct.unpack(e+'I',b[o+5:o+9])[0]; base=(ty&0xffff)%1000; o+=9
        if base in(3,17):
            R=[]
            for _ in range(n): k=struct.unpack(e+'I',b[o:o+4])[0]; o+=4; R.append(np.frombuffer(b,e+'f8',k*dim,o).reshape(k,dim)); o+=8*k*dim
            return R[:1],o
        out=[]
        for _ in range(n): x,o=rd(o); out+=x
        return out,o
    return rd(0)[0]
def tiers(g,z,tile):
    q=transform(IM,g).buffer(2).bounds; P=[]
    for L in [tile]+[x for x in Z['tiles'] if x!=tile]:
        if P: break
        try: _,_,w,_=pyogrio.raw.read(G3,sql=f'SELECT CAST(SHAPE AS GEOMETRY(MULTIPOLYGONZ)) FROM Multipatch_{L}',sql_dialect='OGRSQL',bbox=q)
        except Exception as e: continue
        for b in w:
            for a in triangles(bytes(b)):
                if a.shape[1]<3: continue
                p=Polygon([M(x,y) for x,y in a[:,:2]])
                if p.area>.05 and np.ptp(a[:,2])<1.0 and g.buffer(1).contains(p.representative_point()): P.append((float(a[:,2].mean()),p))
    P=[(h,p) for h,p in P]
    if not P: return []
    lo=min(h for h,_ in P); lev=collections.defaultdict(list)
    for h,p in P: lev[round((h-lo)/1.5)*1.5].append(p.buffer(.02))
    done=None; out=[]
    for h in sorted(lev,reverse=True):
        if h<2.5: continue
        u=unary_union(lev[h]).intersection(g); u=u if done is None else u.difference(done); done=unary_union(lev[h]) if done is None else unary_union([done,*lev[h]])
        u=u.buffer(-.4).buffer(.4)
        for p in getattr(u,'geoms',[u]):
            if p.area>15: out.append((p,h))
    top=max((h for _,h in out),default=0); off=top-z if z>=15 and 2<top-z<16 else 0 # the 3D file can start below ground
    return [(p,h-off) for p,h in out if h-off>=2.5 and (z<15 or h-off<=z+15)]
back=set()
for g,z,tile,kind,q in tall:
    o=tiers(g,z,tile); c=sum(p.area for p,_ in o)/g.area; good=c>.7
    if not good and g.area<250 and z>30: print('  left out: thin sliver with no 3D shape',round(g.area),round(z)); continue
    if not good and q: # taller only in the 2026 outline file, not in its 3D file: keep the 2025 shape
        back|=set(q); print('  kept 2025 shape: height not confirmed in 3D',round(g.area),'m2, 2026 says',round(z),'2025 says',round(max(N[k][1] for k in q))); continue
    print(kind,'max',round(z),'ground',round(g.area),'3D cover',round(c,2),'floor area if one block',round(g.area*z/3),'by parts',round(sum(p.area*h/3 for p,h in o)),sorted({(round(h),round(sum(p.area for p,k in o if k==h))) for _,h in o},reverse=True)[:6],[round(v,4) for v in Transformer.from_crs(32617,4326,always_xy=True).transform(*g.representative_point().coords[0])])
    add+=[[p,h,h,'2026','City 3D model 2026'] for p,h in o] if good else [[g,z,z,'2026','City model 2026']]
drop-=back; keep=[n for k,n in enumerate(N) if k not in drop]
U=STRtree([x[0].buffer(0) for v in by.values() for x in v]); gone=[k for k,n in enumerate(keep) if n[0].representative_point().distance(C)<RR+200 and not len(U.query(n[0],predicate='intersects'))]
low=[k for k in gone if keep[k][1]<35]; print('nothing there in 2026',len(gone),'tall ones kept',[(round(keep[k][0].area),round(keep[k][1]),[round(v,4) for v in Transformer.from_crs(32617,4326,always_xy=True).transform(*keep[k][0].representative_point().coords[0])]) for k in gone if k not in low])
pts=[]
for fn in __import__('glob').glob('data/raw/addr*.json'):
    for a in json.load(open(fn)):
        q=json.loads(a['geometry']) if isinstance(a['geometry'],str) else a['geometry']; q=q['coordinates']; q=q[0] if isinstance(q[0],list) else q; pts.append((str(a['ADDRESS_POINT_ID']),Point(T(*q[:2]))))
pt=dict(pts); dem=[pt[str(x['GEO_ID'])] for fn in __import__('glob').glob('data/raw/known/cleared-*.json')+['data/raw/known/active.json'] for x in json.load(open(fn)) if 'emolition' in str(x['WORK'])+str(x['PERMIT_TYPE']) and str(x['GEO_ID']) in pt and (x['APPLICATION_DATE'] or '')>'2015']; td=STRtree(dem)
hit=sum(len(td.query(keep[k][0],predicate='dwithin',distance=30))>0 for k in low); base=[n for k,n in enumerate(keep) if n[0].representative_point().distance(C)<RR and k not in set(gone)][::9]; print('gone and low',len(low),'with a demolition permit within 30 m',hit,'| same test on ordinary buildings',round(sum(len(td.query(n[0],predicate='dwithin',distance=30))>0 for n in base)/len(base),3))
keep=[n for k,n in enumerate(keep) if k not in set(low)]; pickle.dump(keep+add,open('data/raw/shapes26.pkl','wb')); print('dropped old',len(drop),'added',len(add),'total',len(keep)+len(add))
