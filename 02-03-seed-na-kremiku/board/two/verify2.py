import csv,os,re,collections
H=os.path.dirname(os.path.abspath(__file__))
seeds=[int(x) for x in open(H+'/seeds.txt').read().strip().split(',')]
grid=[int(m[1]) for l in open(H+'/grid.txt') for m in [re.match(r'^(\d+);',l)] if m]
lot={int(r['seed']):float(r['fmax_clkf_mhz']) for r in csv.DictReader(open(H+'/lottery.csv'))}
b=collections.defaultdict(set)
if os.path.exists(H+'/builds.csv'):
    for r in csv.DictReader(open(H+'/builds.csv')): b[int(r['seed'])].add(float(r['fmax_clkf_mhz']))
ok=tot=0
for s in seeds:
    for n in grid:
        tot+=1
        p='%s/out/s%d_f%d.bin'%(H,s,n)
        if os.path.isfile(p) and os.path.getsize(p)>0: ok+=1
    bad = b[s]!={lot[s]}
    print(s,sum(os.path.isfile('%s/out/s%d_f%d.bin'%(H,s,n)) and os.path.getsize('%s/out/s%d_f%d.bin'%(H,s,n))>0 for n in grid),'/',len(grid),'fmax',sorted(b[s]),'lot',lot[s],'ROZPOR' if bad and b[s] else '')
print('bin',ok,'/',tot)
