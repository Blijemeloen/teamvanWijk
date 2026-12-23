# bestandslijst van de openbare dataset (alleen namen en groottes)
import sys,json,urllib.request
B='https://huggingface.co/api/datasets/syncster-data/historical-market-data/tree/main/'
def lijst(p):
    u=B+p+'?limit=1000';uit=[]
    while u:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-client'}),timeout=60)
        uit+=json.loads(r.read());l=r.headers.get('Link') or '';u=l.split('<')[1].split('>')[0] if 'rel="next"' in l else None
    return uit
for p in sys.argv[1:]:
    L=lijst(p);print(p,len(L),'items',round(sum(x.get('size',0) for x in L)/1e6,1),'MB')
    for x in L[:12]: print('   ',x['type'],x['path'],round(x.get('size',0)/1e6,2),'MB')
