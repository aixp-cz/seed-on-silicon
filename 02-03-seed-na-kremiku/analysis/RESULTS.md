# Výsledky analýzy (generuje analysis/analyze_all.py)

Označení: **[deska]** = změřeno na desce, **[nástroj]** = hlášeno nástrojem (nextpnr). Desetinná tečka. Bootstrap: 20000 výběrů s vracením, random.seed(1). Zisk = (E[max z N] − průměr jednoho seedu) / medián × 100 %.

## 1. Loterie měřeného návrhu „overclock“ [nástroj]

Zdroj: board/builds.csv, řádky f_set_mhz=96 a clk_constraint_mhz=52; 217 řádků, 198 různých seedů, seedů s duplicitním řádkem: 19, LC: 1069.

Duplicitní řádky téhož seedu mají shodnou Fmax (rozporů: 0).

| N | min | p5 | medián | p95 | max | sm. odchylka | (max−min)/medián | (p95−p5)/medián | různých hodnot | seedů s nejvyšší hodnotou |
|---|---|---|---|---|---|---|---|---|---|---|
| 198 | 46.29 MHz | 47.87 MHz | 51.03 MHz | 54.45 MHz | 54.45 MHz | 2.02 MHz | 15.99 % | 12.89 % | 50 | 15 z 198 (7.6 %) při 54.45 MHz |


Nejčastější hodnoty Fmax [nástroj]: 51.14 MHz ×26, 52.60 MHz ×24, 54.45 MHz ×15, 49.50 MHz ×14, 51.03 MHz ×13, 48.20 MHz ×11.

| N | E[max z N] (MHz) | zisk proti 1 seedu (% mediánu) | P(max ≥ medián+2 %) | P(max ≥ medián+5 %) |
|---|---|---|---|---|
| 1 | 50.66 | 0.01 | 0.250 | 0.090 |
| 2 | 51.82 | 2.27 | 0.438 | 0.175 |
| 4 | 52.73 | 4.07 | 0.677 | 0.314 |
| 8 | 53.49 | 5.56 | 0.899 | 0.529 |
| 16 | 54.06 | 6.67 | 0.990 | 0.780 |
| 32 | 54.37 | 7.28 | 1.000 | 0.953 |


Očekávaná hodnota jednoho náhodného seedu (průměr): 50.66 MHz; medián 51.03 MHz.

## 2. Loterie návrhů z lottery/results.csv [nástroj]

Kontrola „stejný seed → stejná Fmax bez ohledu na target_mhz“ (seedy s ≥2 různými cíli):

| návrh | čip | řádků | různých seedů | seedů s ≥2 cíli | shoda | neshoda | sloučeno na 1 hodnotu/seed |
|---|---|---|---|---|---|---|---|
| acc64 | ice40up5k | 418 | 300 | 100 | 100 | 0 | ano |
| pico_big | ice40up5k | 135 | 115 | 10 | 10 | 0 | ano |
| pico_default | ice40up5k | 145 | 100 | 30 | 30 | 0 | ano |
| serv_ram | gw2a18 | 120 | 120 | 0 | 0 | 0 | ano |
| serv_ram | ice40up5k | 178 | 100 | 60 | 60 | 0 | ano |


| návrh | čip | LC | N | min (MHz) | p5 | medián | p95 | max | sm. odch. | (max−min)/med | (p95−p5)/med | různých hodn. / seedů s max | medián doby běhu (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| acc64 | ice40up5k | 158 | 300 | 37.82 | 37.82 | 37.82 | 37.82 | 37.82 | 0.00 | 0.00 % | 0.00 % | 1 / nejv. ×300 | 1.0 |
| serv_ram | ice40up5k | 730 | 100 | 23.72 | 24.05 | 24.71 | 25.16 | 25.46 | 0.34 | 7.04 % | 4.50 % | 31 / nejv. ×2 | 10.6 |
| serv_ram | gw2a18 | 1038 | 120 | 101.68 | 106.22 | 114.22 | 121.06 | 123.99 | 4.54 | 19.53 % | 12.99 % | 111 / nejv. ×1 | 30.1 |
| pico_default | ice40up5k | 2002 | 100 | 24.81 | 25.15 | 26.05 | 26.87 | 27.35 | 0.53 | 9.75 % | 6.59 % | 56 / nejv. ×1 | 36.7 |
| pico_big | ice40up5k | 3773 | 115 | 18.43 | 19.52 | 21.07 | 22.16 | 22.95 | 0.77 | 21.45 % | 12.56 % | 94 / nejv. ×1 | 76.0 |


Cíle (target_mhz) v datech: acc64/ice40up5k: 12.0,39.7,75.6; serv_ram/ice40up5k: 12.0,25.9,49.4; serv_ram/gw2a18: 12.0; pico_default/ice40up5k: 12.0,27.5,52.4; pico_big/ice40up5k: 12.0,22.6,43.0 MHz. Po sloučení se každý seed počítá jednou.

Bootstrap po návrzích (zisk nejlepšího z N v % mediánu; v závorce P(≥ med+2 %) / P(≥ med+5 %)):

| návrh/čip | N=2 | N=4 | N=8 | N=16 | N=32 |
|---|---|---|---|---|---|
| acc64/ice40up5k | 0.00 (0.00/0.00) | 0.00 (0.00/0.00) | 0.00 (0.00/0.00) | 0.00 (0.00/0.00) | 0.00 (0.00/0.00) |
| serv_ram/ice40up5k | 0.75 (0.08/0.00) | 1.34 (0.15/0.00) | 1.82 (0.28/0.00) | 2.25 (0.47/0.00) | 2.63 (0.73/0.00) |
| serv_ram/gw2a18 | 2.26 (0.44/0.16) | 4.01 (0.69/0.29) | 5.41 (0.90/0.50) | 6.64 (0.99/0.76) | 7.58 (1.00/0.94) |
| pico_default/ice40up5k | 1.14 (0.21/0.00) | 2.03 (0.37/0.00) | 2.72 (0.61/0.00) | 3.29 (0.84/0.00) | 3.79 (0.98/0.00) |
| pico_big/ice40up5k | 2.05 (0.48/0.12) | 3.57 (0.72/0.22) | 4.88 (0.93/0.39) | 6.03 (0.99/0.63) | 7.05 (1.00/0.87) |


## 3. Tabulka „pravidlo“: zisk × šířka rozdělení × LC [nástroj]

| návrh/čip | LC | zaplnění čipu (LC/5280) | N seedů | zisk best-of-2 (%) | best-of-4 | best-of-8 | best-of-16 | (max−min)/medián (%) |
|---|---|---|---|---|---|---|---|---|
| acc64/ice40up5k | 158 | 3.0 % | 300 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| serv_ram/ice40up5k | 730 | 13.8 % | 100 | 0.75 | 1.34 | 1.82 | 2.25 | 7.04 |
| serv_ram/gw2a18 | 1038 | (jiný čip, n/a) | 120 | 2.26 | 4.01 | 5.41 | 6.64 | 19.53 |
| overclock (měřený)/ice40up5k | 1069 | 20.2 % | 198 | 2.27 | 4.07 | 5.56 | 6.67 | 15.99 |
| pico_default/ice40up5k | 2002 | 37.9 % | 100 | 1.14 | 2.03 | 2.72 | 3.29 | 9.75 |
| pico_big/ice40up5k | 3773 | 71.5 % | 115 | 2.05 | 3.57 | 4.88 | 6.03 | 21.45 |


## 4. Křemík

### 4a. Prahy z board/thresholds.csv [deska] vs. hlášená Fmax [nástroj]

Všechna měření (opakovaná měření téhož seedu jsou zvlášť):

| čas | seed | práh A (MHz) | práh B (MHz) | nejvyšší bez chyby (MHz) | počet nahrání | trvání (s) |
|---|---|---|---|---|---|---|
| 2026-12-11T09:36:25 | 1 | 106.5 | n/a | n/a | 9 | 323 |
| 2026-12-11T09:43:29 | 8 | 117.0 | 112.5 | 111.0 | 9 | 297 |
| 2026-12-11T09:53:08 | 136 | 97.5 | 97.5 | 96.0 | 8 | 310 |
| 2026-12-11T10:00:27 | 180 | 96.0 | n/a | n/a | 12 | 439 |


Souhrn po seedech (medián opakování; poslední sloupec = počet měření A/B):

| seed | hlášená Fmax [nástroj] (MHz) | práh A [deska] (MHz) | práh B [deska] (MHz) | A/Fmax | B/Fmax | měření A/B |
|---|---|---|---|---|---|---|
| 1 | 49.50 | 106.5 | n/a | 2.152 | n/a | 1/0 |
| 8 | 54.45 | 117.0 | 112.5 | 2.149 | 2.066 | 1/1 |
| 136 | 51.03 | 97.5 | 97.5 | 1.911 | 1.911 | 1/1 |
| 180 | 46.29 | 96.0 | n/a | 2.074 | n/a | 1/0 |


**Práh A: počet bodů: 4** (méně než 5 – jen čísla, žádné závěry o významnosti)

| Pearson r | Spearman ρ | regrese A = a·Fmax + b | regrese přes počátek A = k·Fmax | rozsah A/Fmax |
|---|---|---|---|---|
| 0.805 | 0.800 | a=2.299, b=-11.45 MHz | k=2.073 | 1.911 – 2.152 |


**Práh B: počet bodů: 2** (méně než 5 – jen čísla, žádné závěry o významnosti)

| Pearson r | Spearman ρ | regrese B = a·Fmax + b | regrese přes počátek B = k·Fmax | rozsah B/Fmax |
|---|---|---|---|---|
| n/a | n/a | a=4.386, b=-126.32 MHz | k=1.993 | 1.911 – 2.066 |


### 4b. Měřené body z board/silicon.csv [deska]

Vyloučeno z tabulky (lock_ok≠1, hodiny nezamkly na zadaném kmitočtu; 2 řádků): seed 1 zadáno 94500 kHz, naměřeno 111000 kHz; seed 1 zadáno 132000 kHz, naměřeno 129000 kHz.

Řádky téhož seedu a kmitočtu (opakovaná měření) jsou sečteny. Seřazeno podle seedu a kmitočtu. E = počet chyb.

| seed | kmitočet (MHz) | měření | oken | součet E | průměr E / okno | max E (okno) | podíl oken s chybou |
|---|---|---|---|---|---|---|---|
| 1 | 94.5 | 1 | 15 | 0 | 0.00 | 0 | 0.0 % |
| 1 | 100.5 | 1 | 15 | 2 | 0.13 | 1 | 13.3 % |
| 1 | 102.0 | 1 | 30 | 2 | 0.07 | 1 | 6.7 % |
| 1 | 103.5 | 2 | 45 | 16 | 0.36 | 2 | 33.3 % |
| 1 | 105.0 | 2 | 46 | 126 | 2.74 | 7 | 89.1 % |
| 1 | 106.5 | 2 | 30 | 222 | 7.40 | 11 | 100.0 % |
| 1 | 132.0 | 2 | 31 | 1015808 | 32768.00 | 32768 | 100.0 % |
| 8 | 111.0 | 1 | 31 | 0 | 0.00 | 0 | 0.0 % |
| 8 | 112.5 | 1 | 30 | 983040 | 32768.00 | 32768 | 100.0 % |
| 8 | 114.0 | 1 | 31 | 0 | 0.00 | 0 | 0.0 % |
| 8 | 115.5 | 2 | 47 | 0 | 0.00 | 0 | 0.0 % |
| 8 | 117.0 | 1 | 16 | 524288 | 32768.00 | 32768 | 100.0 % |
| 8 | 118.5 | 1 | 16 | 524288 | 32768.00 | 32768 | 100.0 % |
| 8 | 121.5 | 1 | 16 | 524288 | 32768.00 | 32768 | 100.0 % |
| 8 | 129.0 | 1 | 16 | 524288 | 32768.00 | 32768 | 100.0 % |
| 126 | 111.0 | 1 | 15 | 491520 | 32768.00 | 32768 | 100.0 % |
| 136 | 88.5 | 1 | 15 | 0 | 0.00 | 0 | 0.0 % |
| 136 | 93.0 | 1 | 31 | 0 | 0.00 | 0 | 0.0 % |
| 136 | 94.5 | 2 | 46 | 0 | 0.00 | 0 | 0.0 % |
| 136 | 96.0 | 2 | 46 | 0 | 0.00 | 0 | 0.0 % |
| 136 | 97.5 | 1 | 15 | 1016 | 67.73 | 84 | 100.0 % |
| 136 | 99.0 | 1 | 15 | 491520 | 32768.00 | 32768 | 100.0 % |
| 136 | 102.0 | 2 | 32 | 1048576 | 32768.00 | 32768 | 100.0 % |
| 136 | 108.0 | 1 | 16 | 524288 | 32768.00 | 32768 | 100.0 % |
| 136 | 120.0 | 1 | 16 | 524288 | 32768.00 | 32768 | 100.0 % |
| 180 | 85.5 | 1 | 31 | 1 | 0.03 | 1 | 3.2 % |
| 180 | 87.0 | 1 | 31 | 1 | 0.03 | 1 | 3.2 % |
| 180 | 88.5 | 1 | 31 | 1 | 0.03 | 1 | 3.2 % |
| 180 | 90.0 | 1 | 31 | 1 | 0.03 | 1 | 3.2 % |
| 180 | 91.5 | 1 | 31 | 2 | 0.06 | 1 | 6.5 % |
| 180 | 93.0 | 1 | 31 | 6 | 0.19 | 2 | 16.1 % |
| 180 | 94.5 | 2 | 47 | 116 | 2.47 | 8 | 87.2 % |
| 180 | 96.0 | 1 | 16 | 203 | 12.69 | 25 | 100.0 % |
| 180 | 97.5 | 1 | 16 | 438 | 27.38 | 36 | 100.0 % |
| 180 | 102.0 | 1 | 16 | 368228 | 23014.25 | 23894 | 100.0 % |
| 180 | 111.0 | 1 | 16 | 524288 | 32768.00 | 32768 | 100.0 % |


Grafy: hist_overclock.svg, hist_designs.svg, silicon_vs_model.svg, bestofn.svg (v adresáři analysis/).

## Kontroly

### (a) Bootstrap na umělých datech

| test | očekáváno | spočteno |
|---|---|---|
| všechny hodnoty 5.0, E[max z 2] | 5.0000 | 5.0000 |
| všechny stejné, zisk (% mediánu) | 0.0000 | 0.0000 |
| 0/1 půl na půl, E[max z 2] | 0.7500 | 0.7467 |
| 0/1 půl na půl, E[max z 4] | 0.9375 | 0.9359 |
| 0/1 půl na půl, E[max z 8] | 0.9961 | 0.9959 |
| rovnoměrně 1..100, E[max z 2] = Σk(2k−1)/100² (přesně) | 67.1650 | 67.2258 |


Shoda v toleranci bootstrapu: **ANO**.

### (b) Načtené a vynechané řádky

| soubor | položka | počet |
|---|---|---|
| board/builds.csv | nacteno | 263 |
| board/builds.csv | vynechano (vadne) | 0 |
| board/builds.csv | použito (f_set=96, constraint=52) | 217 |
| lottery/results.csv | nacteno | 996 |
| lottery/results.csv | vynechano (vadne) | 2 |
| lottery/results.csv | vynecháno (fmax<=0) | 0 |
| board/thresholds.csv | nacteno | 4 |
| board/thresholds.csv | vynechano (vadne) | 0 |
| board/silicon.csv | nacteno | 47 |
| board/silicon.csv | vynechano (vadne) | 0 |
| board/silicon.csv | použito (lock_ok=1) | 45 |
| board/silicon.csv | vyloučeno (lock_ok≠1) | 2 |


Varování při zpracování (3):

- lottery/results.csv radek 886: necitelne cislo, vynechan: pico_big,ice40up5k,22.55,117,,3.8,3773,nextpnr-0.11.1-147-g4a262a28,rc=143 bez M
- lottery/results.csv radek 887: necitelne cislo, vynechan: pico_big,ice40up5k,22.55,116,,12.0,3773,nextpnr-0.11.1-147-g4a262a28,rc=143 bez 
- silicon.csv: 2 řádků s lock_ok!=1 vyloučeno z tabulky
