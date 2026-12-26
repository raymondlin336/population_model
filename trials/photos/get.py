"""Download the picked photos and save one picture per building in trials/photos/img. 360 photos are cropped to 100 degrees facing the building."""
import json,os,io,urllib.request,concurrent.futures as cf,time
from PIL import Image
t=open('access_token.txt',encoding='utf-8-sig').read().strip(); os.makedirs('trials/photos/img',exist_ok=True); os.makedirs('data/raw/photos',exist_ok=True)
def url(u,h={},n=3):
    for k in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-script',**h}),timeout=120).read()
        except Exception as e: err=e; time.sleep(2)
    raise err
R=json.load(open('trials/photos/pick.json'))
def raw(q):
    k,p=q; f=f'data/raw/photos/{k}.jpg'
    if not os.path.exists(f):
        s='thumb_2048_url' if p else 'thumb_1024_url'; u=json.loads(url(f'https://graph.mapillary.com/{k}?fields={s}',{'Authorization':'OAuth '+t}))[s]; b=url(u)
        open(f+'.part','wb').write(b); os.replace(f+'.part',f)
    return f
bad=[]
def one(q):
    try: raw(q)
    except Exception as e: bad.append((q[0],repr(e)[:80].replace(t,'***')))
with cf.ThreadPoolExecutor(4) as e: list(e.map(one,sorted({(r['photo'],r['pano']) for r in R})))
n=0
for r in R:
    f=f"data/raw/photos/{r['photo']}.jpg"
    if not os.path.exists(f): continue
    m=Image.open(f).convert('RGB'); w,h=m.size
    if r['pano']:
        c=int(w*(.5+r['off']/360)); s=int(w*100/360/2); d=Image.new('RGB',(w*3,h)); [d.paste(m,(w*k,0)) for k in range(3)]; m=d.crop((w+c-s,int(h*.12),w+c+s,int(h*.68)))
    m.thumbnail((900,900)); m.save(f"trials/photos/img/{r['id']}.jpg",quality=85); n+=1
print('pictures',n,'of',len(R),'failed',len(bad),bad[:4])
