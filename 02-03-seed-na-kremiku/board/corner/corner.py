import re,subprocess,os
os.environ['PATH']="D:/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin;D:/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/lib;"+os.environ['PATH']
tf=open('D:/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/share/icebox/timings_up5k.txt').read()
db={};cur=None
for ln in tf.splitlines():
    p=ln.split()
    if not p: continue
    if p[0]=='CELL': cur=p[1]
    elif p[0]=='IOPATH' and '*' not in ln: db[(cur,p[1],p[2])]=([float(x) for x in p[3].split(':')],[float(x) for x in p[4].split(':')])
    elif p[0]=='SETUP' and cur=='LogicCell40': db[('S',p[1],p[2])]=([float(x) for x in p[3].split(':')],)
meas={1:106.5,8:117.0,136:97.5,180:96.0,126:97.5}
rep={1:49.50,8:54.45,136:51.03,180:46.29,126:46.29}
res={}
for S in (1,8,136,180,126):
    log=open(f'out/s{S}_f96.log').read()
    cp=log.split("Critical path report for clock 'clkf'")[1].split("Critical path report for clock 'clk'")[0]
    last=re.findall(r'routing\s+([\d.]+)\s+[\d.]+ Net \S+ \((\d+),(\d+)\) -> \((\d+),(\d+)\)\s+Info:\s+Sink \S+\.(\w+)\n',cp)[-1]
    frout=float(last[0]); ex,ey=last[1],last[2]; snk=last[5].lower()
    setup_np=float(re.search(r'setup\s+([\d.]+)',cp).group(1))
    iv=open(f'corner/s{S}.v').read()
    mm=re.search(rf'\) lc40_{ex}_{ey}_7 \((.*?)\);',iv,re.S)
    net=re.search(r'\.lcout\((net_\d+)\)',mm.group(1)).group(1)
    out=subprocess.run(['icetime','-d','up5k','-P','sg48','-p','top.pcf','-T',net,f'out/s{S}_f96.asc'],capture_output=True,text=True).stdout
    open(f'corner/ice_path_s{S}.txt','w').write(out)
    els=re.findall(r'^\s+(\S+) \((\w+)\) (\[clk\]|\S+)(?: -> (\S+))?:? ?(?:->)? ?(\S+)?',out,re.M)
    items=[]
    for ln in out.splitlines():
        m=re.match(r'\s+\S+ \((\w+)\) (.*?): ([\d.]+) ns',ln)
        if not m or 'setup' in m.group(2): continue
        t,arc,d=m.group(1),m.group(2),float(m.group(3))
        if t=='LogicCell40':
            if arc.startswith('[clk]'): key=('LogicCell40','posedge:clk','lcout'); cat='clkq'
            else:
                a,b=re.match(r'(\S+) -> (\S+)',arc).groups(); key=('LogicCell40',a,b); cat='carry' if 'carry' in b else 'lut'
        elif t=='ICE_CARRY_IN_MUX': key=(t,'carryinitin','carryinitout'); cat='carry'
        else: key=(t,'I','O'); cat='route'
        items.append((cat,key,d))
    tot_ice=sum(d for _,_,d in items)
    R={}
    for mode in ('worst','avg'):
        for c in range(3):
            comp={'clkq':0,'lut':0,'carry':0,'route':0,'setup':0}
            for cat,key,d in items:
                r,f=db[key]; v=max(r[c],f[c]) if mode=='worst' else (r[c]+f[c])/2
                comp[cat]+=v/1000
            su=db[('S','posedge:in%s'%snk[-1],'posedge:clk')][0][c], db[('S','negedge:in%s'%snk[-1],'posedge:clk')][0][c]
            comp['setup']=(max(su) if mode=='worst' else sum(su)/2)/1000
            R[(mode,c)]=comp
    # final routing: unknown composition -> same as icetime routing ratio
    for k,comp in R.items():
        c=k[1]
        # max-corner worst reference ratio
        ref=R[('worst',2)]['route']; 
        comp['route_ratio']=comp['route']/R[(k[0],2)]['route'] if False else None
    # add final hop (frout in max, nextpnr): scaled by corner route ratio of same mode
    for k,comp in R.items():
        sc=comp['route']/R[('worst',2)]['route'] if k[0]=='worst' else comp['route']/R[('worst',2)]['route']
        comp['route']+=frout*sc
    res[S]=(R,tot_ice,frout,setup_np,items[-1][1])
    Tm=sum(R[('worst',2)][x] for x in ('clkq','lut','carry','route','setup'))
    print(S,'icetime_path_nofinal %.3f'%tot_ice,'final_route %.2f setup_np %.2f'%(frout,setup_np),'last',items[-1],'nitems',len(items),'T_max_worst %.3f -> %.2f MHz (nextpnr %.2f)'%(Tm,1000/Tm,rep[S]))
import pickle;pickle.dump(res,open('corner/res.pkl','wb'))
print()
for mode in ('worst','avg'):
  print('mode',mode)
  print('seed rep  | Fmax max/typ/min | typ/max min/max | meas  meas/typ meas/min')
  for S,(R,*_ ) in res.items():
    T=[sum(R[(mode,c)][x] for x in ('clkq','lut','carry','route','setup')) for c in range(3)]
    F=[1000/t for t in T]
    print(f'{S:4d} {rep[S]:5.2f} | {F[2]:.2f} {F[1]:.2f} {F[0]:.2f} | {F[1]/F[2]:.3f} {F[0]/F[2]:.3f} | {meas[S]:6.1f} {meas[S]/F[1]:.3f} {meas[S]/F[0]:.3f}')
  for S,(R,*_ ) in res.items():
    print(S,mode,' '.join(f"{x}: {R[(mode,2)][x]:.2f}/{R[(mode,1)][x]:.2f}/{R[(mode,0)][x]:.2f} ({R[(mode,2)][x]/R[(mode,1)][x]:.2f})" for x in ('clkq','lut','carry','route','setup')))
