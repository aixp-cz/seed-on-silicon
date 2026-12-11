#!/usr/bin/env python3
"""analyze.py -> SUMMARY.md (+ PNG pokud je matplotlib; jinak textove histogramy). Bootstrap: 20000 vyberu, pevny seed 20260101."""
import csv, os, random, statistics as st, collections
H = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(f'{H}/results.csv')))
try:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; MPL = True
except Exception: MPL = False
G = collections.OrderedDict(); fails = collections.Counter(); rt = collections.defaultdict(list); lcs = {}
for r in rows:
    if ':rep' in r['note']: continue
    k = (r['design'], r['chip'], float(r['target_mhz']))
    if r['fmax_mhz'] == '': fails[k] += 1; continue
    G.setdefault(k, []).append(float(r['fmax_mhz'])); rt[k].append(float(r['runtime_s'])); lcs[r['design']] = r['lc']
def pct(v, p):
    s = sorted(v); i = (len(s)-1)*p; lo = int(i); hi = min(lo+1, len(s)-1); return s[lo]+(s[hi]-s[lo])*(i-lo)
rng = random.Random(20260101); B = 20000
out = ['# SUMMARY: rozdeleni Fmax podle seedu (nextpnr)\n', f'Bootstrap: {B} vyberu na kombinaci a N, pevny seed generatoru 20260101, bez predpokladu normality. Zisk = (E[max z N] - E[jeden nahodny seed]) / median * 100 %.\n',
       '| navrh | cip | cil MHz | N | LC | min | median | max | sm.odch. | (max-min)/med | (p95-p5)/med | zisk N=2 | N=4 | N=8 | N=16 | P(>med+2%) N=2/4/8/16 | P(>+5%) | P(>+10%) | med. beh s | selhani |', '|'+'---|'*20]
hist = []
for k, v in G.items():
    n = len(v); med = st.median(v); mean = sum(v)/n; sd = st.pstdev(v) if n > 1 else 0
    gains, probs = [], {2: [], 4: [], 8: [], 16: []}
    th = {t: med*(1+t/100) for t in (2, 5, 10)}
    pr = {t: [] for t in (2, 5, 10)}; 
    for N in (2, 4, 8, 16):
        mx = [max(rng.choices(v, k=N)) for _ in range(B)]
        gains.append((sum(mx)/B - mean)/med*100)
        for t in (2, 5, 10): pr[t].append(sum(1 for m in mx if m > th[t])/B*100)
    f = lambda L: '/'.join(f'{x:.0f}' for x in L)
    out.append(f"| {k[0]} | {k[1]} | {k[2]:g} | {n} | {lcs.get(k[0],'')} | {min(v):.2f} | {med:.2f} | {max(v):.2f} | {sd:.2f} | {(max(v)-min(v))/med*100:.1f} % | {(pct(v,.95)-pct(v,.05))/med*100:.1f} % | "
               + ' | '.join(f'{g:+.2f} %' for g in gains) + f" | {f(pr[2])} % | {f(pr[5])} % | {f(pr[10])} % | {st.median(rt[k]):.1f} | {fails.get(k,0)} |")
    # textovy histogram
    lo, hi = min(v), max(v); bins = 12 if hi > lo else 1; w = (hi-lo)/bins or 1
    cnt = [0]*bins
    for x in v: cnt[min(int((x-lo)/w), bins-1)] += 1
    mxc = max(cnt) or 1
    hist.append(f"\n### {k[0]} / {k[1]} / cil {k[2]:g} MHz (N={n})\n```")
    for i, c in enumerate(cnt): hist.append(f"{lo+i*w:7.2f} | {'#'*round(40*c/mxc)} {c}")
    hist.append('```')
    if MPL:
        plt.figure(figsize=(6, 3)); plt.hist(v, bins=bins); plt.axvline(med, color='r'); plt.title(f'{k[0]} {k[1]} cil {k[2]:g} (N={n})'); plt.xlabel('Fmax MHz')
        plt.savefig(f'{H}/hist_{k[0]}_{k[1]}_{k[2]:g}.png', dpi=80, bbox_inches='tight'); plt.close()
out.append('\nCil 12 MHz = orientacni beh (cil je daleko pod dosazenou Fmax). Cile A = median12*1.05, B = median12*2.\n')
bad = [(k, c) for k, c in fails.items()]
if bad: out.append('Behy bez Fmax: ' + '; '.join(f'{k}: {c}' for k, c in bad) + ' (duvody ve sloupci note v results.csv)\n')
out.append('\n## Histogramy ' + ('(PNG: hist_*.png, plus text)' if MPL else '(matplotlib neni k dispozici, jen text)'))
open(f'{H}/SUMMARY.md', 'w', encoding='utf-8').write('\n'.join(out + hist) + '\n')
print('\n'.join(out))
# --- opakovatelnost
orig = {(r['design'], r['chip'], float(r['target_mhz']), r['seed']): r['fmax_mhz'] for r in rows if ':rep' not in r['note']}
rep = ['\n## Kontrola opakovatelnosti (seedy 1 a 2 podruhé, stejný cíl)\n', '| návrh | cíl MHz | seed | původně | znovu | shoda na setiny |', '|---|---|---|---|---|---|']
for r in rows:
    if ':rep' in r['note']:
        k = (r['design'], r['chip'], float(r['target_mhz']), r['seed']); o = orig.get(k, '')
        rep.append(f"| {r['design']} | {k[2]:g} | {r['seed']} | {o} | {r['fmax_mhz']} | {'ANO' if o and o == r['fmax_mhz'] else 'NE/neni orig.'} |")
open(f'{H}/SUMMARY.md', 'a', encoding='utf-8').write('\n'.join(rep) + '\n'); print('\n'.join(rep))
notes = """
## Podmínky měření a omezení (viz též odpověď)
- Doba běhu (sloupec "med. běh s") byla měřena při souběhu 12 běhů nextpnr z této práce plus cizí zátěž na stejném stroji (16 jader); je tedy nadhodnocená proti klidnému stroji (v CSV sloupec `jobs` = souběh uvnitř jednoho sweepu, ne celkový).
- Fmax = poslední výskyt "Max frequency" pro hodinovou síť obsahující `clk` (ice40: `clk`; Gowin: `s.clk`). Běh, který nesplní cíl, má `note=timing_not_met`, ale Fmax je zapsána. Cíl B (median x 2) je u všech návrhů mimo dosah, takže tam jde o rozdělení Fmax při selhávající optimalizaci.
- Cíl 12 MHz: orientace; cíle A/B jsou odvozeny z mediánu orientace (acc64 ~37,82, serv_ram 24,68, pico_default 26,18, pico_big 21,48 MHz).
- Řádky s tagem `:rep` jsou kontrola opakovatelnosti a do statistik nevstupují; `:probe` řádky (seedy 1-4 při 12 MHz) do orientace vstupují.
- N je menší než zadaný cíl (300/100) u většiny návrhů kvůli limitu 25 minut; skutečné N je ve sloupci N.
"""
open(f'{H}/SUMMARY.md', 'a', encoding='utf-8').write(notes)
