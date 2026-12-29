from history_frames import duckdb
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,re,tempfile,hashlib,json,sys
OUT=Path('market_data/pre_seed_06/repair')
OUT.mkdir(exist_ok=True)
REV='c3caa828b462249015462ef9a13f20271fe1b873'
def get_month(month):
    url=f'https://huggingface.co/datasets/Ashutosh53/OHLCV-1m/resolve/{REV}/data/ohlcv_{month}.parquet'
    dest=OUT/f'AAPL_{month}.parquet'
    if dest.exists():return
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        def get(bounds):
            a,b=bounds
            key=Path(tmp)/f'{a}_{b}'
            header=key.with_suffix('.header')
            subprocess.run(['curl.exe','-fsSL','--range',f'{a}-{b}','--max-filesize','30000000','--retry','2','--max-time','60',url,'-D',str(header),'-o',str(key)],check=True)
            i,j,n=map(int,re.findall(r'content-range: bytes (\d+)-(\d+)/(\d+)',header.read_text().lower())[-1])
            data=key.read_bytes()
            assert len(data)==j+1-i and (a=='' or (i,j)==bounds)
            return i,data,n
        i,end,n=get(('',65536))
        assert end[-4:]==b'PAR1'
        if int.from_bytes(end[-8:-4],'little')+8>len(end):
            i,end,n=get(('',int.from_bytes(end[-8:-4],'little')+8))
        tmpfile=Path(tmp)/'layout.parquet'
        with tmpfile.open('wb') as f:
            f.write(b'PAR1')
            f.seek(i)
            f.write(end)
        db=duckdb.connect(config={'threads':1})
        try:
            meta=db.execute("""select row_group_id,least(dictionary_page_offset,data_page_offset),total_compressed_size,path_in_schema,
                        stats_min_value,stats_max_value from parquet_metadata(?)""",[str(tmpfile)]).fetchall()
            def patch(ranges):
                with tmpfile.open('r+b') as out,ThreadPoolExecutor(4) as executor:
                    for offset,block,total in executor.map(get,ranges):
                        assert n==total
                        out.seek(offset)
                        out.write(block)
            patch([(a,a+b-1) for _,a,b,k,lo,hi in meta if k=='ticker' and lo<='AAPL.O' and hi>='AAPL'])
            offsets=db.execute("""select ticker,min(file_row_number),max(file_row_number),count(*) from read_parquet(?,file_row_number=true)
                   where ticker between 'AAPL' and 'AAPL.O' group by 1""",[str(tmpfile)]).fetchall()
            print(month,offsets,flush=True)
            groups=db.execute('select row_group_id,row_group_num_rows from parquet_metadata(?) where path_in_schema=\'ticker\' order by 1',[str(tmpfile)]).fetchall()
            start=0
            bounds=[]
            for g,count in groups:
                if any(t in ('AAPL','AAPL.O') and lo<start+count and hi>=start for t,lo,hi,_ in offsets):
                    parts=[(a,a+b-1) for group,a,b,*_ in meta if group==g]
                    bounds.append((min(parts)[0],max(parts,key=lambda p:p[1])[1]))
                start+=count
            assert bounds
            patch(bounds)
            # Read only confirmed row groups by row number.
            frames=[]
            for t,lo,hi,count in offsets:
                if t not in ('AAPL','AAPL.O'):continue
                q=db.execute("""select * from read_parquet(?,file_row_number=true) where file_row_number between ? and ? and ticker=? order by timestamp""",[str(tmpfile),lo,hi,t]).df()
                assert len(q)==count
                frames.append(q)
            import pandas as pd
            out=pd.concat(frames)
            print(out.head(1),flush=True)
            db.execute("copy out to ? (format parquet)",[str(dest)])
        finally:db.close()
if __name__=='__main__':
    for m in sys.argv[1:]:get_month(m)
