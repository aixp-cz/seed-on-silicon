# worst/ – nejhorší operandy (dlouhý přenos) vs. LFSR v témže bitstreamu

Vše zde je jen na počítači (návrh, simulace, sestavení). **Nic z toho neběželo na desce.**

## Návrh (top_w.v)
- Pomalá doména: `md` (0..4) se zvýší na konci výpisu (přechod do CLR); vypisuje se `mm` = režim právě skončeného okna.
  Řádek: `F=... L=. T=... E=..... S=. M=<0..4>`. Pořadí oken: M=0,1,2,3,4,0,...
- Rychlá doména: 2 synchronizační registry `ms0/ms1`, pak předregistrované `wm = (M!=0)` a `smask`.
  Vstup registru `lf` je multiplexer: `wm ? {18'b0, ~lf[45], 13'b0, smask} : krok LFSR` (povolení ph[0] jako dřív).
- Mapování: s = lf[31:0], k = lf[63:32]; sčítanec B = rotl(k,19) = {k[12:0],k[31:13]}, tedy B[0] = k[13] = lf[45].
  V M>=1 je s = smask (konstanta) a k střídá 0 a 1<<13, takže B střídá 0 a 1 a součet střídá smask a smask+1.
  - M=1: smask=FFFFFFFF → FFFFFFFF ↔ 00000000, přenos bit0→bit31 (31 kroků COUT), sum[31] se mění v každém testu.
  - M=2: 00FFFFFF (L=24, mění se sum[24]); M=3: 0000FFFF (L=16); M=4: 000000FF (L=8).
  - Obě hrany přenosu jsou dlouhé: při a=1, b=0 je cout=cin, takže i odeznění přenosu (B 1→0) se šíří celým řetězem.
  - Ostatní členy (rotl(s,7), k&rotr(s,4), rotr(k,8)) se mění jen krátkými cestami (s je konstantní, mění se 1 bit k).
- Po návratu do M=0 LFSR pokračuje ze vzoru (není to zakázaný stav samé jedničky XNOR-LFSR).

## Simulace (tb_w.v, jen rychlá doména, perioda 10 ns, 4000 testů na režim)
Model -DADDSIM=d: ripple sčítačka s d ns na bit přenosu (iverilog; tb kompiluje fp_only.v = fastpart vyříznutý z top_w.v).
| d [ns/bit] | práh L≈10/d | M=0 | M=1 (31) | M=2 (24) | M=3 (16) | M=4 (8) |
|---|---|---|---|---|---|---|
| 0.01 | - | 0 | 0 | 0 | 0 | 0 |
| 0.25 | 40 | 0 | 0 | 0 | 0 | 0 |
| 0.4 | 25 | 0 | 4000 | 0 | 0 | 0 |
| 0.5 | 20 | 1 | 4000 | 4000 | 0 | 0 |
| 0.7 | 14 | 1 | 4000 | 4000 | 4000 | 0 |
| 1.0 | 10 | 6 | 4000 | 4000 | 4000 | 0 |
| 1.3 | 7.7 | 17 | 4000 | 4000 | 4000 | 4000 |
| 2.1 | 4.8 | 130 | 4000 | 4000 | 4000 | 4000 |
V M=1 (d=0.5) se sum[31] mění naposled 15,50 ns po změně lf = 31 × 0,5 ns: změna projde celým řetězem.
Jednotné zpoždění celé cesty (-DSIMDELAY): 10,5 ns → 4000/4000 chyb ve všech režimech; 9,5 ns → 0.
Závěr simulace: M=k chybuje skokově přesně, když L·d > perioda; M=0 jen vzácně (dlouhé náhodné přenosy), řádově méně.

## Sestavení (build_w.sh, build_all.sh; CLKC=52 MHz pre-pack jako board/build.sh; výstup worst/out/)
- Seedy 1 a 8 × 48,54,60,...,114 MHz (icepll: všechny přesně dosažitelné, 48/54 MHz s DIVQ=4). 24 bitstreamů, LC 1088.
- Hlášená Fmax clkf (roh max): seed 1 = 48,20 MHz, seed 8 = 48,35 MHz (pro všech 12 kmitočtů shodná).
  typ = ×1,541: 74,3 / 74,5 MHz; min = ×2,694: 129,9 / 130,3 MHz (měřítko z corner/CORNER_ICE.md, ne nový výpočet icetime).
- Kritická cesta clkf (log f96): seed 1 lf → 31× COUT → t (20,75 ns); seed 8 lf(k) → 31× COUT → r (20,68 ns). Multiplexer ani řízení režimu kritické nejsou.
- .asc každého kmitočtu se od f48 téhož seedu liší o 2–8 řádků diffu (PLL) → rozmístění shodné.

## Měření (nespuštěno)
`python board/worst/scan.py --seed 1 --sec 20` (pak --seed 8); --selftest prošel. Zapisuje worst/scan.csv a worst/raw/;
flash_read.ps1 navíc ukládá kopii do board/raw/ (jako dosud).

## Simulace celého top_w (tb_uart.v, sim_top_short.v = top_w se zkrácenými okny RUNT=20000/CLRT=200, PLL stub 100 MHz, ADDSIM=0.5)
Dekódované řádky UARTu: `E=00001 S=1 M=0`, `E=20833 S=1 M=1`, `E=20834 S=1 M=2` (20 833 testů/okno = všechny);
pole M i přepínání režimu po oknech fungují. F/T nesedí, protože okno je zkrácené (měřítko platí pro RUNT=6144000).
Běh přerušen časovým limitem po 3 řádcích (M=3,4 v celém top nesimulovány; v tb_w.v ano).
