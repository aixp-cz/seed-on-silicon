# NOTES – deska iCESugar (iCE40UP5K), měření kmitočtu první chyby

Start 09:11, první data z desky 09:14:51 (F=096000 L=1).

## Soubory
- `top.v` – návrh. 12 MHz doména (PLL port A = průchod 12 MHz): okna, měřák kmitočtu, převod na dekadické číslice, UART 115200. Rychlá doména (PLL port B, `clkf`): modul `fastpart`.
- `top.pcf` – piny 35 (clk), 6 (tx), 4 (rx), 39/40/41 LED.
- `build.sh SEED FMHZ` → `out/s<SEED>_f<FMHZ>.{bin,asc,log}`, řádek do `builds.csv`. Proměnné: `CLKC` (pevné omezení clkf, výchozí 52 MHz), `YDEF=-DTWOROUND` (starší dvoukolová varianta), `TAG` (přípona). Trvá cca 7 s (yosys ~3 s + nextpnr ~4 s); 4 souběžně cca 10–15 s.
- `flash_read.ps1 -Bin out\s1_f96.bin -Seconds 10` (PowerShell 7; `-NoFlash` jen čte; `-Wait 12` čekání po kopii). Zkopíruje na E:, čeká, kontroluje E:\FAIL.TXT, čte COM12, filtruje řádky `F=...`, ukládá do `raw/<jméno>_<čas>.txt`.
- `sim/tb.v`, `sim/result.txt` – simulace samokontroly.
- `freqs.txt` – dosažitelné kmitočty PLL 60–220 MHz (z icepll).

## Návrh
- PLL: `SB_PLL40_2_PAD` na pinu 35 (PLLOUTGLOBALA = 12 MHz pro pomalou doménu, PLLOUTGLOBALB = F). nextpnr ho umístil na X12/Y31/pll_3, prošlo bez chyb, na desce L=1 na všech zkoušených kmitočtech 24–192 MHz.
- Výpis každých ~0,51 s: `F=kHz L=lock(po celé okno) T=testy v okně E=chyby (saturace 32768) S=lepkavý příznak`. Okno RUN = 6 144 000 taktů 12 MHz (0,512 s). F = hrany děličky /4096 × 8 → rozlišení 8 kHz. T = hrany × 512 (jeden test na 8 taktů F).
- Měřená cesta: operandy s,k = 64bitový XNOR LFSR (posun o 1 bit, 1 LUT), jedno kolo `(s + rotl(k,19)) ^ rotl(s,7) ^ (k & rotr(s,4))` a XOR s `rotr(k,8)`. Výsledek se zachytí v `t` po 1 taktu (fáze 1) a v `r` po 7 taktech (fáze 7); operandy se mění jen ve fázi 0 (clock-enable). `x = t^r` (fáze 0) → OR po 4 bitech (fáze 1) → OR 8 (fáze 2) → předregistrovaný `inc` → 16b saturující čítač chyb. Fáze: 3b čítač + předdekódované registry.
- Přechody domén: run/clr 2FF do rychlé domény, čítač chyb + příznak čten 2FF až po zastavení okna (kvazistatické), dělička /4096 přes 3FF.
- Dvoukolová varianta (`-DTWOROUND`) dala 31,7–35,1 MHz na 9 seedech (pod cílem 35–60) → zvolena jednokolová.

## Pevné omezení a identita rozmístění (krok 3)
- `--pre-pack out/prepack_*.py`: `ctx.addClock("clkf", 52)` a `ctx.addClock("clk", 12)`. 52 MHz = těsně nad mediánem 51,14 MHz z 20 seedů. Log: „constraining clock net 'clkf' to 52.00 MHz“; Fmax pro seed 1 vychází 49,50 MHz na všech 12 postavených kmitočtech.
- ZMĚŘENO: porovnání `.asc` seedu 1 po blocích (11 089 bloků, stejné klíče): 24 vs 60 MHz liší se 1 řádek v `.io_tile 10 31` a 2 řádky v `.io_tile 11 31`; 24 vs 96: 1 řádek v `.io_tile 11 31`; 24 vs 192: 2 řádky v `.io_tile 11 31`. Všechny logické a směrovací bloky shodné. Dlaždice X10–11/Y31 jsou IO dlaždice nad PLL (X12/Y31) – domněnka, že jde o PLLCONFIG bity (sedí s počtem změněných DIVF/DIVQ/FILTER bitů, nedekódoval jsem je přes icebox).
- Pozn.: syntéza se dělá pro každý kmitočet zvlášť (parametry přes -D); JSON se liší, ale výsledné .asc ne (viz výše). Spolehlivější alternativa (P&R jednou + patch PLL bitů) není potřeba, dokud diff drží – doporučuji diff kontrolovat u každého nového seedu (stačí `cmp` mimo io_tile 10/11 31).

## Fmax na 20 seedech (F=96, CLKC=52) – ZMĚŘENO (nextpnr)
min 47,96 (seed 4, 16), max 54,45 (seed 8), medián 51,14; rozsah 13,5 %. Seed 1: 49,50 MHz. LC: 1 069.
Kritická cesta clkf (seed 1): z `fp.lf[*]` (LFSR operand) přes routing na sčítačku kola (carry chain) do `fp.r`/`fp.t` – 12,51 ns logika + 7,69 ns routing = 20,2 ns. Tedy měřená logika. Další cesty v clkf (komparátor atd.) jsou podle reportu kratší (nejdelší ostatní ~4–9 ns u děličky/řízení – ověřeno jen zběžně).

## Krok 1 – deska (ZMĚŘENO, první verze se dvěma koly, raw/s1_f{24,96,192}_2026121109*.txt)
- 24 MHz → F=024000 L=1 E=0; 96 → F=096000 L=1 E=32768 (saturace, 2 kola, Fmax 32); 192 → F=192000 L=1 **E=00001** v každém okně – podezřelé: při masivním selhání měřené logiky by měl čítač saturovat. Vysvětlení (domněnka): při 192 MHz selhávalo řízení čítače chyb (nepředregistrovaný enable/clr) → chyby MIMO měřenou cestu. Poté přidán předregistrovaný `inc`/`clrr`. Nad ~130 MHz jsem novou verzi s čítačem neověřoval kromě 132 MHz (E=32768, saturace – OK).

## Simulace (ZMĚŘENO, sim/result.txt)
fastpart při 100 MHz (perioda 10 ns), ~1000 testů, `assign #D` na výstup měřené logiky:
D=4 → E=0; D=9 → E=0; D=12 → E=1000 S=1; D=30 → E=1000; bez zpoždění → E=0.

## Krok 4 – seed 1, jednokolová verze (ZMĚŘENO, raw/s1_f*_202612110917*–0921*)
| F nastavená | okna | E v oknech |
|---|---|---|
| 84 | 5 | 0 |
| 96 | 7 (09:19) | 0 |
| 97,5 | 12 + 77 (40 s, 09:25–09:26, bez přehrání) | 0 |
| 99 | 11 | jednou 1, jinak 0 |
| 100,5 | 11 | jednou 1, jinak 0 |
| 102 | 7 | jednou 1, jinak 0 |
| 108 | 5 | 10–20 v každém okně |
| 132 | 5 | 32768 (saturace) |
Lock L=1 a F sedí s nastavenou (rozlišení 8 kHz; 100,5 → 100504) ve všech řádcích.
- Nejvyšší kmitočet bez chyby: 97,5 MHz (89 oken ≈ 46 s, ~555 M testů, 0 chyb). První chyba: 99 MHz (1 chyba za ~5,6 s).
- Přechod NENÍ ostrý: pásmo občasných chyb 99–~105 MHz (~1 chyba / 5 s), pak 108 MHz desítky za okno, 132 MHz saturace. Poměr první chyba / hlášená Fmax = 99/49,5 = 2,0.
- Neověřeno: delší okna (minuty) na 96–97,5 – vzácné chyby pod 99 MHz nelze vyloučit; teplota neřízená.

## Mřížka PLL 60–220 MHz (ZMĚŘENO z icepll, freqs.txt, 83 hodnot)
DIVR je vždy 0 (F = 12·(DIVF+1)/2^DIVQ): 60–66 MHz po 0,75 (DIVQ=4), 67,5–132 po 1,5 (DIVQ=3), 135–219 po 3 (DIVQ=2).
build.sh bere celé MHz a icepll zvolí nejbližší: `build.sh 1 98` → 97,5 MHz, `101` → 100,5 (skutečná hodnota je v builds.csv, sloupec f_achieved_mhz). Pro necelé hodnoty volat s celým číslem nejbližším bodu mřížky.

## Neověřeno / domněnky
- Strop PLL ani chování nad ním jsem neměřil (nejvýš 192 MHz, tam L=1 a F sedělo – ve staré verzi).
- Zda se při 99–105 MHz chyby objevují jen v měřené cestě: kritická cesta podle nextpnr ano, ostatní logika má podle reportu výrazně kratší cesty, ale nezávisle (např. pevným vzorem bez měřené logiky) jsem to na desce neověřil.
- Vzácné chyby pod 99 MHz při dlouhých oknech nevyloučeny; teplota neřízena, jediný kus desky.
