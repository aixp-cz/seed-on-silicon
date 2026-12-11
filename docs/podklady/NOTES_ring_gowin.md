# Kruhové oscilátory z LUT – GW2A-18 (Tang Primer 20K), 2026-12-11

## Stav (průběžně)
- 10:29 Sestavení: yosys bez potíží (instance LUT1/LUT2 s (* keep *)). nextpnr-himbaechel BEZ `--ignore-loops` skončí:
  `Info: Found 6 combinational loops:` ... `ERROR: Timing analysis failed due to combinational loops.` (out/ring_noignore.pnr.log).
  S `--ignore-loops` projde (~20 s celý řetězec), .fs vznikne.
- 10:30 Deska: první čísla OK (raw/ring1-*.txt). Měřič: PLL 102 600 kHz, C27 27 000 kHz přesně. Povolení 0 => F=0.

## Návrh (ring.v)
- Kruh: stupeň 0 = LUT2 INIT=4'b0111 (NAND(en, poslední)), stupně 1..N-1 = LUT1 INIT=2'b01 (invertor). N = 3,5,9,17,33,65.
- Každý kanál: ripple dělička /1024 (10 FF, první taktovaný přímo výstupem kruhu s[N-1]) -> 3 FF synchronizace v 27 MHz -> čítač hran za okno 0,512 s.
  F[kHz] = 2 × hrany. Kvantum 2 kHz. Kanály 6 = rPLL 102,6 MHz, 7 = přímo clk 27 MHz (kontrola měřiče).
- Režimy cyklicky: M=A všechny kruhy zapnuté, M=1..6 jen kruh č. (pořadí 3,5,9,17,33,65), M=Z vše vypnuto. Každý režim = 1 okno, 8 řádků.

## Příkazy
- `bash gowin/ring/build.sh ring --ignore-loops`  (yosys synth_gowin; nextpnr-himbaechel ... --freq 27 --sdf out/ring.sdf --report out/ring.rep.json --detailed-timing-report --ignore-loops; gowin_pack)
- `powershell -File gowin\ring\load_read.ps1 -Fs gowin\ring\out\ring.fs -Sec 12 -Tag ring1` (jen SRAM, -m)

## Model (10:33) – z SDF, který nextpnr zapíše i s --ignore-loops (model.py, out/model.json)
- SDF: LUT IOPATH I0->F (344:446:549) ps (min:typ:max), stejné pro náběžnou i sestupnou hranu; LUT2 I1->F 363:466:569 (cesta en, do smyčky nevstupuje).
  INTERCONNECT po spojích: jedna hodnota (min=typ=max), 4–907 ps podle trasy. T_model = 2 × Σ(LUT I0->F + spoj) po obvodu.
- Výsledky model.py:
  N=3  LUT 1338 typ, spoje 314 -> T 3,304 ns, F 302,7 MHz (min..max roh 255,0..371,5)
  N=5  2230 + 740  -> 5,940 ns, 168,4 MHz (143,5..203,3)
  N=9  4014 + 1408 -> 10,844 ns, 92,2 MHz (78,8..111,0)
  N=17 7582 + 2823 -> 20,810 ns, 48,1 MHz (41,1..57,7)
  N=33 14718 + 7459 -> 44,354 ns, 22,5 MHz (19,5..26,6)
  N=65 28990 + 13753 -> 85,486 ns, 11,7 MHz (10,1..13,8)

## Kontrola trasy (check.py, z out/ring.pnr.json)
- Každý kruh přesně N buněk (typy jen LUT1, LUT2), každý výstup F má právě 1 uživatele v kruhu (I0 dalšího stupně) + u posledního stupně CLK děličky; žádná vložená passthrough LUT v kruzích (216 passthrough LUT v SDF jsou jen u D vstupů čítačů).
- Žádná síť kruhu nejde přes globální/dlouhé dráty (GB/GT/SPINE/LW v ROUTING: 0). Kruh N=3 leží v 1 dlaždici (X32Y8), N=65 ve 23 dlaždicích.

## Kontrola z bitstreamu (10:33, bitcheck.py; `gowin_unpack -d GW2A-18 -o out/unpack.v out/ring.fs`, 16 s)
- Z rozbaleného .fs (assign = zapnuté pipy, `define = aliasy drátů mezi dlaždicemi) jsem prošel graf: výstup F LUT -> dráty -> vstupy LUT, na kterých INIT skutečně závisí.
  Pro všech 6 kruhů: smyčka má přesně N LUT, je uzavřená, každý výstup vede na právě 1 závislý vstup LUT (+ CLK děličky), INIT jen 5555 (=~I0) a 1× 7777 (NAND), množina LUT == BEL z pnr.json. Výsledek: out/bitcheck.txt.
- NEOVĚŘENO: shoda pip po pipu mezi ROUTING v pnr.json a bitstreamem (ověřena jen topologie LUT).

## Měření seed 1 (raw/ring_long-20261211-103342.txt, 200 s, ~46 oken na kruh a režim; out/anal_long.txt)
- Měřič: C27 = 27 000 kHz ve všech 372 oknech; PLL 102 600 kHz (sd 0,18 kHz). M=Z: 276× F=0; vypnuté kruhy v režimu jeden-po-druhém 1400× F=0.
- Změřeno (MHz, jeden / všechny naráz): N=3 309,53 / 309,86; N=5 179,75 / 179,91; N=9 95,10 / 95,02; N=17 49,685 / 49,659; N=33 24,149 / 24,159; N=65 12,203 / 12,196.
- model/změřeno (perioda, typ): 1,023 1,068 1,031 1,034 1,071 1,043 – model je ve všech kruzích pomalejší o 2–7 %, uvnitř min..max.
- Přímky: měření T = -0,903 + 1,2743·N ns (637 ps/stupeň); model T = -0,901 + 1,3344·N ns (667 ps/stupeň; z toho LUT 446 ps, spoje průměr 221 ps).
- POZOROVÁNÍ (nevysvětleno): v režimu jeden-po-druhém jsou krátké kruhy BIMODÁLNÍ mezi okny: N=3 ~309,25 vs ~309,78 MHz, N=5 179,50 vs 179,95, N=9 94,94 vs 95,22 (0,2–0,3 %).
  V režimu všechny naráz jen horní hladina a sd 5× menší. Kruh N=3 v M=1 navazuje bez restartu na M=A (en zůstává 1), takže to není start kruhu. Příčinu jsem neurčil.
- Drift (poslední třetina vs první třetina, ~3 min): |drift| < 200 ppm kromě bimodálních (N=9 +1331 ppm = jiný podíl hladin).

## Kde model vzít (zjištěno)
- `--report X.json --detailed-timing-report`: s --ignore-loops kruhy vůbec neobsahuje (detailed_net_timings 413 sítí, žádná síť kruhu; critical_paths jen domény děliček). Nepoužitelné.
- `--sdf X.sdf`: obsahuje IOPATH každé LUT (min:typ:max) a INTERCONNECT každého spoje driver->sink po routingu => přímo součet po kruhu. Použito. Dvojče s registrem nebylo potřeba.
- Python API (--run/--post-route) jsem nezkoušel.

## Seed 2 (jiné umístění, raw/ring_s2-*.txt, 60 s, 14 oken; out/anal_s2.txt) – test, zda model sleduje trasu
- Bitstream ověřen stejně (out/bitcheck_s2.txt: všech 6 kruhů N LUT, uzavřené, LUT == BEL).
- model/změřeno: 1,024 1,052 1,080 1,059 1,038 1,040. Nejvýraznější: N=9 model 10,84 -> 13,16 ns (+21 %), změřeno 10,52 -> 12,18 ns (+16 %). Model změnu trasy sleduje správným směrem.
- Přímky s2: měření T = 0,542 + 1,1932·N ns (597 ps/stupeň); model T = 0,776 + 1,2374·N ns (619 ps/stupeň).
- N=5 v režimu jeden-po-druhém sd 1033 kHz (opět dvě hladiny).
## Společný fit (fit2.py, 12 kruhů): T_mer ≈ 1,041·LUT_model + 0,766·spoje_model, odchylka ≤ 3,9 % (jinak ≤ 1,6 %).
  => LUT v modelu sedí (~464 ps vs 446 typ), spoje model přeceňuje o ~23 %. To je ZÁVĚR z fitu, ne měření jednotlivých složek.
- Stav na konci: v SRAM desky je ring_s2.fs.
