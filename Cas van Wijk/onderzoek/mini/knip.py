# optiestromen van gekozen onderliggende waarden uit de grote bestanden halen
import pyarrow.parquet as pq,pyarrow.compute as pc,pyarrow as pa,glob,sys,os
from concurrent.futures import ProcessPoolExecutor
U=os.environ['WERKMAP'].rstrip('/')+'/'+'r109/'
W='SPY QQQ SPX SPXW NDX NDXP XSP IWM RUT DIA DJX VIX VIXW UVXY SQQQ TQQQ XLK SMH XLF HYG TLT GLD SLV GDX IAU UUP USO IBIT ETHA BITO MSTR COIN MARA FXI EEM EWG AAPL MSFT NVDA AMZN META GOOG GOOGL TSLA AMD NFLX AVGO PLTR BABA BA DIS GME IBM INTC JPM KO MCD NKE QCOM XOM V WMT PFE BAC T ARM ASML ZM RACE'.split()
def doe(f):
    p=pq.ParquetFile(f);uit=[]
    for g in range(p.metadata.num_row_groups):
        k=[i for i in range(p.metadata.num_columns) if p.metadata.row_group(g).column(i).path_in_schema=='symbol'][0]
        s=p.metadata.row_group(g).column(k).statistics
        if s and s.has_min_max and not any(s.min<=w<=s.max for w in W): continue
        t=p.read_row_group(g);t=t.filter(pc.is_in(t['symbol'],value_set=pa.array(W,t['symbol'].type)))
        if t.num_rows: uit.append(t)
    return pa.concat_tables(uit) if uit else None
if __name__=='__main__':
    F=sorted(glob.glob(U+'ruw/flow5/*.parquet'))
    with ProcessPoolExecutor(4) as E: T=[t for t in E.map(doe,F) if t is not None]
    T=pa.concat_tables(T);d=T.to_pandas();d['ts']=d.ts.dt.tz_localize(None).astype('datetime64[s]').astype('int64');os.makedirs(U+'k/flow',exist_ok=True)
    for s,g in d.groupby('symbol'):
        g=g.sort_values('ts');g.drop(columns='symbol').to_parquet(f'{U}k/flow/{s}.parquet')
        import pandas as pd
        print(s.ljust(6),len(g),str(pd.to_datetime(g.ts.iloc[0],unit='s')),str(pd.to_datetime(g.ts.iloc[-1],unit='s')),'premie/dag (mln) %.1f'%((g.call_premium+g.put_premium).sum()/max(1,g.ts.floordiv(86400).nunique())/1e6),'aandeel met kant %.2f'%((g.call_ask_volume+g.call_bid_volume+g.put_ask_volume+g.put_bid_volume).sum()/(g.call_volume+g.put_volume).sum()),flush=True)
