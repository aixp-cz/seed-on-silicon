#!/usr/bin/env python
# scan.py --seed N [--freqs 48,54,...,114] [--sec 20] [--wait 12] [--selftest]
# Projde kmitocty vzestupne, nahraje worst/out/s<SEED>_f<F>.bin pres board/flash_read.ps1,
# zkontroluje L=1 a F +-0,5 %, zahodi prvni 2 okna a pro kazdy rezim M zapise radek do worst/scan.csv.
import argparse, datetime, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.dirname(HERE)
LINE = re.compile(r'^(?:\d\d:\d\d:\d\d\.\d+\s+)?F=(\d+) L=(\d) T=(\d+) E=(\d+) S=(\d)(?: M=(\d))?\s*$')
FREQS = [48, 54, 60, 66, 72, 78, 84, 90, 96, 102, 108, 114]
HDR = "cas_iso,seed,f_set_khz,f_mereno_khz,M,oken,soucet_E,max_E,oken_s_chybou\n"


def parse_line(s):
    m = LINE.match(s.strip())
    if not m:
        return None
    return dict(F=int(m[1]), L=int(m[2]), T=int(m[3]), E=int(m[4]), S=int(m[5]),
                M=int(m[6]) if m[6] is not None else None)


def check_windows(win, fset_khz):
    if not win:
        return "zadna uplna okna"
    for w in win:
        if w['L'] != 1:
            return "L=%d (PLL nezamkla) v okne F=%d" % (w['L'], w['F'])
        if abs(w['F'] - fset_khz) > 0.005 * fset_khz:
            return "F=%d kHz mimo +-0,5 %% od %.0f kHz" % (w['F'], fset_khz)
        if w['M'] is None:
            return "radek bez pole M (stary bitstream?)"
    return None


def per_mode(win):
    out = {}
    for w in win:
        out.setdefault(w['M'], []).append(w)
    res = {}
    for m, ws in sorted(out.items()):
        fs = sorted(w['F'] for w in ws)
        res[m] = dict(n=len(ws), sumE=sum(w['E'] for w in ws), maxE=max(w['E'] for w in ws),
                      werr=sum(1 for w in ws if w['E'] > 0), med=fs[len(fs) // 2])
    return res


def selftest():
    ok = True

    def a(c, msg):
        nonlocal ok
        print(("OK   " if c else "FAIL ") + msg)
        ok = ok and bool(c)
    g = parse_line("09:21:04.217 F=096000 L=1 T=06144000 E=00012 S=1 M=1")
    a(g and g['F'] == 96000 and g['E'] == 12 and g['M'] == 1, "radek s casem a M")
    a(parse_line("F=096000 L=1 T=06144000 E=00000 S=0 M=0")['M'] == 0, "radek bez casu s M=0")
    n = parse_line("F=096000 L=1 T=06144000 E=00000 S=0")
    a(n is not None and n['M'] is None, "radek bez pole M se rozparsuje, M=None")
    a(check_windows([n], 96000) is not None, "radek bez M neprojde kontrolou")
    z = parse_line("F=096000 L=0 T=06144000 E=00000 S=0 M=2")
    a(z is not None and z['L'] == 0, "radek s L=0 se rozparsuje")
    a(check_windows([z], 96000) is not None, "L=0 selze: %s" % check_windows([z], 96000))
    a(check_windows([parse_line("F=090000 L=1 T=1 E=0 S=0 M=0")], 96000) is not None, "spatne F selze")
    a(parse_line("F=096000 L=1 T=0614") is None, "useknuty radek -> None")
    a(parse_line("F=096000 L=1 T=06144000 E=00000 S=0 M=") is None, "useknute M -> None")
    a(parse_line("@prog 12 ok") is None, "hlaska programatoru -> None")
    ws = [parse_line("F=096000 L=1 T=1 E=%05d S=%d M=%d" % (e, e > 0, m)) for m, e in
          [(0, 0), (1, 32768), (2, 5), (0, 1), (1, 32768), (2, 0)]]
    r = per_mode(ws)
    a(r[0] == dict(n=2, sumE=1, maxE=1, werr=1, med=96000) and r[1]['sumE'] == 65536 and r[2]['werr'] == 1,
      "souhrn po rezimech: %s" % r)
    a(check_windows(ws, 96000) is None, "dobra okna projdou kontrolou")
    print("SELFTEST OK" if ok else "SELFTEST FAIL")
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int)
    ap.add_argument('--freqs', default=','.join(map(str, FREQS)))
    ap.add_argument('--sec', type=float, default=20)
    ap.add_argument('--wait', type=int, default=12)
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        selftest()
    if a.seed is None:
        ap.error('--seed je povinny')
    csv = os.path.join(HERE, 'scan.csv')
    if not os.path.exists(csv):
        open(csv, 'w').write(HDR)
    os.makedirs(os.path.join(HERE, 'raw'), exist_ok=True)
    for f in sorted(int(x) for x in a.freqs.split(',')):
        b = os.path.join(HERE, 'out', 's%d_f%d.bin' % (a.seed, f))
        if not os.path.isfile(b):
            print("chybi %s, preskakuji" % b); continue
        r = subprocess.run(['pwsh', '-NoProfile', '-File', os.path.join(BOARD, 'flash_read.ps1'), '-Bin', b,
                            '-Seconds', str(a.sec), '-Wait', str(a.wait)], capture_output=True, text=True)
        if r.returncode != 0:
            print("f=%d: nahrani/cteni selhalo: %s" % (f, (r.stdout[-300:] + r.stderr[-300:]).strip())); continue
        lines = [l for l in r.stdout.splitlines() if not l.startswith('ULOZENO:')]
        raw = "s%d_f%d_%s.txt" % (a.seed, f, datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
        open(os.path.join(HERE, 'raw', raw), 'w').write("# bin=%s read=%ss\n" % (b, a.sec) + "\n".join(lines) + "\n")
        win = [w for w in (parse_line(l) for l in lines) if w][2:]
        err = check_windows(win, f * 1000)
        if err:
            print("f=%d: %s (raw/%s)" % (f, err, raw)); continue
        now = datetime.datetime.now().isoformat(timespec='seconds')
        with open(csv, 'a') as fh:
            for m, s in per_mode(win).items():
                fh.write("%s,%d,%d,%d,%d,%d,%d,%d,%d\n" % (now, a.seed, f * 1000, s['med'], m, s['n'], s['sumE'], s['maxE'], s['werr']))
                print("f=%d M=%d oken=%d sumE=%d maxE=%d s_chybou=%d" % (f, m, s['n'], s['sumE'], s['maxE'], s['werr']))


if __name__ == '__main__':
    main()
