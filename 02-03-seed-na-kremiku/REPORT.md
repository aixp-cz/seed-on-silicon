# REPORT – Seed na křemíku

Spojené experimenty FPGA 2 („Kolik váš čip doopravdy snese“) a FPGA 3 („Loterie se seedem“). 11. 12. 2026, 09:09–10:09. Deska iCESugar (iCE40UP5K-SG48), OSS CAD Suite 20261209, nextpnr 0.11.1-147.

> **Oprava z odpoledne (15:04).** Tabulka „Rezerva čipu (deska)“ v první části a ranní závěr o pořadí seedů na iCE40 stojí na jednokolové variantě obvodu. Odpoledne se ukázalo, že nad zhruba 111 MHz se u ní rozpadá detektor chyb (střídají se pásma zasycení a falešných nul), takže práh seedu 8 (117 MHz) není věrohodný. Platné výsledky pro iCE40 jsou ve třetí části na konci (dvoukolová varianta, 15 seedů). Prahy pomalých seedů z první části (1, 136, 180) se odpoledne potvrdily.

## Výsledek jednou větou

U měřeného návrhu hlásí nextpnr podle seedu 46 až 54 MHz, nejlepší z 16 seedů přidá proti náhodnému necelých 7 %, a tento jeden kus čipu za pokojové teploty začal trvale chybovat až mezi 96 a 117 MHz, tedy zhruba na dvojnásobku hlášené hodnoty.

Výhra z loterie se seedy je proti rezervě časového modelu malá. Na čtyřech seedech změřených na desce byl nejlepší seed na papíře nejlepší i na čipu a nejhorší nejhorší, dva prostřední si pořadí prohodily.

## Co je změřeno

### Rezerva čipu (deska)

Měřený obvod: jedno kolo míchání nad 32 bity se sčítačkou, operandy z LFSR, 1 069 buněk. Výsledek zachycený po jednom taktu se porovnává s týmž výsledkem zachyceným po sedmi taktech. Rychlá část běží z PLL, vysílač a okna měření na 12 MHz. U každého řádku z desky je změřený kmitočet a stav zámku PLL.

| Seed | Hlášená Fmax | Trvalé chyby od (práh A) | První chyba (práh B) | Bez chyby do | A / Fmax |
|---|---|---|---|---|---|
| 180 (nejhorší z 198) | 46,29 MHz | 96,0 MHz | nejvýš 85,5 MHz, viz níže | nezjištěno | 2,07 |
| 1 | 49,50 MHz | 106,5 MHz | nejvýš 99 MHz | 97,5 MHz | 2,15 |
| 136 (medián) | 51,03 MHz | 97,5 MHz | 97,5 MHz | 96,0 MHz | 1,91 |
| 8 (nejlepší) | 54,45 MHz | 117,0 MHz | 112,5 MHz | 111,0 MHz | 2,15 |

- Práh A je nejnižší bod mřížky PLL (krok 1,5 MHz) s průměrem aspoň 5 chyb na okno 0,512 s.
- „Bez chyby“ znamená bez chyby za 8 až 46 sekund měření, ne navždy.
- Seed 180 měl ojedinělé chyby (jedna za 16 s) na všech bodech od 93 MHz dolů až po 85,5 MHz, kde hledání skončilo. Jestli jde o skutečné vzácné chyby, nebo o jednu chybu po startu, nevím; u seedu 136 se na 93–96 MHz neobjevila žádná.
- Tvar přechodu se mezi seedy liší: seed 8 a 136 přejdou z nuly do tisíců chyb během jednoho až dvou kroků, seed 1 a 180 mají pásmo občasných chyb široké 6 MHz i víc.

Surová data: `board/raw/`, `board/silicon.csv`, `board/thresholds.csv`.

### Loterie se seedem (počítač)

Každý seed jednou, UP5K, není-li uvedeno jinak. Zisk je očekávaná hodnota nejlepšího z N proti jednomu náhodnému seedu, převzorkováním z naměřených hodnot, v procentech mediánu.

| Návrh | Buněk (zaplnění) | Seedů | Medián Fmax | Rozsah | Nejlepší z 2 / 4 / 8 / 16 |
|---|---|---|---|---|---|
| 64bitový akumulátor | 158 (3 %) | 300 | 37,82 MHz | 0 % | 0 / 0 / 0 / 0 |
| SERV s pamětí | 730 (14 %) | 100 | 24,71 MHz | 7,0 % | +0,8 / +1,3 / +1,8 / +2,3 % |
| měřený obvod | 1 069 (20 %) | 198 | 51,03 MHz | 16,0 % | +2,3 / +4,1 / +5,6 / +6,7 % |
| PicoRV32 výchozí | 2 002 (38 %) | 100 | 26,05 MHz | 9,8 % | +1,1 / +2,0 / +2,7 / +3,3 % |
| PicoRV32 s MUL/DIV | 3 773 (71 %) | 115 | 21,07 MHz | 21,5 % | +2,1 / +3,6 / +4,9 / +6,0 % |
| SERV s pamětí, GW2A-18 | 1 038 | 120 | 114,22 MHz | 19,5 % | +2,3 / +4,0 / +5,4 / +6,6 % |

Pravděpodobnost, že nejlepší z N překoná medián aspoň o 5 %:

| Návrh | N = 8 | N = 16 |
|---|---|---|
| SERV, PicoRV32 výchozí (UP5K) | 0 | 0 |
| PicoRV32 s MUL/DIV (UP5K) | 0,39 | 0,63 |
| SERV na GW2A-18 | 0,50 | 0,76 |

Další změřené věci:

- Stejný seed dá stejný výsledek (8 z 8 opakování na setiny MHz; jeden seed jsem přeměřil sám).
- Cílový kmitočet zadaný nextpnr výsledek neovlivnil: 200 z 200 dvojic návrh–seed dalo stejnou Fmax pro cíl 12 MHz, 1,05× medián i 2× medián. Příčinu neznám.
- Akumulátor s dlouhým přenosem nemá loterii žádnou, 300 seedů dalo pokaždé 37,82 MHz.
- U měřeného obvodu mění seed jen délku tras od zdrojového registru ke sčítačce (5,85–9,09 ns), logická část cesty je stejná (12,51 ns). Nejvyšší hodnotu 54,45 MHz sdílí 15 seedů se shodným časem cesty.

Data: `lottery/results.csv`, `board/builds.csv`, souhrn `analysis/RESULTS.md`, grafy `analysis/*.svg`.

## Závěry (moje, ne změřené)

- **Pravidlo pro seedy na těchto pěti návrzích:** osm seedů vytěží většinu toho, co loterie dává; šestnáct přidá už jen půl až jeden procentní bod. Chybí-li do cíle víc než 5 %, u návrhu, který čip zaplňuje do 40 %, to seed nespravil ani jednou; u návrhu přes 70 % čipu zhruba v polovině případů. Stojí to na pěti návrzích a jedné verzi nástroje, není to zákon.
- **Rozptyl roste se zaplněním čipu** (7 % → 10 % → 21 % u tří jader na UP5K), měřený obvod s 16 % při 20 % zaplnění ale z řady vybočuje. Rozhoduje spíš to, jestli kritickou cestu tvoří pevná struktura, nebo trasy.
- **Rezerva kolem dvojnásobku** platí pro tento kus, pokojovou teplotu, napájení z USB a tento obvod. Časový model musí platit pro nejhorší kus, nejvyšší teplotu a nejnižší napětí; na rezervu nejde spoléhat a výsledek není doporučení přetaktovat.
- **Pořadí seedů na čipu:** čtyři body (Spearman 0,8) nestačí na tvrzení, že lepší seed na papíře je lepší i na křemíku. Seed 136 je protipříklad: na papíře o 3 % lepší než seed 1, na čipu o 8 % horší.

## Co nefungovalo

- **Dva programy na jedné desce.** Měření seedů jsem spustil dřív, než subagent dokončil zkoušku skriptu. Běh seedu 126 spadl, dva běhy subagenta skončily na kontrole kmitočtu. Neplatné body jsou v `silicon.csv` označené `lock_ok=0`.
- **Špatný odhad rozsahu u seedu 136.** Čekal jsem práh kolem 110 MHz, byl pod 99 MHz; první běh skončil na kraji rozsahu (99,0 MHz) a je neplatný.
- **Práh první chyby u seedu 1** ze skriptu (102 MHz) je chybný kvůli chybě ve skriptu; platí ruční měření (první chyba při 99 MHz, jindy 2 chyby za 8 s při 100,5 MHz).
- **Vyčištění prahů.** Původní výstup skriptu je v `board/thresholds_raw.csv`. V `board/thresholds.csv`, ze kterého počítá analýza, jsem ručně vynechal neplatný běh seedu 136 a vymazal práh první chyby u seedů 1 a 180 (chybný, resp. nejistý). Graf `silicon_vs_model.svg` má proto bod první chyby jen u seedů 8 a 136.
- **Loterie nestihla cílové počty** v prvním kole; velký PicoRV32 a Gowin jsem doplňoval zvlášť. Tři buildy měřeného obvodu při souběhu spadly (seedy 3, 21, 77 nemají log).
- **Histogramy jen jako SVG psané ručně**, matplotlib v balíku není. Grafy nikdo vizuálně neprohlédl.

## Co zůstalo neověřeno

- Že chyby na desce vznikají jen v měřené cestě. Podle časové zprávy vede kritická cesta u všech 197 seedů měřenou logikou, nezávislý test na desce chybí.
- Proč se liší tvar přechodu mezi seedy a co jsou ojedinělé chyby seedu 180 hluboko pod prahem.
- Opakovatelnost prahů v čase a vliv ohřevu: žádný seed nebyl změřen dvakrát platně, drift jsem neměřil.
- Že se bitstreamy téhož seedu liší jen v bitech PLL: ověřeno porovnáním `.asc` pro seedy 1 a 8 (1 až 8 lišících se řádků v dlaždicích u PLL), bity nedekódovány.
- Gowin: jen jeden návrh, jeden cíl, piny zkušební, nic na desce.
- Odkazy z rešerše četl subagent přes shrnující nástroj; před zveřejněním je otevřít znovu. Novost netvrdím.
- Kruhové oscilátory jsem v první hodině nedělal; na Gowinu jsou v pokračování níže, na iCE40 chybí.

## Čemu bych věnoval další hodinu

1. Dvacet až třicet seedů na desce s opakováním, aby se dalo říct, jestli pořadí na papíře a na čipu souvisí. Měření jednoho seedu by šlo zkrátit z pěti minut pod dvě (předpřipravené bitstreamy, kratší čekání po nahrání).
2. Zjistit, co selhává u seedu 136 dřív, než model čeká: porovnat jeho trasy se seedem 1 a změřit druhý obvod, kde kritickou cestu netvoří přenos.
3. Opakované měření jednoho seedu po deseti minutách běhu a po ochlazení, aby bylo vidět, kolik z rozdílů dělá teplota.
4. Kruhový oscilátor jako nezávislé měřítko zpoždění buňky.

## Soubory

- `JOURNAL.md` – průběh a rozhodnutí
- `research/RESERSE.md` – rešerše s odkazy
- `lottery/` – návrhy (`DESIGNS.md`), skripty, `results.csv`
- `board/` – měřený obvod (`top.v`), `build.sh`, `flash_read.ps1`, `measure_seed.ps1`, `NOTES.md`, surová data
- `analysis/` – `analyze_all.py`, `RESULTS.md`, `CRITPATHS.md`, čtyři SVG

# Pokračování: Tang Primer 20K (10:12–11:27)

Zadavatel po první hodině připojil desku Sipeed Tang Primer 20K s dokem (Gowin GW2A-LV18PG256C8/I7). Nahrávalo se jen do SRAM. iCESugar během této části připojená nebyla.

## Výsledek jednou větou

Na GW2A-18 sedí časový model na křemík mnohem těsněji než na iCE40: kruhové oscilátory kmitaly jen o 2–8 % rychleji než prostřední hodnota modelu, synchronní obvod začal trvale chybovat na 1,32–1,43násobku hlášené Fmax, a seed lepší na papíře byl lepší i na čipu (korelace 0,92 ze 13 seedů).

## Kruhové oscilátory (změřeno)

Šest kruhů z LUT v jednom bitstreamu, každý s vlastní děličkou a čítačem, dva seedy (dvě různá umístění). Model je součet zpoždění LUT a spojů téže natrasované smyčky ze SDF, hodnota „typ“.

| Stupňů | Změřeno (seed 1) | Perioda | Model | Model / změřeno | Seed 2: model / změřeno |
|---|---|---|---|---|---|
| 3 | 309,53 MHz | 3,231 ns | 3,304 ns | 1,023 | 1,024 |
| 5 | 179,75 MHz | 5,563 ns | 5,940 ns | 1,068 | 1,052 |
| 9 | 95,10 MHz | 10,516 ns | 10,844 ns | 1,031 | 1,080 |
| 17 | 49,685 MHz | 20,127 ns | 20,810 ns | 1,034 | 1,059 |
| 33 | 24,149 MHz | 41,409 ns | 44,354 ns | 1,071 | 1,038 |
| 65 | 12,203 MHz | 81,949 ns | 85,486 ns | 1,043 | 1,040 |

- Zpoždění na stupeň včetně spoje: změřeno 637 ps (seed 1) a 597 ps (seed 2), model 667 a 619 ps.
- Nástroje: yosys přímé instance `LUT1`/`LUT2` s `(* keep *)` nechal být. `nextpnr-himbaechel` bez přepínače skončí chybou „Timing analysis failed due to combinational loops“, s `--ignore-loops` projde. Zpoždění smyčky je jen ve výstupu `--sdf`, časová zpráva kruhy neobsahuje.
- Kontroly: měřič ukazuje na 27 MHz přesně 27 000 kHz a na PLL 102 600 kHz; s vypnutým povolením je všude nula; každý kruh má podle výsledku place & route i podle rozbaleného bitstreamu přesně N LUT bez vložených průchozích. Čtení z desky jsem zopakoval sám a čísla seděla.
- Nevysvětleno: kruhy se 3, 5 a 9 stupni přeskakují mezi dvěma kmitočty lišícími se o 0,2–0,3 %, když běží samy.

## Z kterého rohu se počítá Fmax (zjištěno)

Kritická cesta dvoukolového obvodu (seed 1) sečtená ze SDF: min 194,4 MHz, typ 167,0 MHz, max 145,645 MHz. Nextpnr hlásí 145,65 MHz; sedí jen roh max, krok po kroku. Poměr max/typ je u LUT 1,23, u celé cesty 1,15, protože spoje mají jedinou hodnotu. „Typ“ je střed mezi min a max, ne samostatná typická hodnota (ověřeno na šesti dvojicích čísel, ne ve zdroji). Přepínač pro volbu rohu nástroj nemá.

## Seedy na křemíku (změřeno)

Dvoukolová varianta měřeného obvodu. Loterie 200 seedů: hlášená Fmax 125,33–159,74 MHz, medián 139,5 MHz, rozsah 24,7 %; nejlepší z 2 / 4 / 8 / 16 dává +2,6 / +4,9 / +6,8 / +8,5 %.

| Seed | Hlášená Fmax | Trvalé chyby od | První chyba | Bez chyby při | Poměr |
|---|---|---|---|---|---|
| 133 | 125,33 MHz | 177,0 MHz | 172,1 MHz | 169,7 MHz | 1,41 |
| 81 | 132,50 MHz | 189,0 MHz | 181,3 MHz | 178,9 MHz | 1,43 |
| 148 | 134,46 MHz | 192,0 MHz | 181,3 MHz | 178,9 MHz | 1,43 |
| 181 | 136,05 MHz | 181,3 MHz | 181,3 MHz | 178,9 MHz | 1,33 |
| 141 | 137,55 MHz | 189,0 MHz | 178,9 MHz | 177,0 MHz | 1,37 |
| 4 | 139,59 MHz | 195,8 MHz | 189,0 MHz | 186,0 MHz | 1,40 |
| 95 | 140,90 MHz | 192,0 MHz | 189,0 MHz | 186,0 MHz | 1,36 |
| 51 | 143,23 MHz | 195,8 MHz | 192,0 MHz | 189,0 MHz | 1,37 |
| 97 | 144,38 MHz | 202,5 MHz | 198,0 MHz | 195,8 MHz | 1,40 |
| 1 | 145,65 MHz | 195,8 MHz | 192,0 MHz | 189,0 MHz | 1,34 |
| 195 | 147,93 MHz | 195,8 MHz | 192,0 MHz | 189,0 MHz | 1,32 |
| 172 | 157,28 MHz | 207,0 MHz | 202,5 MHz | 199,8 MHz | 1,32 |
| 72 | 159,74 MHz | 216,0 MHz | 209,3 MHz | 207,0 MHz | 1,35 |

- Korelace hlášené Fmax s prahem trvalých chyb, 13 seedů: Pearson 0,92, Spearman 0,90.
- Opakovatelnost: seedy 133, 72 a 4 změřené znovu po 24–26 minutách daly všechny tři prahy stejné. Platí to na rozlišení mřížky PLL, tedy 1,5–3 MHz.
- Rozmístění se při změně PLL nemění (žádná z 2 035 buněk nemá jiné místo) a hlášená Fmax každého sestavení seděla s loterií.
- Každý bod stojí na 5–6 oknech po 0,512 s, u prahu první chyby na 14 oknech.

## Závěry (moje)

- **Rezerva není vlastnost „FPGA“, ale časového modelu konkrétního čipu.** iCE40UP5K: zhruba 2×. GW2A-18: 1,3–1,4× u synchronního obvodu a jen jednotky procent proti prostřední hodnotě modelu u oscilátoru. Obojí na jednom kusu, za pokojové teploty.
- **Kde se rezerva Gowinu bere:** asi 1,15× z toho, že Fmax vychází z nejpomalejšího rohu, zbytek z toho, že tento kus je rychlejší než střed modelu a že model přeceňuje spoje (z proložení 12 kruhů asi o 23 %). Rozklad na složky je závěr z proložení, ne měření.
- **Seed na křemíku:** na Gowinu se výhra z loterie na čipu skutečně vyplatí, 13 bodů to ukazuje dost zřetelně. Na iCE40 zůstává otázka otevřená (čtyři body, jeden protipříklad).
- Novost netvrdím; kruhové oscilátory i přetaktování jsou známé techniky.

## Co v této části nefungovalo nebo zůstalo neověřeno

- **Moje chyba v loterii:** nejdřív jsem ji vyhodnotil z řádku logu pro síť 27 MHz místo rychlé sítě a zadavateli napsal špatný rozsah (103,65–123,12 MHz). Opraveno, chybný soubor je přejmenovaný.
- **Jednokolová varianta na Gowinu** dala u dvou seedů prahy blízko sebe (kolem 280–300 MHz) bez ohledu na hlášenou Fmax. Proč, nevím; dál jsem ji neměřil a přešel na dvoukolovou.
- **Nad asi 540 MHz** přestává počítat i čítač chyb a hlásí falešně nulu; všechna měření zůstala hluboko pod tím.
- Neověřeno: původ a platnost časových dat (teplota, napětí, rychlostní stupeň), zdrojový kód volby rohu, shoda trasy kruhů s bitstreamem spoj po spoji, teplota čipu.
- **Na iCESugar chybí:** tytéž kruhové oscilátory a víc seedů s opakováním. Bez toho nejsou oba čipy změřené stejným metrem.

## Soubory této části

- `gowin/NOTES.md`, `gowin/top_gw.v`, `gowin/build.sh`, `gowin/load_read.ps1` – oživení a měřený obvod
- `gowin/ring/` – oscilátory (`ring.v`, `NOTES.md`, surová data, `model.py`, kontroly)
- `gowin/corner/CORNER.md` – roh modelu
- `gowin/lot2/fmax_two.csv` – loterie; `gowin/seeds/` – skript, `thresholds_gw.csv`, `silicon_gw.csv`, surová data

# Pokračování 2: zpět na iCESugar (11:43–15:04)

## Výsledek jednou větou

Tento kus křemíku leží na obou čipech pár procent pod typickou hodnotou časové tabulky; „rezerva“ v hlášené Fmax je hlavně vzdálenost k nejpomalejšímu rohu, ze kterého nástroje počítají – na iCE40UP5K to dává zhruba dvojnásobek, na GW2A-18 asi 1,3–1,4×.

## Kruhové oscilátory na iCE40 (změřeno)

Stejná metoda jako na Gowinu, šest kruhů, dva seedy. Tři modely téže smyčky.

| Stupňů | Změřeno | Perioda | SDF z nextpnr | icetime | Roh „typ“ tabulky |
|---|---|---|---|---|---|
| 3 | 95,05 MHz | 10,52 ns | 18,27 ns (1,74×) | 18,17 ns (1,73×) | 10,75 ns (1,022×) |
| 5 | 58,25 MHz | 17,17 ns | 30,45 ns (1,77×) | 29,82 ns (1,74×) | 17,63 ns (1,027×) |
| 9 | 33,61 MHz | 29,76 ns | 54,81 ns (1,84×) | 51,99 ns (1,75×) | 30,70 ns (1,032×) |
| 17 | 17,37 MHz | 57,57 ns | 104,62 ns (1,82×) | 98,81 ns (1,72×) | 58,39 ns (1,014×) |
| 33 | 8,81 MHz | 113,53 ns | 202,27 ns (1,78×) | 196,65 ns (1,73×) | 116,35 ns (1,025×) |
| 65 | 4,54 MHz | 220,16 ns | 395,85 ns (1,80×) | 384,15 ns (1,75×) | 227,11 ns (1,032×) |

- Druhý seed: SDF 1,80–1,86×, icetime 1,72–1,77×, roh typ 1,016–1,046×.
- **Zjištěno:** časová tabulka UP5K (`timings_up5k.txt`) má min, typ, max i obě hrany; nextpnr-ice40 z ní bere jen max s horší hranou, pro SDF i pro hlášenou Fmax. Všechny prvky mají stejné měřítko max : typ : min = 1 : 0,649 : 0,374.
- Kontroly: 12 MHz → 12 000 kHz, PLL 276 MHz → 276 000 kHz, vypnuté kruhy nula, přesně N LUT v každém kruhu podle grafu z bitstreamu, rozptyl do 0,035 %.

## Srovnání obou čipů

| | iCE40UP5K | GW2A-18 |
|---|---|---|
| Kruh z LUT proti rohu „typ“ | o 1,4–4,6 % rychlejší | o 2–8 % rychlejší |
| Kruh proti tomu, co hlásí nástroj | 1,72–1,86× rychlejší | (nástroj rohy v SDF uvádí; Fmax z max) |
| Z čeho se počítá hlášená Fmax | roh max, horší hrana | roh max |
| Poměr max / typ u celé cesty | 1,54 | 1,15 |
| Trvalé chyby synchronního obvodu ÷ hlášená Fmax | 1,81–2,00 (15 seedů, dvě kola) | 1,32–1,43 (13 seedů, dvě kola) |
| Korelace hlášené Fmax s prahem trvalých chyb | 0,62 (pořadová 0,67) | 0,92 (pořadová 0,90) |
| Korelace s první chybou | 0,82 (pořadová 0,81) | – |
| Opakovatelnost prahů | 2 seedy po 65 min shodné | 3 seedy po 25 min shodné |

## Seedy na iCE40, dvoukolová varianta (změřeno)

Loterie 200 seedů: hlášená Fmax 30,43–35,14 MHz, medián 33,16 MHz; nejlepší z 2 / 4 / 8 / 16 dává +1,9 / +3,3 / +4,4 / +5,2 %. Kontrolní sken seedu 16 přes 36 bodů 48–102 MHz je monotónní: nula do 65,25 MHz, plynulý růst od 67,5 MHz, zasyceno od 76,5 MHz až do konce rozsahu.

| Seed | Hlášená Fmax | Trvalé chyby od | První chyba | Bez chyby při | Poměr |
|---|---|---|---|---|---|
| 197 | 30,43 MHz | 60,8 MHz | 56,2 MHz | 54,8 MHz | 2,00 |
| 153 | 31,66 MHz | 62,2 MHz | 57,8 MHz | 56,2 MHz | 1,97 |
| 27 | 32,21 MHz | 63,8 MHz | 60,8 MHz | 59,2 MHz | 1,98 |
| 34 | 32,39 MHz | 59,2 MHz | 57,8 MHz | 56,2 MHz | 1,83 |
| 17 | 32,90 MHz | 65,2 MHz | 62,2 MHz | 60,8 MHz | 1,98 |
| 2 | 33,01 MHz | 65,2 MHz | 63,8 MHz | 62,2 MHz | 1,98 |
| 32 | 33,16 MHz | 63,8 MHz | 62,2 MHz | 60,8 MHz | 1,92 |
| 57 | 33,57 MHz | 60,8 MHz | 59,2 MHz | 57,8 MHz | 1,81 |
| 50 | 33,63 MHz | 60,8 MHz | 59,2 MHz | 57,8 MHz | 1,81 |
| 1 | 33,69 MHz | 65,2 MHz | 62,2 MHz | 60,8 MHz | 1,94 |
| 79 | 33,93 MHz | 67,5 MHz | 65,2 MHz | 63,8 MHz | 1,99 |
| 8 | 34,21 MHz | 65,2 MHz | 63,8 MHz | 62,2 MHz | 1,91 |
| 21 | 34,36 MHz | 65,2 MHz | 63,8 MHz | 62,2 MHz | 1,90 |
| 170 | 34,71 MHz | 65,2 MHz | 63,8 MHz | 62,2 MHz | 1,88 |
| 16 | 35,14 MHz | 67,5 MHz | 67,5 MHz | 65,2 MHz | 1,92 |

- Krok mřížky je 1,5 MHz (jednou 2,25 MHz mezi 65,25 a 67,5 MHz) a celý rozsah prahů má 5–6 kroků; seedy od sebe dělí jen pár kroků.
- Protipříklady k pořadí: seedy 57 a 50 jsou na papíře nad mediánem a na čipu stejně pomalé jako nejhorší seed; seed 34 má nejnižší práh ze všech.

## Zkouška s nejhoršími operandy (změřeno, jednokolová varianta)

Jeden bitstream střídá po oknech náhodné operandy a operandy, které pokaždé rozeběhnou přenos přes 31, 24, 16 nebo 8 bitů. Hlášená Fmax varianty 48,2 MHz, roh typ asi 74 MHz. S nejdelším přenosem běžel obvod bez chyby do 108 MHz (seed 1) a 102 MHz (seed 8); náhodná data nechybovala později. Kratší přenosy (16, 8 bitů) nechybovaly do 114 MHz vůbec. Moje domněnka, že dvojnásobná rezerva je artefakt náhodných dat, se tím **vyvrátila**. Výhrada: selhání nastávalo v pásmu, kde je detektor jednokolové varianty nespolehlivý, takže skutečný práh cesty může být ještě vyšší.

## Vada jednokolového měření na iCE40 (zjištěno)

Úplný sken seedu 8: bez chyb do 111 MHz, zasyceno 112,5, bez chyb 114–115,5, zasyceno 117–121,5, bez chyb 123–124,5, zasyceno 126 MHz. Seed 76 podobně. Seed 126 (pomalý) je naopak monotónní od 88,5 MHz do konce rozsahu. Jednokolové prahy od asi 109 MHz výš proto nejsou věrohodné (seedy 33, 61, 14, 34, 38, 8, 63 v `board/seeds2/thresholds_ice.csv`). Příčinu střídání neznám.

## Závěry (moje)

- **Čip je blízko „typ“, nástroj počítá z „max“.** To je společné oběma čipům. Liší se, jak daleko od sebe ty rohy v tabulce jsou.
- **Na iCE40 je navíc rychlejší řetěz přenosu.** Typický roh dává pro cestu se sčítačkou 1,54–1,7× hlášené Fmax, obvod vydržel 1,8–2,0×. Protože LUT a spoje sedí na typ, zbývá přenos; dopočtem na něj vychází asi 3 ns místo 6,9 ns (typ). Přímo změřené to není.
- **Seed na křemíku:** na Gowinu se výhra z loterie na čipu vyplatí (0,92). Na iCE40 jen zhruba: nejlepší seed byl nejlepší a nejhorší mezi nejhoršími, ale uprostřed je pořadí volné (0,62 u trvalých chyb, 0,82 u první chyby) a rozlišení měření je proti rozsahu hrubé.
- Vše platí pro jeden kus od každého čipu, pokojovou teplotu, napájení z USB. Rezerva není doporučení přetaktovat: časový model musí platit pro nejhorší kus, teplotu a napětí.

## Co zůstalo neověřeno

- Řetěz přenosu na iCE40 samostatně (oscilátor vedený přes přenos).
- Proč jednokolová varianta nad 111 MHz střídá zasycení a nuly, a proč jednokolová varianta na Gowinu měla u dvou seedů stejný práh.
- Proč má u seedu 8 ve zkoušce s operandy přenos 24 bitů chyby dřív než přenos 31 bitů.
- Teplota a napětí; jiný kus čipu.
- Analytický skript `analysis/analyze_all.py` a grafy pokrývají jen první hodinu; odpolední data jsou v CSV a v tabulkách této zprávy, grafy z nich nejsou.

## Soubory této části

- `board/ring/` – oscilátory na iCE40 (`NOTES.md`, `ring.v`, skripty, surová data)
- `board/corner/` – kritická cesta v rozích tabulky
- `board/worst/` – zkouška s nejhoršími operandy (`top_w.v`, `scan.csv`, `NOTES.md`)
- `board/seeds2/` – jednokolové seedy novým skriptem, `fullscan.csv` (strop detektoru)
- `board/two/` – dvoukolová varianta: `lottery.csv`, `thresholds_two.csv`, `silicon_two.csv`, `scan_two.csv`

## Dodatek po oponentuře (11. 12. 2026)

Zadavatel si vyžádal oponenturu výsledků. Napsal ji tentýž model, který experiment vedl, takže nejde o nezávislý posudek. Tento dodatek přidává dopočty z už naměřených dat (žádné nové měření) a opravuje formulace hlavních závěrů. Starší text zprávy výše necháváme beze změny; kde se s ním dodatek rozchází, platí dodatek. Dopočty dělal krátký skript v Pythonu bez knihoven mimo složku projektu; čte `docs/podklady/data.json`, `silicon_two.csv` a `silicon_gw.csv`, bootstrap má pevné semínko 20261211.

### Dopočty

**Poměry k hlášené Fmax** (dvoukolová varianta; iCE40 15 seedů, Gowin 13 seedů):

| | iCE40UP5K, 1 kus | GW2A-18, 1 kus |
|---|---|---|
| bez chyby ÷ Fmax | 1,72–1,88, medián 1,81 | 1,27–1,36, medián 1,32 |
| první chyba ÷ Fmax | 1,76–1,93, medián 1,86 | 1,29–1,37, medián 1,34 |
| práh trvalých chyb ÷ Fmax | 1,81–2,00, medián 1,92 (kontrola sedí) | 1,32–1,43, medián 1,37 (kontrola sedí) |
| rozpětí hlášené Fmax (vybrané seedy = celá loterie 200 seedů) | 30,43–35,14 MHz, 15,5 % | 125,33–159,74 MHz, 27,5 % |

**Korelace hlášené Fmax s výsledkem na čipu.** Pearson s 95% intervalem z Fisherovy transformace; Spearman s 95% intervalem z bootstrapu (20 000 převzorkování, percentilový).

| | iCE40 Pearson | iCE40 Spearman | Gowin Pearson | Gowin Spearman |
|---|---|---|---|---|
| práh trvalých chyb (A) | 0,620 [0,158; 0,859] | 0,668 [0,265; 0,869] | 0,920 [0,747; 0,976] | 0,900 [0,683; 0,985] |
| první chyba (B) | 0,821 [0,533; 0,939] | 0,808 [0,455; 0,956] | 0,956 [0,855; 0,987] | 0,932 [0,721; 0,991] |
| bez chyby | 0,820 [0,531; 0,938] | 0,808 [0,455; 0,956] | 0,956 [0,854; 0,987] | 0,932 [0,721; 0,991] |

**Test rozdílu korelací mezi čipy** (Fisherovo z pro nezávislé vzorky, dvoustranně, Pearson):

- A: z = 2,01, p = 0,044 – hraniční;
- B: z = 1,72, p = 0,086 – neprůkazné;
- bez chyby: z = 1,72, p = 0,086 – neprůkazné.
- Orientačně pro Spearman (rozptyl 1,06/(n − 3)): A p = 0,13, B a bez chyby p = 0,21.

**Kolik testů stojí za „bez chyby“.** V `top.v` i `top_gw.v` se LFSR posouvá a výsledek porovnává jen v jedné fázi z osmi (`ph[...]`), tedy jeden test na 8 taktů; okno je 0,512 s (`RUNT`). Testů za okno je f × 0,512 / 8.

- iCE40, nejvyšší čistý bod (seed 16, 65,25 MHz): 4,18 milionu testů za okno (sedí s polem T = 4 175 872). Rozhodující čtení 18 oken = 75 milionů testů; se skenem a opakováním 56 oken = 234 milionů.
- Gowin, nejvyšší čistý bod (seed 72, 207 MHz): 13,25 milionu testů za okno. Rozhodující čtení 14 oken = 185 milionů; s opakováním 28 oken = 371 milionů.
- Rozhodující (delší) čtení v čistém bodě mělo podle `measure_two.py` a `measure_seed.py` (dvojnásobná doba čtení, první dvě okna se zahazují) 17–18 oken na iCE40 (63–75 milionů testů) a 14 oken na Gowinu (152–185 milionů testů). Ověřeno v `silicon_two.csv` a `silicon_gw.csv`.
- Nula chyb v 63 milionech testů dává podle pravidla tří horní 95% mez chybovosti asi 5·10⁻⁸ na test. Není to záruka; skutečný návrh potřebuje chybovost o mnoho řádů nižší.
- Gowin seed 95: v bodě 186 MHz, vedeném jako „bez chyby“, přišla v kratším čtení (6 oken) 1 chyba; delší čtení (14 oken) bylo čisté. Skript rozhoduje podle delšího čtení.

**Mřížka PLL kolem prahů.**

- iCE40: body 53,25 až 69,0 MHz, krok 1,5 MHz (jednou 2,25 MHz mezi 65,25 a 67,5), tedy 2,2–3,4 %. Různých hodnot: A 6, B 8, bez chyby 8 (z 15 seedů). Směrodatná odchylka A/Fmax 0,065 (3,4 % průměru).
- Gowin (podmnožina mřížky z `measure_seed.py`, krok aspoň 1,5 MHz): body 168,0 až 216,0 MHz, krok 1,5–4,5 MHz, tedy 0,8–2,1 %. Různých hodnot: A 8, B 8, bez chyby 8 (z 13 seedů). Směrodatná odchylka A/Fmax 0,039 (2,8 % průměru).

### Opravené formulace hlavních závěrů

- **Rezerva je výsledek jednoho kusu s jedním obvodem, ne vlastnost čipu.** Měřili jsme jeden kus od každého typu, za pokojové teploty a s napájením z USB; teplotu ani napětí jsme neměřili. Rozdíl mezi čipy proto neumíme oddělit od rozdílu mezi kusy. Dřív: „iCE40 zhruba 2×, Gowin 1,3–1,4×“. Nově: tento kus iCE40 s dvoukolovým obvodem běžel bez chyby do 1,72–1,88× hlášené Fmax, tento kus Gowinu do 1,27–1,36×; prahy trvalých chyb (1,81–2,00× a 1,32–1,43×) uvádíme jako doplněk.
- **Přenos loterie na čip.** Dřív: „na Gowinu se výhra z loterie na čipu vyplatí (0,92), na iCE40 jen zhruba“. Nově: na obou kusech šla hlášená Fmax s výsledkem na čipu stejným směrem; rozdíl korelací mezi čipy není průkazný (p = 0,086 u kmitočtu bez chyby a první chyby) a u prahu trvalých chyb je hraniční (p = 0,044, jeden ze tří testů). Tvrzení, že se výhra na Gowinu přenáší lépe, stahujeme. Rozdíl může být zdánlivý: seedy nebyly vybrány náhodně, ale aby pokryly rozsah (nadsazuje korelaci); rozpětí hlášené Fmax je na iCE40 užší (15 % proti 27 %); krok mřížky PLL je srovnatelný s rozptylem prahů.
- **„Čip je blízko typ.“** Na Gowinu sloupec „typ“ není charakterizovaný roh, v časových datech je to střed mezi min a max (`gowin/corner/CORNER.md`). Tvrzení, že kus leží pár procent pod „typ“, tedy pro Gowin znamená jen to, že leží blízko středu tabulky. Závěry o „tabulce“ se týkají databáze otevřených nástrojů; s nástroji výrobce jsme nesrovnávali a původ dat jsme nezkoumali.
- **Měřicí přístroj.** Vzorový registr, porovnání i čítač chyb běží na týchž přetaktovaných hodinách jako měřená logika. Dvoukolové variantě věříme, protože je monotónní a leží pod pásmem, kde jednokolová lhala – ne proto, že bychom vadě jednokolové varianty rozuměli. Nevíme, která cesta selhává první. Zkouška s nejhoršími operandy proběhla jen u jednokolové varianty na iCE40.
- **Rozsah platnosti.** Rezerva kolem 1,8× na iCE40 platí pro obvod, v jehož kritické cestě dominuje řetěz přenosu; na jiné návrhy ji nepřenášíme. Loterie se počítala hlavně na procesorech a dalších návrzích, na čipu jsme měřili umělý obvod – spojuje je jen ten. Vliv zaplnění čipu na rozptyl loterie je zaměněný s vlivem návrhu.

### Co by stálo za vyzkoušení

Seznam, ne plán; neslibujeme, že to uděláme.

1. Změřit řetěz přenosu samostatně: kruhový oscilátor se smyčkou přes řetěz přenosu v délkách 8/16/24/32 bitů, zpoždění na bit ze sklonu. Rozhodne, zda rezerva na iCE40 pochází odtud (dopočet asi 3 ns místo 6,9 ns). Totéž na Gowinu.
2. Opravit měřicí přístroj: porovnání a čítač s násobně větší časovou rezervou; v každém okně úmyslně vnutit známý počet chyb jako sebekontrolu; pak zopakovat jednokolovou variantu nad 111 MHz. Rozhodne, zda šlo o vadu přístroje.
3. Přeměřit seedy: 40–50 náhodně vybraných na čip, jemnější mřížka nebo půlení intervalu, okna v minutách (miliardy testů), nejhorší operandy i u dvou kol a na Gowinu, práh z celé křivky chybovosti předem daným pravidlem. Rozhodne, zda se přenos loterie na čip mezi čipy liší.
4. Skutečný návrh: procesor z loterie (SERV nebo PicoRV32) počítající program s kontrolním součtem, přetaktovat a porovnat s hlášenou Fmax u 5–10 seedů. Rozhodne, zda závěry z umělého obvodu platí pro procesor.
5. Víc kusů od každého čipu (aspoň tři) a dvě až tři teploty. Jediná cesta, jak oddělit čip od kusu a zjistit, kolik rezervy sní teplo.
6. Porovnat časová data otevřených nástrojů s nástroji výrobce. Rozhodne, zda závěry o „tabulce“ platí mimo otevřené nástroje.
7. Vliv zaplnění: stejný návrh s přidanou výplní na 30/50/70/90 % čipu. Rozhodne, zda rozptyl loterie roste se zaplněním, nebo jen s návrhem.
