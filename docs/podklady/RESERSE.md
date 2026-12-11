# Rešerše: seed place & route, Fmax nextpnr a skutečný křemík (iCE40)

Datum: 2026-12-11. Metoda: WebFetch (stránku čte a shrnuje malý model, ne já doslovně) + u datasheetu a AN 584 vlastní extrakce textu z PDF (pdftotext/pypdf). Označení: OVĚŘENO = otevřeno a přečteno; NEOVĚŘENO = neotevřeno / nepodařilo se. Čísla z GitHubu jsou tedy "OVĚŘENO přes shrnutí fetch nástroje"; kritická čísla stojí za rychlý pohled do originálu.

## 1. Čtyři tvrzení z zadání

| # | URL | Verdikt | Co stránka opravdu říká |
|---|-----|---------|-------------------------|
| 1 | https://github.com/harshilv17/SysMAC/pull/16 | ANO | iCE40 HX8K (CT256), 50 MHz constraint, seedy 1-5, uvedena medián z 5 seedů. Systolic array 3256 LUT4: 51,2 MHz (46,8-52,3). seq_matmul 909 LUT4: 45,6 MHz (45,3-46,3). Sedí s tvrzením. |
| 2 | https://github.com/nathsou/synth/pull/24 | ANO (s upřesněním) | "Four placement seeds (--tries, default 4) ... the best timed kept." Commit: "Fmax +3.3% geomean against one seed, every design faster", 13 designů, 6 seedů. Celkový PR: +8,8 % geomean Fmax (zahrnuje i jiné změny, další 1,9 % z váhy timingu 0,8). Pozor: nástroj má vlastní časovač, který se (dle PR) shoduje s icetime; číslo je tedy změna modelované, ne změřené Fmax. Ne všechny části PR jsou jen iCE40 (název: iCE40 a Artix-7). |
| 3 | https://github.com/YosysHQ/nextpnr/pull/1847 | ČÁSTEČNĚ | Není to pravidlo vývojářů. Autor PR (hedj, placer_static, momentum timing weighting) uvádí benchmarky: iCE40 HX8K ct256 "10 seeds", LP8K cm225 "10 seeds", ECP5 "5 seeds", GateMate 5 seedů; párování stejných seed párů. Je to postup jednoho PR, ne politika projektu. Zdroj z vyhledávání: zlepšení routed Fmax s --placer static +5,8 % (HX8K), +5,7 % (LP8K) – to jsem v PR sám nepotvrdil jako doslovný text (jen přes souhrn vyhledávače). |
| 4 | https://github.com/YosysHQ/nextpnr/issues/218 | ANO (s důležitým vysvětlením) | Autor (jlwehle): icetime dal přes 40 seedů "anywhere from 202 MHz to 281 MHz", nextpnr-ice40 "154 MHz in all forty cases". Maintainer daveshah1: icetime zahrnuje cesty IO-registr, nextpnr hlásí jen vnitřní reg-reg cesty (IO zvlášť); kritická cesta byla reg-reg mezi sousedními dlaždicemi a seed na ni neměl vliv. nextpnr navíc správně řeší cesty mezi náběžnou a sestupnou hranou, icetime ne. Issue je z doby ~2018, dnes nemusí platit. Tedy "stejná Fmax pro všechny seedy" nebylo vada seedování, ale důsledek toho, co se měřilo. |

## 2. Předchozí práce

### (A) Rozdělení Fmax přes seedy, pravidlo "kolik seedů"
Nenašel jsem histogram stovek seedů pro iCE40 ani publikované pravidlo pro nextpnr. Nejbližší data (vše OVĚŘENO přes fetch):

- https://github.com/awtoau/cynthion-workspace/issues/481 : 40 seedů na netlist, nextpnr, speed grade 8 model (zařízení v textu nenamenované; pravděpodobně ne iCE40 – NEOVĚŘENO). Baseline clk Fmax: min 65,75 / medián 71,42 / max 74,94 / průměr 70,84 / sd 2,77 MHz. (Rozpětí min-max ~14 % mediánu.) Nejbližší "skoro histogram".
- https://github.com/awtoau/cynthion-workspace/issues/407 : tři běhy téhož gateware: 73,52 / 59,25 / 69,07 MHz (~24 % rozptyl); autor: "closes on placer luck". (Tady možná zapojena --parallel-refine; zařízení nejasné.)
- https://github.com/DeanoC/nextpnr/issues/113 : Cyclone V (nextpnr-mistral router2), 30 seedů, 44,281-56,654 MHz; jen seed 6 dosáhl cíle 56 MHz. Není iCE40.
- https://github.com/YosysHQ/nextpnr/issues/68 : iCE40 UP5K picosoc, 12 seedů: 10,57-12,56 MHz (~17 %). daveshah1: férové srovnání potřebuje průměr z 10 až 20 běhů. To je nejbližší "pravidlo" od vývojáře nextpnr (jde o srovnání změn, ne o výběr nejlepšího seedu). Issue uzavřeno "not planned" 2023.
- https://github.com/harshilv17/SysMAC/pull/16 (viz výše): 5 seedů HX8K, rozpětí 46,8-52,3 u většího designu (~11 % mediánu), jen ~2 % u menšího.
- Poznatek z vyhledávání (NEOVĚŘENO jako primární zdroj, viz https://github.com/awtoau/cynthion-workspace/issues/478): Fmax nextpnr je funkcí jen (netlist, seed); constraint 60 vs 80 MHz dal bit-identickou Fmax na 12/12 seedech. Constraint tedy nemění výsledek, jen PASS/FAIL.

Pravidla výrobců (komerční obdoby):
- Intel AN 584, sekce 1.3 "Change Fitter Placement Seeds" (OVĚŘENO, PDF zkopírované přes https://www.myfpga.cn/zb_users/<user>/2023/08/202308081691465840383097.pdf, verze 683145 | 2021.10.08, str. 5-6): "On average, you can expect to see about ±5% variance in the results across different seed values." (v extrakci je znak ± poškozen na "�5%".) "There is no definitive seed value that guarantees the best results for every design." Popisuje "seed sweep"; počet seedů nedoporučuje. Výchozí seed 1.
- https://www.fpgarelated.com/showthread/comp.arch.fpga/61777-1.php (OVĚŘENO, 2007): Vaughn Betz (Altera): "The average design improves by about 5% if you run several seeds rather than just taking the result of the first (default) seed." Počet neuvádí; odkazuje na Design Space Explorer. Ben Twijnstra: seed jen na "poslední nanosekundy".
- Intel Community "Quartus II Fitter advice" https://community.intel.com/t5/Intel-Quartus-Prime-Software/Quartus-II-Fitter-advice/td-p/82050 : NEOVĚŘENO (fetch dal 404; "10 seedů je skoro optimum, Altera lidé říkají ~5" je jen z vyhledávače).
- Intel SEED doc (https://www.intel.com/content/www/us/en/docs/programmable/683296/24-1/fitterassignmentsseed.html) a Intel PDF "Fitting Algorithms, Seeds, and Variation" (https://www.intel.com/content/dam/support/us/en/programmable/support-resources/fpga-wiki/asset01/fittingalgorithms-and-seedsweeps.pdf): NEOVĚŘENO (přesměrování/404).
- Xilinx/Vivado: nic jsem nenašel ani neověřoval. NEOVĚŘENO. (Zmíněný DATuner, https://www.csl.cornell.edu/~zhiruz/pdfs/datuner-fpga2017.pdf, je pouze z výsledků vyhledávače: NEOVĚŘENO.)

Nástroje: nextpnr má volbu --seed (a --randomize-seed – existenci druhé jsem neověřoval). qor-guard https://github.com/Suhas888/qor-guard (ze souhrnu vyhledávače, NEOVĚŘENO) sbírá per-seed JSON reporty. nathsou/synth má vestavěné --tries (default 4), viz PR 24.

### (B) Skutečná rezerva křemíku proti hlášené Fmax
Systematické měření jsem nenašel. Jediný reálný datový bod:
- https://pub.pages.cba.mit.edu/ring/GPIO/iCE40/notes.html (OVĚŘENO, MIT CBA, iCEBreaker; stránka UP5K přímo nejmenuje): kruhový oscilátor; 111 MHz je "fastest clock that icetime approves"; při 120 MHz design nesplňuje timing, ale "no problems"; při 129 MHz stabilní oscilace, jednou chaotický signál (nereprodukováno); nad 129 MHz "things start to go wrong". Tedy ~8 % (120 vs 111) až ~16 % (129 vs 111) nad icetime. Pozor: text uvádí 24/111/120/129 MHz, popisky obrázků 12/55,5/60/64,5 MHz (zhruba poloviční; stránka to nevysvětluje). Anekdota, jeden design, žádné teploty/napětí/statistika; navíc jde o ring (oscilace), ne o ověřené datové cesty.
- Druhý test téhož projektu (komunikační ring): nejvyšší hodinová frekvence procházející icetime 39,75 MHz, autor zůstal v limitech (z vyhledávače, NEOVĚŘENO).
- https://github.com/YosysHQ/nextpnr/issues/68 : nextpnr vs icetime se liší (13 MHz cíl: 10,91 vs 11,99; 12 MHz cíl: 12,05 vs 12,15 MHz). Jde o dva modely, ne křemík.
- Datasheet (Table 4.19 / sekce 4.22, FPGA-DS-02008-2.0, str. 36): "Logic timing ... in the Lattice design tools are worst case numbers in the operating range. Actual delays may be much faster." Potvrzuje, že hlášená Fmax je worst-case, nikoli typická.
- Zdroje o PLL přetaktování (damdoy/ice40_ultraplus_examples pll README, z80.ro "Using PLL for a faster clock"): jen z vyhledávače, otevřeno nebylo: NEOVĚŘENO.

### (C) Má seed s lepší hlášenou Fmax vyšší reálnou Fmax na křemíku?
Nenašel jsem nic. Vyhledávání "best seed verified on hardware / overclock" vrátilo jen odhady nástroje (např. https://github.com/Thorwegian/noaidi-fpga-synth/issues/425, https://github.com/MurderBot1/apriltag-processor/pull/16 – jen z vyhledávače, NEOVĚŘENO). Jedna zmínka, že nic se na FPGA nespustilo a Fmax je jen odhad. Závěr: (C) vypadá jako nepokrytá mezera = prostor pro náš experiment. Absence nálezu není důkaz, že nikdo neměřil (hledáno jen v jednom kole).

## 3. Lattice iCE40 UltraPlus (UP5K) – datasheet FPGA-DS-02008, rev 2.0
Zdroj otevřený a přečtený: https://pages.hmc.edu/brake/class/e155/fa23/assets/doc/FPGA-DS-02008-2-0-iCE40-UltraPlus-Family-Data-Sheet.pdf (kopie rev 2.0; čísla stran podle tištěné patičky).

- Table 4.22 sysCLOCK PLL Timing (tištěná str. 38): fIN (REFERENCECLK, EXTFEEDBACK) 10-133 MHz; fOUT (PLLOUT) 16-275 MHz; fVCO 533-1066 MHz; fPFD 10-133 MHz; duty cycle 40-60 %; fáze přesnost ±12 deg; jitter periody fOUT>=100 MHz max 450 ps p-p.
- Table 4.21 External Switching Characteristics (str. 37): fMAX_GBUF = 185 MHz (max frekvence globální hodinové sítě, All Devices). Pin-LUT-Pin tPD best case 9,0 ns.
- Table 4.19 Maximum sysI/O Buffer Performance (str. 36): výstup LVCMOS33/25 250 MHz, LVCMOS18 155 MHz.
- SPRAM fMAX min 70 MHz (Table 4.18); DSP MULT 50 MHz (Table 4.17) – zajímavé, pokud design použije SPRAM/DSP.
- Poznámka: fOUT PLL (275 MHz) je vyšší než fMAX_GBUF (185 MHz) – PLL tedy může dodat hodiny nad deklarovaný limit globální sítě; kdo chce přetaktovat nad 185 MHz, jde mimo specifikaci.
- Nad rámec: mimo-datasheet zdroj tvrdí stejné PLL limity pro rev 1.4-2.4 – jen z vyhledávače, NEOVĚŘENO; ověřena je jen rev 2.0. Oficiální Lattice URL (rev 2.1) vrátila 404; rev 2.4 (Digikey) neotevřena.
- Primitiva SB_PLL40_CORE (parametry DIVR/DIVF/DIVQ): popis jsem v datasheetu nehledal; je v Lattice SB iCE Technology Library (neotevřeno): NEOVĚŘENO. Sekce 3.1.4 datasheetu: výstupní dělič 1 až 64 (v násobcích 2).

## Shrnutí pro experiment
1. Seed variance je reálná a velká: u iCE40 ~2-17 % rozpětí (SysMAC, issue 68), u jiných zařízení 14-24 %. Intel udává typicky ±5 %.
2. Žádné pravidlo "kolik seedů" pro nextpnr; vývojáři používají 10-20 pro hodnocení změn, nathsou/synth default 4. Intel/Altera: ~5-10 seedů, přínos ~5 % oproti výchozímu seedu.
3. Reálná rezerva křemíku: jediná anekdota ~8-16 % nad icetime (MIT CBA ring), datasheet sám říká, že reálná zpoždění mohou být "much faster".
4. (C) nenalezeno.
5. Pozor na pasti: nextpnr tiskne "Max frequency" blok vícekrát (první je odhad před routingem – zdroj issue 478/425, NEOVĚŘENO), a Fmax závisí jen na (netlist, seed), ne na constraintu.
