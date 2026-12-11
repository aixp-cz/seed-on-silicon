# anal.py raw.txt seed -> tabulka mereni vs model (SDF), primky
import re, sys, statistics as st, subprocess
raw, S = sys.argv[1], sys.argv[2]
NS = [3,5,9,17,33,65]
d = {}
for ln in open(raw):
    m = re.match(r'R N=(\w+) F=(\d+) M=(\w)', ln.strip())
    if m: d.setdefault((m.group(1), m.group(3)), []).append(int(m.group(2)))
# zahodit prvni okno kazdeho klice (muze byt nacteno v pulce po nahrani)
for k in d: d[k] = d[k][1:]
mod = {}
for ln in subprocess.run(['python3','model.py',S],capture_output=True,text=True).stdout.splitlines()[1:]:
    p = ln.split(); mod[int(p[0])] = (float(p[4]), int(p[1]), int(p[2]))
print(f'# {raw}')
for ref in ('PLL','C12'):
    a = [x for k,v in d.items() if k[0]==ref for x in v]; print(f'{ref}: n={len(a)} min={min(a)} max={max(a)} kHz')
z = [x for k,v in d.items() if k[1]=='Z' and k[0] not in ('PLL','C12') for x in v]
off = [x for (n,mm),v in d.items() if mm not in 'AZ' and n not in ('PLL','C12') and NS.index(int(n))+1 != int(mm) for x in v]
print(f'M=Z kruhy: n={len(z)} max={max(z)}; vypnute v rezimu jeden: n={len(off)} max={max(off)}')
print('N | jeden: n F_mean[MHz] sd[kHz] | vse: n F_mean sd | T_mer[ns] | T_model[ns] | model/mer | vse/jeden-1 [ppm]')
X=[];Y=[];Ym=[]
for i,N in enumerate(NS):
    a = d[(f'{N:03d}', str(i+1))]; b = d[(f'{N:03d}','A')]
    fa = st.mean(a)/1000; fb = st.mean(b)/1000; T = 1000/fa; Tm = mod[N][0]
    print(f'{N:3d} | {len(a)} {fa:9.3f} {st.pstdev(a):6.1f} | {len(b)} {fb:9.3f} {st.pstdev(b):6.1f} | {T:8.3f} | {Tm:8.3f} | {Tm/T:.3f} | {(fb/fa-1)*1e6:+.0f}')
    X.append(N); Y.append(T); Ym.append(Tm)
def fit(x,y):
    mx,my=st.mean(x),st.mean(y); b=sum((a-mx)*(c-my) for a,c in zip(x,y))/sum((a-mx)**2 for a in x); return my-b*mx,b
for lab,ys in (('mereni',Y),('model',Ym)):
    a,b=fit(X,ys); print(f'{lab}: T = {a:+.3f} + {b:.4f}*N ns  ({b/2*1000:.0f} ps/stupen); rezidua: '+' '.join(f'{y-(a+b*x):+.3f}' for x,y in zip(X,ys)))
    a,b=fit(X[2:],ys[2:]); print(f'   bez N=3,5: T = {a:+.3f} + {b:.4f}*N ns ({b/2*1000:.0f} ps/stupen)')
