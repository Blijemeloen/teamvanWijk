# Zet TVW-ORB.mq5 om naar C++, zodat precies dezelfde EA-code op echte ticks kan draaien (sim.cpp). python3 naar_cpp.py <TVW-ORB.mq5> <ea.inc>
import re,sys
s=open(sys.argv[1],encoding='utf-8').read()
s=re.sub(r'^#property.*$|^#include.*$|^input group.*$','',s,flags=re.M)
s=re.sub(r'^input (?=\w)','',s,flags=re.M)
TYPES='string|double|long|int|bool|ulong|Kaars|MqlRates|MqlCalendarValue|datetime'
s=re.sub(r'(const )?\b(%s) &(\w+)\[\]'%TYPES,lambda m:(m[1] or '')+'Arr<'+m[2]+'> &'+m[3],s) # array als argument
def decl(m): # losse arrays zonder maat in een declaratie apart zetten
    d,delen,diep,cur=[],[],0,''
    for c in m[3]:
        if c in '({[':diep+=1
        if c in ')}]':diep-=1
        if c==','and diep==0:delen.append(cur);cur=''
        else:cur+=c
    delen.append(cur);dyn=[x.strip()[:-2] for x in delen if x.strip().endswith('[]')];rest=[x for x in delen if not x.strip().endswith('[]')]
    return m[1]+((m[2]+' '+','.join(rest)+';') if rest else '')+'Arr<'+m[2]+'> '+','.join(dyn)+';'
s=re.sub(r'((?:^|(?<=[;{(\n]))\s*)(%s) ([^;()=]*\w\[\][^;()]*|[^;()]*,\w+\[\][^;()]*);'%TYPES,decl,s)
s=s.replace('const string STATUS[]=','const string STATUS[8]=')
voor,na=s.split('//--- EINDE ZUIVER')
KOPREGEL=r'^((?:%s|void) \w+\([^\n]*?\))\{'%TYPES
proto=[m[1]+';' for m in re.finditer(KOPREGEL,na,flags=re.M)]
na=re.sub(KOPREGEL,lambda m:re.sub(r'(\w)=[^,()]+',r'\1',m[1])+'{',na,flags=re.M) # standaardwaarden alleen in de aankondiging
open(sys.argv[2],'w',encoding='utf-8').write(voor+'\n'.join(proto)+'\n'+na)
