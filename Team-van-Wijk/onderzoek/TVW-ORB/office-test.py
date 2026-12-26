"""Run existing office test with isolated mock files and no broker."""
import os,sys,subprocess as sp,tempfile,shutil,time
from pathlib import Path
base=Path('../../../Cas van Wijk').resolve()
with tempfile.TemporaryDirectory() as tmp:
    r=Path(tmp)/'onderzoek';p=r/'checks'
    shutil.copytree(base/'onderzoek'/'checks',p)
    for sub in ['o2','data']:
        (r/sub).symlink_to(base/'onderzoek'/sub)
    (r.parent/'marktdata-mt5').symlink_to(base/'marktdata-mt5')
    app=r/'run34/app';app.mkdir(parents=True)
    (r/'run34/local').mkdir()
    prog=Path(sys.argv[1]).resolve()/'Programma'
    env=dict(os.environ,APPDATA=str(app),LOCALAPPDATA=str(r/'run34/local'),TVW_FAKE_NOW='1797595230000',START_REAL=str(int(time.time()*1000)),TVW_PROG=str(prog),TVW_SPRONG=str(r/'run34/sprong'),DEEL='kantoor')
    test=p/'orb-e2e.cjs'
    test.write_text(test.read_text().replace('chromium.launch()',"""chromium.launch({executablePath:'/usr/bin/chromium'})""").replace("const x=await live();A.equal(x.ea,null);","A.match(await deel('orb-review'),/866 trades/);const x=await live();A.equal(x.ea,null);"))
    run=['node','-r','./checks/mock/fake-clock.cjs']
    children=[]
    try:
        for args in [['checks/mock/mock-ea-fund.cjs',str(app)],['-r','./checks/mock/mock-fetch.cjs',str(prog/'bridge.cjs')]]:
            children.append(sp.Popen(run+args,cwd=r,env=env,stdout=sp.DEVNULL))
        time.sleep(6)
        assert all(x.poll() is None for x in children)
        sp.run(['node',test],cwd=r,env=env,timeout=110,check=True)
    finally:
        for x in children:x.terminate();x.wait()
