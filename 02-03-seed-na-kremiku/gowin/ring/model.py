# Modelove zpozdeni kruhu z SDF (nextpnr --sdf) + kontrola z pnr.json
import re, json, sys
NS = [3,5,9,17,33,65]
P = sys.argv[1] if len(sys.argv)>1 else 'ring'
sdf = open(f'out/{P}.sdf').read()
ic = {}
for m in re.finditer(r'\(INTERCONNECT (\S+) (\S+) \((\d+):(\d+):(\d+)\) \((\d+):(\d+):(\d+)\)\)', sdf):
    ic[(m.group(1).replace('\\',''), m.group(2).replace('\\',''))] = tuple(int(x) for x in m.group(3,4,5,6,7,8))
cell = {}
for m in re.finditer(r'\(INSTANCE ([^)]*)\)\s*\(DELAY\s*\(ABSOLUTE\s*((?:\(IOPATH[^\n]*\n\s*)+)', sdf):
    inst = m.group(1).replace('\\','')
    for p in re.finditer(r'\(IOPATH (\S+) (\S+) \((\d+):(\d+):(\d+)\) \((\d+):(\d+):(\d+)\)\)', m.group(2)):
        cell[(inst, p.group(1))] = tuple(int(x) for x in p.group(3,4,5,6,7,8))
def nm(k, i): return f'r{k}.u0' if i == 0 else f'r{k}.st[{i}].u'
pnr = json.load(open(f'out/{P}.pnr.json'))
mod = pnr['modules']['top']; cells = mod['cells']; nets = mod['netnames']
res = []
for k, N in enumerate(NS):
    L = [0]*6; W = [0]*6; wl = []
    for i in range(N):
        src = nm(k, (i-1) % N); dst = nm(k, i)
        d = cell[(dst, 'I0')]; L = [a+b for a,b in zip(L, d)]
        w = ic[(src+'/F', dst+'/I0')]; W = [a+b for a,b in zip(W, w)]; wl.append(w[1])
    # kontrola: buňky kruhu v pnr.json
    rc = [c for c in cells if c.startswith(f'r{k}.')]
    bels = [cells[c]['attributes'].get('NEXTPNR_BEL','?') for c in rc]
    types = sorted(set(cells[c]['type'] for c in rc))
    res.append(dict(N=N, ncell=len(rc), types=types, L=L, W=W, wmax=max(wl), wmin=min(wl),
                    tiles=len(set(b.rsplit('/',1)[0] for b in bels))))
print('N  ncell typy  dlazdic | LUT min/typ/max [ps] | spoje [ps] (min..max na spoj) | T_model=2*(L+W) typ [ns] F_typ min..max [MHz]')
for r in res:
    Lt, Wt = r['L'][1], r['W'][1]
    T = 2*(Lt+Wt); Tmin = 2*(r['L'][0]+r['W'][0]); Tmax = 2*(r['L'][2]+r['W'][2])
    print(f"{r['N']:3d} {r['ncell']:3d} {r['types']} {r['tiles']:3d} | {r['L'][0]}/{Lt}/{r['L'][2]} | {Wt} ({r['wmin']}..{r['wmax']}) | {T/1000:.3f} | {1e6/T:.1f}  {1e6/Tmax:.1f}..{1e6/Tmin:.1f}")
    # rise/fall
    assert r['L'][:3] == r['L'][3:] and r['W'][:3] == r['W'][3:], 'rise!=fall'
json.dump(res, open(f'out/{P}.model.json','w'), indent=1)
