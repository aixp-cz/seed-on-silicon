# T_mer ~ alfa*2*L_typ + beta*2*W  (pres oba seedy) -> jak by se musely skalovat LUT a spoje v modelu
import re, json, glob, sys
NS=[3,5,9,17,33,65]; X=[]; Y=[]; lab=[]
for P,raw in (('ring','raw/ring_long-*.txt'),('ring_s2','raw/ring_s2-*.txt')):
    fs=glob.glob(raw)
    if not fs: continue
    rows=re.findall(r'R N=(\S{3}) F=(\d{7}) M=(\S)', open(fs[-1]).read())
    mod={r['N']:r for r in json.load(open(f'out/{P}.model.json'))}
    for i,N in enumerate(NS):
        v=[int(f) for x,f,m in rows if x=='%03d'%N and m==str(i+1)]
        T=1e6/(sum(v)/len(v)); L=2*mod[N]['L'][1]/1000; W=2*mod[N]['W'][1]/1000
        X.append((L,W)); Y.append(T); lab.append((P,N,T,L+W))
import numpy as np
A=np.array(X); y=np.array(Y)
c,res,rk,sv=np.linalg.lstsq(A,y,rcond=None)
print('alfa(LUT)=%.3f beta(spoj)=%.3f  => LUT %.0f ps/stupen, spoje x%.2f' % (c[0],c[1],446*c[0],c[1]))
for (P,N,T,Tm),p in zip(lab,A@c): print(f'{P:8s} N={N:2d} T_mer {T:7.3f} T_mod {Tm:7.3f} mod/mer {Tm/T:.3f} fit {p:7.3f} ({(p-T)/T*100:+.1f} %)')
