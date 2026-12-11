# Kruhové oscilátory z LUT – iCE40UP5K-SG48 (iCESugar), 2026-12-11

Metoda převzata z gowin/ring (6 kruhů N = 3,5,9,17,33,65; stupeň 0 NAND s povolením, ostatní invertory; ripple dělička /1024
přímo z výstupu kruhu, čítač hran v doméně 12 MHz za okno 0,512 s; F[kHz] = 2 × hrany; režimy M=A všechny, M=1..6 po jednom, M=Z vše vypnuto).

## Soubory
- ring.v (SB_LUT4 s (* keep *): u0 LUT_INIT 7777 = NAND(I0=poslední, I1=en), ostatní 5555 = ~I0; PLL SB_PLL40_2_PAD 276 MHz; kanály PLL a C12)
- build.sh SEED [args] (yosys synth_ice40; nextpnr-ice40 --up5k --package sg48 --freq 12 --no-promote-globals --sdf; icepack)
- load_read.ps1 (kopie .bin na E:, 12 s, FAIL.TXT, čtení COM12), raw/ surové řádky
- model.py (součet ze SDF), bitcheck.py (kontrola z bitstreamu přes icebox_vlog), icet.py (icetime -T po smyčce),
  corners.py (rohy min/typ/max z timings_up5k.txt), anal.py, table.py; výstupy v out/

## Průběh
- 11:44 nextpnr-ice40 BEZ --ignore-loops: "Found 6 combinational loops ... ERROR: Timing analysis failed due to combinational loops" (out/s1_noignore.log).
  S `--ignore-loops` projde, SDF se zapíše. Seed 1 a 2 sestaveny (~4 s každý).
- --no-promote-globals: aby výstupy kruhů (hodiny děliček) nedostaly SB_GB.
- 11:45 deska seed 1, 11:47 seed 2 (každý 50 s čtení, ~11 oken na kruh a režim). Seed 2 je v desce i teď (flash).

## Referenční kanály a nuly (změřeno)
- C12: 12 000 kHz ve všech 85 + 85 oknech. PLL 276 MHz (DIVR 0, DIVF 45, DIVQ 1): 276 000 kHz (s2 jednou 276 002) => dělička + čítač počítají správně aspoň do 276 MHz.
- M=Z: 66 + 66 oken F=0; vypnuté kruhy v režimu po jednom: 315 + 315 oken F=0.

## Kontrola, že na čipu je modelovaná smyčka (bitcheck.py, z .asc přes icebox_vlog)
- Graf LUT->LUT z bitstreamu, silně souvislé komponenty: přesně 6 cyklů, délky 3,5,9,17,33,65 (oba seedy).
  Každý cyklus: N-1 × výraz !n a 1 × (n ? !n : 1) (=NAND s en), každý výstup vede na právě 1 LUT v kruhu a na žádnou LUT mimo kruh,
  + 1 hodinový vstup FF (dělička). Žádná vložená průchozí LUT v kruzích. (61 LUT typu "n" v bitstreamu jsou mimo kruhy.)
- icetime -T po smyčce vypsal pro každý kruh přesně N LogicCell40 a N × (LocalMux+InMux), plus Cascade/Odrv/Span dle trasy.
- NEOVĚŘENO: shoda pip po pipu mezi trasou v nextpnr a bitstreamem (SDF vs icetime ale dávají stejné součty spojů, viz níže).

## Model – co nástroje mají
- SDF nextpnr-ice40: jedna hodnota (min=typ=max), rise=fall. LUT IOPATH I0->O 1284 ps vždy (logický pin I0),
  spoje 1761 ps pro lokální skok (= LocalMux 1099,3 + InMux 662,2 = roh MAX, náběžná hrana z timings_up5k.txt).
- icetime čte skutečné fyzické piny LUT z .asc: v kruzích jsou použity in0..in3 (nextpnr permutuje vstupy), in3 874 ps, in0 1285 ps.
  Spoje icetime = spoje SDF do ps. icetime bere roh MAX a horší z hran (max(rise,fall)).
- timings_up5k.txt (icestorm) má min:typ:max a zvlášť rise/fall. corners.py: T = Σ (rise+fall) přes prvky smyčky ve 3 rozích.
- Max frequency v logu nextpnr počítá ze stejných čísel (clk-to-q 1,39 = 1390,68 max; routing 1,76; logic 1,21 = in2 max) => roh MAX, horší hrana.

## Výsledky (out/table.txt, out/corners.txt, out/anal_s1.txt, out/anal_s2.txt) – měření = režim po jednom, 10–11 oken, první okno zahozeno
```
seed N | F_mer[MHz] sd[kHz] n | T_mer[ns] | T_SDF | T_icetime | SDF/mer icetime/mer | ps/stupen mer SDF(LUT+spoj) icetime(LC+spoj)
s1   3 |   95.047  28.6 11 |   10.521 |   18.270 |   18.170 | 1.737 1.727 |  1754 1284+1761 1267+1761
s1   5 |   58.246   8.8 10 |   17.169 |   30.450 |   29.822 | 1.774 1.737 |  1717 1284+1761 1221+1761
s1   9 |   33.607   4.3 10 |   29.756 |   54.810 |   51.990 | 1.842 1.747 |  1653 1284+1761 1127+1761
s1  17 |   17.370   3.0 10 |   57.570 |  104.616 |   98.812 | 1.817 1.716 |  1693 1284+1793 1107+1799
s1  33 |    8.808   1.5 11 |  113.533 |  202.266 |  196.652 | 1.782 1.732 |  1720 1284+1781 1199+1781
s1  65 |    4.542   1.0 11 |  220.159 |  395.850 |  384.146 | 1.798 1.745 |  1694 1284+1761 1194+1761
s2   3 |  100.655  33.2 11 |    9.935 |   18.270 |   17.348 | 1.839 1.746 |  1656 1284+1761 1130+1761
s2   5 |   59.671   9.1 10 |   16.759 |   30.450 |   29.638 | 1.817 1.769 |  1676 1284+1761 1203+1761
s2   9 |   33.980   4.5 10 |   29.429 |   54.810 |   51.220 | 1.862 1.740 |  1635 1284+1761 1085+1761
s2  17 |   17.193   3.8 10 |   58.162 |  105.702 |  100.352 | 1.817 1.725 |  1711 1284+1825 1138+1814
s2  33 |    8.964   1.3 11 |  111.560 |  202.266 |  191.772 | 1.813 1.719 |  1690 1284+1781 1125+1781
s2  65 |    4.437   0.9 11 |  225.354 |  404.792 |  388.368 | 1.796 1.723 |  1733 1284+1830 1158+1830
fit (12 kruhu, icetime slozky): T_mer = 0.344*LC_icetime + 0.729*spoje ; rel. odchylky: -0.019 -0.007 +0.012 +0.000 -0.005 +0.001 +0.011 +0.014 +0.014 +0.002 -0.002 -0.000

seed N | T_min T_typ T_max (rise+fall) [ns] | T_icetime(2*max hrany) | typ/mer max/mer | typ: LC+spoje ps/stupen
s1   3 |    6.15   10.75   16.57 |   18.17 | 1.022 1.575 | 808+984
s1   5 |   10.08   17.63   27.16 |   29.82 | 1.027 1.582 | 779+984
s1   9 |   17.56   30.70   47.30 |   51.99 | 1.032 1.589 | 721+984
s1  17 |   33.39   58.39   89.96 |   98.81 | 1.014 1.563 | 709+1008
s1  33 |   66.54  116.35  179.25 |  196.65 | 1.025 1.579 | 766+997
s1  65 |  129.90  227.11  349.91 |  384.15 | 1.032 1.589 | 763+984
s2   3 |    5.86   10.24   15.77 |   17.35 | 1.031 1.588 | 722+984
s2   5 |   10.03   17.54   27.02 |   29.64 | 1.046 1.612 | 769+984
s2   9 |   17.30   30.24   46.59 |   51.22 | 1.028 1.583 | 696+984
s2  17 |   33.94   59.33   91.41 |  100.35 | 1.020 1.572 | 728+1017
s2  33 |   64.81  113.31  174.58 |  191.77 | 1.016 1.565 | 720+997
s2  65 |  131.44  229.82  354.08 |  388.37 | 1.020 1.571 | 741+1027
```
Přímky (anal_*.txt): s1 měření T = +0,128 + 3,3935·N ns (1697 ps/stupeň), SDF model T = +0,328 + 6,0931·N ns (3047 ps/stupeň)
  s2 měření T = -1,185 + 3,4721·N ns (1736 ps/stupeň), SDF model T = -0,964 + 6,2278·N ns (3114 ps/stupeň)
Přímky rohů (z corners.txt): s1 typ(r+f) T = -0,191 + 3,5006·N (1750 ps/st.), max(r+f) 2697 ps/st., icetime 2960 ps/st., min 1001 ps/st.
  s2 typ(r+f) T = -1,013 + 3,5345·N (1767 ps/st.), icetime 2987 ps/st.
Rozdělení podle modelu typ (na stupeň): LUT ~700–810 ps + spoje ~985–1030 ps (rise+fall/2). SDF: LUT 1284 + spoje 1761–1830.

## Závěry (odvozené, ne přímo měřené)
- Roh TYP (rise+fall, ze stejné tabulky timings_up5k, kterou používá icetime i nextpnr) sedí na měření: typ/změřeno 1,014–1,046 u všech 12 kruhů
  (model o 1–5 % pomalejší, jako na Gowinu 2–8 % proti "typ").
- Co nástroje skutečně hlásí (SDF, Fmax, icetime) je roh MAX s horší hranou: SDF/změřeno 1,74–1,86, icetime/změřeno 1,72–1,77.
  Tedy časový model nextpnr-ice40 pro UP5K je pro LUT+lokální spoje ~1,75× pomalejší než tento kus křemíku (pokoj. teplota).
- Změna trasy s1->s2: změřeno N=3 -5,6 %, N=5 -2,4 %, N=9 -1,1 %, N=17 +1,0 %, N=33 -1,7 %, N=65 +2,4 % (perioda);
  icetime/typ -4,7, -0,5, -1,5, +1,6, -2,6, +1,2 %; SDF 0, 0, 0, +1,0, 0, +2,3 %. SDF nevidí změnu fyzického pinu LUT (vždy I0 1284 ps),
  icetime ano; obojí sleduje změnu spojů.
- Společný fit T = a·LC + b·spoje (table.py) je špatně podmíněný (spoje skoro vždy 1761 ps/skok) – koeficienty nebrat vážně.
- Synchronní obvod (board/NOTES) chyboval až na 1,9–2,15× hlášené Fmax; kruhy dávají ~1,75× u LUT+lokálních spojů. Zbytek (~10–20 %)
  domněnka: jiný mix prvků (carry, clk-to-q, setup, delší spoje) nebo okraj detekce chyb; neověřeno.
- Nejkratší věrohodný kruh: N=3 (95–101 MHz) – dělička ověřena PLL 276 MHz, perioda N=3 leží na přímce (reziduum < 0,25 ns) a poměr
  typ/změřeno 1,02–1,03 je stejný jako u dlouhých kruhů.
- Všechny naráz vs po jednom: všechny naráz o 0,25–0,33 % pomaleji u všech N (změřeno, oba seedy) – vzájemné ovlivnění (napájení?) – domněnka.

## Drift (raw/s2_drift-20261211-115103.txt, 150 s bez přehrání, ~35 oken na kruh; out/drift_s2.txt) – 11:51
- PLL 276 000–276 002 kHz, C12 12 000–12 002 kHz (kvantum 2 kHz), 1255 nul ve vypnutých kanálech.
- Poslední vs první třetina (~100 s): N=3 +307, N=5 -354, N=9 -139, N=17 -95, N=33 -223, N=65 -123 ppm; sd 1–25 kHz (≤ 0,03 %).
- Bimodalita z Gowinu (dvě hladiny mezi okny) zde NEpozorována; v 50s bězích jen pomalý pokles (~ -300 až -700 ppm, ohřev? domněnka).
- 11:51 hotovo, deska uvolněna (ve flash zůstává out/s2.bin).

## NEOVĚŘENO / nezkoušeno
- Shoda pip po pipu nextpnr vs bitstream; teplota/napětí; jiné kusy čipu; kritická cesta synchronního obvodu ze SDF v rohu typ (nestihnuto/nezkoušeno).
- Roh "typ" není to, co nástroje hlásí; jde o hodnoty z téže tabulky (timings_up5k.txt), které nextpnr/icetime nepoužívají.
