# Souhrn: mereni (jeden kruh) vs SDF model vs icetime model, oba seedy; spolecny fit T_mer = a*LUT + b*spoje
import re, glob, statistics as st, subprocess
NS=[3,5,9,17,33,65]; rows=[]
for S in ('s1','s2'):
    raw = sorted(glob.glob(f'raw/{S}-*.txt'))[0]
    d={}
    for ln in open(raw):
        m=re.match(r'R N=(\d+) F=(\d+) M=(\w)',ln.strip())
        if m: d.setdefault((int(m.group(1)),m.group(3)),[]).append(int(m.group(2)))
    sdf={int(l.split()[0]):(float(l.split()[4]),int(l.split()[1]),int(l.split()[2])) for l in subprocess.run(['python3','model.py',S],capture_output=True,text=True).stdout.splitlines()[1:]}
    it={}
    for l in open(f'out/{S}.icetime_model.txt'):
        m=re.match(r'N=\s*(\d+).*LC=([\d.]+) spoje=([\d.]+) T=([\d.]+)',l); it[int(m.group(1))]=tuple(float(x) for x in m.group(2,3,4))
    for i,N in enumerate(NS):
        a=d[(N,str(i+1))][1:]; F=st.mean(a)/1000; T=1000/F
        rows.append((S,N,F,T,st.pstdev(a),len(a),sdf[N][0],it[N][2],sdf[N][1],sdf[N][2],it[N][0],it[N][1]))
print('seed N | F_mer[MHz] sd[kHz] n | T_mer[ns] | T_SDF | T_icetime | SDF/mer icetime/mer | ps/stupen mer SDF(LUT+spoj) icetime(LC+spoj)')
for r in rows:
    S,N,F,T,sd,n,Ts,Ti,L,W,lc,w=r
    print(f'{S} {N:3d} | {F:8.3f} {sd:5.1f} {n} | {T:8.3f} | {Ts:8.3f} | {Ti:8.3f} | {Ts/T:.3f} {Ti/T:.3f} | {T/2/N*1000:5.0f} {L/N:.0f}+{W/N:.0f} {lc/N*1000:.0f}+{w/N*1000:.0f}')
# fit T_mer = a*2*LC_icetime + b*2*spoje (bez konstanty)
import itertools
X=[(2*r[10],2*r[11]) for r in rows]; Y=[r[3] for r in rows]
s11=sum(x[0]*x[0] for x in X); s12=sum(x[0]*x[1] for x in X); s22=sum(x[1]*x[1] for x in X)
t1=sum(x[0]*y for x,y in zip(X,Y)); t2=sum(x[1]*y for x,y in zip(X,Y)); det=s11*s22-s12*s12
a=(t1*s22-t2*s12)/det; b=(s11*t2-s12*t1)/det
print(f'fit (12 kruhu, icetime slozky): T_mer = {a:.3f}*LC_icetime + {b:.3f}*spoje ; rel. odchylky: '+' '.join(f'{(a*x[0]+b*x[1])/y-1:+.3f}' for x,y in zip(X,Y)))
