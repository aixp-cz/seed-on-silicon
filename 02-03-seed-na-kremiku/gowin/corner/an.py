import re
s=open('out/c.sdf').read()
ic={};cell={}
for m in re.finditer(r'\(INTERCONNECT (\S+) (\S+) \((\d+):(\d+):(\d+)\) \((\d+):(\d+):(\d+)\)\)',s):
    ic[(m.group(1).replace('\\',''),m.group(2).replace('\\',''))]=tuple(int(x) for x in m.group(3,4,5))
for m in re.finditer(r'\(INSTANCE ([^)]*)\)\s*\(DELAY\s*\(ABSOLUTE\s*((?:\(IOPATH[^\n]*\n\s*)+)',s):
    inst=m.group(1).replace('\\','')
    for p in re.finditer(r'\(IOPATH (\S+) (\S+) \((\d+):(\d+):(\d+)\)',m.group(2)):
        cell[(inst,p.group(1),p.group(2))]=tuple(int(x) for x in p.group(3,4,5))
L=open('out/c.pnr.log').read().split('\n')[294:542]
steps=[];cur=None
for l in L:
    l=l[6:] if l.startswith('Info: ') else l
    m=re.match(r'\s+(clk-to-q|routing|logic|setup)\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(Source|Net) (\S+)',l)
    if m: cur=[m.group(1),float(m.group(2)),m.group(5),None];steps.append(cur);continue
    m=re.match(r'\s+Sink (\S+)',l)
    if m and cur: cur[3]=m.group(1)
tot={k:[0,0,0] for k in ('clkq','logic','route','setup')};rows=[];prevsink=None;prevnet=None
agg={}
for typ,d,name,sink in steps:
    if typ=='clk-to-q':
        inst,pin=name.rsplit('.',1);v=cell[(inst,'CLK',pin)];k='clkq';lab='clk->Q'
    elif typ=='logic':
        inst,pin=name.rsplit('.',1);ipin=prevsink.rsplit('.',1)[1]
        v=cell[(inst,ipin,pin)];k='logic';ct=ipin+'->'+pin;lab=re.sub(r'.*?(ALU|MUX2_LUT5|passthrough|LUT4)',lambda m:m.group(1),inst)[:8]+' '+ct
        lab=('ALU ' if pin in ('COUT','SUM') else 'MUX ' if pin=='O' else 'LUT ')+ct
    elif typ=='routing':
        src=prevsrc.replace('.','/') if False else re.sub(r'\.([^.]+)$',r'/\1',prevsrc);snk=re.sub(r'\.([^.]+)$',r'/\1',sink);v=ic.get((src,snk))
        if v is None: v=(-1,-1,-1)
        k='route';lab='net'
    else:
        v=(None,)*3;k='setup';lab='setup'
    if typ=='clk-to-q' or typ=='logic': prevsrc=name
    if typ=='routing': prevsink=sink
    rows.append((typ,lab,d,v))
    if v[0] is not None:
        for i in range(3): tot[k][i]+=v[i]
    a=agg.setdefault((typ,lab),[0,0,0,0,0]);a[0]+=1;a[1]+=d
    if v[0] is not None:
        for i in range(3): a[2+i]+=v[i]
for r in rows:
    if r[0]!='routing' and r[2]>0.05 or r[0]=='routing' and r[2]>0: print(r)
print('agg');
for k,a in sorted(agg.items()): print(k,a)
print(tot)
