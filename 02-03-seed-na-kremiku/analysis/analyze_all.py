#!/usr/bin/env python3
# Znovuspustitelna analyza: loterie seedu, kremik vs. model. Jen standardni knihovna.
# Spusteni: python3 analysis/analyze_all.py   (cesty se odvozuji od umisteni skriptu)
import csv, math, os, random, statistics
from collections import defaultdict, Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = os.path.join(ROOT, "analysis")
F_BUILDS = os.path.join(ROOT, "board", "builds.csv")
F_THR = os.path.join(ROOT, "board", "thresholds.csv")
F_SIL = os.path.join(ROOT, "board", "silicon.csv")
F_RES = os.path.join(ROOT, "lottery", "results.csv")
NS = [1, 2, 4, 8, 16, 32]
NBOOT = 20000
UP5K_LC = 5280
WARN = []
FILESTAT = {}


def warn(m):
    WARN.append(m)


def read_csv(path, name, header, intcols=(), floatcols=(), optfloat=()):
    """Robustni cteni: vadne radky (pocet sloupcu, necitelna cisla) se vynechaji a nahlasi."""
    rows = []
    skipped = 0
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        rd = csv.reader(fh)
        first = next(rd, None)
        if first is None or [c.strip() for c in first] != header:
            warn("%s: neocekavana hlavicka %r" % (name, first))
        for ln, r in enumerate(rd, start=2):
            if not r or all(not c.strip() for c in r):
                continue
            if len(r) != len(header):
                skipped += 1
                warn("%s radek %d: %d sloupcu misto %d, vynechan: %s" % (name, ln, len(r), len(header), ",".join(r)[:80]))
                continue
            d = dict(zip(header, [c.strip() for c in r]))
            try:
                for c in intcols:
                    d[c] = int(float(d[c]))
                for c in floatcols:
                    d[c] = float(d[c])
                for c in optfloat:
                    d[c] = float(d[c]) if d[c] != "" else None
            except ValueError:
                skipped += 1
                warn("%s radek %d: necitelne cislo, vynechan: %s" % (name, ln, ",".join(r)[:80]))
                continue
            rows.append(d)
    FILESTAT[name] = {"nacteno": len(rows), "vynechano (vadne)": skipped}
    return rows


def pct(vals, p):
    s = sorted(vals)
    if len(s) == 1:
        return s[0]
    k = (len(s) - 1) * p / 100.0
    lo = int(math.floor(k))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def med(v):
    return statistics.median(v)


def stats(vals):
    m = med(vals)
    sd = statistics.pstdev(vals) if len(vals) > 1 else 0.0
    c = Counter(round(v, 4) for v in vals)
    top = max(c)
    return dict(N=len(vals), min=min(vals), p5=pct(vals, 5), med=m, p95=pct(vals, 95), max=max(vals), sd=sd,
                rng=(max(vals) - min(vals)) / m, r90=(pct(vals, 95) - pct(vals, 5)) / m,
                distinct=len(c), ntop=c[top], topval=top, counter=c)


def boot(vals, ns=NS, nb=NBOOT, seed=1):
    """Bootstrap: pro kazde N prumer max z N vyberu s vracenim; vraci i P(max>=prah)."""
    random.seed(seed)
    m = med(vals)
    base = sum(vals) / len(vals)  # presna ocekavana hodnota jednoho nahodneho seedu
    out = {}
    for n in ns:
        acc = 0.0
        h2 = h5 = 0
        for _ in range(nb):
            mx = max(random.choices(vals, k=n))
            acc += mx
            if mx >= m * 1.02 - 1e-12:
                h2 += 1
            if mx >= m * 1.05 - 1e-12:
                h5 += 1
        em = acc / nb
        out[n] = dict(emax=em, gain=(em - base) / m * 100.0 if m else 0.0, p2=h2 / nb, p5=h5 / nb)
    return out


def f(x, d=2):
    if x is None:
        return "n/a"
    s = "%.*f" % (d, x)
    return s[1:] if s.startswith("-") and float(s) == 0 else s


def md_table(head, rows):
    s = "| " + " | ".join(head) + " |\n|" + "|".join("---" for _ in head) + "|\n"
    for r in rows:
        s += "| " + " | ".join(str(c) for c in r) + " |\n"
    return s + "\n"


def ranks(v):
    idx = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and v[idx[j + 1]] == v[idx[i]]:
            j += 1
        for k in range(i, j + 1):
            r[idx[k]] = (i + j) / 2.0 + 1
        i = j + 1
    return r


def pearson(x, y):
    n = len(x)
    if n < 3:
        return None
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0 or syy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sxx * syy)


def spearman(x, y):
    return pearson(ranks(x), ranks(y)) if len(x) >= 3 else None


def ols(x, y):
    n = len(x)
    if n < 2:
        return None
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx == 0:
        return None
    a = sum((p - mx) * (q - my) for p, q in zip(x, y)) / sxx
    return a, my - a * mx


def thru0(x, y):
    sxx = sum(a * a for a in x)
    return None if sxx == 0 else sum(a * b for a, b in zip(x, y)) / sxx


# ---------------------------------------------------------------- SVG
FONT = "font-family=\"Arial, Helvetica, sans-serif\""
COL = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e", "#17becf", "#8c564b"]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def T(x, y, s, size=12, anchor="start", color="#222", rot=None, weight="normal"):
    tr = " transform=\"rotate(%d %.1f %.1f)\"" % (rot, x, y) if rot else ""
    return "<text x=\"%.1f\" y=\"%.1f\" font-size=\"%d\" text-anchor=\"%s\" fill=\"%s\" font-weight=\"%s\" %s%s>%s</text>" % (
        x, y, size, anchor, color, weight, FONT, tr, esc(s))


def svg_wrap(w, h, body):
    return ("<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"%d\" height=\"%d\" viewBox=\"0 0 %d %d\">"
            "<rect width=\"100%%\" height=\"100%%\" fill=\"#fff\"/>%s</svg>\n") % (w, h, w, h, "".join(body))


def nice_ticks(lo, hi, n=8):
    span = hi - lo
    if span <= 0:
        return [lo]
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw), default=mag)
    t = math.ceil(lo / step - 1e-9) * step
    out = []
    while t <= hi + 1e-9:
        out.append(round(t, 6))
        t += step
    return out


def axes(x0, y0, w, h, xmin, xmax, ymin, ymax, xt, yt, xlabel, ylabel, xfmt="%g", yfmt="%g", xmap=None):
    sx = xmap or (lambda v: x0 + (v - xmin) / (xmax - xmin) * w)
    sy = lambda v: y0 + h - (v - ymin) / (ymax - ymin) * h
    b = []
    for v in yt:
        b.append("<line x1=\"%.1f\" y1=\"%.1f\" x2=\"%.1f\" y2=\"%.1f\" stroke=\"#e4e4e4\"/>" % (x0, sy(v), x0 + w, sy(v)))
        b.append(T(x0 - 6, sy(v) + 4, yfmt % v, 11, "end"))
    for v in xt:
        b.append("<line x1=\"%.1f\" y1=\"%.1f\" x2=\"%.1f\" y2=\"%.1f\" stroke=\"#f0f0f0\"/>" % (sx(v), y0, sx(v), y0 + h))
        b.append(T(sx(v), y0 + h + 15, xfmt % v, 11, "middle"))
    b.append("<rect x=\"%.1f\" y=\"%.1f\" width=\"%.1f\" height=\"%.1f\" fill=\"none\" stroke=\"#555\"/>" % (x0, y0, w, h))
    if xlabel:
        b.append(T(x0 + w / 2, y0 + h + 34, xlabel, 12, "middle"))
    b.append(T(x0 - 44, y0 + h / 2, ylabel, 12, "middle", rot=-90))
    return b, sx, sy


def hist_counts(vals, lo, hi, step):
    nb = int(round((hi - lo) / step))
    c = [0] * nb
    for v in vals:
        i = int((v - lo) // step)
        c[max(0, min(nb - 1, i))] += 1
    return c


def svg_hist_overclock(path, vals, board_seeds, seedfmax):
    lo = math.floor(min(vals) * 2) / 2 - 0.5
    hi = math.ceil(max(vals) * 2) / 2 + 1.0
    c = hist_counts(vals, lo, hi, 0.5)
    ymax = max(c) * 1.12
    W, H = 800, 420
    x0, y0, w, h = 70, 40, 700, 300
    b, sx, sy = axes(x0, y0, w, h, lo, hi, 0, ymax, nice_ticks(lo, hi, 10), nice_ticks(0, ymax, 6),
                     "Hlášená Fmax (nextpnr, MHz) – koše po 0,5 MHz", "Počet seedů", yfmt="%d")
    b.insert(0, T(W / 2, 22, "Rozdělení hlášené Fmax měřeného návrhu (overclock, 1069 LC, N=%d seedů) – hlášeno nástrojem" % len(vals), 14, "middle", weight="bold"))
    for i, n in enumerate(c):
        if n:
            b.append("<rect x=\"%.1f\" y=\"%.1f\" width=\"%.1f\" height=\"%.1f\" fill=\"#6baed6\" stroke=\"#fff\"/>" % (
                sx(lo + i * 0.5), sy(n), sx(lo + (i + 1) * 0.5) - sx(lo + i * 0.5), y0 + h - sy(n)))
    for k, s in enumerate(sorted(board_seeds)):
        if s in seedfmax:
            xx = sx(seedfmax[s])
            b.append("<line x1=\"%.1f\" y1=\"%.1f\" x2=\"%.1f\" y2=\"%.1f\" stroke=\"#d62728\" stroke-width=\"2\"/>" % (xx, y0, xx, y0 + h))
            b.append(T(xx + 3, y0 + 12 + 12 * (k % 4), "seed %d" % s, 11, "start", "#d62728"))
    b.append("<line x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\" stroke=\"#d62728\" stroke-width=\"2\"/>" % (x0 + 10, H - 22, x0 + 40, H - 22))
    b.append(T(x0 + 48, H - 18, "seedy měřené na desce (svislá značka na jejich hlášené Fmax)", 11))
    open(path, "w", encoding="utf-8").write(svg_wrap(W, H, b))


def svg_hist_designs(path, groups):
    lo, hi, step = -10.0, 10.0, 0.5
    data = []
    for lab, vals in groups:
        m = med(vals)
        rel = [(v / m - 1) * 100 for v in vals]
        c = hist_counts(rel, lo, hi, step)
        n = len(vals)
        out = sum(1 for r in rel if r < lo or r >= hi)
        data.append((lab, [100.0 * k / n for k in c], n, out))
    ymax = max(max(d[1]) for d in data) * 1.1 if data else 1
    ph, gap = 130, 42
    W = 800
    H = 50 + len(data) * (ph + gap) + 10
    x0, w = 70, 700
    b = [T(W / 2, 22, "Šířka rozdělení hlášené Fmax – návrhy na UP5K (hlášeno nástrojem), osa x v % mediánu", 14, "middle", weight="bold")]
    for i, (lab, pc, n, out) in enumerate(data):
        y0 = 40 + i * (ph + gap)
        last = i == len(data) - 1
        ax, sx, sy = axes(x0, y0, w, ph, lo, hi, 0, ymax, list(range(-10, 11, 2)), nice_ticks(0, ymax, 3),
                          "Odchylka hlášené Fmax od mediánu návrhu (%)" if last else "", "Podíl seedů (%)", xfmt="%+d", yfmt="%g")
        b += ax
        b.append(T(x0 + 6, y0 + 14, "%s (N=%d seedů%s)" % (lab, n, ", mimo osu: %d" % out if out else ""), 12, "start", "#000", weight="bold"))
        for j, v in enumerate(pc):
            if v:
                b.append("<rect x=\"%.1f\" y=\"%.1f\" width=\"%.1f\" height=\"%.1f\" fill=\"%s\" stroke=\"#fff\"/>" % (
                    sx(lo + j * step), sy(v), sx(lo + (j + 1) * step) - sx(lo + j * step), y0 + ph - sy(v), COL[i % len(COL)]))
        b.append("<line x1=\"%.1f\" y1=\"%.1f\" x2=\"%.1f\" y2=\"%.1f\" stroke=\"#000\" stroke-dasharray=\"4 3\"/>" % (sx(0), y0, sx(0), y0 + ph))
    open(path, "w", encoding="utf-8").write(svg_wrap(W, H, b))


def svg_silicon(path, pts):
    W, H = 800, 560
    x0, y0, w, h = 80, 40, 690, 440
    xs = [p[1] for p in pts]
    ys = [v for p in pts for v in (p[2], p[3]) if v is not None]
    xmin, ymin = 40.0, 40.0
    xmax = math.ceil(max([60.0] + [x + 3 for x in xs]) / 5) * 5
    ymax = math.ceil(max([xmax * 2.0] + [y + 5 for y in ys]) / 10) * 10
    b, sx, sy = axes(x0, y0, w, h, xmin, xmax, ymin, ymax, nice_ticks(xmin, xmax, 8), nice_ticks(ymin, ymax, 8),
                     "Hlášená Fmax (nextpnr, MHz) – hlášeno nástrojem", "Kmitočet hodin na desce (MHz) – změřeno na desce")
    b.insert(0, T(W / 2, 22, "Práh chyb na křemíku vs. Fmax hlášená nástrojem (N=%d seedů)" % len(pts), 14, "middle", weight="bold"))
    b.append("<clipPath id=\"cp\"><rect x=\"%d\" y=\"%d\" width=\"%d\" height=\"%d\"/></clipPath>" % (x0, y0, w, h))
    for k, col in ((1, "#555"), (2, "#999")):
        b.append("<line clip-path=\"url(#cp)\" x1=\"%.1f\" y1=\"%.1f\" x2=\"%.1f\" y2=\"%.1f\" stroke=\"%s\" stroke-dasharray=\"6 4\"/>" % (
            sx(xmin), sy(k * xmin), sx(xmax), sy(k * xmax), col))
    for s, fm, a, bb in pts:
        if a is not None:
            b.append("<circle cx=\"%.1f\" cy=\"%.1f\" r=\"5\" fill=\"#d62728\"/>" % (sx(fm), sy(a)))
            b.append(T(sx(fm) + 8, sy(a) - 6, "seed %d" % s, 11, "start", "#d62728"))
        if bb is not None:
            b.append("<rect x=\"%.1f\" y=\"%.1f\" width=\"9\" height=\"9\" fill=\"#1f77b4\"/>" % (sx(fm) - 4.5, sy(bb) - 4.5))
            b.append(T(sx(fm) + 8, sy(bb) + 14, "seed %d" % s, 11, "start", "#1f77b4"))
    ly = y0 + 16
    b.append("<circle cx=\"%d\" cy=\"%d\" r=\"5\" fill=\"#d62728\"/>" % (x0 + 14, ly) + T(x0 + 26, ly + 4, "práh A (nejnižší kmitočet s trvalými chybami)", 11))
    b.append("<rect x=\"%d\" y=\"%d\" width=\"9\" height=\"9\" fill=\"#1f77b4\"/>" % (x0 + 9, ly + 15) + T(x0 + 26, ly + 24, "práh B (první chyba)", 11))
    b.append("<line x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\" stroke=\"#555\" stroke-dasharray=\"6 4\"/>" % (x0 + 8, ly + 40, x0 + 20, ly + 40) + T(x0 + 26, ly + 44, "y = x (co slibuje nástroj)", 11))
    b.append("<line x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\" stroke=\"#999\" stroke-dasharray=\"6 4\"/>" % (x0 + 8, ly + 58, x0 + 20, ly + 58) + T(x0 + 26, ly + 62, "y = 2x (orientace)", 11))
    open(path, "w", encoding="utf-8").write(svg_wrap(W, H, b))


def svg_bestofn(path, series):
    W, H = 800, 480
    x0, y0, w, h = 80, 40, 520, 360
    allg = [r[n]["gain"] for _, r in series for n in NS]
    ymax = max(allg + [1]) * 1.1
    sxf = lambda n: x0 + math.log2(n) / 5.0 * w
    b, sx, sy = axes(x0, y0, w, h, 0, 5, 0, ymax, [], nice_ticks(0, ymax, 7),
                     "N (počet seedů, ze kterých se vybírá nejlepší; log. osa)", "Zisk nejlepšího z N proti 1 seedu (% mediánu)",
                     xmap=lambda v: x0 + v / 5.0 * w)
    b.insert(0, T(W / 2, 22, "Očekávaný zisk nejlepšího z N seedů (bootstrap z hlášené Fmax)", 14, "middle", weight="bold"))
    for t in range(6):
        b.append("<line x1=\"%.1f\" y1=\"%d\" x2=\"%.1f\" y2=\"%d\" stroke=\"#f0f0f0\"/>" % (x0 + t / 5.0 * w, y0, x0 + t / 5.0 * w, y0 + h))
        b.append(T(x0 + t / 5.0 * w, y0 + h + 15, str(2 ** t), 11, "middle"))
    for i, (lab, r) in enumerate(series):
        col = COL[i % len(COL)]
        pts = " ".join("%.1f,%.1f" % (sxf(n), sy(r[n]["gain"])) for n in NS)
        b.append("<polyline points=\"%s\" fill=\"none\" stroke=\"%s\" stroke-width=\"2\"/>" % (pts, col))
        for n in NS:
            b.append("<circle cx=\"%.1f\" cy=\"%.1f\" r=\"3\" fill=\"%s\"/>" % (sxf(n), sy(r[n]["gain"]), col))
        b.append("<line x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\" stroke=\"%s\" stroke-width=\"2\"/>" % (x0 + w + 12, y0 + 20 + 22 * i, x0 + w + 30, y0 + 20 + 22 * i, col))
        b.append(T(x0 + w + 34, y0 + 24 + 22 * i, lab, 11))
    open(path, "w", encoding="utf-8").write(svg_wrap(W, H, b))


# ---------------------------------------------------------------- hlavni
def main():
    out = []
    P = out.append
    P("# Výsledky analýzy (generuje analysis/analyze_all.py)\n")
    P("Označení: **[deska]** = změřeno na desce, **[nástroj]** = hlášeno nástrojem (nextpnr). Desetinná tečka. Bootstrap: %d výběrů s vracením, random.seed(1). Zisk = (E[max z N] − průměr jednoho seedu) / medián × 100 %%.\n" % NBOOT)

    # ---- 1. overclock
    b = read_csv(F_BUILDS, "board/builds.csv", ["seed", "f_set_mhz", "f_achieved_mhz", "fmax_clkf_mhz", "lc", "clk_constraint_mhz"],
                 intcols=("seed", "f_set_mhz", "lc", "clk_constraint_mhz"), floatcols=("f_achieved_mhz", "fmax_clkf_mhz"))
    sel = [r for r in b if r["f_set_mhz"] == 96 and r["clk_constraint_mhz"] == 52]
    FILESTAT["board/builds.csv"]["použito (f_set=96, constraint=52)"] = len(sel)
    byseed = defaultdict(list)
    for r in sel:
        byseed[r["seed"]].append(r["fmax_clkf_mhz"])
    conflicts = {s: v for s, v in byseed.items() if max(v) - min(v) > 0.005}
    dups = sum(1 for v in byseed.values() if len(v) > 1)
    oc = {s: med(v) for s, v in byseed.items()}
    ocv = [oc[s] for s in sorted(oc)]
    lcs = sorted(set(r["lc"] for r in sel))
    P("## 1. Loterie měřeného návrhu „overclock“ [nástroj]\n")
    P("Zdroj: board/builds.csv, řádky f_set_mhz=96 a clk_constraint_mhz=52; %d řádků, %d různých seedů, seedů s duplicitním řádkem: %d, LC: %s.\n" % (len(sel), len(oc), dups, ",".join(map(str, lcs))))
    if conflicts:
        P("**ROZPOR:** seedy s různou Fmax v duplicitních řádcích (použit medián): " + "; ".join("seed %d: %s" % (s, v) for s, v in sorted(conflicts.items())) + "\n")
        warn("builds.csv: %d seedů s rozporem Fmax v duplicitách" % len(conflicts))
    else:
        P("Duplicitní řádky téhož seedu mají shodnou Fmax (rozporů: 0).\n")
    if len(ocv) < 2:
        P("Málo dat.\n")
        finish(out)
        return
    st = stats(ocv)
    P(md_table(["N", "min", "p5", "medián", "p95", "max", "sm. odchylka", "(max−min)/medián", "(p95−p5)/medián", "různých hodnot", "seedů s nejvyšší hodnotou"],
               [[st["N"]] + [f(st[k]) + " MHz" for k in ("min", "p5", "med", "p95", "max", "sd")] + [f(st["rng"] * 100) + " %", f(st["r90"] * 100) + " %", st["distinct"],
                 "%d z %d (%s %%) při %s MHz" % (st["ntop"], st["N"], f(100.0 * st["ntop"] / st["N"], 1), f(st["topval"]))]]))
    P("Nejčastější hodnoty Fmax [nástroj]: " + ", ".join("%s MHz ×%d" % (f(k), v) for k, v in st["counter"].most_common(6)) + ".\n")
    bo = boot(ocv)
    P(md_table(["N", "E[max z N] (MHz)", "zisk proti 1 seedu (% mediánu)", "P(max ≥ medián+2 %)", "P(max ≥ medián+5 %)"],
               [[n, f(bo[n]["emax"]), f(bo[n]["gain"]), f(bo[n]["p2"], 3), f(bo[n]["p5"], 3)] for n in NS]))
    P("Očekávaná hodnota jednoho náhodného seedu (průměr): %s MHz; medián %s MHz.\n" % (f(sum(ocv) / len(ocv)), f(st["med"])))

    # ---- 2. designy
    rs = read_csv(F_RES, "lottery/results.csv", ["design", "chip", "target_mhz", "seed", "fmax_mhz", "runtime_s", "lc", "nextpnr_version", "note", "jobs"],
                  intcols=("seed", "lc"), floatcols=("target_mhz", "fmax_mhz", "runtime_s"))
    bad = [r for r in rs if not (r["fmax_mhz"] > 0)]
    if bad:
        warn("results.csv: %d řádků s fmax<=0 vynecháno" % len(bad))
    FILESTAT["lottery/results.csv"]["vynecháno (fmax<=0)"] = len(bad)
    rs = [r for r in rs if r["fmax_mhz"] > 0]
    combos = defaultdict(list)
    for r in rs:
        combos[(r["design"], r["chip"])].append(r)
    P("## 2. Loterie návrhů z lottery/results.csv [nástroj]\n")
    chk_rows = []
    groups = {}
    for key in sorted(combos):
        rows = combos[key]
        per = defaultdict(list)
        for r in rows:
            per[r["seed"]].append(r)
        multi = [s for s, v in per.items() if len(set(x["target_mhz"] for x in v)) > 1]
        agree = sum(1 for s in multi if max(x["fmax_mhz"] for x in per[s]) - min(x["fmax_mhz"] for x in per[s]) <= 0.005)
        disagree = len(multi) - agree
        merged = disagree == 0
        if merged:
            vals = [med([x["fmax_mhz"] for x in per[s]]) for s in sorted(per)]
        else:
            vals = [x["fmax_mhz"] for x in rows]
            warn("%s/%s: stejný seed dává různou Fmax pro různé cíle (%d neshod) – cíle NEsloučeny, každý (seed, cíl) je vzorek" % (key[0], key[1], disagree))
        groups[key] = dict(vals=vals, lc=sorted(set(r["lc"] for r in rows)), rt=med([r["runtime_s"] for r in rows]), targets=sorted(set(r["target_mhz"] for r in rows)))
        chk_rows.append([key[0], key[1], len(rows), len(per), len(multi), agree, disagree, "ano" if merged else "NE"])
    P("Kontrola „stejný seed → stejná Fmax bez ohledu na target_mhz“ (seedy s ≥2 různými cíli):\n")
    P(md_table(["návrh", "čip", "řádků", "různých seedů", "seedů s ≥2 cíli", "shoda", "neshoda", "sloučeno na 1 hodnotu/seed"], chk_rows))
    tab = []
    gres = {}
    order = sorted(groups, key=lambda k: (groups[k]["lc"][0], k))
    for key in order:
        g = groups[key]
        v = g["vals"]
        if len(v) < 2:
            tab.append([key[0], key[1], ",".join(map(str, g["lc"])), len(v)] + ["n/a"] * 10)
            continue
        s = stats(v)
        gres[key] = (s, boot(v))
        tab.append([key[0], key[1], ",".join(map(str, g["lc"])), s["N"], f(s["min"]), f(s["p5"]), f(s["med"]), f(s["p95"]), f(s["max"]), f(s["sd"]),
                    f(s["rng"] * 100) + " %", f(s["r90"] * 100) + " %", "%d / nejv. ×%d" % (s["distinct"], s["ntop"]), f(g["rt"], 1)])
    P(md_table(["návrh", "čip", "LC", "N", "min (MHz)", "p5", "medián", "p95", "max", "sm. odch.", "(max−min)/med", "(p95−p5)/med", "různých hodn. / seedů s max", "medián doby běhu (s)"], tab))
    P("Cíle (target_mhz) v datech: " + "; ".join("%s/%s: %s" % (k[0], k[1], ",".join(f(t, 1) for t in groups[k]["targets"])) for k in order) + " MHz. Po sloučení se každý seed počítá jednou.\n")
    P("Bootstrap po návrzích (zisk nejlepšího z N v % mediánu; v závorce P(≥ med+2 %) / P(≥ med+5 %)):\n")
    brow = []
    for key in order:
        if key in gres:
            r = gres[key][1]
            brow.append([key[0] + "/" + key[1]] + ["%s (%s/%s)" % (f(r[n]["gain"]), f(r[n]["p2"], 2), f(r[n]["p5"], 2)) for n in NS[1:]])
    P(md_table(["návrh/čip"] + ["N=%d" % n for n in NS[1:]], brow))

    # ---- 3. pravidlo
    P("## 3. Tabulka „pravidlo“: zisk × šířka rozdělení × LC [nástroj]\n")
    allrows = [("overclock (měřený)/ice40up5k", st["rng"], 1069, bo, st["N"])]
    for key in gres:
        s, r = gres[key]
        allrows.append(("%s/%s" % key, s["rng"], groups[key]["lc"][0], r, s["N"]))
    allrows.sort(key=lambda t: t[2])
    P(md_table(["návrh/čip", "LC", "zaplnění čipu (LC/5280)", "N seedů", "zisk best-of-2 (%)", "best-of-4", "best-of-8", "best-of-16", "(max−min)/medián (%)"],
               [[t[0], t[2], ("%s %%" % f(100.0 * t[2] / UP5K_LC, 1)) if "gw2a18" not in t[0] else "(jiný čip, n/a)", t[4]] + [f(t[3][n]["gain"]) for n in (2, 4, 8, 16)] + [f(t[1] * 100)] for t in allrows]))

    # ---- 4. kremik
    thr = read_csv(F_THR, "board/thresholds.csv", ["cas_iso", "seed", "prah_A_mhz", "prah_B_mhz", "nejvyssi_bez_chyby_mhz", "pocet_nahrani", "trvani_s"],
                   intcols=("seed",), optfloat=("prah_A_mhz", "prah_B_mhz", "nejvyssi_bez_chyby_mhz"))
    P("## 4. Křemík\n")
    P("### 4a. Prahy z board/thresholds.csv [deska] vs. hlášená Fmax [nástroj]\n")
    P("Všechna měření (opakovaná měření téhož seedu jsou zvlášť):\n")
    P(md_table(["čas", "seed", "práh A (MHz)", "práh B (MHz)", "nejvyšší bez chyby (MHz)", "počet nahrání", "trvání (s)"],
               [[r["cas_iso"], r["seed"], f(r["prah_A_mhz"], 1), f(r["prah_B_mhz"], 1), f(r["nejvyssi_bez_chyby_mhz"], 1), r["pocet_nahrani"], r["trvani_s"]] for r in thr]) if thr else "Zatím žádná data.\n")
    ts = defaultdict(lambda: {"A": [], "B": []})
    for r in thr:
        if r["prah_A_mhz"] is not None:
            ts[r["seed"]]["A"].append(r["prah_A_mhz"])
        if r["prah_B_mhz"] is not None:
            ts[r["seed"]]["B"].append(r["prah_B_mhz"])
    pts = []
    trows = []
    for s in sorted(ts):
        A = med(ts[s]["A"]) if ts[s]["A"] else None
        B = med(ts[s]["B"]) if ts[s]["B"] else None
        fm = oc.get(s)
        if fm is None:
            warn("seed %d z thresholds.csv nemá hlášenou Fmax v builds.csv (f_set=96, constraint=52)" % s)
        trows.append([s, f(fm), f(A, 1), f(B, 1), f(A / fm, 3) if A is not None and fm else "n/a", f(B / fm, 3) if B is not None and fm else "n/a", "%d/%d" % (len(ts[s]["A"]), len(ts[s]["B"]))])
        if fm is not None:
            pts.append((s, fm, A, B))
    P("Souhrn po seedech (medián opakování; poslední sloupec = počet měření A/B):\n")
    P(md_table(["seed", "hlášená Fmax [nástroj] (MHz)", "práh A [deska] (MHz)", "práh B [deska] (MHz)", "A/Fmax", "B/Fmax", "měření A/B"], trows) if trows else "Zatím žádná data.\n")
    for lab, idx in (("A", 2), ("B", 3)):
        pp = [(p[1], p[idx]) for p in pts if p[idx] is not None]
        x = [a for a, _ in pp]
        y = [c for _, c in pp]
        P("**Práh %s: počet bodů: %d**%s\n" % (lab, len(pp), " (méně než 5 – jen čísla, žádné závěry o významnosti)" if len(pp) < 5 else ""))
        if pp:
            rat = [c / a for a, c in pp]
            L = ols(x, y)
            z = thru0(x, y)
            P(md_table(["Pearson r", "Spearman ρ", "regrese %s = a·Fmax + b" % lab, "regrese přes počátek %s = k·Fmax" % lab, "rozsah %s/Fmax" % lab],
                       [[f(pearson(x, y), 3), f(spearman(x, y), 3), ("a=%s, b=%s MHz" % (f(L[0], 3), f(L[1], 2))) if L else "n/a (potřeba ≥2 různé Fmax)",
                         ("k=%s" % f(z, 3)) if z is not None else "n/a", "%s – %s" % (f(min(rat), 3), f(max(rat), 3))]]))
    sil = read_csv(F_SIL, "board/silicon.csv", ["cas_iso", "seed", "fmhz_zadano", "f_set_khz", "f_mereno_khz", "oken", "soucet_E", "max_E", "oken_s_chybou", "lock_ok", "soubor_raw"],
                   intcols=("seed", "fmhz_zadano", "f_set_khz", "f_mereno_khz", "oken", "soucet_E", "max_E", "oken_s_chybou", "lock_ok"))
    P("### 4b. Měřené body z board/silicon.csv [deska]\n")
    good = [r for r in sil if r["lock_ok"] == 1]
    badl = [r for r in sil if r["lock_ok"] != 1]
    FILESTAT["board/silicon.csv"]["použito (lock_ok=1)"] = len(good)
    FILESTAT["board/silicon.csv"]["vyloučeno (lock_ok≠1)"] = len(badl)
    if badl:
        P("Vyloučeno z tabulky (lock_ok≠1, hodiny nezamkly na zadaném kmitočtu; %d řádků): " % len(badl) +
          "; ".join("seed %d zadáno %d kHz, naměřeno %d kHz" % (r["seed"], r["f_set_khz"], r["f_mereno_khz"]) for r in badl) + ".\n")
        warn("silicon.csv: %d řádků s lock_ok!=1 vyloučeno z tabulky" % len(badl))
    agg = defaultdict(lambda: [0, 0, 0, 0, 0])
    for r in good:
        a = agg[(r["seed"], r["f_set_khz"])]
        a[0] += r["oken"]
        a[1] += r["soucet_E"]
        a[2] += r["oken_s_chybou"]
        a[3] = max(a[3], r["max_E"])
        a[4] += 1
    P("Řádky téhož seedu a kmitočtu (opakovaná měření) jsou sečteny. Seřazeno podle seedu a kmitočtu. E = počet chyb.\n")
    P(md_table(["seed", "kmitočet (MHz)", "měření", "oken", "součet E", "průměr E / okno", "max E (okno)", "podíl oken s chybou"],
               [[s, f(k / 1000.0, 1), a[4], a[0], a[1], f(a[1] / a[0], 2) if a[0] else "n/a", a[3], (f(100.0 * a[2] / a[0], 1) + " %") if a[0] else "n/a"] for (s, k), a in sorted(agg.items())]) if agg else "Zatím žádná data.\n")

    # ---- grafy
    svg_hist_overclock(os.path.join(AN, "hist_overclock.svg"), ocv, set(list(ts) + [r["seed"] for r in good]), oc)
    up = [("%s (%s LC)" % (k[0], groups[k]["lc"][0]), groups[k]["vals"]) for k in order if k[1] == "ice40up5k" and len(groups[k]["vals"]) >= 2]
    svg_hist_designs(os.path.join(AN, "hist_designs.svg"), up)
    svg_silicon(os.path.join(AN, "silicon_vs_model.svg"), [p for p in pts if p[2] is not None or p[3] is not None])
    series = [("overclock (1069 LC)", bo)] + [("%s/%s (%d LC)" % (k[0], k[1], groups[k]["lc"][0]), gres[k][1]) for k in order if k in gres]
    svg_bestofn(os.path.join(AN, "bestofn.svg"), series)
    P("Grafy: hist_overclock.svg, hist_designs.svg, silicon_vs_model.svg, bestofn.svg (v adresáři analysis/).\n")
    finish(out)


def finish(out):
    P = out.append
    P("## Kontroly\n")
    P("### (a) Bootstrap na umělých datech\n")
    rows = []
    checks = []
    r = boot([5.0] * 10, ns=[2, 8])
    rows.append(["všechny hodnoty 5.0, E[max z 2]", "5.0000", f(r[2]["emax"], 4)])
    checks.append((5.0, r[2]["emax"], 1e-9))
    rows.append(["všechny stejné, zisk (% mediánu)", "0.0000", f(r[2]["gain"], 4)])
    checks.append((0.0, r[2]["gain"], 1e-9))
    d = [0.0, 1.0] * 50
    for n in (2, 4, 8):
        exp = 1 - 0.5 ** n
        r = boot(d, ns=[n])
        rows.append(["0/1 půl na půl, E[max z %d]" % n, f(exp, 4), f(r[n]["emax"], 4)])
        checks.append((exp, r[n]["emax"], 0.015))
    r = boot([float(i) for i in range(1, 101)], ns=[2])
    rows.append(["rovnoměrně 1..100, E[max z 2] = Σk(2k−1)/100² (přesně)", "67.1650", f(r[2]["emax"], 4)])
    checks.append((67.17, r[2]["emax"], 1.0))
    ok = all(abs(e - g) <= t for e, g, t in checks)
    P(md_table(["test", "očekáváno", "spočteno"], rows))
    P("Shoda v toleranci bootstrapu: **%s**.\n" % ("ANO" if ok else "NE"))
    if not ok:
        warn("syntetický test bootstrapu mimo toleranci")
    P("### (b) Načtené a vynechané řádky\n")
    P(md_table(["soubor", "položka", "počet"], [[fn, k, v] for fn, d_ in FILESTAT.items() for k, v in d_.items()]))
    P("Varování při zpracování (%d):\n" % len(WARN))
    P(("\n".join("- " + w for w in WARN) + "\n") if WARN else "žádná\n")
    open(os.path.join(AN, "RESULTS.md"), "w", encoding="utf-8").write("\n".join(out))
    print("Hotovo: %d varování" % len(WARN))
    for w in WARN:
        print("VAROVANI:", w)


if __name__ == "__main__":
    main()
