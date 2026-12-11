# Kontrola z bitstreamu: icebox_vlog netlist (.asc -> verilog) -> graf LUT->LUT, silne souvisle komponenty = kruhy.
import re, sys
from collections import defaultdict
S = sys.argv[1]
src = open(f'out/{S}.vlog.v').read()
lut = {}; alias = {}
for m in re.finditer(r'assign (n\d+) = /\* LUT\s+(\d+)\s+(\d+)\s+(\d+) \*/ ([^;]*);', src):
    lut[m.group(1)] = (tuple(int(x) for x in m.group(2,3,4)), m.group(5), re.findall(r'n\d+', m.group(5)))
for m in re.finditer(r'assign (n\d+) = (n\d+);', src): alias[m.group(1)] = m.group(2)
def res(n):
    while n in alias: n = alias[n]
    return n
users = defaultdict(list)
for o, (loc, e, ins) in lut.items():
    for i in ins: users[res(i)].append(o)
# FF hodinove vstupy (kdo je taktovan kruhem)
clk_users = defaultdict(int)
for m in re.finditer(r'always @\(posedge (n\d+)\)', src): clk_users[res(m.group(1))] += 1
sys.setrecursionlimit(10000)
idx = {}; low = {}; stk = []; on = set(); sccs = []; c = [0]
def sc(v):
    idx[v] = low[v] = c[0]; c[0] += 1; stk.append(v); on.add(v)
    for w in users[v]:
        if w not in idx: sc(w); low[v] = min(low[v], low[w])
        elif w in on: low[v] = min(low[v], idx[w])
    if low[v] == idx[v]:
        comp = []
        while True:
            w = stk.pop(); on.discard(w); comp.append(w)
            if w == v: break
        if len(comp) > 1 or v in users[v]: sccs.append(comp)
for v in lut:
    if v not in idx: sc(v)
print(f'{S}: LUT v bitstreamu {len(lut)}, cyklickych komponent {len(sccs)}')
for comp in sorted(sccs, key=len):
    cs = set(comp)
    exprs = defaultdict(int)
    for v in comp: exprs[re.sub(r'n\d+', 'n', lut[v][1])] += 1
    fan = [len([u for u in users[v] if u in cs]) for v in comp]
    ext = sum(len([u for u in users[v] if u not in cs]) for v in comp)
    clk = sum(clk_users[v] for v in comp)
    tiles = len(set(lut[v][0][:2] for v in comp))
    print(f'  N={len(comp):3d} vyrazy={dict(exprs)} fanout_v_kruhu={set(fan)} LUT_mimo_kruh={ext} FF_clk={clk} dlazdic={tiles}')
