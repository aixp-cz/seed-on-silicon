import json, re
NS=[3,5,9,17,33,65]
m=json.load(open('out/ring.pnr.json'))['modules']['top']
cells=m['cells']; nets=m['netnames']
bit2net={}
for n,v in nets.items():
    for b in v['bits']: bit2net.setdefault(b,n)
conn={}
for c,v in cells.items():
    for p,bs in v['connections'].items():
        for b in bs: conn.setdefault(b,[]).append((c,p,v['type']))
for k,N in enumerate(NS):
    rc=[c for c in cells if c.startswith(f'r{k}.')]
    bad=[];pips=[];gl=0
    for c in rc:
        b=cells[c]['connections']['F'][0]
        users=[(x,p,t) for x,p,t in conn[b] if not (x==c and p=='F')]
        exp=[u for u in users if u[0].startswith(f'r{k}.') and u[1]=='I0']
        other=[u for u in users if u not in exp]
        if len(exp)!=1 or any(not (u[1]=='CLK' and u[0].startswith(f'dv[{k}]')) for u in other): bad.append((c,users))
        n=bit2net[b]; r=nets[n]['attributes'].get('ROUTING','')
        ps=[x for x in r.split(';')[1::3] if x]; pips+=ps
        if re.search(r'GB|GT|SPINE|LW|GBO', r): gl+=1
    print(N,'LUT',len(rc),'chybne pripojeni',bad[:2],'pipu',len(pips),'site s GB/GT/SPINE/LW',gl)
# priklad trasy posledniho uzlu kruhu N=3 a N=65
for k in (0,5):
    N=NS[k]; c=f'r{k}.st[{N-1}].u'; b=cells[c]['connections']['F'][0]
    print(k,cells[c]['attributes']['NEXTPNR_BEL'], nets[bit2net[b]]['attributes'].get('ROUTING','')[:600])
