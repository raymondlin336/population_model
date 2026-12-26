"""Download census tracts, small census areas and addresses around the centre in area.json. Run from the area's folder."""
import sys,json,csv,io,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
raw=lambda u,h={}:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-script',**h}),timeout=80).read()
B='https://geo.statcan.gc.ca/geo_wa/rest/services/2021/Digital_boundary_files/MapServer'
A='https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/'
BOX=json.load(open('area.json',encoding='utf8'))['census_box']
def census(name):
    layers={l['id']:l['name'] for l in json.loads(raw(B+'?f=json'))['layers']}
    lid={'ct':next(i for i,n in layers.items() if 'lct_' in n),'da':12}[name]; print(name,lid,layers[lid])
    q={'geometry':BOX,'geometryType':'esriGeometryEnvelope','inSR':4326,'outSR':4326,'spatialRel':'esriSpatialRelIntersects','outFields':'*','f':'geojson'}
    g=json.loads(raw(f'{B}/{lid}/query?'+urllib.parse.urlencode(q))); ids=[f['properties']['DGUID'].replace('.','_') for f in g['features']]; R=[]
    for i in range(0,len(ids),40):
        t=raw('https://api.statcan.gc.ca/census-recensement/profile/sdmx/rest/data/STC_CP,DF_'+name.upper()+'/A5.'+'+'.join(ids[i:i+40])+'.1.1+4+5.1',{'Accept':'application/vnd.sdmx.data+csv;labels=both'}).decode(); R+=list(csv.DictReader(io.StringIO(t)))
    v={}
    for r in R: v.setdefault(r['REF_AREA: Reference area'].split(':')[0],{})[int(r['CHARACTERISTIC: Characteristic'].split(':')[0])]=float(r['OBS_VALUE'] or 0)
    for f in g['features']:
        c=v.get(f['properties']['DGUID'].replace('.','_'),{}); f['properties'].update(people=c.get(1),homes=c.get(4),lived_in=c.get(5))
    json.dump(g,open(f'data/raw/{name}.json','w')); print(name,len(ids),'missing',sum(f['properties']['homes'] is None for f in g['features']),g['features'][0]['properties'])
def address(w):
    get=lambda u:json.loads(raw(u))['result']; r=next(x['id'] for x in get(A+'package_show?id=address-points-municipal-toronto-one-address-repository')['resources'] if x.get('datastore_active'))
    q=lambda o:get(A+'datastore_search?'+urllib.parse.urlencode({'id':r,'limit':4000,'offset':o,'filters':json.dumps({'WARD':[w]})}))
    d=q(0); out=d['records']
    with ThreadPoolExecutor(3) as x:
        for z in x.map(q,range(4000,d['total'],4000)): out+=z['records']
    assert len(out)==d['total']; json.dump(out,open(f'data/raw/addr{w}.json','w')); print('ward',w,len(out))
address(sys.argv[1]) if sys.argv[1].isdigit() else census(sys.argv[1])
