# Rohy min/typ/max z timings_up5k.txt (icestorm) pro prvky smycky, ktere vypsal icetime (-T); T = sum(rise+fall) pres prvky
# (kazdy prvek za periodu prenese jednu nabeznou a jednu sestupnou hranu). icetime sam bere max(rise,fall) v rohu max.
import re, glob
tf = open('D:/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/share/icebox/timings_up5k.txt').read()
db = {}; cur = None
for ln in tf.splitlines():
    p = ln.split()
    if not p: continue
    if p[0] == 'CELL': cur = p[1]
    elif p[0] == 'IOPATH' and '*' not in ln: db[(cur, p[1], p[2])] = ([float(x) for x in p[3].split(':')], [float(x) for x in p[4].split(':')])
meas = {}
for l in open('out/table.txt'):
    m = re.match(r'(s\d)\s+(\d+) \|\s+([\d.]+)\s+\S+ \d+ \|\s+([\d.]+)', l)
    if m: meas[(m.group(1), int(m.group(2)))] = float(m.group(4))
print('seed N | T_min T_typ T_max (rise+fall) [ns] | T_icetime(2*max hrany) | typ/mer max/mer | typ: LC+spoje ps/stupen')
for S in ('s1','s2'):
    for N in (3,5,9,17,33,65):
        rep = open(f'out/{S}.icetime_N{N}.txt').read()
        tot = [0,0,0]; lcs = [0,0,0]; ice = 0
        for name, typ, a, b, d in re.findall(r'(\S+) \((\w+)\) (\S+) -> (\S+): ([\d.]+) ns', rep):
            r, f = db[(typ, a, b)]; ice += float(d)
            for c in range(3):
                tot[c] += r[c] + f[c]
                if typ == 'LogicCell40': lcs[c] += r[c] + f[c]
        T = meas[(S, N)]
        print(f'{S} {N:3d} | {tot[0]/1000:7.2f} {tot[1]/1000:7.2f} {tot[2]/1000:7.2f} | {2*ice:7.2f} | {tot[1]/1000/T:.3f} {tot[2]/1000/T:.3f} | {lcs[1]/2/N:.0f}+{(tot[1]-lcs[1])/2/N:.0f}')
