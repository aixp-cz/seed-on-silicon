# drift.py raw -> pro kazdy kruh (rezim po jednom): prvni vs posledni tretina, ppm; sd; n
import re, sys, statistics as st
NS=[3,5,9,17,33,65]; d={}
for ln in open(sys.argv[1]):
    m=re.match(r'R N=(\w+) F=(\d+) M=(\w)',ln.strip())
    if m: d.setdefault((m.group(1),m.group(3)),[]).append(int(m.group(2)))
for r in ('PLL','C12'):
    a=[x for k,v in d.items() if k[0]==r for x in v]; print(r,len(a),min(a),max(a))
z=[x for (n,mm),v in d.items() if n not in('PLL','C12') and (mm=='Z' or (mm!='A' and NS.index(int(n))+1!=int(mm))) for x in v]
print('nuly: n',len(z),'max',max(z))
for i,N in enumerate(NS):
    a=d[(f'{N:03d}',str(i+1))]; k=len(a)//3
    print(f'N={N:3d} n={len(a)} mean={st.mean(a)/1000:.3f} MHz sd={st.pstdev(a):.1f} kHz drift(posl/prvni tretina)={(st.mean(a[-k:])/st.mean(a[:k])-1)*1e6:+.0f} ppm')
