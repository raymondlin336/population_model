"""Overture Maps places (December 2026) around Yonge and Eglinton -> data/raw/clues/overture.json. Free, no account.
Reads only the parts of the public files whose box covers the area."""
import json,sys,concurrent.futures as cf
import pyarrow.fs as fs,pyarrow.parquet as pq,pyarrow.compute as pc
REL='2026-12-16.0'; X0,Y0,X1,Y1=-79.4225,43.689,-79.3745,43.7245
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',connect_timeout=30,request_timeout=300); D=f'overturemaps-us-west-2/release/{REL}/theme=places/type=place'
files=[f.path for f in s3.get_file_info(fs.FileSelector(D)) if f.size]
def one(p):
    f=pq.ParquetFile(s3.open_input_file(p)); m=f.metadata; ix={m.schema.column(i).path:i for i in range(m.num_columns)}; hit=[]
    for g in range(m.num_row_groups):
        r=m.row_group(g); s={k:r.column(ix['bbox.'+k]).statistics for k in('xmin','xmax','ymin','ymax')}
        if s['xmin'].min<=X1 and s['xmax'].max>=X0 and s['ymin'].min<=Y1 and s['ymax'].max>=Y0: hit.append(g)
    out=[]
    for g in hit:
        cols=[c for c in('id','bbox','names','categories','basic_category','taxonomy','confidence','operating_status','addresses','sources','brand') if c in f.schema_arrow.names]
        t=f.read_row_group(g,columns=cols); b=t['bbox']; q=lambda k:pc.struct_field(b,k)
        t=t.filter(pc.and_(pc.and_(pc.greater(q('xmin'),X0),pc.less(q('xmin'),X1)),pc.and_(pc.greater(q('ymin'),Y0),pc.less(q('ymin'),Y1)))); out+=t.to_pylist()
    return p[-60:-50],len(hit),out
R=[]
with cf.ThreadPoolExecutor(3) as e:
    for n,h,o in e.map(one,files):
        if h: print(n,'parts read',h,'places',len(o),flush=True)
        R+=o
json.dump(R,open('data/raw/clues/overture.json','w',encoding='utf8'),ensure_ascii=False,default=str); print('places',len(R))
