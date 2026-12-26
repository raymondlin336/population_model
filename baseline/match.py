"""Attach recorded facts to buildings in the circle. No estimates: a building with no usable record stays unknown. Rules: baseline/Rules.md"""
import json,re,glob,csv,zipfile,collections,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import shape,Point
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer
T=Transformer.from_crs(4326,32617,always_xy=True).transform; D='data/raw/known/'; J=lambda n:json.load(open(D+n+'.json'))
BX=json.load(open('area.json',encoding='utf8'))['bounds']
SINCE=2006 # dated records older than about 20 years are ignored (temporary choice)
B=json.load(open('data/buildings.json')); P=[transform(T,shape(b['g'])).buffer(0) for b in B]; t=STRtree(P)
newer={p['id']:p['newer'] for p in json.load(open('data/pieces.json'))}
for b in B: b.update(uses=[],homes=[],m2=[],skip=collections.Counter(),names=[])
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
        if not(BX[0]<q[0]<BX[2] and BX[1]<q[1]<BX[3]): continue
        b=near(Point(T(*q[:2])),18)
        if b: byid[str(a['ADDRESS_POINT_ID'])]=b; byad.setdefault(norm(a['ADDRESS_FULL']),b)
def point(x):
    g=x.get('geometry'); g=json.loads(g) if isinstance(g,str) else g
    if not g or not g.get('coordinates'): return None
    q=g['coordinates']; q=q[0] if isinstance(q[0],list) else q; return near(Point(T(*q[:2])),25) if q[0] and BX[0]<float(q[0])<BX[2] and BX[1]<float(q[1])<BX[3] else None
# 1 permits
def group(s):
    s=(s or '').strip().lower()
    if s.startswith(('sfd - ','2 unit','3+ unit','duplex','triplex','converted','laneway')): return 'house'
    if s.startswith(('apartment building','multiple unit','stacked')): return 'apartment'
    if s.startswith(('mixed','live/work')): return 'mixed'
    if s.startswith(('retail','restaurant','personal','bank','fitness','hair','office','medical','motion','commercial','dry clean','car dealer','gas station','undertaking','motel/hotel','laundromat','mall/plaza','repair garage','television studio','industrial')) and 'warehouse' not in s: return 'business'
    if s.startswith(('elementary','secondary','place of worship','transit','child care','nursing','home for the aged','long term','college','university','hospital','library','community hall','student residence','hostel','municipal shelter','group home','convent','museum','art gallery','performing arts','courtroom','police station','arena')): return 'institution'
    if s.startswith('boarding'): return 'house'
INST=r'school|universit|college|church|worship|synagogue|mosque|museum|hospital|librar|communit|fire ?(hall|station)|police|shelter|hostel|group home|student res|day ?care|child ?care|court ?house|recreation|arena|subway|transit|gallery|retirement|nursing|institution|convent'
BUS=r'office|retail|restaurant|bank|commercial|store\b|salon|\bspa\b|yoga|clinic|hotel|take ?-?out|medical|dental|\bvet|mercantile|caf[eé]|\bbar\b|\bgym\b|fitness|repair garage|laundr|supermarket|grocer|pharmac|\bshop'
HSE=r'\bsfd\b|single family|row ?house|town ?house|duplex|triplex|semi|coach house|rooming|[23] unit'
APT=r'apartment|condo'; UNITS=r'multiple unit|multi-?unit'
def text(x): # what the written use says, for permits whose structure type is vague
    v=lambda k:(x[k] or '').strip().lower()
    s=v('PROPOSED_USE'); s=v('CURRENT_USE') if s in('','same','none','n/a','as is','no change','existing') else s
    non=re.search(r'non[ -]?res',s); s=re.sub(r'non[ -]?res\w*','',s)
    if re.search(r'tent|sales (office|cent)|vacant|demo|temporary|parking|storage|warehouse|(?<!repair )garage|comm\w* school|future',s): return 'business' if re.search(r'comm\w* school',s) else None
    i,b,h,a=(re.search(q,s) for q in(INST,BUS,HSE,APT)); r=re.search(r'residen|dwelling',s) and not re.search('student res',s)
    if b and (h or a or r) or (re.search(r'mixed[ -]?use',s) and not(non or b or i)): return 'mixed'
    if i and b: return 'institution' if i.start()<b.start() else 'business'
    return 'institution' if i else 'business' if b else 'house' if h else 'apartment' if a or re.search(UNITS,s) else 'business' if non else None
EX={'sfd - detached':1,'sfd - semi-detached':1,'sfd - townhouse':1,'2 unit - detached':2,'2 unit - semi-detached':2,'2 unit - townhouse':2,'duplex':2,'triplex':3}
seen=0; raw=collections.defaultdict(list)
for fn in glob.glob(D+'cleared-*.json')+[D+'active.json']:
    for x in json.load(open(fn)):
        b=byid.get(str(x['GEO_ID'])) or byad.get(norm(' '.join(filter(None,[x['STREET_NUM'],x['STREET_NAME'],x['STREET_TYPE'],(x['STREET_DIRECTION'] or '').strip()]))))
        if not b: continue
        ap=x['APPLICATION_DATE'] or ''; s=(x['STRUCTURE_TYPE'] or '').strip(); w=(x['WORK'] or '').lower(); new='new building' in w; done=x['COMPLETED_DATE'] and x['COMPLETED_DATE']<='2026-12-31'
        if x['STATUS']=='Cancelled': b['skip']['cancelled']+=1; continue
        if not f'{SINCE}-01-01'<=ap<='2026-12-31': b['skip']['before 2006']+=1; continue
        if new and not done: # an unfinished permit is no record, but shows when a list still describes what stood there before
            u=str(x['DWELLING_UNITS_CREATED'] or 0).split('.')[0]
            if ap>'2018' and u.isdigit(): b['opennew']=max(b.get('opennew',0),int(u))
            b['skip']['not finished']+=1; continue
        if not x['ISSUED_DATE'] and not done: b['skip']['never issued']+=1; continue
        if x['PERMIT_TYPE']=='Demolition Folder (DM)': b['skip']['demolition']+=1; continue
        if x['PERMIT_TYPE']=='Temporary Structures' or s in('First Party','Third Party'): b['skip']['sign or temporary']+=1; continue
        g=group(s) or text(x); raw[b['id']].append((x,s,g,new and done,ap))
for b in B:
    L=raw[b['id']]; since={}
    for x,s,g,nd,ap in L:
        if nd and g and x['PERMIT_TYPE'] in('New Building','New Houses') and not s.lower().startswith('laneway'): k=str(x['GEO_ID']); since[k]=max(since.get(k,''),ap)
    pr={}
    for x,s,g,nd,ap in L:
        if not nd and ap<since.get(str(x['GEO_ID']),''): b['skip']['older than the new building']+=1; continue
        if not g: b['skip']['no clear use']+=1; continue
        seen+=1; k=(' '.join(x['PERMIT_NUM'].split()[:2]),g); y=int(ap[:4])
        if k not in pr or y>pr[k][0]: pr[k]=(y,ap,s if group(s) else (x['PROPOSED_USE'] if (x['PROPOSED_USE'] or '').strip().lower() not in('','same','none') else x['CURRENT_USE'] or s).strip())
        if s.lower() in EX: b.setdefault('ptypes',[]).append(s.lower())
        try: u=int(float(x['DWELLING_UNITS_CREATED'] or 0))
        except ValueError: u=0
        if nd and u>=5 and g in('apartment','mixed'): b.setdefault('newu',[]).append(u)
    b['proj']=[(g,y,ap,s) for (_,g),(y,ap,s) in pr.items()]; b['pyears']=[(g,y) for g,y,_,_ in b['proj']]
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
    if k in byad and (y is None or y<SINCE): old+=byad[k]['in']; byad[k]['oldcondo']=y or 'undated'; continue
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
        if b: b['uses'].append(('institution',src,x.get(lab) if x.get(lab) not in(None,'','None') else 'listed without a name')) 
CITY={'Residential House':'house','Multi-Unit Residence':'apartment'}
for x in J('real-estate-asset-inventory'):
    b=point(x); k=x['Building Type'] or ''
    if not b: continue
    g=CITY.get(k) or ('business' if re.search('Office|Retail|Commercial',k) and 'Residence' not in k else 'mixed' if 'Mixed' in k else 'institution' if re.search('Library|Fire|Police|EMS|Recreation|Community|Child Care|School|Subway|Arena|Long-Term|Shelter|Theatre|TTC',k) else None)
    if g: b['uses'].append((g,'city building list',k)); b['m2'].append((float(x['Gross Floor Area (M2)'] or 0),'city building list'))
KID=[(r'School|College|Worship|Church|Synagogue|Communit|Rec|Purpose|Hospital|Health|Human','institution'),('Apartment','apartment'),('Commercial|Office|Industrial','business')]
AD=lambda x:norm(re.sub(r',.*','',x['ADDRESS'] or ''))
for x in J('licensed-child-care-centres'):
    b=point(x) or byad.get(AD(x))
    if b: b.setdefault('kid',[]).append((next((g for q,g in KID if re.search(q,x['bldg_type'] or '')),None),x['LOC_NAME'].strip(),x['bldg_type']))
# settle each building
SRC=['building permits','rental registry','condo registry','community housing','new-building permit','school list','places of worship list','library list','police list','fire station list','city building list','child care list']
out=[];drop=collections.Counter(); ex=[]
for b in B:
    if not b['in']: continue
    big=b['h']>15 or b['floor']>1500; r={'id':b['id'],'address':b['addr'],'height_m':b['h'],'floor_area_m2':round(b['floor'])}; note={}
    H=[(n,s) for n,s in b['homes'] if b['floor']/n<=400] # over 400 m2 a home: the record covers only part of the building
    H.sort(key=lambda x:(b['floor']/x[0]>=30,x[0]),reverse=True) # baseline/Rules.md: the largest count that leaves 30 m2 per home
    for n,s in b['homes']:
        note[s]=f'{n} home'+'s'*(n!=1)
        if b['floor']/n>400: drop['homes '+s]+=1; ex.append((s,n,round(b['floor']),b['h'],b['addr'][:28])); note[s]+=', too few for this building, so not used'
    own=b['uses']; pj=b['proj']
    for u in own: note[u[1]]=(note[u[1]]+'; ' if u[1] in note else '')+str(u[2])
    pc=collections.Counter(p[3] for p in pj); note_p='; '.join(f'{k} ({v})' for k,v in pc.most_common(4))+(f'; {len(pc)-4} more kind'+'s'*(len(pc)!=5) if len(pc)>4 else '')
    if big and any(p[0]=='house' for p in pj): drop['house permit on a big building']+=1; pj=[p for p in pj if p[0]!='house']; note_p+='. House permits not used on a building this big'
    if big: own=[u for u in own if u[0]!='house']
    al=collections.Counter(p[0] for p in pj); rec=[p for p in pj if p[1]>=2017] or pj; c=collections.Counter(p[0] for p in rec); last={}
    for p in rec: last[p[0]]=max(last.get(p[0],''),p[2])
    tot=sum(al.values()) or 1; bs=(al['business']+al['mixed'])/tot; hs=(al['house']+al['apartment']+al['mixed'])/tot; use=src=None
    pub=[u for u in own if u[0]=='institution' and u[1]!='school list'] or [u for u in own if u[1]=='school list' and b['floor']>600] or [u for u in own if u[0]!='institution']
    # a listed school or church may only rent a room: it counts as one vote beside the permits, which win ties above 18 m
    lost_=None
    if pub:
        rest=sum(v for k,v in c.items() if k!=pub[0][0]); mine=c[pub[0][0]]+1
        if rest>mine or (rest==mine and b['h']>18): lost_=pub[0][1]; pub=[]; c.pop('institution',None)
    kid=next((k for k in b.get('kid',[]) if k[0]),None)
    if H and bs>=.2: use,src='mixed',H[0][1]+' and building permits'
    elif H: use,src='apartment',H[0][1]
    elif pub: use,src=pub[0][0],pub[0][1]
    elif c: use='mixed' if bs>=.2 and hs>=.2 else max((k for k in c),key=lambda k:(c[k],last[k])); src='building permits'
    elif kid: use,src=kid[0],'child care list'
    n=ns=None
    if H: n,ns=H[0]
    elif use=='house' and src=='building permits':
        v=[EX[s] for s in b.get('ptypes',[]) if s in EX]
        if v and len(b['addr'].split('; '))<=1: n,ns=collections.Counter(v).most_common(1)[0][0],'house type on permit'
    if lost_: note[lost_]+=', outvoted by permits'
    if b.get('kid'): note['child care list']='; '.join(f'{k[1]} (in: {k[2]})' for k in b['kid'][:2])
    if pj or pc: note['building permits']=note_p
    elif b['skip']: note['building permits']='None usable: '+', '.join(f'{v} {k}' for k,v in b['skip'].most_common(3))
    if b.get('oldcondo') and 'condo registry' not in note: note['condo registry']=f"Registered {b['oldcondo']}, before our 2006 cutoff" if b['oldcondo']!='undated' else 'No date, so not used'
    dec=[s for s in SRC if src and s in src.split(' and ')]; r['checked']=[[SRC.index(s),1 if s in dec else 0,re.sub(r'\s+',' ',note[s])[:240]] for s in SRC if s in note]
    # do the other sources point the same way? (label only, never changes the answer; baseline/Rules.md)
    say={s:'apartment' for _,s in H}
    for u in own: say[u[1]]=u[0]
    if kid: say['child care list']=kid[0]
    pc2=collections.Counter(p[0] for p in rec)
    if pc2 and 'new-building permit' not in say: say['building permits']=max(pc2,key=lambda k:(pc2[k],last[k]))
    fits=lambda v:v==use or use=='mixed' and v!='institution' or v=='mixed' and use in('apartment','business')
    r['sources_for']='; '.join(s for s in SRC if use and s in say and (s in dec or fits(say[s]))); r['sources_against']='; '.join(s for s in SRC if use and s in say and s not in dec and not fits(say[s]))
    m=max((x for x,_ in b['m2'] if x),default=None)
    r['part_count']=bool(H and b['floor']>1500 and b['floor']/H[0][0]>200); r['shape_outdated']=bool(H and (b['floor']/H[0][0]<30 or newer[b['id']] and b.get('opennew',0)>1.2*H[0][0])); # new shape, but the list still has the old building or only one of its towers
    yr=[y for g,y in b.get('pyears',[]) if use=='mixed' or g==use]; r['use_year']=(max(yr) if yr else None) if src=='building permits' else cyear.get(id(b)) if src and src.startswith('condo') else 'current list' if src and not src.startswith('new-') else max(yr,default=None)
    r['homes_year']={'condo registry':cyear.get(id(b)),'house type on permit':max(yr,default=None),'new-building permit':max(yr,default=None)}.get(ns,'current list') if ns else None
    r.update(use=use,use_source=src,homes=n,homes_source=ns,recorded_floor_m2=round(m) if m else None,permit_types=note_p.split('. House')[0],all_counts='; '.join(f'{x} {s}' for x,s in b['homes'])); out.append(r)
json.dump(out,open('baseline/known.json','w'))
with open('baseline/known.csv','w',newline='',encoding='utf8') as f: w=csv.DictWriter(f,out[0].keys()); w.writeheader(); w.writerows({**r,'checked':'; '.join(('* ' if d else '')+SRC[i]+': '+q for i,d,q in r['checked'])} for r in out)
N=len(out); print('buildings',N,'use known',sum(r['use'] is not None for r in out),'homes known',sum(r['homes'] is not None for r in out),'nothing',sum(r['use'] is None and r['homes'] is None for r in out)); print(collections.Counter(r['use'] for r in out)); print(collections.Counter(r['use_source'] for r in out).most_common()); print(collections.Counter(r['homes_source'] for r in out)); print('homes counted',sum(r['homes'] or 0 for r in out)); print('dropped',drop,ex[:30])
F=sum(r['floor_area_m2'] for r in out); print('share of floor area with known use',sum(r['floor_area_m2'] for r in out if r['use'])/F,'known homes',sum(r['floor_area_m2'] for r in out if r['homes'])/F)
big=[r for r in out if r['floor_area_m2']>1500]; print('big buildings',len(big),'use known',sum(r['use'] is not None for r in big),'homes known',sum(r['homes'] is not None for r in big))
two=[(r['address'][:30],r['all_counts']) for r in out if r['all_counts'].count(';')]; print('two sources',len(two),two)

print('shape outdated',[(r['address'][:28],r['homes'],r['homes_source'],r['floor_area_m2'],r['height_m']) for r in out if r['shape_outdated']])
import random; random.seed(4); print('sample'); [print('  ',r['address'][:34],'|',r['height_m'],'m',r['floor_area_m2'],'m2 |',r['use'],'|',r['use_source'],'|',r['homes'],'|',r['permit_types'][:90]) for r in random.sample([r for r in out if r['use']],16)]
print('counted homes (registries only)',sum(r['homes'] or 0 for r in out if r['homes_source'] and r['homes_source']!='house type on permit'),'buildings',sum(1 for r in out if r['homes_source'] and r['homes_source']!='house type on permit'))
print('floor recorded',sum(r['recorded_floor_m2'] is not None for r in out)); print('big unknown',[(r['address'][:30],r['floor_area_m2']) for r in sorted(out,key=lambda r:-r['floor_area_m2']) if not r['use']][:12])
