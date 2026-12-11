# Druhy model: icetime (-T net) nad .asc. Pro kazdy kruh vezme lcout jedne LC kruhu (poloha z bitcheck/icebox_vlog),
# icetime rozrizne smycku na tomto netu ("loop-start") a vypise cestu kolem; T = 2 * (prichod - 1e6 ns).
import re, sys, subprocess, os
sys.argv += []
S = sys.argv[1]
exec(open('bitcheck.py').read().split("print(f'{S}: LUT")[0])   # znovupouzije parser a SCC
iv = open(f'out/{S}.icetime.v').read()
env = dict(os.environ)
for comp in sorted(sccs, key=len):
    x, y, i = lut[comp[0]][0]
    m = re.search(rf'\) lc40_{x}_{y}_{i} \((.*?)\);', iv, re.S)
    net = re.search(r'\.lcout\((net_\d+)\)', m.group(1)).group(1)
    out = subprocess.run(['icetime','-d','up5k','-P','sg48','-p','ring.pcf','-T',net,f'out/{S}.asc'],capture_output=True,text=True).stdout
    arr = [float(a) for a in re.findall(r'^(\d+\.\d+) ns net_', out, re.M)]
    hops = re.findall(r'\((\w+)\) \S+ -> \S+: ([\d.]+) ns', out)
    lc = sum(float(d) for t,d in hops if t=='LogicCell40'); wire = sum(float(d) for t,d in hops if t!='LogicCell40')
    types = {}
    for t,d in hops: types[t] = types.get(t,0)+1
    open(f'out/{S}.icetime_N{len(comp)}.txt','w').write(out)
    print(f'N={len(comp):3d} net={net} LC={lc:.3f} spoje={wire:.3f} T={2*(lc+wire):.3f} ns F={1e3/(2*(lc+wire)):.2f} MHz hops={types}')
