"""Attach recorded facts to buildings in the circle. No estimates: a building with no usable record stays unknown."""
import json,re,glob,csv,zipfile,collections,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import shape,Point
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer
T=Transformer.from_crs(4326,32617,always_xy=True).transform; D='data/raw/known/'; J=lambda n:json.load(open(D+n+'.json'))
SINCE=2006 # dated records older than about 20 years are ignored (temporary choice)
B=json.load(open('data/buildings.json')); P=[transform(T,shape(b['g'])).buffer(0) for b in B]; t=STRtree(P)
for b in B: b.update(uses=[],homes=[],m2=[])
TY=dict(STREET='ST',AVENUE='AVE',AV='AVE',ROAD='RD',CRESCENT='CRES',CR='CRES',DRIVE='DR',BOULEVARD='BLVD',PLACE='PL',TERRACE='TER',GARDENS='GDNS',GDN='GDNS',EAST='E',WEST='W',TERR='TER',SQUARE='SQ',COURT='CRT',CT='CRT')
def norm(s):
    w=[TY.get(x,x) for x in re.sub(r'[^A-Z0-9 \-]','',s.upper()).split()]
    if not w: return ''
    m=re.match(r'(\d+)',w[0]); return ' '.join([m.group(1) if m else w[0]]+w[1:])
def near(p,mx):
    i=t.query_nearest(p,max_distance=mx,all_matches=False); return B[int(i[0])] if len(i) else None
byid={};byad={}
for f in glob.glob('data/raw/addr*.json'):
    for a in json.load(open(f)):
        g=a['geometry']; g=json.loads(g) if isinstance(g,str) else g; q=g['coordinates']; q=q[0] if g['type']=='MultiPoint' else q
        if not(-79.43<q[0]<-79.365 and 43.68<q[1]<43.735): continue
        b=near(Point(T(*q[:2])),18)
        if b: byid[str(a['ADDRESS_POINT_ID'])]=b; byad.setdefault(norm(a['ADDRESS_FULL']),b)
def point(x):
    g=x.get('geometry'); g=json.loads(g) if isinstance(g,str) else g
    if not g or not g.get('coordinates'): return None
    q=g['coordinates']; q=q[0] if isinstance(q[0],list) else q; return near(Point(T(*q[:2])),25) if q[0] and -79.43<float(q[0])<-79.365 and 43.68<float(q[1])<43.735 else None
# 1 permits
def group(s):
    s=(s or '').strip().lower()
    if s.startswith(('sfd - ','2 unit','3+ unit','duplex','triplex','converted','laneway')): return 'house'
    if s.startswith(('apartment building','multiple unit','stacked')): return 'apartment'
    if s.startswith('mixed'): return 'mixed'
    if s.startswith(('retail','restaurant','personal','bank','fitness','hair','office','medical','motion','commercial','dry clean','car dealer','gas station','undertaking')): return 'business'
    if s.startswith(('elementary','secondary','place of worship','transit','child care','nursing','home for the aged','long term','college','university','hospital','library','community hall')): return 'institution'
EX={'sfd - detached':1,'sfd - semi-detached':1,'sfd - townhouse':1,'2 unit - detached':2,'2 unit - semi-detached':2,'2 unit - townhouse':2,'duplex':2,'triplex':3}
seen=0
for fn in glob.glob(D+'cleared-*.json')+[D+'active.json']:
    for x in json.load(open(fn)):
        if x['STATUS']=='Cancelled' or not f'{SINCE}-01-01'<=(x['APPLICATION_DATE'] or '')<='2022-12-31': continue
        new='new building' in (x['WORK'] or '').lower(); done=x['COMPLETED_DATE'] and x['COMPLETED_DATE']<='2022-12-31'
        if new and not done: continue
        b=byid.get(str(x['GEO_ID'])) or byad.get(norm(' '.join(filter(None,[x['STREET_NUM'],x['STREET_NAME'],x['STREET_TYPE'],(x['STREET_DIRECTION'] or '').strip()]))))
        if not b: continue
        s=(x['STRUCTURE_TYPE'] or '').strip(); g=group(s); seen+=1
        if g: b['uses'].append((g,'building permits',s)); b.setdefault('ptypes',[]).append(s.lower()); b.setdefault('pyears',[]).append((g,int(x['APPLICATION_DATE'][:4])))
        try: u=int(float(x['DWELLING_UNITS_CREATED'] or 0))
        except ValueError: u=0
        if new and done and u>=5 and g in('apartment','mixed'): b.setdefault('newu',[]).append(u)
print('permits matched',seen)
# 2 counted homes
def sheet(f):
    z=zipfile.ZipFile(f); ss=[''.join(re.findall(r'<t[^>]*>([^<]*)</t>',m)) for m in re.findall(r'<si>(.*?)</si>',z.read('xl/sharedStrings.xml').decode(),re.S)]
    for r in re.findall(r'<row [^>]*>(.*?)</row>',z.read('xl/worksheets/sheet1.xml').decode(),re.S):
        d={}
        for a,c in re.findall(r'<c ([^>]*?)(?:/>|>(.*?)</c>)',r,re.S):
            v=re.search(r'<v>([^<]*)</v>',c or '')
            if v: d[re.search(r'r="([A-Z]+)',a).group(1)]=ss[int(v[1])] if 't="s"' in a else v[1]
        yield d
condo=collections.defaultdict(int); cyear={}; old=0; cm=0; streets={k.split(' ',1)[1] for k in byad if ' ' in k}; lost=[]
for d in sheet(glob.glob(D+'condo-app.-2*')[0]):
    if not str(d.get('I','')).isdigit(): continue
    k=norm(f"{d['A']} {d['B']}")
    y=1900+int(float(d['D'])/365.25) if str(d.get('D','')).replace('.','').isdigit() else max((2000+int(z) for z in re.findall(r'/(\d\d)\b(?!/)',str(d.get('D','')))),default=None) # some cells list several dates
    if k in byad and (y is None or y<SINCE): old+=byad[k]['in']; continue
    if k in byad: cyear[id(byad[k])]=y; condo[id(byad[k])]+=int(d['I']); cm+=1
    elif k.split(' ',1)[-1] in streets: lost.append((k,d['I']))
print('condos in circle skipped as too old or undated',old); print('condo rows matched',cm,'same street but no match',len(lost),lost[:25])
tch=collections.defaultdict(int)
for x in J('toronto-community-housing-data'):
    b=point(x)
    if b and str(x['TTL_RES_UNIT'] or '').isdigit(): tch[id(b)]+=int(x['TTL_RES_UNIT'])
for b in B:
    if b['rent']: b['homes'].append((b['rent'],'rental registry'))
    if condo[id(b)]: b['homes'].append((condo[id(b)],'condo registry'))
    if tch[id(b)]: b['homes'].append((tch[id(b)],'community housing'))
    if b.get('newu'): b['homes'].append((max(b['newu']),'new-building permit'))
# 3 lists of public places
for n,src,lab in (('school-locations-all-types','school list','NAME'),('places-of-worship','places of worship list','PLACE_NAME'),('library-branch-general-information','library list','BranchName'),('police-facility-locations','police list','FACILITY'),('fire-station-locations','fire station list','ADDRESS')):
    for x in J(n):
        b=byid.get(str(x.get('ADDRESS_POINT_ID'))) or point(x)
        if b: b['uses'].append(('institution',src,str(x.get(lab)))) 
CITY={'Residential House':'house','Multi-Unit Residence':'apartment'}
for x in J('real-estate-asset-inventory'):
    b=point(x); k=x['Building Type'] or ''
    if not b: continue
    g=CITY.get(k) or ('business' if re.search('Office|Retail|Commercial',k) and 'Residence' not in k else 'mixed' if 'Mixed' in k else 'institution' if re.search('Library|Fire|Police|EMS|Recreation|Community|Child Care|School|Subway|Arena|Long-Term|Shelter|Theatre|TTC',k) else None)
    if g: b['uses'].append((g,'city building list',k)); b['m2'].append((float(x['Gross Floor Area (M2)'] or 0),'city building list'))
# settle each building
out=[];drop=collections.Counter(); ex=[]
for b in B:
    if not b['in']: continue
    big=b['h']>15 or b['floor']>1500; r={'id':b['id'],'address':b['addr'],'height_m':b['h'],'floor_area_m2':round(b['floor'])}
    H=[(n,s) for n,s in b['homes'] if b['floor']/n<=400] # over 400 m2 a home: the record covers only part of the building
    for n,s in b['homes']:
        if b['floor']/n>400: drop['homes '+s]+=1; ex.append((s,n,round(b['floor']),b['h'],b['addr'][:28]))
    own=[u for u in b['uses'] if u[1]!='building permits']; pm=[u for u in b['uses'] if u[1]=='building permits']
    if big and any(u[0]=='house' for u in pm): drop['house permit on a big building']+=1; pm=[u for u in pm if u[0]!='house']
    if big: own=[u for u in own if u[0]!='house']
    c=collections.Counter(u[0] for u in pm); use=src=None
    pub=[u for u in own if u[0]=='institution' and u[1]!='school list'] or [u for u in own if u[1]=='school list' and b['floor']>600] or [u for u in own if u[0]!='institution']
    # a listed school or church may only rent a room: it counts as one vote beside the permits, which win ties above 18 m
    if pub:
        rest=sum(v for k,v in c.items() if k!=pub[0][0]); mine=c[pub[0][0]]+1
        if rest>mine or (rest==mine and b['h']>18): pub=[]; c.pop('institution',None)
    if H and c['business']+c['mixed']: use,src='mixed',H[0][1]+' and building permits'
    elif H: use,src='apartment',H[0][1]
    elif pub: use,src=pub[0][0],pub[0][1]
    elif c:
        kinds={'business'} if set(c)=={'business'} else set(c)
        use='mixed' if c['mixed'] or (c['business'] and c['apartment']) else c.most_common(1)[0][0]; src='building permits'
    n=ns=None
    if H: n,ns=H[0]
    elif use=='house' and src=='building permits':
        v=[EX[s] for s in b['ptypes'] if s in EX]
        if v and len(b['addr'].split('; '))<=1: n,ns=collections.Counter(v).most_common(1)[0][0],'house type on permit'
    m=max((x for x,_ in b['m2'] if x),default=None)
    r['shape_outdated']=bool(H and b['floor']/H[0][0]<30); yr=[y for g,y in b.get('pyears',[]) if use=='mixed' or g==use]; r['use_year']=(max(yr) if yr else None) if src=='building permits' else cyear.get(id(b)) if src and src.startswith('condo') else 'current list' if src and not src.startswith('new-') else max(yr,default=None)
    r['homes_year']={'condo registry':cyear.get(id(b)),'house type on permit':max(yr,default=None),'new-building permit':max(yr,default=None)}.get(ns,'current list') if ns else None
    r.update(use=use,use_source=src,homes=n,homes_source=ns,recorded_floor_m2=round(m) if m else None,permit_types='; '.join(f'{k} ({v})' for k,v in collections.Counter(u[2] for u in b['uses']).most_common(4)),all_counts='; '.join(f'{x} {s}' for x,s in b['homes'])); out.append(r)
json.dump(out,open('baseline/known.json','w'))
with open('baseline/known.csv','w',newline='',encoding='utf8') as f: w=csv.DictWriter(f,out[0].keys()); w.writeheader(); w.writerows(out)
N=len(out); print('buildings',N,'use known',sum(r['use'] is not None for r in out),'homes known',sum(r['homes'] is not None for r in out),'nothing',sum(r['use'] is None and r['homes'] is None for r in out)); print(collections.Counter(r['use'] for r in out)); print(collections.Counter(r['use_source'] for r in out).most_common()); print(collections.Counter(r['homes_source'] for r in out)); print('homes counted',sum(r['homes'] or 0 for r in out)); print('dropped',drop,ex[:30])
F=sum(r['floor_area_m2'] for r in out); print('share of floor area with known use',sum(r['floor_area_m2'] for r in out if r['use'])/F,'known homes',sum(r['floor_area_m2'] for r in out if r['homes'])/F)
big=[r for r in out if r['floor_area_m2']>1500]; print('big buildings',len(big),'use known',sum(r['use'] is not None for r in big),'homes known',sum(r['homes'] is not None for r in big))
two=[(r['address'][:30],r['all_counts']) for r in out if r['all_counts'].count(';')]; print('two sources',len(two),two)

print('shape outdated',[(r['address'][:28],r['homes'],r['homes_source'],r['floor_area_m2'],r['height_m']) for r in out if r['shape_outdated']])
import random; random.seed(4); print('sample'); [print('  ',r['address'][:34],'|',r['height_m'],'m',r['floor_area_m2'],'m2 |',r['use'],'|',r['use_source'],'|',r['homes'],'|',r['permit_types'][:90]) for r in random.sample([r for r in out if r['use']],16)]
m=[r for r in out if r['use_source']=='building permits']; g=lambda r:{group(x.rsplit(' (',1)[0]) for x in r['permit_types'].split('; ')}-{None}; print('permit-only buildings',len(m),'with more than one kind',sum(len(g(r))>1 for r in m))
print('counted homes (registries only)',sum(r['homes'] or 0 for r in out if r['homes_source'] and r['homes_source']!='house type on permit'),'buildings',sum(1 for r in out if r['homes_source'] and r['homes_source']!='house type on permit'))
print('floor recorded',sum(r['recorded_floor_m2'] is not None for r in out)); print('big unknown',[(r['address'][:30],r['floor_area_m2']) for r in sorted(out,key=lambda r:-r['floor_area_m2']) if not r['use']][:12])
