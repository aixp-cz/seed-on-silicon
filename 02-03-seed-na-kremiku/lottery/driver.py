#!/usr/bin/env python3
# driver.py DESIGN JOBS ORIENT_SEEDS(a-b) NA NB : orientace @12 -> median -> cil A (x1.05) -> cil B (x2)
import sys, csv, statistics, subprocess, os
H = os.path.dirname(os.path.abspath(__file__))
d, jobs, orient, na, nb = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
def sw(target, seeds): subprocess.run([sys.executable, f'{H}/sweep.py', d, str(target), seeds, '--jobs', jobs])
if orient != 'skip': sw(12, orient)
v = [float(r['fmax_mhz']) for r in csv.DictReader(open(f'{H}/results.csv')) if r['design']==d and float(r['target_mhz'])==12.0 and r['fmax_mhz']]
med = statistics.median(v); a = round(med*1.05, 2); b = round(med*2, 2)
open(f'{H}/targets_{d}.txt','w').write(f'median12={med}\nA={a}\nB={b}\nn_orient={len(v)}\n')
sw(a, f'1-{na}'); sw(b, f'1-{nb}')
open(f'{H}/done_{d}.txt','w').write('ok')
