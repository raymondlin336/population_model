"""Grade two sets of answers on the same buildings. python trials/compare.py <with folder> <without folder> <out.json>"""
import os,csv,glob,json,sys,collections,statistics as st
sys.path.insert(0,'ai'); import labels; X={p['id']:len(p['addr']) for p in json.load(open('data/pieces.json',encoding='utf8'))}; B={b['id']:b for b in json.load(open('data/buildings.json',encoding='utf8'))}
J=lambda f:json.load(open(f,encoding='utf8')); K={r['id']:r for r in J('baseline/known.json')}; G=('house','apartment','business or mixed','institution')
def load(d):
    A={}
    for f in sorted(glob.glob(d+'/part*.csv')):
        for r in csv.DictReader(open(f,encoding='utf-8-sig')):
            s=[float(r[k]) for k in('homes_pct','shops_pct','office_pct','institution_pct','other_pct')]; i=int(r['id']); assert abs(sum(s)-100)<.6 and i not in A,(f,i)
            homes=float(r['homes']); g=labels.group(labels.use(s,homes,X[i],B[i]['h'],B[i]['floor']))
            A[i]=dict(g=g,homes=homes,jobs=float(r['jobs']),conf=r['confidence'].strip(),photo=(r.get('photo') or '').strip(),why=r['why'],s=s)
    return A
W,O=load(sys.argv[1]),load(sys.argv[2]); print('with',len(W),'without',len(O)); assert set(W)==set(O)
kg=lambda i:'business or mixed' if K[i]['use'] in('mixed','business') else K[i]['use']; I=[i for i in W if K[i]['use']]
def sc(A,S): e={g:[sum(A[i]['g']==g==kg(i) for i in S),sum(kg(i)==g for i in S)] for g in G}; return {'right':round(sum(v[0] for v in e.values())/len(S),3),'average of groups':round(st.mean(v[0]/v[1] for v in e.values() if v[1]),3),'each':e}
def pair(n,S): f=[i for i in S if W[i]['g']==kg(i)!=O[i]['g']]; b=[i for i in S if O[i]['g']==kg(i)!=W[i]['g']]; print('\n'+n,len(S),'\n  with   ',sc(W,S),'\n  without',sc(O,S),'\n  fixed',len(f),'broken',len(b)); return f,b
f,b=pair('ALL',I); P='photo' in sys.argv[1]
if P:
    Y={r['id']:r for r in J('trials/photos/pick.json')}; pair('photos before 2019',[i for i in I if Y[i]['year']<2019]); pair('2019 and later',[i for i in I if Y[i]['year']>=2019]); print('\nphoto rated',collections.Counter(W[i]['photo'] for i in W))
    for q in('useful','some','useless'): pair('rated '+q,[i for i in I if W[i]['photo']==q])
H=[i for i in W if K[i]['homes'] and K[i]['homes_source']!='house type on permit' and not K[i]['shape_outdated']]
for n,A in(('with',W),('without',O)): m=[abs(A[i]['homes']-K[i]['homes'])/K[i]['homes'] for i in H]; print('homes',n,len(H),'typical miss',round(st.median(m),3),'within 25%',sum(x<=.25 for x in m),'total',round(sum(A[i]['homes'] for i in H)),'real',sum(K[i]['homes'] for i in H))
print('jobs total with',round(sum(a['jobs'] for a in W.values())),'without',round(sum(a['jobs'] for a in O.values())))
for n,L in(('FIXED',f),('BROKEN',b)): print('\n'+n); [print('  ',K[i]['address'][:26],'| record',K[i]['use'],K[i]['use_year'],'| without',O[i]['g'],'| with',W[i]['g'],'|',W[i]['why'][:95]) for i in L]
json.dump({'with':sc(W,I),'without':sc(O,I),'fixed':len(f),'broken':len(b)},open(sys.argv[3],'w'),indent=1)
