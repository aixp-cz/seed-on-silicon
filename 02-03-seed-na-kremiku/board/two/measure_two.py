#!/usr/bin/env python
# measure_two.py --seed N | --seeds a,b,c [--lo 48 --hi 102 --sec 6 --wait 12] [--selftest] [--scan SEED]
# Dvoukolova varianta (TWOROUND). Prah A/B pro seed na iCESugar (iCE40UP5K). Bitstreamy two/out/s<SEED>_f<FMHZ>.bin,
# mrizka two/grid.txt, Fmax z two/lottery.csv. Zapisuje two/silicon_two.csv, two/thresholds_two.csv, two/raw/*.txt.
# --scan SEED: vsechny body mrizky vzestupne (bez puleni) -> two/scan_two.csv
import argparse, datetime, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'out')
BASH = r"C:\Program Files\Git\bin\bash.exe"
LINE = re.compile(r'^(?:\d\d:\d\d:\d\d\.\d+\s+)?F=(\d+) L=(\d) T=(\d+) E=(\d+) S=(\d)\s*$')
HERE_MSYS = "/d/servers/weby/aixp/_arena/claude/02-03-seed-na-kremiku/board/two"


class MeasureError(Exception):
    pass


def parse_line(s):
    m = LINE.match(s.strip())
    if not m:
        return None
    return dict(F=int(m[1]), L=int(m[2]), T=int(m[3]), E=int(m[4]), S=int(m[5]))


def check_windows(win, fset_khz):
    """Vrati text chyby, nebo None (L=1 vsude, F do +-0,5 % od nastaveneho)."""
    if not win:
        return "zadna uplna okna"
    for w in win:
        if w['L'] != 1:
            return "L=%d (PLL nezamkla) v okne F=%d" % (w['L'], w['F'])
        if abs(w['F'] - fset_khz) > 0.005 * fset_khz:
            return "F=%d kHz mimo +-0,5 %% od %.0f kHz" % (w['F'], fset_khz)
    return None


def summarize(win):
    fs = sorted(w['F'] for w in win)
    med = fs[len(fs) // 2] if fs else 0
    return dict(n=len(win), sumE=sum(w['E'] for w in win), maxE=max((w['E'] for w in win), default=0),
                werr=sum(1 for w in win if w['E'] > 0), med=med)


def persistent(r):
    return r['sumE'] >= 5 * r['n']


def search(n, meas):
    """Hleda prahy nad indexy 0..n-1. meas(i, mult) -> dict(n,sumE,...) nebo vyhodi MeasureError.
    Vraci dict(A, B, nb, note). A/B/nb jsou indexy nebo None."""
    out = dict(A=None, B=None, nb=None, note=[])
    if persistent(meas(0, 1)):
        out['note'].append("prah mimo rozsah (trvale chyby uz na --lo)")
        return out
    if not persistent(meas(n - 1, 1)):
        out['note'].append("prah mimo rozsah (na --hi nejsou trvale chyby)")
        return out
    lo, hi = 0, n - 1          # lo neni trvaly, hi je trvaly
    cache = {0: None}
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if persistent(meas(mid, 1)):
            hi = mid
        else:
            lo = mid
    A = hi
    out['A'] = A
    # kontrola monotonnosti: body A+2 a A+4 (pokud existuji) nesmi mit < 1/10 chyb na okno nez bod A
    rA = meas(A, 1)
    epA = rA['sumE'] / max(rA['n'], 1)
    for k in (2, 4):
        if A + k < n:
            rk = meas(A + k, 1)
            if rk['sumE'] / max(rk['n'], 1) < 0.1 * epA:
                out['note'].append("NEMONOTONNI")
                break
    # prah B: 3 body pod A (2x delsi cteni), pak dolu po jednom (nejvys 6), dokud neni bod bez chyb
    fine = {}
    for k in (1, 2, 3):
        if A - k >= 0:
            fine[A - k] = meas(A - k, 2)
    low = min(fine) if fine else A
    extra = 0
    while low > 0 and fine.get(low, {'sumE': 0})['sumE'] > 0 and extra < 6:
        low -= 1
        extra += 1
        fine[low] = meas(low, 2)
    ev = {i: r['sumE'] for i, r in fine.items()}
    ev[A] = 1  # A ma z definice trvale chyby
    zeros = [i for i in ev if ev[i] == 0]
    if not zeros:
        out['note'].append("B nenalezeno (bod bez chyb pod A nenalezen)")
    else:
        nb = max(zeros)
        out['nb'] = nb
        out['B'] = min(i for i in ev if i > nb and ev[i] > 0)
    return out


def selftest():
    ok = True

    def a(c, m):
        nonlocal ok
        print(("OK   " if c else "FAIL ") + m)
        ok = ok and bool(c)
    g = parse_line("09:21:04.217 F=100504 L=1 T=06432256 E=00000 S=0")
    a(g and g['F'] == 100504 and g['E'] == 0, "dobry radek (s casem) se rozparsuje")
    a(parse_line("F=100504 L=1 T=06432256 E=00000 S=0") is not None, "dobry radek bez casu se rozparsuje")
    a(check_windows([g], 100500) is None, "dobry radek projde kontrolou L/F")
    b = parse_line("F=100504 L=0 T=06432256 E=00000 S=0")
    a(check_windows([b], 100500) is not None, "L=0 selze: %s" % check_windows([b], 100500))
    b = parse_line("F=096000 L=1 T=06432256 E=00000 S=0")
    a(check_windows([b], 100500) is not None, "spatne F selze: %s" % check_windows([b], 100500))
    a(parse_line("F=100504 L=1 T=0643") is None, "useknuty radek -> None")
    a(parse_line("=100504 L=1 T=06432256 E=00000 S=0") is None, "radek bez zacatku -> None")
    a(parse_line("@prog 12 ok") is None, "hlaska programatoru -> None")
    a(check_windows([], 100500) is not None, "prazdna sada oken selze")
    a(check_windows([g, parse_line("F=100504 L=0 T=1 E=0 S=0")], 100500) is not None, "jedno spatne okno mezi dobrymi selze")
    # suchy beh pulenim; umela mrizka 84..126 po 1,5 (29 bodu)
    G = [84 + 1.5 * i for i in range(29)]

    def make(T, band):
        def meas(i, mult):
            f = G[i]
            if f >= T:
                return dict(n=9, sumE=9 * 50, maxE=60, werr=9, med=0)
            if f in band:
                return dict(n=9, sumE=1 * mult, maxE=1, werr=1, med=0)
            return dict(n=9, sumE=0, maxE=0, werr=0, med=0)
        return meas
    band = (100.5, 102.0)   # obcasne chyby pod prahem; 99.0 a nize bez chyb
    r = search(29, make(103.5, band))
    a(r['A'] is not None and G[r['A']] == 103.5, "A=103.5 (%s)" % (G[r['A']] if r['A'] is not None else None))
    a(r['B'] is not None and G[r['B']] == 100.5 and G[r['nb']] == 99.0, "B=100.5, nejvyssi bez chyby 99.0 (B=%s nb=%s)" % (
        G[r['B']] if r['B'] is not None else None, G[r['nb']] if r['nb'] is not None else None))
    r = search(29, make(85.5, ()))        # prah na spodnim kraji: lo (84) bez chyb, A = 85.5, pod nim jen 84 bez chyb
    a(r['A'] == 1 and r['nb'] == 0 and r['B'] == 1, "prah u --lo: A=85.5, B=85.5 (A=%s B=%s nb=%s)" % (r['A'], r['B'], r['nb']))
    r = search(29, make(126.0, (123.0, 124.5)))   # prah na hornim kraji
    a(r['A'] == 28 and G[r['B']] == 123.0 and G[r['nb']] == 121.5, "prah u --hi: A=126, B=123.0, bez chyb 121.5 (A=%s B=%s nb=%s)" % (r['A'], r['B'], r['nb']))
    r = search(29, make(84.0, ()))
    a(r['A'] is None and 'mimo rozsah' in r['note'][0], "prah <= lo -> prah mimo rozsah: %s" % r['note'])
    r = search(29, make(127.5, ()))
    a(r['A'] is None and 'mimo rozsah' in r['note'][0], "prah > hi -> prah mimo rozsah: %s" % r['note'])
    r = search(29, make(103.5, tuple(G[:21])))  # chyby i hluboko pod prahem: B jen nejistě / nenalezeno
    a(r['A'] is not None and r['B'] is None and any('B nenalezeno' in x for x in r['note']), "B nenalezeno kdyz chyby nekonci (limit 6 bodu): %s" % r['note'])
    # monotonnost: monotonni funkce -> bez poznamky; falesna nula nad prahem -> NEMONOTONNI
    r = search(29, make(103.5, band))
    a('NEMONOTONNI' not in r['note'], "monotonni funkce bez poznamky NEMONOTONNI: %s" % r['note'])

    def make_fz(T):
        def meas(i, mult):
            f = G[i]
            if f >= T + 2.9 and f < T + 7.0:      # falesna nula nad prahem (body A+2..A+4)
                return dict(n=9, sumE=0, maxE=0, werr=0, med=0)
            if f >= T:
                return dict(n=9, sumE=9 * 50, maxE=60, werr=9, med=0)
            return dict(n=9, sumE=0, maxE=0, werr=0, med=0)
        return meas
    r = search(29, make_fz(103.5))
    a(r['A'] is not None and G[r['A']] == 103.5 and 'NEMONOTONNI' in r['note'], "falesna nula nad prahem -> NEMONOTONNI: %s" % r['note'])
    # grid.txt a lottery.csv se daji nacist
    try:
        gg = load_grid()
        a(len(gg) >= 2 and gg == sorted(gg), "grid.txt nacten: %d bodu %.2f..%.2f" % (len(gg), gg[0][0], gg[-1][0]))
    except Exception as e:
        a(False, "grid.txt: %s" % e)
    print("SELFTEST OK" if ok else "SELFTEST FAIL")
    sys.exit(0 if ok else 1)


def load_grid():
    """grid.txt: 'FMHZ; skutecny_MHz' -> serazeny seznam (skutecny, FMHZ)."""
    g = []
    for l in open(os.path.join(HERE, 'grid.txt')):
        m = re.match(r'^\s*(\d+)\s*;\s*(\d+\.\d+)', l)
        if m:
            g.append((float(m[2]), int(m[1])))
    return sorted(g)


def fmax_for(seed):
    vals = set()
    p = os.path.join(HERE, 'lottery.csv')
    if os.path.exists(p):
        for l in open(p):
            f = l.strip().split(',')
            if len(f) >= 2 and f[0] == str(seed) and f[1]:
                try:
                    vals.add(float(f[1]))
                except ValueError:
                    pass
    return vals


def run_seed(a):
    seed = a.seed
    t0 = time.time()
    allgrid = load_grid()
    sel = [(g, n) for g, n in allgrid if a.lo - 1e-9 <= g <= a.hi + 1e-9]
    G = [g for g, n in sel]
    if len(G) < 2:
        print("mrizka v <%s,%s> ma < 2 body" % (a.lo, a.hi))
        return
    pts = []
    pts = [n for g, n in sel]
    fmv = fmax_for(seed)
    notes = []
    if len(fmv) > 1:
        notes.append("Fmax nejednotna v lottery.csv: %s" % sorted(fmv))
    fmax_s = ("%.2f" % list(fmv)[0]) if len(fmv) == 1 else ('' if not fmv else '/'.join("%.2f" % x for x in sorted(fmv)))
    sil = os.path.join(HERE, 'silicon_two.csv')
    thr = os.path.join(HERE, 'thresholds_two.csv')
    os.makedirs(os.path.join(HERE, 'raw'), exist_ok=True)
    if not os.path.exists(sil):
        open(sil, 'w').write("cas_iso,seed,f_set_khz,f_mereno_khz,oken,soucet_E,max_E,oken_s_chybou,lock_ok,soubor_raw\n")
    if not os.path.exists(thr):
        open(thr, 'w').write("cas_iso,seed,fmax_hlasena,prah_A_mhz,prah_B_mhz,nejvyssi_bez_chyby_mhz,pocet_nahrani,trvani_s,poznamka\n")
    loads = [0]

    def ensure_bin(i):
        n = pts[i]
        b = os.path.join(OUT, 's%d_f%d.bin' % (seed, n))
        if not (os.path.isfile(b) and os.path.getsize(b) > 0):
            w = "VAROVANI: chybi bitstream s%d_f%d (%.1f MHz), sestavuji" % (seed, n, G[i])
            print(w, flush=True)
            notes.append(w)
            r = subprocess.run([BASH, '-lc', "cd %s && bash build2.sh %d %d" % (HERE_MSYS, seed, n)], capture_output=True, text=True)
            if r.returncode != 0 or not (os.path.isfile(b) and os.path.getsize(b) > 0):
                raise MeasureError("build2.sh selhal pro seed %d FMHZ %d" % (seed, n))
        return b

    def flash_once(i, secs):
        b = ensure_bin(i)
        r = subprocess.run(['pwsh', '-NoProfile', '-File', os.path.join(BOARD, 'flash_read.ps1'), '-Bin', b,
                            '-Seconds', str(secs), '-Wait', str(a.wait)], capture_output=True, text=True)
        loads[0] += 1
        if r.returncode != 0:
            raise MeasureError("nahrani/cteni selhalo: " + (r.stdout[-300:] + r.stderr[-300:]).strip())
        lines = [l for l in r.stdout.splitlines() if not l.startswith('ULOZENO:')]
        allw = [parse_line(l) for l in lines]
        allw = [w for w in allw if w]
        win = allw[2:]      # prvni dve okna po nahrani zahodit
        raw = "s%d_f%d_%s.txt" % (seed, pts[i], datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
        open(os.path.join(HERE, 'raw', raw), 'w').write("# bin=%s read=%ss, vsechny radky (prvni 2 okna se zahazuji)\n" % (b, secs) + "\n".join(lines) + "\n")
        fset = G[i] * 1000
        err = check_windows(win, fset) if len(win) >= 3 else "jen %d oken po zahozeni" % len(win)
        s = summarize(win)
        open(sil, 'a').write("%s,%d,%.0f,%d,%d,%d,%d,%d,%d,%s\n" % (
            datetime.datetime.now().isoformat(timespec='seconds'), seed, fset, s['med'], s['n'], s['sumE'], s['maxE'], s['werr'], 0 if err else 1, raw))
        if err:
            raise MeasureError("neplatne mereni %.1f MHz: %s" % (G[i], err))
        print("  %7.1f MHz oken=%2d sumE=%6d maxE=%5d s_chybou=%d" % (G[i], s['n'], s['sumE'], s['maxE'], s['werr']), flush=True)
        return s

    def meas(i, mult):
        secs = int(round(a.sec * mult))
        try:
            return flash_once(i, secs)
        except MeasureError as e:
            print("  zkousim znovu (nove nahrani): %s" % e, flush=True)
            return flash_once(i, secs)      # druha chyba -> vyjimka vyse

    cache = {}

    def meas_cached(i, mult):
        if mult == 1:
            if i not in cache:
                cache[i] = meas(i, 1)
            return cache[i]
        return meas(i, mult)

    if a.scan:
        return scan(a, seed, G, pts, flash_once)
    res = None
    try:
        res = search(len(G), meas_cached)
        notes.extend(res['note'])
    except MeasureError as e:
        notes.append("seed ukoncen: %s" % e)
        print("SEED %d: %s" % (seed, e), flush=True)
    f1 = lambda i: ("%.1f" % G[i]) if i is not None else ''
    A = res['A'] if res else None
    row = "%s,%d,%s,%s,%s,%s,%d,%d,%s\n" % (datetime.datetime.now().isoformat(timespec='seconds'), seed, fmax_s,
                                          f1(A), f1(res['B']) if res else '', f1(res['nb']) if res else '', loads[0],
                                          round(time.time() - t0), "; ".join(notes).replace(',', ';'))
    open(thr, 'a').write(row)
    print("seed %d: A=%s B=%s bez_chyb=%s nahrani=%d %ds %s" % (seed, f1(A) or '-', (f1(res['B']) if res else '') or '-', (f1(res['nb']) if res else '') or '-',
                                                              loads[0], round(time.time() - t0), notes), flush=True)


def scan(a, seed, G, pts, flash_once):
    p = os.path.join(HERE, 'scan_two.csv')
    if not os.path.exists(p):
        open(p, 'w').write("cas_iso,seed,f_set_khz,f_mereno_khz,oken,soucet_E,max_E,oken_s_chybou,lock_ok\n")
    for i, g in enumerate(G):
        ts = datetime.datetime.now().isoformat(timespec='seconds')
        try:
            s = flash_once(i, int(round(a.sec)))
            row = "%s,%d,%.0f,%d,%d,%d,%d,%d,1\n" % (ts, seed, g * 1000, s['med'], s['n'], s['sumE'], s['maxE'], s['werr'])
        except MeasureError as e:
            print("  SCAN %.1f MHz: %s" % (g, e), flush=True)
            row = "%s,%d,%.0f,0,0,0,0,0,0\n" % (ts, seed, g * 1000)
        open(p, 'a').write(row)
    print("scan seed %d hotov: %d bodu" % (seed, len(G)), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--seeds', type=str, default='')
    ap.add_argument('--lo', type=float, default=48)
    ap.add_argument('--hi', type=float, default=102)
    ap.add_argument('--scan', type=int, default=0, help='SEED: zmerit vsechny body mrizky vzestupne -> scan_two.csv')
    ap.add_argument('--sec', type=float, default=6)
    ap.add_argument('--wait', type=int, default=12)
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        selftest()
    if a.scan:
        a.seed = a.scan
        run_seed(a)
        return
    seeds = [int(x) for x in a.seeds.split(',')] if a.seeds else ([a.seed] if a.seed > 0 else [])
    if not seeds:
        ap.error("zadej --seed N nebo --seeds a,b,c")
    for sd in seeds:
        a.seed = sd
        try:
            run_seed(a)
        except Exception as e:
            print("SEED %d CHYBA: %s" % (sd, e), flush=True)


if __name__ == '__main__':
    main()
