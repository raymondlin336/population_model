"""Download City of Toronto records that state facts about single buildings. Usage: fetch.py <what>"""
import sys,json,urllib.request,urllib.parse
A='https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/'
def g(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-script'}),timeout=60))['result']
def table(p): return next(r['id'] for r in g(A+'package_show?id='+p)['resources'] if r.get('datastore_active'))
def rows(p,f=None,step=5000):
    q={'id':table(p),'limit':step}; q.update({'filters':json.dumps(f)} if f else {}); out=[]
    while True:
        d=g(A+'datastore_search?'+urllib.parse.urlencode({**q,'offset':len(out)})); out+=d['records']
        if len(out)>=d['total'] or not d['records']: assert len(out)==d['total'],(p,len(out),d['total']); return out
POST={'a':['M4S','M4P'],'b':['M4R','M5P'],'c':['M5N','M4N','M4V'],'d':['M4G','M4T','M5M']}
w=sys.argv[1]
r=rows('building-permits-cleared-permits',{'POSTAL':POST[w[-1]]}) if w.startswith('cleared') else rows('building-permits-active-permits',{'POSTAL':sum(POST.values(),[])}) if w=='active' else rows(w)
json.dump(r,open(f'data/raw/known/{w}.json','w')); print(w,len(r),flush=True)
