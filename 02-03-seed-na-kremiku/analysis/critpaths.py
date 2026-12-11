import re,sys,collections
D='../board/out/s%d_f96.log'
def bit(n):
    m=re.search(r'_Q_(\d+)_D',n)
    if m: return int(m.group(1))
    if re.search(r'_Q_D',n): return 0
    return None
def parse(s):
    try: L=open(D%s,encoding='utf-8',errors='replace').read().split('\n')
    except: return None
    i=None
    for k,l in enumerate(L):
        if "Critical path report for clock 'clkf'" in l: i=k
    if i is None: return None
    src=end=None;ncell=0;carry=0;tot=None;lg=rt=None;endnet=None
    for l in L[i+1:]:
        if l.startswith('Info: Critical path report'): break
        m=re.match(r'Info:\s+(clk-to-q|logic|routing|setup)\s+([\d.]+)\s+([\d.]+)\s+(Source|Net)\s+(\S+)',l)
        if m:
            t,_,tt,kind,nm=m.groups(); tot=float(tt)
            if t=='clk-to-q': src=nm.split('.O')[0] if nm.endswith('.O') else nm
            if t in('clk-to-q','logic'): ncell+=1
            if t=='logic' and nm.endswith('.COUT'): carry+=1
            if t=='setup': end=nm.rsplit('.',1)[0]
        m=re.match(r'Info: ([\d.]+) ns logic, ([\d.]+) ns routing',l)
        if m: lg,rt=float(m[1]),float(m[2])
    fm=None
    for l in L:
        m=re.search(r"Max frequency for clock\s+'clkf': ([\d.]+) MHz",l)
        if m: fm=float(m[1])
    return dict(seed=s,fmax=fm,src=src,end=end,tot=tot,lg=lg,rt=rt,ncell=ncell,carry=carry)
def reg(n):
    if n is None: return None
    m=re.match(r'(fp\.\w+?)_SB_',n)
    return m.group(1) if m else n
R=[parse(s) for s in range(1,201)]
print('seed|Fmax|start|end|tot|logic|rout|cells|carry|bit_end|bit_start')
for s in [1,8,63,126,136,180,33,76,34]:
    r=R[s-1]
    if not r: print(s,'NO LOG/clkf');continue
    print(s,r['fmax'],r['src'],r['end'],r['tot'],r['lg'],r['rt'],r['ncell'],r['carry'],bit(r['end']),bit(r['src']),sep='|')
print('---all')
ok=[r for r in R if r]
print('missing',[i+1 for i,r in enumerate(R) if not r])
pairs=collections.Counter((reg(r['src']),reg(r['end'])) for r in ok)
print('pairs regs',len(pairs),pairs.most_common(10))
pairs2=collections.Counter((r['src'],r['end']) for r in ok)
print('pairs cells',len(pairs2),pairs2.most_common(5))
print('endbits',sorted(collections.Counter(bit(r['end']) for r in ok).items(),key=lambda x:str(x)))
print('startbits',sorted(collections.Counter(bit(r['src']) for r in ok).items(),key=lambda x:str(x)))
mx=max(r['fmax'] for r in ok if r['fmax'])
top=[r for r in ok if r['fmax']==mx]
print('max',mx,len(top),[r['seed'] for r in top])
for r in top: print(r['seed'],r['src'],r['end'],r['tot'],r['lg'],r['rt'],r['ncell'],r['carry'],sep='|')
print('top pairs',collections.Counter((reg(r['src']),reg(r['end'])) for r in top))
print('top lg/rt',collections.Counter((r['lg'],r['rt'],r['tot']) for r in top))
print('top ncell/carry',collections.Counter((r['ncell'],r['carry']) for r in top))
print('fmax dist',sorted(collections.Counter(r['fmax'] for r in ok).items(),reverse=True)[:8])
odd=[(r['seed'],r['src'],r['end']) for r in ok if reg(r['src'])!='fp.lf' or reg(r['end']) not in('fp.t','fp.r')]
print('odd',len(odd),odd[:30])
print('start regs',collections.Counter(reg(r['src']) for r in ok),'end regs',collections.Counter(reg(r['end']) for r in ok))
