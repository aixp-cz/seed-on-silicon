# Kritické cesty sítě clkf, seedy 1–200 (board/out/s<SEED>_f96.log)

Skript: analysis/critpaths.py. V každém logu je jediný report „Critical path report for clock 'clkf'“ (ne dva); Fmax je poslední řádek „Max frequency for clock 'clkf'“ (po routování).
Logy seedů 3, 21, 77 jsou prázdné (nextpnr skončil na chybě parsování JSON top_f96.json) – tyto seedy se do statistik nepočítají (197 použitelných).

## Devět seedů
| seed | Fmax MHz | start (buňka) | konec (buňka) | celkem ns | logika / trasy ns | buněk | carry kroků (COUT) | bit sčítačky na konci |
|---|---|---|---|---|---|---|---|---|
| 1 | 49,50 | fp.lf_..Q_31_D_..LUT4_O_LC | fp.r_..Q_DFFLC | 20,20 | 12,51 / 7,69 | 33 | 31 | 0 (r) |
| 8 | 54,45 | fp.lf_..Q_31_D_..LUT4_O_LC | fp.t_..Q_DFFLC | 18,36 | 12,51 / 5,85 | 33 | 31 | 0 (t) |
| 63 | 54,45 | fp.lf_..Q_31_D_..LUT4_O_LC | fp.t_..Q_DFFLC | 18,36 | 12,51 / 5,85 | 33 | 31 | 0 (t) |
| 126 | 46,29 | fp.lf_..Q_31_D_..LUT4_O_LC | fp.r_..Q_DFFLC | 21,60 | 12,51 / 9,09 | 33 | 31 | 0 (r) |
| 136 | 51,03 | fp.lf_..Q_31_D_..LUT4_O_LC | fp.r_..Q_DFFLC | 19,60 | 12,51 / 7,08 | 33 | 31 | 0 (r) |
| 180 | 46,29 | fp.lf_..Q_31_D_..LUT4_O_LC | fp.r_..Q_DFFLC | 21,60 | 12,51 / 9,09 | 33 | 31 | 0 (r) |
| 33 | 46,74 | fp.lf_..Q_31_D_..LUT4_O_LC | fp.r_..Q_DFFLC | 21,40 | 12,51 / 8,88 | 33 | 31 | 0 (r) |
| 76 | 48,35 | fp.k_..Q_18_DFFLC | fp.r_..Q_DFFLC | 20,68 | 12,45 / 8,23 | 33 | 31 | 0 (r) |
| 34 | 52,52 | fp.lf_..Q_31_D_..LUT4_O_LC | fp.t_..Q_2_DFFLC | 19,04 | 11,96 / 7,08 | 31 | 29 | 2 (t) |

Poznámky: "bit sčítačky" je číslo z názvu buňky (Q_n; „Q_DFFLC“ = bit 0, to je ale odvození z pojmenování yosys, ne ověřená vazba na zdroj). Start „fp.lf_..Q_31_D…“ je buňka LFSR (první síť na cestě např. u seedu 1 fp.lf[0]); „fp.k_..Q_18“ je alias horní poloviny lf (top.v: k = lf[63:32]).

## Souhrn
1. Použitelných logů 197 z 200 (3, 21, 77 spadly na poškozený JSON).
2. Registrové dvojice (začátek, konec): 4 – (fp.lf→fp.t) 103×, (fp.lf→fp.r) 88×, (fp.k→fp.r) 3×, (fp.k→fp.t) 3×. Na úrovni konkrétních buněk 19 různých dvojic; nejčastější fp.lf_Q_31 → fp.t_Q (bit 0) 79×, druhá → fp.r_Q (bit 0) 64×.
3. Konec cesty: bit 0 v 158 seedech, bit 1 v 28, bit 2 v 9, bit 4 ve 2; start: fp.lf Q_31 v 179 seedech, jinak Q_27–30 (lf) nebo fp.k Q_12/Q_18 (6 seedů).
4. Všech 197 cest začíná v LFSR (fp.lf, resp. fp.k = horní polovina lf) a končí v fp.t nebo fp.r; žádná kritická cesta nevede přes komparátor, čítač chyb ani řízení fází. Šest seedů začíná ve fp.k místo fp.lf: 15, 76, 115, 176, 183, 199 (stále LFSR; jde o jiné jméno části téhož registru).
5. Seedy s nejvyšší Fmax 54,45 MHz: 15 (8, 25, 31, 37, 45, 54, 63, 64, 72, 94, 128, 135, 139, 158, 166). Všech 15 má identickou cestu: fp.lf_Q_31 → fp.t_Q (bit 0), 18,36 ns, 12,51 logika / 5,85 trasy, 33 buněk, 31 carry kroků.
6. Rozpad logiky je u prakticky všech seedů stejný (12,51 ns, 33 buněk, 31 carry); mění se jen trasy (5,85 až 9,09 ns u uvedených seedů). Odchylky: seed 34 (11,96 ns logiky, 31 buněk), seed 76 (12,45).
7. Domněnka se potvrzuje: strop tvoří pevný carry řetěz přes 32 bitů (logika ≈12,5 ns, 31 carry kroků, se seedem se nemění); seed mění jen trasy (u vrcholu 5,85 ns, u horších seedů až 9,09 ns). 54,45 MHz je nejvyšší hodnota v souboru. Zda jde o fyzický strop, z logů nejde poznat.
8. Z logů nejde poznat: která konkrétní bitová pozice lf/k je u start-buňky „zdrojem“ mimo pojmenování yosys, ani proč nejlepších 15 seedů dává přesně tytéž trasy (zdá se, že jde o totéž umístění, ale polohy buněk jsem nesrovnával).
