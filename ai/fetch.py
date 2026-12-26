"""Download the clues the AI sees (businesses, licences) and the map background. Usage: fetch.py osm|roads|lic08|lic12|lic15"""
import sys,json,urllib.request,urllib.parse
A='https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/'; H={'User-Agent':'research-script'}
g=lambda u:json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60))
w=sys.argv[1]; bb=json.load(open('area.json',encoding='utf8'))['clue_box']
if w in('osm','roads'):
    q=''.join(f'nwr["{k}"]({bb});' for k in('shop','amenity','office','leisure','healthcare','tourism'))+f'nwr["railway"="station"]({bb});' if w=='osm' else f'way["highway"]({bb});way["railway"~"subway|light_rail|rail"]({bb});way["leisure"~"park|pitch|garden"]({bb});way["landuse"~"grass|cemetery|recreation_ground"]({bb});'
    q=f'[out:json][timeout:50];({q});out {"center" if w=="osm" else "geom"} tags;'
    for h in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request(h,data=urllib.parse.urlencode({'data':q}).encode(),headers=H),timeout=55)); break
        except Exception as e: print(h,e)
    r=d['elements']
else:
    i=next(r['id'] for r in g(A+'package_show?id=municipal-licensing-and-standards-business-licences-and-permits')['result']['resources'] if r.get('datastore_active')); r=[]
    while True:
        d=g(A+'datastore_search?'+urllib.parse.urlencode({'id':i,'limit':5000,'offset':len(r),'filters':json.dumps({'Ward':int(w[3:])})}))['result']; r+=d['records']
        if len(r)>=d['total'] or not d['records']: break
json.dump(r,open(f'data/raw/clues/{w}.json','w')); print(w,len(r))
