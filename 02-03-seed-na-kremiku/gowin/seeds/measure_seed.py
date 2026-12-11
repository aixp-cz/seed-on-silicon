#!/usr/bin/env python
# measure_seed.py --seed N [--lo 140 --hi 260 --sec 4] [--selftest]
# Prah A/B pro seed na Tang Primer 20K (TWOROUND). Zapisuje seeds/silicon_gw.csv a seeds/thresholds_gw.csv.
import argparse, csv, os, re, subprocess, sys, time, datetime, threading
from fractions import Fraction
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
GOWIN = os.path.dirname(HERE)
BASH = r"C:\Program Files\Git\bin\bash.exe"
LINE = re.compile(r'^F=(\d+) L=(\d) T=(\d+) E=(\d+) S=(\d)\s*$')

def parse_line(s):
    m = LINE.match(s.strip())
    if not m: return None
    return dict(F=int(m[1]), L=int(m[2]), E=int(m[4]), S=int(m[5]))

def check_windows(win, fset_khz):
    if not win: return "zadna uplna okna"
    for w in win:
        if w['L'] != 1: return f"L={w['L']} (PLL nezamkla) v okne F={w['F']}"
        if abs(w['F'] - fset_khz) > 0.005 * fset_khz: return f"F={w['F']} kHz mimo +-0,5 % od {fset_khz:.0f} kHz"
    return None

def selftest():
    ok = True
    def a(c, m):
        nonlocal ok
        print(("OK   " if c else "FAIL ") + m); ok &= bool(c)
    g = parse_line("F=100504 L=1 T=06432256 E=00000 S=0")
    a(g and g['F'] == 100504 and g['E'] == 0, "dobry radek se rozparsuje")
    a(check_windows([g], 100500) is None, "dobry radek projde")
    b = parse_line("F=100504 L=0 T=06432256 E=00000 S=0")
    a(check_windows([b], 100500) is not None, "L=0 selze: " + str(check_windows([b], 100500)))
    b = parse_line("F=096000 L=1 T=06432256 E=00000 S=0")
    a(check_windows([b], 100500) is not None, "spatne F selze: " + str(check_windows([b], 100500)))
    a(parse_line("F=100504 L=1 T=0643") is None, "useknuty radek -> None")
    a(parse_line("=100504 L=1 T=06432256 E=00000 S=0") is None, "radek bez zacatku -> None")
    a(check_windows([], 100500) is not None, "prazdna sada oken selze")
    a(check_windows([g, parse_line("F=100504 L=0 T=1 E=0 S=0")], 100500) is not None, "jedno spatne okno mezi dobrymi selze")
    print("SELFTEST OK" if ok else "SELFTEST FAIL"); sys.exit(0 if ok else 1)

def build_grid():
    pts = {}
    for idv in range(0, 64):
        pfd = Fraction(27) / (idv + 1)
        if not (3 <= pfd <= 500): continue
        for fb in range(0, 64):
            clk = pfd * (fb + 1)
            for od in (2, 4, 8, 16, 32, 48, 64, 80, 96, 112, 128):
                vco = clk * od
                if 500 <= vco <= 1250 and Fraction(3906, 1000) <= clk <= 625:
                    key = clk
                    cand = (idv, fb, od)
                    if key not in pts or cand[0] < pts[key][0] or (cand[0] == pts[key][0] and abs(vco - 875) < abs(clk*pts[key][2] - 875)):
                        pts[key] = cand
    allp = sorted(pts.items())
    # podmnozina s krokem >= 1,5 MHz, 60..500 MHz
    sub = []
    for f, t in allp:
        if f < 60 or f > 500: continue
        if not sub or f - sub[-1][0] >= Fraction(3, 2): sub.append((f, t))
    return sub

def fmax_csv(seed):
    for l in open(os.path.join(GOWIN, 'lot2', 'fmax_two.csv')):
        p = l.strip().split(',')
        if p and p[0] == str(seed): return float(p[1])
    return None

def fmax_log(name):
    last = None
    for l in open(os.path.join(GOWIN, 'out', name + '.pnr.log'), errors='replace'):
        m = re.search(r"Max frequency for clock\s+'clkf':\s+([\d.]+) MHz", l)
        if m: last = float(m[1])
    return last

pool = ThreadPoolExecutor(4)
futs = {}
flock = threading.Lock()
warnings = []

def do_build(seed, trio):
    name = f"s{seed}_i{trio[0]}f{trio[1]}o{trio[2]}"
    fs = os.path.join(GOWIN, 'out', name + '.fs')
    if not os.path.exists(fs):
        cmd = f"export PATH=/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin:/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/lib:$PATH; cd /d/servers/weby/aixp/_arena/claude/02-03-seed-na-kremiku/gowin && bash build.sh top_gw.v {name} {seed} 100 -DIDIV={trio[0]} -DFBDIV={trio[1]} -DODIV={trio[2]} -DTWOROUND"
        r = subprocess.run([BASH, '-c', cmd], capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(fs):
            raise RuntimeError(f"build selhal {name}: {r.stdout[-300:]} {r.stderr[-300:]}")
    return name, fmax_log(name)

def prefetch(seed, trio):
    k = (seed, trio)
    with flock:
        if k not in futs: futs[k] = pool.submit(do_build, seed, trio)
        return futs[k]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--lo', type=float, default=140); ap.add_argument('--hi', type=float, default=260)
    ap.add_argument('--sec', type=float, default=4)
    ap.add_argument('--next', type=int, default=0)  # seed ke predsestaveni
    ap.add_argument('--seeds', type=str, default='')  # carkami oddelene seedy, bezi za sebou
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest: selftest()
    if a.seeds:
        sl = [int(x) for x in a.seeds.split(',')]
        for k, sd in enumerate(sl):
            a.seed = sd; a.next = sl[k+1] if k+1 < len(sl) else 0
            try: run_seed(a)
            except Exception as e: print(f"SEED {sd} CHYBA: {e}", flush=True)
        return
    run_seed(a)

def run_seed(a):
    seed = a.seed; t0 = time.time()
    grid = build_grid()
    G = [(float(f), t) for f, t in grid]    # (MHz, trio)
    def idx_ge(mhz): return next(i for i, g in enumerate(G) if g[0] >= mhz - 1e-9)
    def idx_le(mhz): return max(i for i, g in enumerate(G) if g[0] <= mhz + 1e-9)
    ilo, ihi = idx_ge(a.lo), idx_le(a.hi)
    fm_csv = fmax_csv(seed)
    sil = os.path.join(HERE, 'silicon_gw.csv'); thr = os.path.join(HERE, 'thresholds_gw.csv')
    if not os.path.exists(sil):
        open(sil, 'w').write("cas_iso,seed,f_set_khz,f_mereno_khz,oken,soucet_E,max_E,oken_s_chybou,lock_ok,soubor_raw\n")
    if not os.path.exists(thr):
        open(thr, 'w').write("cas_iso,seed,fmax_hlasena,prah_A_mhz,prah_B_mhz,nejvyssi_bez_chyby_mhz,pocet_nahrani,trvani_s,poznamka\n")
    notes = []; loads = 0
    def log(s): print(s, flush=True)
    def pf(i):
        if 0 <= i < len(G): prefetch(seed, G[i][1])
    fm_log = {}
    def measure(i, sec):
        nonlocal loads
        mhz, trio = G[i]
        name, fl = prefetch(seed, trio).result()
        if fm_csv is not None and fl is not None and abs(fl - fm_csv) > 0.0051 and name not in fm_log:
            w = f"VAROVANI Fmax {name}: log {fl} != lot2 {fm_csv}"; notes.append(w); log(w)
        fm_log[name] = fl
        fs = os.path.join(GOWIN, 'out', name + '.fs')
        r = subprocess.run(['powershell', '-NoProfile', '-File', os.path.join(HERE, 'load_read.ps1'), '-Fs', fs, '-Sec', str(int(sec)), '-Tag', name],
                           capture_output=True, text=True); loads += 1
        out = r.stdout
        if r.returncode != 0 or 'exit=0' not in out: raise RuntimeError("nahrani selhalo: " + out[-400:] + r.stderr[-300:])
        m = re.search(r'\[saved\] (.+)', out); raw = os.path.basename(m[1].strip()) if m else '?'
        allw = [w for w in (parse_line(l) for l in out.splitlines()) if w]
        win = allw[2:]    # prvni dve okna zahodit
        fset = mhz * 1000
        err = check_windows(win, fset) if len(win) >= 3 else f"jen {len(win)} oken po zahozeni"
        fs_ = sorted(w['F'] for w in win); med = fs_[len(fs_)//2] if fs_ else 0
        sumE = sum(w['E'] for w in win); maxE = max((w['E'] for w in win), default=0); werr = sum(1 for w in win if w['E'] > 0)
        open(sil, 'a').write(f"{datetime.datetime.now().isoformat(timespec='seconds')},{seed},{fset:.0f},{med},{len(win)},{sumE},{maxE},{werr},{0 if err else 1},{raw}\n")
        if err: raise RuntimeError(f"neplatne mereni {mhz:.3f} MHz: {err}")
        log(f"  {mhz:8.3f} MHz oken={len(win):2d} sumE={sumE:6d} maxE={maxE:5d} s_chybou={werr}")
        return dict(mhz=mhz, n=len(win), sumE=sumE)
    persistent = lambda r: r['sumE'] >= 5 * r['n']
    cache = {}; fine = {}
    def get(i):
        if i not in cache: cache[i] = measure(i, a.sec)
        return cache[i]
    # predsestaveni krajnich bodu a prostredku
    for i in (ihi, ilo, (ilo + ihi) // 2): pf(i)
    # rozsireni nahoru
    while not persistent(get(ihi)):
        if G[ihi][0] >= 500: raise RuntimeError("Hi 500 MHz bez chyb: prah A nenalezen")
        old = ihi; ihi = min(idx_le(min(G[ihi][0] + 20, 500)), len(G) - 1); notes.append(f"Hi rozsiren na {G[ihi][0]:.1f}")
        log(notes[-1]); [pf(k) for k in (ihi, (old + ihi) // 2)]
    while persistent(get(ilo)):
        ilo = idx_ge(max(G[ilo][0] - 20, 60)); notes.append(f"Lo snizeno na {G[ilo][0]:.1f}"); log(notes[-1]); pf(ilo)
        if G[ilo][0] <= 60: raise RuntimeError("Lo 60 MHz ma chyby")
    lo_, hi_ = ilo, ihi   # lo_ neni trvaly, hi_ je
    while hi_ - lo_ > 1:
        mid = (lo_ + hi_) // 2
        pf((lo_ + mid) // 2); pf((mid + hi_) // 2)
        for x in ((lo_, (lo_+mid)//2), ((lo_+mid)//2, mid), (mid, (mid+hi_)//2), ((mid+hi_)//2, hi_)): pf((x[0]+x[1])//2)
        if hi_ - lo_ <= 6: [pf(hi_ - k) for k in (2, 3, 4)]
        if persistent(get(mid)): hi_ = mid
        else: lo_ = mid
    A = hi_
    log(f"prah A = {G[A][0]:.3f} MHz")
    if a.next:
        ng = G
        for i in (idx_ge(a.lo), idx_le(a.hi), (idx_ge(a.lo)+idx_le(a.hi))//2, (3*idx_ge(a.lo)+idx_le(a.hi))//4, (idx_ge(a.lo)+3*idx_le(a.hi))//4): prefetch(a.next, ng[i][1])
    for k in (1, 2, 3): pf(A - k)
    for k in range(1, 7): pf(A - 3 - k) if False else None
    for k in (1, 2, 3):
        fine[A - k] = measure(A - k, 2 * a.sec)
    low = A - 3; extra = 0
    while fine[low]['sumE'] > 0 and extra < 6 and low > 0:
        low -= 1; extra += 1; fine[low] = measure(low, 2 * a.sec)
    Bi = None; nb = None
    ev = {i: fine[i]['sumE'] for i in fine}; ev[A] = cache[A]['sumE']
    for i in sorted(ev):
        if ev[i] == 0 and any(j > i and ev[j] > 0 for j in ev): nb = i
    if nb is None: notes.append("B nenalezeno (bod bez chyb pod bodem s chybami nenalezen)")
    else: Bi = min(i for i in ev if i > nb and ev[i] > 0)
    dur = round(time.time() - t0)
    f3 = lambda i: f"{G[i][0]:.3f}" if i is not None else ""
    open(thr, 'a').write(f"{datetime.datetime.now().isoformat(timespec='seconds')},{seed},{fm_csv if fm_csv is not None else ''},{G[A][0]:.3f},{f3(Bi)},{f3(nb)},{loads},{dur},{'; '.join(notes)}\n")
    log(f"seed {seed}: A={G[A][0]:.3f} B={f3(Bi) or 'nenalezeno'} bez_chyb={f3(nb)} nahrani={loads} {dur}s {notes}")

if __name__ == '__main__':
    main()
