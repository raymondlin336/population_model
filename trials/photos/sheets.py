"""Clue sheets for the photo trial: the same rows as the main run, in 8 parts, with and without a photo note."""
import json,glob,random,os,shutil,sys
Q=sys.argv[1]; R={r['id']:r for r in json.load(open('trials/photos/pick.json')) if os.path.exists(f"trials/photos/img/{r['id']}.jpg")}
rows={};head=None
for f in glob.glob('ai/sheets/full*.txt'):
    L=open(f,encoding='utf8').read().splitlines(); head=L[0]; rows.update({int(l.split('|')[0]):l for l in L[1:] if l})
# house-sized rows have a shorter form; rebuild them the long way
C={c['id']:c for c in json.load(open('ai/clues.json',encoding='utf8'))}
for i in R:
    if i not in rows:
        r=C[i]; rows[i]='|'.join(str(v) for v in(i,' + '.join(f'{a} x {h} ({x})' for a,h,x in r['pieces'][:12]),r['lots'],r['touch'],r['addr'],r['near'],r['place'],r['biz'],r['lic'],'drawings' if r['newer'] else 'scan',r['open']))
ids=sorted(R); random.seed(5); random.shuffle(ids); n=8; b=open('ai/Brief.md',encoding='utf8').read().split('## Answers for a `small` sheet')[0]
where=lambda r:'centre' if r['pano'] or abs(r['off'])<10 else ('right' if r['off']>0 else 'left')+(' edge' if abs(r['off'])>25 else ' of centre')
P="""
## The photo
Each building has one street photo, `img/<id>.jpg`. Open every photo (Read) before judging its building. The sheet's last column gives the year it was taken, how far away the building is, and where in the picture it should be. That position comes from GPS and can be a little off, so match the picture with the footprint, height and address. Other buildings may be in view: judge only the right one. Use what you see: storeys, shopfronts, signs, balconies, doorbells, school or church features, building work. Old photos may show shops that have changed. If the photo is blocked, dark or shows the wrong place, ignore it.
Add one more column at the end of each answer row, `photo`: `useful`, `some` or `useless`.
"""
for lab in('with','without'):
    d=f'{Q}/{lab}'; os.makedirs(d+'/img' if lab=='with' else d,exist_ok=True); open(d+'/Brief.md','w',encoding='utf8').write(b+(P if lab=='with' else ''))
    for k in range(n):
        with open(f'{d}/part{k+1}.txt','w',encoding='utf8') as f:
            f.write(head+('|photo' if lab=='with' else '')+'\n')
            for i in ids[k::n]:
                r=R[i]; f.write(rows[i]+(f"|{r['year']}, {r['dist']} m away, {where(r)}" if lab=='with' else '')+'\n')
                if lab=='with': shutil.copy(f'trials/photos/img/{i}.jpg',f'{d}/img/{i}.jpg')
print('buildings',len(ids),'per part',len(ids[0::n]),'not in the long sheets before',sum(C[i]['small'] for i in ids))
