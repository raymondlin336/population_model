"""One row of clues per building in the circle. Uses no baseline fact."""
import json,re,glob,random,os,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import shape,Point
from shapely.ops import transform
from shapely.strtree import STRtree
from pyproj import Transformer
T=Transformer.from_crs(4326,32617,always_xy=True).transform
B={b['id']:b for b in json.load(open('data/buildings.json'))}; X={p['id']:p for p in json.load(open('data/pieces.json'))}; ids=list(B); t=STRtree([transform(T,shape(B[i]['g'])).buffer(0) for i in ids])
TY=dict(STREET='ST',AVENUE='AVE',AV='AVE',ROAD='RD',CRESCENT='CRES',CR='CRES',DRIVE='DR',BOULEVARD='BLVD',PLACE='PL',TERRACE='TER',GARDENS='GDNS',GDN='GDNS',EAST='E',WEST='W',TERR='TER',SQUARE='SQ',COURT='CRT',CT='CRT')
def norm(s):
    w=[TY.get(x,x) for x in re.sub(r'[^A-Z0-9 \-]','',s.upper()).split()]
    if not w: return ''
    m=re.match(r'(\d+)',w[0]); return ' '.join([m.group(1) if m else w[0]]+w[1:])
skip=set('parking_space bench waste_basket bicycle_parking parking vending_machine post_box bicycle_rental drinking_water parking_entrance recycling telephone pitch swimming_pool garden shelter waste_disposal loading_dock motorcycle_parking charging_station car_sharing picnic_table taxi playground toilets fountain park outdoor_seating'.split())
poi={i:[] for i in ids}; lic={i:[] for i in ids}; n=0
for e in json.load(open('data/raw/clues/osm.json')):
    x=e.get('tags',{}); k=next((k for k in('shop','amenity','office','healthcare','leisure','railway','tourism') if k in x),None)
    if not k or x[k] in skip: continue
    lo=e.get('center',e); j=t.query_nearest(Point(T(lo['lon'],lo['lat'])),max_distance=8,all_matches=False)
    if len(j): poi[ids[int(j[0])]].append(f"{x.get('name','unnamed')} ({x[k]})"); n+=1
where={norm(a):i for i in ids for a in X[i]['addr']}; m=0
keep=('EATING','PERSONAL SERV','TAKE-OUT','LAUNDRY','HOLISTIC','ENTERTAINMENT','PET SHOP','SMOKE','VAPOUR','SECOND-HAND','PUBLIC GARAGE','AMUSEMENT')
for f in glob.glob('data/raw/clues/lic*.json'):
    for x in json.load(open(f)):
        if not x['Category'].startswith(keep) or x['Cancel Date']: continue
        i=where.get(norm((x['Licence Address Line 1'] or '').split(',')[0]))
        if i: lic[i].append(f"{x['Operating Name']} ({x['Category'].lower()})"); m+=1
print('businesses',n,'licences',m)
# open new-building permits: only that one exists and its year, never its homes or use
opn={}
for x in json.load(open('data/raw/known/active.json')):
    if x['WORK']!='New Building' or not x['ISSUED_DATE'] or x['COMPLETED_DATE'] or x['STATUS'] not in('Inspection','Permit Issued','Revision Issued'): continue
    i=where.get(norm(' '.join(filter(None,[x['STREET_NUM'],x['STREET_NAME'],x['STREET_TYPE'],(x['STREET_DIRECTION'] or '').strip()]))))
    if i and 'Garage' not in str(x['STRUCTURE_TYPE']) and 'Laneway' not in str(x['STRUCTURE_TYPE']): opn[i]=max(opn.get(i,''),x['ISSUED_DATE'][:7])
print('open new-building permits',sum(B[i]['in'] for i in opn),'on big buildings',[(X[i]['addr'][:1],B[i]['h'],v) for i,v in opn.items() if B[i]['in'] and B[i]['floor']>1500])
json.dump(opn,open('data/open.json','w'))
AP=[(Point(B[i]['xy']),a) for i in ids for a in X[i]['addr'][:1]]; at=STRtree([p for p,_ in AP]); j=lambda v:'; '.join(list(dict.fromkeys(v))[:25]).replace('|','/').replace('\n',' ')
R=[]
for i in ids:
    b,p=B[i],X[i]
    if not b['in']: continue
    q=at.query_nearest(Point(b['xy']),max_distance=60,all_matches=False) if not p['addr'] else []
    R.append({'id':i,'pieces':p['pieces'],'lots':p['lots'],'touch':p['touch'],'addr':j(p['addr']),'near':AP[int(q[0])][1] if len(q) else '','open':opn.get(i,''),'newer':p['newer'],'place':j(p['place']),'biz':j(poi[i]),'lic':j(lic[i]),
      'small':b['floor']<450 and b['h']<13 and i not in opn and not(p['place'] or poi[i] or lic[i]) and len(p['addr'])<=3})
json.dump(R,open('ai/clues.json','w')); S=[r for r in R if r['small']]; F=[r for r in R if not r['small']]; print(len(R),'house-sized',len(S),'other',len(F),'house-sized no address',sum(not r['addr'] for r in S))
os.makedirs('ai/sheets',exist_ok=True); [os.remove(f) for f in glob.glob('ai/sheets/*')]
random.seed(26); random.shuffle(F); nf=-(-len(F)//240); ns=-(-len(S)//825) # about the same number of rows per run in every area
for k in range(nf):
    with open(f'ai/sheets/full{k+1}.txt','w',encoding='utf8') as f:
        f.write('id|pieces: footprint_m2 x average_height_m (max_height_m, 0=unknown)|property_lots_covered|other_buildings_touching|addresses|nearest_address_if_none|place_name|mapped_businesses|licences|shape_from (scan = already there in 2015, drawings = modelled from plans)|open_new_building_permit_issued\n')
        for r in F[k::nf]: f.write('|'.join(str(v) for v in(r['id'],' + '.join(f'{a} x {h} ({x})' for a,h,x in r['pieces'][:12]),r['lots'],r['touch'],r['addr'],r['near'],r['place'],r['biz'],r['lic'],'drawings' if r['newer'] else 'scan',r['open']))+'\n')
st=lambda r:(re.sub(r'^\S+ ','',(r['addr'] or r['near']).split(';')[0]),int((re.findall(r'^\d+',r['addr'] or r['near']) or [0])[0])); S.sort(key=st); c=-(-len(S)//ns)
for k in range(ns):
    with open(f'ai/sheets/small{k+1}.txt','w',encoding='utf8') as f:
        f.write('id|footprint_m2 x average_height_m, per piece|lots|touching|address (~ = none of its own, this is the nearest)\n')
        for r in S[k*c:(k+1)*c]: f.write('|'.join(str(v) for v in(r['id'],' + '.join(f'{a}x{h}' for a,h,x in r['pieces']),r['lots'],r['touch'],r['addr'] or '~'+r['near']))+'\n')
