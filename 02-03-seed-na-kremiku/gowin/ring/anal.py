import re, sys, json, statistics as S
NS=[3,5,9,17,33,65]
txt=open(sys.argv[1]).read()
rows=re.findall(r'R N=(\S{3}) F=(\d{7}) M=(\S)', txt)
model={r['N']:r for r in json.load(open(f'out/{sys.argv[2] if len(sys.argv)>2 else "ring"}.model.json'))}
def st(v): return (S.mean(v), S.stdev(v) if len(v)>1 else 0, len(v))
print('ref:', {n:st([int(f) for x,f,m in rows if x==n]) for n in ('PLL','C27')})
zero=[int(f) for x,f,m in rows if m=='Z' and x not in('PLL','C27')]
print('M=Z (vse vypnuto): pocet', len(zero), 'max F', max(zero) if zero else None)
offs=[int(f) for x,f,m in rows if m not in('A','Z') and x not in('PLL','C27') and int(x)!=NS[int(m)-1]]
print('vypnute kruhy v rezimu jeden-po-druhem: pocet', len(offs), 'max F', max(offs))
tab=[]
for i,N in enumerate(NS):
    n='%03d'%N
    one=[int(f) for x,f,m in rows if x==n and m==str(i+1)]
    al=[int(f) for x,f,m in rows if x==n and m=='A']
    mo,so,co=st(one); ma,sa,ca=st(al)
    Tm=1e6/mo  # ns (F v kHz)
    r=model[N]; Tmod=2*(r['L'][1]+r['W'][1])/1000
    tab.append((N,mo,so,co,ma,sa,ca,Tm,Tmod))
    k=len(one)//3
    drift=(S.mean(one[-k:])-S.mean(one[:k]))/mo*1e6 if k>0 else 0
    print(f"N={N:2d} jeden: {mo/1000:9.3f} MHz sd {so:5.1f} kHz n={co} | vse: {ma/1000:9.3f} sd {sa:5.1f} n={ca} | (vse-jeden)/jeden {(ma-mo)/mo*1e6:+6.0f} ppm | T_mer {Tm:7.3f} ns T_mod {Tmod:7.3f} ns model/mer {Tmod/Tm:.3f} | drift posl.1/3-prvni 1/3 {drift:+.0f} ppm")
def fit(x,y):
    n=len(x); mx=sum(x)/n; my=sum(y)/n
    b=sum((a-mx)*(c-my) for a,c in zip(x,y))/sum((a-mx)**2 for a in x); a=my-b*mx
    res=[c-(a+b*q) for q,c in zip(x,y)]
    return a,b,max(abs(e) for e in res)
x=[t[0] for t in tab]
for name,idx in (('mereni',7),('model',8)):
    a,b,e=fit(x,[t[idx] for t in tab]); print(f"{name}: T = {a:.3f} + {b:.4f}*N ns, max odchylka od primky {e:.3f} ns; na stupen {b/2*1000:.0f} ps (= b/2)")
    a,b,e=fit(x[1:],[t[idx] for t in tab[1:]]); print(f"  bez N=3: T = {a:.3f} + {b:.4f}*N ns, max odch. {e:.3f}")
for lab,key in (('LUT','L'),('spoj','W')):
    a,b,e=fit(x,[2*model[N][key][1]/1000 for N in NS]); print(f"model {lab}: 2*sum = {a:.3f} + {b:.4f}*N ns")
