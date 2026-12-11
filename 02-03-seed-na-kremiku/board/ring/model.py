# Model kruhu ze SDF nextpnr-ice40: T = 2 * sum(IOPATH I0->O + INTERCONNECT O->I0) po obvodu
import re, sys
NS = [3,5,9,17,33,65]
S = sys.argv[1]
sdf = open(f'out/{S}.sdf').read().replace('\\','')
ic = {(m.group(1), m.group(2)): (int(m.group(4)), int(m.group(7))) for m in re.finditer(r'\(INTERCONNECT (\S+) (\S+) \((\d+):(\d+):(\d+)\) \((\d+):(\d+):(\d+)\)\)', sdf)}
cell = {}
for m in re.finditer(r'\(INSTANCE ([^)]*)\)\s*\(DELAY\s*\(ABSOLUTE\s*((?:\(IOPATH[^\n]*\n\s*)+)', sdf):
    for p in re.finditer(r'\(IOPATH (\S+) (\S+) \((\d+):(\d+):(\d+)\) \((\d+):(\d+):(\d+)\)\)', m.group(2)):
        cell[(m.group(1), p.group(1))] = tuple(int(x) for x in p.group(3,4,5,6,7,8))
def nm(k, i): return f'r{k}.u0_LC' if i == 0 else f'r{k}.st[{i}].u_LC'
print(f'# {S}: N | LUT sum [ps] | spoje sum [ps] (min..max) | T_model [ns] | F_model [MHz]')
for k, N in enumerate(NS):
    L = W = 0; wl = []
    for i in range(N):
        c = cell[(nm(k,i), 'I0')]; assert len(set(c)) == 1, c; L += c[0]
        w = ic[(nm(k,(i-1)%N)+'/O', nm(k,i)+'/I0')]; assert w[0]==w[1]; W += w[0]; wl.append(w[0])
    T = 2*(L+W)
    print(f'{N:3d} {L:6d} {W:6d} ({min(wl)}..{max(wl)}) {T/1000:8.3f} {1e6/T:8.2f}  lut/st={L/N:.0f} spoj/st={W/N:.0f}')
