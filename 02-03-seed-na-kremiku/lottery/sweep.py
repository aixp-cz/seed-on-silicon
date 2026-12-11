#!/usr/bin/env python3
"""Seed sweep: python3 sweep.py DESIGN TARGET_MHZ SEEDS(a-b|a,b,c) [--jobs 12] [--chip ice40up5k] [--tag X]
Zapisuje radky do results.csv prubezne (flock-free: zapisuje jen hlavni vlakno)."""
import sys, os, re, subprocess, time, argparse, csv
from concurrent.futures import ThreadPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('design'); ap.add_argument('target', type=float); ap.add_argument('seeds')
ap.add_argument('--jobs', type=int, default=12); ap.add_argument('--chip', default='ice40up5k')
ap.add_argument('--csv', default=os.path.join(HERE, 'results.csv')); ap.add_argument('--tag', default='')
a = ap.parse_args()
BIN = '/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin'
BIN = 'D:/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin' if os.name == 'nt' else BIN
if '-' in a.seeds: lo, hi = a.seeds.split('-'); seeds = list(range(int(lo), int(hi)+1))
else: seeds = [int(s) for s in a.seeds.split(',')]
env = dict(os.environ); env['PATH'] = BIN + os.pathsep + BIN.replace('/bin','/lib') + os.pathsep + env['PATH']
def cmd(seed):
    if a.chip == 'ice40up5k':
        return ['nextpnr-ice40', '--up5k', '--package', 'sg48', '--json', f'{HERE}/syn/{a.design}.json',
                '--pcf', f'{HERE}/src/{a.design}.pcf', '--seed', str(seed), '--freq', str(a.target)]
    if a.chip == 'gw2a18':
        return ['nextpnr-himbaechel', '--device', 'GW2A-LV18PG256C8/I7', '--vopt', 'family=GW2A-18', '--vopt', f'cst={HERE}/src/gowin.cst',
                '--json', f'{HERE}/syn_gowin/{a.design}.json', '--seed', str(seed), '--freq', str(a.target)]
    raise SystemExit('chip?')
def ver():
    exe = 'nextpnr-ice40' if a.chip == 'ice40up5k' else 'nextpnr-himbaechel'
    return subprocess.run([exe,'--version'],capture_output=True,text=True,env=env).stdout.strip() or \
           subprocess.run([exe,'--version'],capture_output=True,text=True,env=env).stderr.strip()
VER = re.search(r'Version (\S+)\)?', ver()).group(1).rstrip(')')
def lc(text):
    m = re.findall(r'(?:ICESTORM_LC|\bLUT4):\s+(\d+)/', text); return m[-1] if m else ''
def run(seed):
    t = time.time()
    p = subprocess.run(cmd(seed), capture_output=True, text=True, env=env)
    rt = time.time() - t
    out = p.stdout + p.stderr
    fm = re.findall(r'Max frequency for clock\s+\'([^\']+)\': ([\d.]+) MHz', out)
    fmax, note = '', ''
    if fm:
        # hlavni hodinova sit: posledni vyskyt (po routingu) pro sit clk
        main = [x for x in fm if 'clk' in x[0]] or fm
        fmax = main[-1][1]
        if p.returncode != 0: note = 'timing_not_met'
    else:
        err = [l for l in out.splitlines() if 'ERROR' in l]
        note = (err[-1] if err else f'rc={p.returncode} bez Max frequency').replace(',', ';')[:120]
    os.makedirs(f'{HERE}/logs', exist_ok=True)
    tail = '\n'.join(out.splitlines()[-40:])
    with open(f'{HERE}/logs/{a.design}_{a.chip}_{a.target}_{seed}{a.tag}.txt', 'w') as f: f.write(tail)
    return seed, fmax, rt, lc(out), note
new = not os.path.exists(a.csv) or os.path.getsize(a.csv) == 0
with open(a.csv, 'a', newline='') as f:
    w = csv.writer(f)
    if new: w.writerow('design,chip,target_mhz,seed,fmax_mhz,runtime_s,lc,nextpnr_version,note,jobs'.split(',')); f.flush()
    with ThreadPoolExecutor(a.jobs) as ex:
        for fu in as_completed([ex.submit(run, s) for s in seeds]):
            s, fm, rt, l, note = fu.result()
            w.writerow([a.design, a.chip, a.target, s, fm, f'{rt:.1f}', l, VER, note + (a.tag and ('|'+a.tag) or ''), a.jobs]); f.flush()
