"""Download the City's 3D models into data/raw: m25.zip, m26.zip and mp26.zip (the last must be unpacked for merge.py)."""
import urllib.request,json
A='https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show?id=3d-massing'; H={'User-Agent':'research-script'}
L={x['name']:x['url'] for x in json.load(urllib.request.urlopen(urllib.request.Request(A,headers=H)))['result']['resources']}
for name,out in (('Shapefile_2025','m25'),('Shapefile_2026','m26'),('Multipatch_2026','mp26')):
    r=urllib.request.urlopen(urllib.request.Request(L[f'3DMassing{name}_WGS84.zip'],headers=H),timeout=100)
    with open(f'data/raw/{out}.zip','wb') as f:
        while (b:=r.read(1<<20)): f.write(b)
    print(out)
