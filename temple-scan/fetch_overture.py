"""Pull one Overture Maps layer for a bounding box, straight from the public bucket.
Usage: fetch_overture.py <theme> <type> <west> <south> <east> <north> <out.parquet> [col,col,...]"""
import pyarrow.parquet as pq, pyarrow.fs as fs, pyarrow.dataset as ds, pyarrow.compute as pc, sys, os, time
from concurrent.futures import ThreadPoolExecutor
R='overturemaps-us-west-2/release/2026-12-16.0/'
theme,typ,x0,y0,x1,y1,out=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7]),sys.argv[7]
S=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),tls_ca_file_path='/root/.ccr/ca-bundle.crt') if 'tls_ca_file_path' in fs.S3FileSystem.__init__.__doc__ else fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'))
COL=sys.argv[8].split(',')+['bbox'] if len(sys.argv)>8 else None
t=time.time(); files=[f.path for f in S.get_file_info(fs.FileSelector(R+f'theme={theme}/type={typ}/')) if f.path.endswith('.parquet')]
print(len(files),'files',round(time.time()-t,1))
def scan(p):
    f=pq.ParquetFile(S.open_input_file(p)); m=f.metadata; names=[m.schema.column(i).path for i in range(m.num_columns)]
    ix={k:names.index('bbox.'+k) for k in ('xmin','xmax','ymin','ymax')}; hit=[]
    for g in range(m.num_row_groups):
        s={k:m.row_group(g).column(i).statistics for k,i in ix.items()}
        if s['xmin'].min<=x1 and s['xmax'].max>=x0 and s['ymin'].min<=y1 and s['ymax'].max>=y0: hit.append(g)
    return p,hit
with ThreadPoolExecutor(24) as ex: hits=[h for h in ex.map(scan,files) if h[1]]
print([(os.path.basename(p)[:12],len(g)) for p,g in hits],round(time.time()-t,1))
import pyarrow as pa
tabs=[]
for p,g in hits:
    f=pq.ParquetFile(S.open_input_file(p)); tb=f.read_row_groups(g,columns=COL); b=tb['bbox'].combine_chunks()
    m=pc.and_(pc.and_(pc.less_equal(b.field('xmin'),x1),pc.greater_equal(b.field('xmax'),x0)),pc.and_(pc.less_equal(b.field('ymin'),y1),pc.greater_equal(b.field('ymax'),y0)))
    tabs.append(tb.filter(m))
tb=pa.concat_tables(tabs); pq.write_table(tb,out); print(tb.num_rows,'rows',round(time.time()-t,1)); print(tb.schema.names)
