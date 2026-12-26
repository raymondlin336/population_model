"""Older City job counts (2011) for neighbourhoods almost wholly inside the circle, scaled by citywide job growth. Rough check only, see ai/Rules.md. Run from the area's folder."""
import json,io,re,html,zipfile,collections,urllib.request
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer
A='https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/'; get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-script'}),timeout=40).read(); G=lambda q:json.loads(get(A+q))['result']
CITY2025=1623710 # Toronto Employment Survey 2025, table 1
z=zipfile.ZipFile(io.BytesIO(get(G('package_show?id=wellbeing-toronto-economics')['resources'][0]['url']))); ss=[html.unescape(''.join(re.findall(r'<t[^>]*>([^<]*)</t>',m))) for m in re.findall(r'<si>(.*?)</si>',z.read('xl/sharedStrings.xml').decode(),re.S)]
def rows(i):
    for r in re.findall(r'<row [^>]*>(.*?)</row>',z.read(f'xl/worksheets/sheet{i}.xml').decode(),re.S):
        d={}
        for a,c in re.findall(r'<c ([^>]*?)(?:/>|>(.*?)</c>)',r,re.S):
            v=re.search(r'<v>([^<]*)</v>',c or '')
            if v: d[re.search(r'r="([A-Z]+)',a)[1]]=ss[int(v[1])] if 't="s"' in a else v[1]
        yield d
R=list(rows(3)); hd=next(r for r in R if 'Local Employment' in r.values()); col={v:k for k,v in hd.items()}; J={}
for r in R:
    try: J[int(float(r[col['Neighbourhood Id']]))]=(r[col['Neighbourhood']],float(r[col['Local Employment']]))
    except (KeyError,ValueError): pass
tot=sum(v for _,v in J.values()); print('neighbourhoods',len(J),'city jobs 2011',round(tot),'growth to 2025',round(CITY2025/tot,4)); assert len(J)==140
res=next(r for r in G('package_show?id=neighbourhoods')['resources'] if '140' in r['name'] and r.get('datastore_active') in(True,'True')); N=G('datastore_search?limit=500&id='+res['id'])['records']; assert len(N)==140
T=Transformer.from_crs(4326,32617,always_xy=True).transform; Z=json.load(open('area.json',encoding='utf8')); c=transform(T,Point(*Z['centre'])).buffer(Z['radius'],64); out=[]
for n in N:
    g=json.loads(n['geometry']) if isinstance(n['geometry'],str) else n['geometry']; p=transform(T,shape(g)).buffer(0); s=p.intersection(c).area/p.area; k=int(n['AREA_SHORT_CODE'] if n.get('AREA_SHORT_CODE') else re.search(r'\((\d+)\)',n['AREA_NAME'])[1])
    if s>.8: print(' ',J[k],'share inside',round(s,3))
    if s>=.95: out.append({'id':k,'name':J[k][0],'inside':round(s,3),'jobs2011':J[k][1],'growth':CITY2025/tot,'geometry':g})
json.dump(out,open('data/raw/area/jobs2011.json','w')); print('kept',[o['name'] for o in out])
