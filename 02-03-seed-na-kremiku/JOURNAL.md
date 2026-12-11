# JOURNAL – Seed na křemíku (spojené experimenty FPGA 2 a FPGA 3)

Start: 11. 12. 2026, 09:09. Konec nejpozději 10:09.

## Před startem (sonda, 08:55–09:05)

- Zadavatel navrhl spojit `FPGA2.md` (rezerva čipu) a `FPGA3.md` (loterie se seedem) do jednoho experimentu. Spojovací otázka: je výhra z přehození seedu skutečná i na čipu a jak velká je proti rezervě časového modelu?
- Sonda: zkušební návrh (8 kol míchání nad 32 bity, 1 343 LC, 25 % UP5K), 20 seedů, cíl 60 MHz. Hlášená Fmax 48,98–52,09 MHz (rozsah asi 6 %). Seed 1 při opakování dal znovu 52,09 MHz. 20 běhů souběžně trvalo 18 s na 16 jádrech. **Změřeno.** Kritérium zahození z FPGA3 nenastalo.
- Zadavatel schválil návrh slovem „jo“.

## 09:09 Plán a rozdělení práce

Tři souběžné větve, kód píší subagenti:

1. **Rešerše** (menší model): co už kdo změřil o rozdělení Fmax podle seedu a o přetaktování iCE40; ověření odkazů z `FPGA3.md`.
2. **Loterie** (menší model): čtyři hotové návrhy, stovky seedů na UP5K, CSV; Gowin jen když se rozběhne do 10 minut.
3. **Deska** (Opus): návrh se samokontrolou, rychlá část z PLL, vysílač na 12 MHz; nejdřív nejjednodušší bitstream „PLL + dělička + výpis kmitočtu“, potom měřený obvod. Desku má do odevzdání výhradně tato větev, potom já.

Kritérium zahození desky: do 09:29 musí z COM12 téct smysluplná čísla.

## 09:14 Rešerše se vrátila (`research/RESERSE.md`)

- Čtyři odkazy z `FPGA3.md`: tři sedí, jeden částečně (PR 1847 v nextpnr je postup autora jednoho PR, ne zvyk vývojářů). Issue 218 má vysvětlení: kritická cesta tam byla mezi sousedními dlaždicemi a seed ji neměnil.
- Histogram ze stovek seedů pro iCE40 rešerše nenašla; nejbližší je 40 seedů bez uvedeného čipu. Výrobci (Intel AN 584) uvádějí „asi ±5 %“ bez počtu seedů.
- Rezerva křemíku: jediný nalezený bod je kruhový oscilátor MIT CBA na iCEBreakeru (asi 8–16 % nad icetime), anekdota.
- Zda je lepší seed rychlejší i na křemíku, rešerše nenašla nikde. Hledalo se jedno kolo, takže to není důkaz, že to nikdo neměřil. **Novost netvrdím.**
- Datasheet UP5K (FPGA-DS-02008 rev 2.0): výstup PLL 16–275 MHz, globální hodinová síť zaručena do 185 MHz. Strop měření je tedy někde tady; selhání měřeného obvodu musí přijít níž, jinak nepoznám, co selhalo.
- Výhrada: stránky z GitHubu četl agent přes shrnující nástroj, ne doslova. Před uvedením na stránce je otevřít znovu.

## 09:28 Deska žije: první číslo (`board/NOTES.md`)

- První data z desky tekla v 09:14:51, necelých 6 minut od startu. Kritérium zahození nenastalo.
- PLL (`SB_PLL40_2_PAD` na pinu 35) funguje; změřený kmitočet sedí s nastaveným, LOCK drží. Zkoušeno nejvýš 192 MHz.
- Měřený obvod: jedno kolo míchání nad 32 bity, operandy z LFSR, výsledek zachycený po 1 taktu se porovnává s týmž výsledkem zachyceným po 7 taktech. 1 069 LC. Kritická cesta podle nextpnr vede měřenou logikou (20,2 ns).
- **Změřeno, seed 1:** nextpnr hlásí 49,50 MHz. Na desce bez chyby do 97,5 MHz (asi 555 milionů testů), první chyba při 99 MHz, v pásmu 99–105 MHz občasné chyby (asi jedna za 5 s), od 108 MHz trvalé. Poměr první chyby k hlášené Fmax je 2,0.
- Rozmístění pro stejný seed je mezi kmitočty shodné; `.asc` se liší jen 1–3 řádky ve dvou IO dlaždicích u PLL (že jde o bity PLL, je domněnka agenta, nedekódováno).
- Kontrola umí selhat: simulace s vloženým zpožděním 12 ns při periodě 10 ns dá 1000 chyb z 1000, s 9 ns nulu; na desce E=0 při 24–96 MHz a zasycení při 132 MHz.
- 20 seedů téhož návrhu: 47,96–54,45 MHz, rozpětí 13,5 %. To je dost na to, aby šlo seedy na desce rozlišit (krok PLL je 1,5 MHz).
- Neověřeno: že chyby v pásmu 99–105 MHz vznikají jen v měřené cestě (je to závěr z časové zprávy, nezávislý test na desce není).

Rozhodnutí: přechod není ostrý, proto dva prahy. **Práh A** = nejnižší kmitočet s trvalými chybami (v průměru aspoň 5 na okno), hledá se půlením. **Práh B** = první chyba, dohledává se delším měřením tří bodů pod prahem A. Skript na to píše menší model a zkouší ho na seedu 1.

Souběžně stavím měřený návrh se seedy 1–200 (pevné nastavení PLL, pevné omezení 52 MHz), abych z rozdělení vybral nejhorší, prostřední a nejlepší seed pro desku.

## 09:33 Loterie na počítači: první výsledky (`lottery/SUMMARY.md`, stav k 09:32)

Čtyři návrhy na UP5K, jádra v jednotném obalu se třemi piny. Cíl A = 1,05× medián, cíl B = 2× medián. **Změřeno**, ale počty seedů jsou u velkých návrhů pod cílem; sweepy běží dál na pozadí a souhrn přegeneruji.

| návrh | LC | N (cíl A) | medián MHz | min–max | nejlepší z 2 / 4 / 8 / 16 |
|---|---|---|---|---|---|
| acc64 (64bitový akumulátor) | 158 | 300 | 37,82 | 37,82–37,82 | 0 |
| serv_ram (SERV s pamětí) | 730 | 100 | 24,71 | 23,72–25,46 | +0,8 / +1,3 / +1,8 / +2,3 % |
| pico_default (PicoRV32) | 2 002 | 65 | 26,09 | 24,81–26,95 | +1,1 / +1,9 / +2,5 / +2,9 % |
| pico_big (PicoRV32 s MUL/DIV, 71 % čipu) | 3 773 | 18 | 20,95 | 19,33–22,07 | +1,9 / +3,3 / +4,3 / +4,9 % |

- Akumulátor s dlouhým přenosem nemá loterii žádnou: 300 seedů, pokaždé 37,82 MHz. Kritickou cestu tvoří pevný řetěz přenosu, se kterým umisťovač nehne.
- Rozptyl roste se zaplněním čipu (7 % u malých, 13 % u velkého), jak naznačovala rešerše. U `pico_big` je to zatím z 18 seedů.
- Opakovatelnost: 8 z 8 opakovaných běhů se shodlo na setiny MHz.
- Gowin GW2A-18: řetězec `synth_gowin` → `nextpnr-himbaechel` funguje. Zatím jen SERV, 14 seedů při cíli 12 MHz: 108,4–123,9 MHz. Piny jsou zkušební, neověřené proti desce.
- Agent nestihl cílové počty a nedokázal své sweepy zastavit (zákaz od nástroje). Nechávám je doběhnout, víc dat se hodí.
- Histogramy jen textové, matplotlib v balíku není a nic se neinstaluje.

## 09:38 Výběr seedů pro desku a přeměření

- 200 seedů měřeného návrhu (198 výsledků, dva buildy při souběhu chybí): hlášená Fmax 46,29–54,45 MHz. Nejvyšší hodnotu 54,45 MHz sdílí víc seedů, rozdělení má strop.
- Skript `board/measure_seed.ps1` na seedu 1: práh A (trvalé chyby) 106,5 MHz, práh B (první chyba) 102,0 MHz, 9 nahrání, 323 s. Ruční měření předtím vidělo první chybu už při 99 MHz – přechodové pásmo je široké a „první chyba“ závisí na délce čekání. Práh A beru jako hlavní míru, práh B jako orientační.
- Jeden seed trvá přes 5 minut, do konce se vejde 4–5 seedů. Pořadí: 126 (nejhorší, 46,29), 8 (nejlepší, 54,45), 136 (prostřední, 51,03), 63 (druhý se stejnou nejlepší hodnotou), 180 (druhý se stejnou nejhorší), pak 33, 76, 34. Rozsah půlení zúžen podle odhadu 2,15× hlášená Fmax ± 12 MHz; když práh vyjde na kraji rozsahu, měření neplatí.
- Namátková kontrola loterie: SERV, seed 42, cíl 25,91 MHz jsem pustil sám, vyšlo 24,37 MHz jako v tabulce. **Změřeno.**
- Vedlejší nález: u všech 200 dvojic návrh–seed, které mají výsledek pro víc cílových kmitočtů, vyšla Fmax stejná bez ohledu na cíl (12 MHz, 1,05× medián i 2× medián). Rada „zadejte rozumný cíl“ tedy na těchto návrzích a této verzi nextpnr nic nemění. **Změřeno**, příčinu neznám.
- Analýzu a grafy (SVG, bez knihoven) píše menší model, pustím ji znovu na konečných datech.

## 09:40 Moje chyba: dva programy na jedné desce

- Řetěz měření seedů jsem spustil v 09:37:53, když agent se skriptem ještě zkoušel seed 1. Oba nahrávali na tutéž desku. Následky: můj běh seedu 126 skončil chybou („zařízení není připraveno“), dva agentovy běhy skončily na kontrole kmitočtu (čekal 94,5 MHz, naměřil 111 MHz – to byl můj bitstream).
- Kontrola změřeného kmitočtu proti nastavenému tedy cizí bitstream zachytila; do `silicon.csv` se takové body zapsaly s `lock_ok=0` a analýza je musí vynechat. Dva platně vypadající body z doby souběhu (seed 126 při 111 MHz, seed 8 při 129 MHz) jsou obě zasycení na horním kraji rozsahu a na výsledek půlení nemají vliv; přesto je beru s výhradou.
- Agent skončil v 09:39, od té doby má desku jen můj řetěz (seed 8 od 09:38:31). Seed 126 vypadl; nejhorší hlášenou Fmax (46,29 MHz) má i seed 180, který je ve frontě.
- Práh B seedu 1 z prvního běhu skriptu (102 MHz) je chybný: skript měl kvůli chybě v indexu přestat hledat dolů. Platí jen „první chyba nejvýš při 100,5 MHz“ (2 chyby za 8 s). Chyba opravena před dalšími běhy; opravená větev na desce ověřená není.

## 09:44–09:50 První dva seedy na křemíku, kritické cesty

- **Změřeno:** seed 8 (hlášeno 54,45 MHz): trvalé chyby od 117,0 MHz, první chyba 112,5 MHz, čistý do 111 MHz. Seed 1 (49,50 MHz): trvalé chyby od 106,5 MHz. Poměr prahu A k hlášené Fmax: 2,149 a 2,152.
- Tvar přechodu se liší: seed 8 jde z nuly do zasyceného čítače mezi 115,5 a 117 MHz, seed 1 má pásmo občasných chyb široké asi 6 MHz. Příčinu neznám.
- Kritické cesty z logů (`analysis/CRITPATHS.md`, 197 seedů): všechny začínají v LFSR a končí v testovaném nebo referenčním registru, žádná nevede řízením ani komparátorem. Logická část je u skoro všech stejná (12,51 ns, 31 kroků přenosu); seed mění jen trasy (5,85–9,09 ns). Strop 54,45 MHz je 15 seedů s totožným časem cesty. **Závěr:** loterie tohoto návrhu je loterie o to, jak daleko od sčítačky skončí zdrojový registr.
- Doplňkové sweepy (PicoRV32 velký, Gowin SERV) spuštěny 09:43 s limitem 14 minut, do vlastních CSV (`lottery/extra_*.csv`).
- Analytický skript `analysis/analyze_all.py` hotový; kontrola bootstrapu na umělých datech sedí (0/1 půl na půl: 0,7467 proti 0,75).

## 09:47–10:00 Zbylé seedy na desce

- Seed 136 (hlášeno 51,03 MHz) měl zasycené chyby už při 102 MHz; můj odhad rozsahu (99–120 MHz) byl špatně. První běh skončil na kraji rozsahu (A = 99,0 MHz, neplatné). Řetěz jsem zastavil a pustil znovu s rozsahem 78–102 MHz.
- **Změřeno:** seed 136: trvalé chyby od 97,5 MHz, čistý při 96 MHz i níž. Seed 180 (46,29 MHz): trvalé chyby od 96,0 MHz, ojedinělé chyby (jedna za 16 s) až dolů k 85,5 MHz, kde hledání skončilo.
- Poměr prahu A k hlášené Fmax: 2,07 (seed 180), 2,15 (1), 1,91 (136), 2,15 (8). Pořadí na čipu: 180 < 136 < 1 < 8; na papíře 180 < 1 < 136 < 8.
- Seedy 63 a 126 se už nestihly (limit pro start nového seedu 10:00).
- Přeměřeno mnou: bitstreamy seedu 8 pro 115,5 a 117 MHz se liší jediným řádkem v IO dlaždici 10/31.

## 10:01 Závěr

- Doplňkové sweepy doběhly (limit 14 minut): velký PicoRV32 má 115 seedů, Gowin SERV 120. Připojeny do `lottery/results.csv` (záloha původního stavu `results_before_extra.csv`), analýza přegenerována. Žádný nextpnr už neběží.
- Prahy vyčištěny ručně: původní výstup skriptu je v `board/thresholds_raw.csv`; v `board/thresholds.csv` chybí neplatný běh seedu 136 a práh první chyby u seedů 1 a 180. Analýza přegenerována v 10:02 (Pearson 0,81, Spearman 0,80 ze čtyř bodů, bez závěru o významnosti).
- Kruhové oscilátory nedělány. Grafy SVG vizuálně neprohlédnuty.
- Napsán `REPORT.md`.

# Pokračování: Tang Primer 20K (od 10:12)

Zadavatel po přečtení výsledků nabídl připojit Tang Primer 20K s dokem a dovolil i kruhové oscilátory. Podmínky: nahrávat jen do SRAM, pracovat přes subagenty, nejdřív desku osahat a ozvat se. iCESugar bude připojena znovu, když zbude čas (teď připojená není).

## 10:12 Detekce

- **Změřeno:** `openFPGALoader --detect` vidí GW2A(R)-18(C), idcode 0x81b, přes FTDI2232 (SIPEED). Sériová linka programátoru je COM16. Disk E: (iCESugar) neexistuje.
- Oživení zadáno subagentovi (Opus), limit 25 minut: blikač s UART do SRAM, PLL s měřičem kmitočtu, port měřeného obvodu, hrubý kmitočet prvních chyb pro jeden seed, a zda jde držet stejné rozmístění při změně PLL.

## 10:23 Tang Primer 20K osahán (`gowin/NOTES.md`)

- **Změřeno (subagent, 10:13–10:23):** nahrání do SRAM funguje (`openFPGALoader -b tangprimer20k -m`, 2,6 s), UART na COM16, piny H11 (27 MHz), M11 (TX), T13 (RX) podle příkladu Sipeed.
- PLL (`rPLL`) změřena od 102,6 do 594 MHz, měřič sedí na ±8 kHz, LOCK drží. Mřížka v pásmu 100–500 MHz má 206 bodů, medián kroku 1,29 MHz, největší mezera 9 MHz.
- Měřený obvod přenesen (`gowin/top_gw.v`). Hrubé prahy, každý bod jedno nahrání se 4–6 okny:

| Varianta, seed | Hlášená Fmax | Bez chyby při | Chyby při | Poměr k hlášené |
|---|---|---|---|---|
| jedno kolo, seed 1 | 224,92 MHz | 275,4 MHz | 280,8 MHz | 1,22–1,25 |
| jedno kolo, seed 2 | 195,66 MHz | 280,8 MHz | 302,4 MHz | 1,44–1,55 |
| dvě kola, seed 1 | 145,65 MHz | 172,8 MHz | 199,8 MHz | 1,19–1,37 |

- Rezerva vychází výrazně menší než na iCE40 (tam kolem 2×). U jednoho kola mají oba seedy práh blízko sebe (280–300 MHz), i když se hlášená Fmax liší o 15 %. **Domněnka:** kolem 280–300 MHz může omezovat něco společného (hodinová síť, řízení), ne měřená cesta. Dvoukolová varianta má práh pod 200 MHz, daleko od toho pásma.
- Nad asi 540 MHz přestává počítat i čítač chyb (při 594 MHz hlásí falešně nulu). Půlení musí zůstat pod 520 MHz.
- Rozmístění se při změně PLL nemění: žádná z 2 035 buněk nemá jiný BEL mezi 200 a 594 MHz, `.fs` se liší ve 25–27 bajtech.
- Neověřeno: opakovatelnost, teplota, strop hodinové sítě (v datasheetu nenalezen), pole T ve výpisu přetéká.
- Jedno sestavení 12–19 s, nahrání a čtení asi 7 s; odhad 1,5–2 minuty na seed.

## 10:27 Kruhové oscilátory na Gowinu zadány

- Zadavatel: začít oscilátory; když se Gowin vzepře, budeme to vědět.
- Subagent (Opus), limit 25 minut: kruhy několika délek z LUT, vlastní dělička a čítač pro každý, výpis po UARTu; k tomu modelová perioda téže natrasované smyčky z nextpnr-himbaechel (SDF, časová zpráva nebo Python API) a kontrola, že v kruhu je přesně N LUT. Desku má výhradně on.
- Souběžně, bez desky: loterie 200 seedů dvoukolové varianty měřeného obvodu pro GW2A-18 (`gowin/lot2/`), aby byla připravená pro případné měření seedů.

## 10:37 Kruhové oscilátory na Gowinu: fungují (`gowin/ring/NOTES.md`)

- Gowin se nevzepřel. yosys přímé instance `LUT1`/`LUT2` s `(* keep *)` nechal být; nextpnr-himbaechel bez přepínače skončí chybou „Timing analysis failed due to combinational loops“, s `--ignore-loops` projde. Modelová zpoždění smyčky jdou vzít ze SDF (`--sdf`), časová zpráva kruhy neobsahuje.
- **Změřeno**, šest kruhů, dva seedy (různé umístění), jeden kruh zapnutý, model = hodnota „typ“ ze SDF:

| N | Seed 1 změřeno | Perioda | Model | Model / změřeno | Seed 2 model / změřeno |
|---|---|---|---|---|---|
| 3 | 309,53 MHz | 3,231 ns | 3,304 ns | 1,023 | 1,024 |
| 5 | 179,75 MHz | 5,563 ns | 5,940 ns | 1,068 | 1,052 |
| 9 | 95,10 MHz | 10,516 ns | 10,844 ns | 1,031 | 1,080 |
| 17 | 49,685 MHz | 20,127 ns | 20,810 ns | 1,034 | 1,059 |
| 33 | 24,149 MHz | 41,409 ns | 44,354 ns | 1,071 | 1,038 |
| 65 | 12,203 MHz | 81,949 ns | 85,486 ns | 1,043 | 1,040 |

- Zpoždění na stupeň: změřeno 637 ps (seed 1) a 597 ps (seed 2), model 667 a 619 ps. Model rozlišuje u LUT rohy 344 : 446 : 549 ps (min : typ : max), spoje mají jednu hodnotu.
- Kontroly: měřič na 27 MHz ukazuje 27 000 kHz, na PLL 102 600 kHz; s vypnutým povolením je všude nula; každý kruh má podle `pnr.json` i podle rozbaleného bitstreamu přesně N LUT, bez průchozích LUT.
- Přeměřeno mnou v 10:36 čtením z desky bez nahrání (seed 2): N=3 kolem 299,3 MHz, N=9 kolem 82,0 MHz, N=65 12,88 MHz – sedí s tabulkou subagenta.
- Nevysvětleno: krátké kruhy (3, 5, 9) mají v režimu „po jednom“ dvě hladiny kmitočtu lišící se o 0,2–0,3 %.
- **Můj závěr (neověřeno):** kruh sedí na typickou hodnotu modelu s rezervou 2–8 %. Hlášená Fmax se nejspíš počítá z rohu „max“, který je u LUT 1,23× pomalejší než „typ“. To by vysvětlovalo, proč synchronní obvod na téže desce vydržel 1,2–1,5× hlášené hodnoty a ne dvojnásobek jako na iCE40. Který roh nextpnr-himbaechel pro Fmax bere, jsem neověřil.

## 10:41 Doměření na Gowinu; oprava mé chyby v loterii

- Zadavatel: doměřit na Gowinu, co je potřeba, iCESugar potom.
- **Moje chyba:** loterii dvoukolového obvodu pro GW2A-18 jsem vyhodnotil z posledního řádku „Max frequency“ v logu, a ten patří síti 27 MHz, ne rychlé síti `clkf`. Čísla 103,65–123,12 MHz, která jsem zadavateli napsal, jsou špatně. Správně (síť `clkf`, 200 seedů): 125,33–159,74 MHz, medián 139,59 MHz, rozsah 24,7 % mediánu. Chybný soubor je přejmenovaný na `gowin/lot2/fmax_two_WRONG_CLOCK_27MHz_domain.csv`. Poučení: u návrhu s více hodinovými sítěmi brát Fmax podle jména sítě, ne podle pořadí řádku.
- Zadáno subagentovi (limit 35 minut, desku má výhradně on): skript na půlení prahů pro Gowin a měření 12 seedů pokrývajících rozdělení (133, 72, 4, 81, 172, 148, 97, 181, 195, 141, 51, 95), potom opakování tří seedů kvůli opakovatelnosti.
- Souběžně bez desky: druhý subagent zjišťuje, ze kterého rohu modelu (min/typ/max) počítá nextpnr-himbaechel hlášenou Fmax.

## 10:45 Roh modelu: Fmax se počítá z „max“ (`gowin/corner/CORNER.md`)

- **Zjištěno:** kritická cesta dvoukolového obvodu (seed 1) sečtená ze SDF dává v rohu min 5 143 ps (194,4 MHz), typ 5 988 ps (167,0 MHz), max 6 866 ps (145,645 MHz). Log nextpnr hlásí 6,87 ns a 145,65 MHz. Sedí jen max, a to krok po kroku.
- Poměr max/typ: u LUT a sčítačky 1,23, u celé cesty 1,147, protože spoje (37 % cesty) mají jedinou hodnotu.
- „Typ“ v SDF není samostatná typická hodnota, je to střed mezi min a max (ověřeno na šesti dvojicích, ne ve zdroji).
- Přepínač pro volbu rohu nextpnr-himbaechel nemá. Časy pocházejí ze souboru `.tm` z Gowin IDE (čte je `tm_parser.py` Apiculy).
- Moje domněnka z 10:37 platí napůl: Fmax opravdu vychází z rohu max, ale samotný poměr max/typ dá jen 1,15×, ne 1,23×. Zbytek rezervy musí pocházet z toho, že skutečný křemík je rychlejší než „typ“ (kruhy o 2–8 %) a spoje model přeceňuje.
- Neověřeno: zdrojový kód nextpnr (v balíku jen binárka), význam čtveřice hodnot v `.tm`.

## 11:10 Devět seedů na Gowinu (`gowin/seeds/thresholds_gw.csv`)

**Změřeno** (dvoukolový obvod, práh A = trvalé chyby, práh B = první chyba; čtení 4 s, 5–6 oken na bod, krok mřížky 1,5–3 MHz):

| Seed | Hlášená Fmax | Práh A | Práh B | Bez chyby při | A / Fmax |
|---|---|---|---|---|---|
| 133 | 125,33 | 177,0 | 172,1 | 169,7 | 1,41 |
| 81 | 132,50 | 189,0 | 181,3 | 178,9 | 1,43 |
| 148 | 134,46 | 192,0 | 181,3 | 178,9 | 1,43 |
| 181 | 136,05 | 181,3 | 181,3 | 178,9 | 1,33 |
| 4 | 139,59 | 195,8 | 189,0 | 186,0 | 1,40 |
| 97 | 144,38 | 202,5 | 198,0 | 195,8 | 1,40 |
| 195 | 147,93 | 195,8 | 192,0 | 189,0 | 1,32 |
| 172 | 157,28 | 207,0 | 202,5 | 199,8 | 1,32 |
| 72 | 159,74 | 216,0 | 209,3 | 207,0 | 1,35 |

- Korelace hlášené Fmax s prahem A, devět bodů: Pearson 0,92, Spearman 0,92. Na rozdíl od iCE40 (čtyři body) tu lepší seed na papíře znamená lepší seed na čipu dost spolehlivě; pořadí není dokonalé (seed 181 a 195 vybočují dolů).
- Rezerva 1,32–1,43× hlášené Fmax. Přechod je pozvolný: mezi posledním bodem bez chyby a trvalými chybami leží 2–13 MHz.
- Hlášená Fmax každého sestavení seděla s loterií, rozmístění tedy odpovídá.
- Subagent stihl 9 z 12 seedů a žádné opakování (zdržovalo sestavování). Opakování seedů 133, 72, 4 a zbylé seedy 141, 51, 95, 1 jsem v 11:10 pustil sám týmž skriptem; desku má jen tento běh.

## 11:27 Opakování a zbylé seedy na Gowinu

- **Změřeno:** seedy 133, 72 a 4 změřené podruhé o 24–26 minut později daly stejný práh A, práh B i nejvyšší bod bez chyby jako poprvé (177,0 / 216,0 / 195,75 MHz). Na rozlišení mřížky (1,5–3 MHz) je tedy měření opakovatelné; jemnější drift vidět není.
- Další čtyři seedy: 141 (137,55 → 189,0), 51 (143,23 → 195,75), 95 (140,90 → 192,0), 1 (145,65 → 195,75 MHz).
- Celkem 13 seedů: Pearson 0,92, Spearman 0,90 mezi hlášenou Fmax a prahem A; poměr A/Fmax 1,32–1,43.
- Loterie dvoukolového obvodu na GW2A-18 (200 seedů, síť `clkf`): medián 139,5 MHz, rozsah 24,7 %; nejlepší z 2/4/8/16 dává +2,6 / +4,9 / +6,8 / +8,5 % mediánu (převzorkování, 20 000 výběrů).
- `REPORT.md` doplněn o část Tang Primer 20K.

# Pokračování: zpět na iCESugar (od 11:43)

Zadavatel odpojil Gowin a vrátil iCESugar (disk E:, COM12 ověřeny v 11:42).

## 11:44 Plán

Deska je jedna, takže měření jdou za sebou; poučení z ranní kolize.

1. **Teď na desce:** kruhové oscilátory stejnou metodou jako na Gowinu (subagent Opus, limit 22 minut): šest kruhů, model ze SDF a z icetime, kontrola průchozích LUT z bitstreamu, zjistit, z čeho nextpnr-ice40 počítá Fmax.
2. **Souběžně jen na počítači:** předsestavení bitstreamů pro 14 seedů × všechny body mřížky 84–126 MHz a rychlejší měřicí skript v Pythonu po vzoru Gowinu (subagent, limit 15 minut, na desku nesmí).
3. **Potom na desce:** seedy 126, 33, 76, 61, 1, 136, 14, 34, 105, 8, 63, 180, 184, 38 a opakování několika z nich.

## 11:52 Kruhové oscilátory na iCE40 (`board/ring/NOTES.md`)

- **Změřeno**, šest kruhů, dva seedy, jeden kruh zapnutý. Tři modely téže smyčky: SDF z nextpnr, icetime, a roh „typ“ z tabulky `timings_up5k.txt` se sečtenou náběžnou a sestupnou hranou.

| Stupňů | Změřeno (seed 1) | Perioda | SDF nextpnr | icetime | Roh typ |
|---|---|---|---|---|---|
| 3 | 95,047 MHz | 10,52 ns | 18,27 ns (1,74×) | 18,17 ns (1,73×) | 10,75 ns (1,022×) |
| 5 | 58,246 MHz | 17,17 ns | 30,45 ns (1,77×) | 29,82 ns (1,74×) | 17,63 ns (1,027×) |
| 9 | 33,607 MHz | 29,76 ns | 54,81 ns (1,84×) | 51,99 ns (1,75×) | 30,70 ns (1,032×) |
| 17 | 17,370 MHz | 57,57 ns | 104,62 ns (1,82×) | 98,81 ns (1,72×) | 58,39 ns (1,014×) |
| 33 | 8,808 MHz | 113,53 ns | 202,27 ns (1,78×) | 196,65 ns (1,73×) | 116,35 ns (1,025×) |
| 65 | 4,542 MHz | 220,16 ns | 395,85 ns (1,80×) | 384,15 ns (1,75×) | 227,11 ns (1,032×) |

- Seed 2 vychází stejně: SDF 1,80–1,86×, icetime 1,72–1,77×, roh typ 1,016–1,046×.
- Zpoždění na stupeň: změřeno 1 697 ps (seed 1) a 1 736 ps (seed 2); SDF 3 047, icetime 2 960, typ 1 750, min 1 001 ps.
- **Zjištěno:** SDF z nextpnr-ice40 má jedinou hodnotu a je to roh max s horší hranou z `timings_up5k.txt`; hlášená Fmax se počítá ze stejných čísel. Tabulka přitom min/typ/max i obě hrany obsahuje.
- icetime sleduje změnu umístění líp než SDF, protože čte skutečný fyzický vstup LUT; SDF uvádí vždy I0.
- Kontroly: 12 MHz → 12 000 kHz, PLL 276 MHz → 276 000 kHz; vypnuté kruhy nula; přesně N LUT v každém kruhu podle grafu z `icebox_vlog`, bez průchozích; rozptyl do 0,035 %; všechny naráz o 0,25–0,33 % pomaleji než jeden.
- **Závěr (můj):** oba čipy se chovají stejně – tento kus křemíku leží v obou případech pár procent pod typickou hodnotou časové tabulky. Liší se nástroje: pro iCE40 počítají z rohu max, který je asi 1,75× pomalejší než typ, pro Gowin z rohu max, který je u celé cesty jen asi 1,15× pomalejší. Odtud „dvojnásobná rezerva“ iCE40 a „třetinová“ Gowinu.
- Neověřeno: proč synchronní obvod na iCE40 vydržel 1,9–2,15× a kruhy ukazují 1,75× (jiný mix prvků na cestě – přenos, clk-to-q, setup); kritická cesta synchronního obvodu ve třech rozích sečtená není.

## 11:59 Seedy na iCE40 podruhé

- Přípravný subagent: nový skript `board/seeds2/measure_seed_ice.py` (logika ověřená nasucho, 17 kontrol), předsestavení bitstreamů běží na pozadí asi 2 minuty na seed.
- Zkouška na desce, seed 126 (hlášeno 46,29 MHz): práh A 97,5 MHz, práh B 88,5 MHz, čistý při 87 MHz, zasycení od 99 MHz. Mezi 88,5 a 97,5 MHz chyby plynule přibývají (2, 7, 14, 17, 24, 37, 67 za měření), pak skok do zasycení. 14 nahrání, 325 s.
- Poznámka: přechod má dvě části – pozvolný ocas vzácných chyb a ostrý útes. Práh A (5 chyb na okno) leží mezi nimi.
- 11:59 spuštěno 13 dalších seedů a na konci opakování seedů 126 a 8 (odhad přes hodinu). Seedy 8, 136, 1 a 180 jsou zároveň opakováním ranních měření po více než dvou hodinách.
- Souběžně bez desky: subagent sčítá kritickou cestu synchronního obvodu v rozích min/typ/max, aby bylo vidět, proč vydržel 1,9–2,15× a kruhy jen 1,75×.

## 12:08 Rohy pro synchronní obvod na iCE40 (`board/corner/`); nová domněnka

- **Zjištěno:** časová tabulka UP5K má pro všechny prvky stejné měřítko max : typ : min = 1 : 0,649 : 0,374. Přenos ani spoje tedy nemají větší odstup max/typ než LUT. Moje domněnka, že sčítačka vydrží větší násobek kvůli rohu, je vyvrácena.
- Kritická cesta v rohu typ dává 1,54× hlášené Fmax (horší hrana) až asi 1,7× (průměr hran), roh min 2,69×. Deska chybuje trvale až na 1,91–2,15×, tedy o 9–28 % nad rohem typ, zatímco kruhy seděly na typ na 1,4–4,6 %.
- **Nová domněnka (moje, neověřená):** měření s náhodnými operandy kritickou cestu vůbec nevidí. Ta vede přes všech 31 kroků přenosu, ale u náhodných 32bitových čísel bývá nejdelší přenos jen několik bitů. Obvod tak chybuje teprve tehdy, když nestíhají běžně se vyskytující kratší přenosy; vzácné chyby pod prahem by byly vzácné dlouhé přenosy. Sedělo by to s pozvolným ocasem chyb. Pokud to platí, „rezerva 2×“ z přetaktování je z části vlastnost testovacích dat, ne čipu, a totéž by platilo pro Gowin (tam 1,32–1,43× proti 1,15× z rohu).
- Ověření: subagent (Opus) připravuje variantu, která v témže bitstreamu střídá po oknech náhodné operandy a operandy budící celý řetěz přenosu. Jen návrh, simulace a sestavení; na desku půjde, až doběhnou seedy.

## 12:16 Změna pořadí: nejdřív zkouška s nejhoršími operandy

- Varianta `board/worst/top_w.v` je hotová a ověřená simulací: v jednom bitstreamu střídá po oknech režim M=0 (náhodné operandy) a M=1–4 (operandy budící přenos přes 31, 24, 16 a 8 bitů). V simulaci s modelem sčítačky po bitech chybuje režim s přenosem L skokově právě tehdy, když L × zpoždění bitu přesáhne periodu; náhodné operandy chybují řádově méně. Sestaveno pro seedy 1 a 8 a 12 kmitočtů 48–114 MHz. Hlášená Fmax varianty: 48,20 a 48,35 MHz (netlist je jiný než u původního obvodu).
- Tahle zkouška rozhoduje o výkladu celého měření, proto jsem řetěz seedů v 12:15 zastavil (hotové: 126, 8, 136, 1, 33; žádný proces nezůstal běžet) a pustil sken obou seedů, asi 16 minut. Zbylé seedy doměřím potom.
- Průběžně ze seedů: seed 8 a 136 daly po 2,5 hodinách stejný práh A jako ráno (117,0 a 97,5 MHz), seed 1 také (106,5 MHz). Seed 33 (hlášeno 46,74 MHz) má práh A 112,5 MHz, o 15 MHz výš než seed 126 se skoro stejnou hlášenou Fmax.

## 12:31 Zkouška s nejhoršími operandy: domněnka vyvrácena (`board/worst/scan.csv`)

**Změřeno**, součet chyb za 7–8 oken, krok 6 MHz. Hlášená Fmax varianty 48,20 MHz (seed 1) a 48,35 MHz (seed 8), roh typ asi 74 MHz, roh min asi 130 MHz.

| Kmitočet | Seed 1: náhodné | přenos 31 | 24 | 16 | 8 | Seed 8: náhodné | přenos 31 | 24 | 16 | 8 |
|---|---|---|---|---|---|---|---|---|---|---|
| 48–96 MHz | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 102 MHz | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 35 | 0 | 0 |
| 108 MHz | 37 | 0 | 0 | 0 | 0 | zasyceno | zasyceno | zasyceno | 0 | 0 |
| 114 MHz | zasyceno | zasyceno | 0 | 0 | 0 | zasyceno | zasyceno | zasyceno | 0 | 0 |

- **Domněnka z 12:08 neplatí.** I když operandy pokaždé rozeběhnou přenos přes všech 31 bitů, obvod běží bez chyby do 102–108 MHz, tedy na 2,1–2,3násobku hlášené Fmax a vysoko nad rohem typ (74 MHz). Náhodná data nechybují později než nejhorší operandy; u seedu 1 dokonce o krok dřív.
- Režimy fungují, jak mají: delší přenos selže dřív než kratší (31 a 24 bitů selhávají, 16 a 8 bitů do 114 MHz ne). Kontrola tedy umí selhat i na desce.
- **Závěr (můj):** rezerva kolem 2× u synchronního obvodu je skutečná vlastnost této cesty na tomto kusu, ne artefakt testovacích dat. Protože kruhy z LUT a lokálních spojů sedí na roh typ, musí být řetěz přenosu na křemíku výrazně rychlejší, než říká tabulka i v rohu typ. Hrubý odhad: když ostatní prvky cesty vezmu v rohu typ (asi 6 ns), zbývá na 31 kroků přenosu asi 3 ns místo 6,9 ns podle typ a 10,7 ns podle max. Je to dopočet, ne měření jednotlivého prvku.
- Nevysvětleno: u seedu 8 má přenos 24 bitů chyby už při 102 MHz, přenos 31 bitů až při 108 MHz.
- 12:31 obnoveno měření seedů: 76, 61, 14, 34, 105, 63, 180, 184, 38 a opakování 126.

## 13:12 Seedy na iCE40 doměřeny; nalezen strop měření kolem 111 MHz

- **Změřeno**, 13 seedů novým skriptem (`board/seeds2/thresholds_ice.csv`): práh A 96,0–117,0 MHz, poměr k hlášené Fmax 1,91–2,41. Opakování seedu 126 po 70 minutách: stejné tři hodnoty (97,5 / 88,5 / 87,0 MHz). Seedy 8, 136, 1, 180 proti ránu: práh A stejný (117,0 / 97,5 / 106,5 / 96,0 MHz).
- Seed 76 skript přeskočil, protože při 126 MHz hlásil nula chyb. Ruční sken seedu 76: 96–108 MHz nula, 111 MHz asi 1 000 chyb na okno, **114 MHz nula**, 117–123 MHz zasyceno, **126 MHz nula**. Chování není monotónní.
- Totéž je v datech seedu 8: 112,5 MHz zasyceno, 114 a 115,5 MHz nula, od 117 MHz zasyceno. Ostatní seedy porušení v měřených bodech nemají (124 bodů, 14 seedů); na Gowinu žádné (125 bodů, 13 seedů).
- **Závěr (můj):** zhruba od 111 MHz výš se na iCE40 rozpadá něco jiného než měřená cesta (řízení fází, komparátor nebo čítač chyb) a detektor pak hlásí buď zasycení, nebo falešnou nulu. Je to obdoba stropu 540 MHz na Gowinu, jen mnohem blíž měřeným prahům. Důsledky:
  - prahy A od asi 109 MHz výš (seedy 33, 61, 14, 34, 38, 8, 63) jsou nejspíš strop detektoru, ne vlastnost seedu; věrohodné jsou jen prahy pod ním (126, 180, 184, 136, 105, 1);
  - půlení u rychlých seedů mohlo skončit jinde, než by mělo;
  - zkouška s nejhoršími operandy selhávala právě na 108–114 MHz, tedy na stropu. Její závěr (plný přenos nechybuje dřív než náhodná data, do 102 MHz čisto) platí, ale skutečný práh cesty může ležet ještě výš.
- Ranní závěr „nejlepší seed na papíře je nejlepší i na čipu“ pro iCE40 tedy stojí na bodech u stropu a neplatí jako změřený.

## 13:16 Dvoukolová varianta na iCE40

- Zadavatel: doměřit.
- Subagent (jen počítač, limit 25 minut): vlastní build skript s `TWOROUND` a bez sdílených mezisouborů, loterie 200 seedů, výběr 14 seedů přes rozdělení, předsestavení celé mřížky 48–102 MHz, měřicí skript s kontrolou monotónnosti (dva body nad prahem A) a s režimem úplného skenu.
- Deska je mezitím volná, proto jsem na ní pustil úplný sken jednokolové varianty pro seedy 8 a 126 přes celou mřížku 84–126 MHz (`board/seeds2/fullscan.csv`), aby byl strop detektoru zdokumentovaný. Skončí dřív než příprava.

## 13:38 Úplné skeny jednokolové varianty; dvoukolová připravena

- **Změřeno** (`board/seeds2/fullscan.csv`, 29 bodů 84–126 MHz, 5–6 oken):
  - seed 8: bez chyb do 111 MHz, zasyceno 112,5, bez chyb 114 a 115,5, zasyceno 117–121,5, bez chyb 123 a 124,5, zasyceno 126 MHz. Pásma se střídají; ranní „práh 117 MHz“ byl jeden z přechodů.
  - seed 126: monotónní. Jednotky chyb od 88,5 MHz, 55 při 97,5 MHz, od 99 MHz výš všude zasyceno, žádná falešná nula.
- Závěr: pomalé seedy (prahy pod asi 108 MHz) jsou změřené čistě, u rychlých je jednokolové měření nad 111 MHz nečitelné. Příčinu střídání neznám.
- Dvoukolová varianta (`board/two/`): omezení clkf 34 MHz, loterie 200 seedů 30,43–35,14 MHz (medián 33,16; nejlepší z 2/4/8/16: +1,9 / +3,3 / +4,4 / +5,2 %), 15 vybraných seedů, mřížka 36 bodů 48–102 MHz. Rozmístění seedu 1 se mezi 60 a 90 MHz liší 8 řádky u PLL. Předsestaveno 451 z 540, každý hotový seed má jedinou Fmax shodnou s loterií; poslední tři seedy dobíhají.
- 13:38 spuštěno na desce: úplný sken nejlepšího seedu (16) přes všech 36 bodů jako kontrola monotónnosti, potom dávka 15 seedů a opakování seedů 197 a 16.

## 13:50 Kontrolní sken dvoukolové varianty: monotónní

- **Změřeno** (`board/two/scan_two.csv`, seed 16, hlášeno 35,14 MHz, 36 bodů 48–102 MHz, 5–6 oken): bez chyb do 65,25 MHz; při 67,5 MHz 118 chyb, pak plynulý růst (942, 3 894, 19 077, 68 004, 136 510) a od 76,5 MHz do 102 MHz všude zasyceno. Žádná falešná nula, žádné střídání.
- Práh leží kolem 1,9násobku hlášené Fmax a daleko pod pásmem, kde jednokolová varianta zlobila. Dávka 15 seedů běží.

## 15:04 Dvoukolová varianta na iCE40 doměřena (`board/two/thresholds_two.csv`)

- **Změřeno**, 15 seedů: práh A (trvalé chyby) 59,2–67,5 MHz, práh B (první chyba) 56,2–67,5 MHz; poměr A k hlášené Fmax 1,81–2,00, B 1,76–1,93. Žádný seed nemá poznámku o nemonotónnosti.
- Opakování po 65 minutách: seed 197 a seed 16 daly stejné všechny tři hodnoty.
- Korelace hlášené Fmax s prahem A: Pearson 0,62, Spearman 0,67; s prahem B: 0,82 a 0,81 (15 bodů). Slabší než na Gowinu (0,92), a rozsah prahů je jen 5–6 kroků mřížky.
- Protipříklady: seedy 57 a 50 (hlášeno 33,57 a 33,63 MHz, nad mediánem) mají práh A 60,8 MHz jako nejhorší seed 197; seed 34 (32,39 MHz) má nejnižší práh ze všech, 59,2 MHz.
- `REPORT.md` doplněn o třetí část a o opravu ranních závěrů.

## 16:42 Dodatek po oponentuře (bez nového měření)

- Zadavatel si vyžádal oponenturu; napsal ji tentýž model. Na desky jsme nesahali, jen dopočty z hotových dat.
- **Dopočteno:** bez chyby ÷ Fmax 1,72–1,88 (iCE40) a 1,27–1,36 (Gowin) – nově hlavní číslo. Korelace s 95% intervaly; rozdíl mezi čipy neprůkazný (p = 0,086 bez chyby i první chyba), u prahu A hraniční (p = 0,044). „Bez chyby“ = 63–75 mil. testů (iCE40) a 152–185 mil. (Gowin) v rozhodujícím čtení; Gowin seed 95 měl v „čistém“ bodě 186 MHz jednu chybu v kratším čtení.
- Stránka a `REPORT.md` (dodatek na konci) přepsány na „jeden kus, jeden obvod“; tvrzení o lepším přenosu loterie na Gowinu staženo. Přidán seznam sedmi pokusů, které by výhrady rozhodly.
