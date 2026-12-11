# Overeni kruhu primo z rozbaleneho bitstreamu (gowin_unpack -> out/unpack.v)
import re, json, sys
P = sys.argv[1] if len(sys.argv)>1 else 'ring'; U = 'unpack' if P=='ring' else 'unpack_'+P.split('_')[1]
NS=[3,5,9,17,33,65]
v=open(f'out/{U}.v').read()
defs=dict(re.findall(r'^`define (\S+) (\S+)', v, re.M))
def res(x):
    n=0
    while x in defs and n<10: x=defs[x]; n+=1
    return x
v=re.sub(r'`(\w+)', lambda m: res(m.group(1)), v)
fwd={}
for d,s in re.findall(r'^assign (\S+) = (\S+);', v, re.M): fwd.setdefault(s,[]).append(d)
luts={}; pin2lut={}
for name,body,init in re.findall(r'LUT4 (\S+) \((.*?)\);\ndefparam \1\.INIT = 16\'h([0-9a-f]{4});', v, re.S):
    ports=dict(re.findall(r'\.(\w+)\((\S+?)\)', body)); I=int(init,16)
    dep=[i for i in range(4) if any(((I>>x)&1)!=((I>>(x^(1<<i)))&1) for x in range(16))]
    luts[name]=(ports,init,dep)
    for i in dep: pin2lut.setdefault(ports[f'I{i}'],[]).append((name,i))
clkpins=set(re.findall(r'\.CLK\((\S+?)\)', v))
F2lut={p[0]['F']:n for n,p in luts.items()}
def reach(w):
    seen={w}; st=[w]; out=[]; clk=[]
    while st:
        x=st.pop()
        out+=pin2lut.get(x,[])
        if x in clkpins and x!=w: clk.append(x)
        for y in fwd.get(x,[]):
            if y not in seen: seen.add(y); st.append(y)
    return out, clk
cells=json.load(open(f'out/{P}.pnr.json'))['modules']['top']['cells']
def lutname(bel):
    m=re.match(r'X(\d+)Y(\d+)/LUT(\d)',bel); x,y,n=map(int,m.groups()); return f'R{y+1}C{x+1}_LUT4_{n}'
for k,N in enumerate(NS):
    start=lutname(cells[f'r{k}.u0']['attributes']['NEXTPNR_BEL'])
    belset={lutname(cells[c]['attributes']['NEXTPNR_BEL']) for c in cells if c.startswith(f'r{k}.')}; vis=set()
    cur=start; steps=0; ok=True; inits=[]; branch=0
    while True:
        ports,init,dep=luts[cur]; inits.append(init); vis.add(cur)
        nxt,clk=reach(ports['F'])
        branch=max(branch,len(nxt))
        if len(nxt)!=1: ok=False; print(' rozvetveni',cur,nxt,clk); 
        cur=nxt[0][0]; steps+=1
        if cur==start or steps>200: break
    print(f'N={N}: kruh v bitstreamu ma {steps} LUT, uzavren={cur==start}, jednoznacny={ok}, INIT: {sorted(set(inits))} ({inits.count("7777")}x NAND), LUT == BEL z pnr.json: {vis==belset}')
