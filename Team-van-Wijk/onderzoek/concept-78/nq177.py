"""Run with Python, DuckDB 2.0.1 and a C++17 compiler. No raw data output."""
import duckdb, hashlib, subprocess, sys, tempfile
from pathlib import Path
src=Path(sys.argv[1]).resolve()
with src.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='7be328128862cc511b33fcf4afd350c89964eff5a37012824d5405d855c73f8b'
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'replay'
    subprocess.run(['g++','-std=c++17','-O3','nq177.cpp','-o',exe],check=True)
    db=duckdb.connect(config={'threads':1,'preserve_insertion_order':True})
    db.read_parquet(str(src)).create_view('ticks')
    with subprocess.Popen([exe],stdin=subprocess.PIPE) as p:
        db.execute(f"""copy (select ts_recv,action,side,price,size,order_id,flags
            from ticks where symbol='NQU6') to '/dev/fd/{p.stdin.fileno()}' (format csv, header false)""")
        p.stdin.close()
        if p.wait():raise RuntimeError('Replay failed')
