# ODKAZY – ověřené zdroje pro popularizační stránku (FPGA, iCE40UP5K a Gowin GW2A)

Ověřeno 2026-12-11 načtením stránek (WebFetch, u PDF i lokální extrakce textu). Fakta níže jsou jen z načteného textu.

## Wikipedie

1. **FPGA** – OVĚŘENO. https://cs.wikipedia.org/wiki/Programovatelné_hradlové_pole – cs – „Programovatelné hradlové pole“.
   Obvody, které si zákazník naprogramuje až po výrobě (na rozdíl od ASIC s funkcí pevnou z výroby). První FPGA vyrobil roku 1984 Xilinx. Dělí se podle uložení konfigurace: SRAM (volatilní) nebo flash/EEPROM/antifuse (nevolatilní).

2. **PLL** – OVĚŘENO. https://cs.wikipedia.org/wiki/Fázový_závěs – cs – „Fázový závěs“.
   Zpětnovazební obvod, jehož výstupní signál má fázi závislou na fázi referenčního vstupu. Skládá se z fázového detektoru, dolní propusti a napěťově řízeného oscilátoru, někdy s děličem kmitočtu. Umí demodulovat FM signály.

3. **Kruhový oscilátor** – český článek NEEXISTUJE (HTTP 404 na cs.wikipedia.org/wiki/Kruhový_oscilátor). OVĚŘENO anglicky: https://en.wikipedia.org/wiki/Ring_oscillator – en – „Ring oscillator“.
   Smyčka invertorů; u nebufferovaných invertorů je třeba lichý počet, aspoň 3. Kmitočet f = 1/(2tn) (t = zpoždění jednoho invertoru, n = počet). Jitter se používá v hardwarových generátorech náhodných čísel; výrobci čipů je dávají do testovacích struktur k měření variability procesu.

4. **LFSR** – OVĚŘENO. https://cs.wikipedia.org/wiki/Posuvný_registr_s_lineární_zpětnou_vazbou – cs – „Posuvný registr s lineární zpětnou vazbou“.
   Posuvný registr, jehož výstup lineárně závisí na předchozích výstupech a stavu (zkratka LFSR). Používá se jako generátor pseudonáhodných čísel a v kryptografii jako součást proudových šifer. Obvyklá implementace počítá po bitech lineární funkci nad dvouprvkovým tělesem, kde sčítání je XOR.

5. **Statická časová analýza** – český článek NEEXISTUJE (404). Anglicky OVĚŘENO: https://en.wikipedia.org/wiki/Static_timing_analysis – en – „Static timing analysis“.
   Metoda odhadu časování synchronního digitálního obvodu bez plné simulace. Možné jsou jen dva druhy časových chyb: max (signál přijde pozdě, setup) a min (signál se změní příliš brzy, hold). Kritická cesta je cesta s největším zpožděním.

6. **Place and route** – český článek NEEXISTUJE (404 na cs.wikipedia.org/wiki/Place_and_route). Anglicky OVĚŘENO: https://en.wikipedia.org/wiki/Place_and_route – en – „Place and route“.
   Fáze návrhu desek, integrovaných obvodů a FPGA se dvěma kroky: placement (kam co umístit) a routing (jak vést spoje). U FPGA ji obvykle dělá software výrobce čipu nebo jiného dodavatele, ne člověk ručně.

7. **Sčítačka / přenos** – OVĚŘENO (ČÁSTEČNĚ k pojmu). https://cs.wikipedia.org/wiki/Binární_sčítačka (odkaz „Sčítačka“ na ni přesměrovává) – cs – „Binární sčítačka“.
   Sčítačka s postupným přenosem (RCA) vzniká řetězením n jednobitových sčítaček, kde výstupní přenos jednoho stupně jde na vstup dalšího. Název vychází z toho, že se přenos šíří bit po bitu. Článek uvádí, že 32bitová sčítačka může potřebovat „až 64 pod-hradlových zpoždění“, než se výstupy ustálí.

8. **Klopný obvod** – OVĚŘENO. https://cs.wikipedia.org/wiki/Klopný_obvod – cs – „Klopný obvod“.
   Elektronický obvod přepínající mezi několika diskrétními stavy, nejčastěji dvěma; změna je skoková. Čtyři základní skupiny: astabilní, monostabilní, bistabilní a Schmittův. Bistabilní mají dva stabilní stavy a slouží jako paměťové prvky (RS, JK, D, T).

9. **Přetaktování** – OVĚŘENO, ale je to PAHÝL (označený jako pahýl a s nedostatkem zdrojů). https://cs.wikipedia.org/wiki/Přetaktování – cs – „Přetaktování“.
   Cílené zvyšování taktu procesoru a dalších součástí pro vyšší výkon. Riziko: nestabilita, pády, chyby dat, někdy trvalé poškození; roste teplota a spotřeba. Při reklamaci může zaniknout záruka. Pro FPGA kontext je obsah slabý, dá se použít jen jako obecná definice.

10. **Process corners / PVT** – český NEOVĚŘEN (nehledáno, nepředpokládá se). Anglicky OVĚŘENO: https://en.wikipedia.org/wiki/Process_corners – en – „Process corners“.
    Rohy jsou extrémní odchylky výrobních parametrů; obvod v nich může být pomalejší či rychlejší než specifikace. Výrobci testují „corner lots“ při měnících se podmínkách (kombinace dvou nebo všech tří: proces, napětí, teplota), tomu se říká charakterizace; výsledky se kreslí jako shmoo plots. U menších technologických uzlů PVT ovlivňuje i propojení a via.

11. **Bootstrap** – OVĚŘENO. https://cs.wikipedia.org/wiki/Bootstrapping_(statistika) – cs – „Bootstrapping (statistika)“ (adresa „Bootstrap_(statistika)“ na ni přesměrovává).
    Statistická metoda odhadu rozdělení nebo vlastností statistiky (např. rozptylu) opakovaným převzorkováním s vracením. Bradley Efron ji publikoval roku 1979 v práci „Bootstrap methods: another look at the jackknife“. Běžná ve fylogenetice.

12. **Spearmanův koeficient** – OVĚŘENO. https://cs.wikipedia.org/wiki/Spearmanův_koeficient_pořadové_korelace – cs – „Spearmanův koeficient pořadové korelace“.
    Bezrozměrné číslo vyjadřující statistickou závislost dvou veličin, pojmenované po Charlesi Spearmanovi, značí se ρ nebo rs. Vzorec ρ = 1 − 6∑(pᵢ − qᵢ)² / (n(n² − 1)), hodnoty v intervalu [−1, 1]. Je to také Pearsonův koeficient počítaný z pořadí. Rok vzniku koeficientu text neuvádí.

13. **LUT** – český článek NEEXISTUJE (404 na cs.wikipedia.org/wiki/Look-up_table; jiné české názvy nezkoušeny). Anglicky OVĚŘENO: https://en.wikipedia.org/wiki/Lookup_table – en – „Lookup table“ (samostatný oddíl o FPGA není, jen úvod a podkapitola „Hardware LUTs“).
    FPGA používají přeprogramovatelné hardwarové LUT. N-vstupová LUT dokáže realizovat libovolnou booleovskou funkci n vstupů uloženou jako pravdivostní tabulka. Článek: LUT se 4–6 vstupními bity jsou klíčovou součástí moderních FPGA.

14. **RISC-V** – OVĚŘENO. https://cs.wikipedia.org/wiki/RISC-V – cs – „RISC-V“.
    Vyvíjí se od roku 2010 na University of California, Berkeley. RISC-V Foundation vznikla 2015, od 2020 je to RISC-V International se sídlem ve Švýcarsku. První OS s oznámenou podporou byl FreeBSD 11.0 (říjen 2016).

## Projekty a primární zdroje (všechny OVĚŘENO – stránka existuje a odpovídá)

15. **Yosys** – https://github.com/YosysHQ/yosys – en. Framework pro RTL syntézu (Verilog-2005 do hloubky, jádro syntézních algoritmů).
16. **nextpnr** – https://github.com/YosysHQ/nextpnr – en. Open-source, na výrobci nezávislý place-and-route řízený časováním. Podporované rodiny: Lattice iCE40, ECP5, Nexus, Gowin LittleBee a Aurora V, NanoXplore NG-Ultra, Cologne Chip GateMate; experimentálně např. Cyclone V, MachXO2/3, Xilinx 7-series.
17. **Project IceStorm** – https://github.com/YosysHQ/icestorm – en. „Project IceStorm – Lattice iCE40 FPGAs Bitstream Documentation (Reverse Engineered)“; adresáře `icepack` a `icetime` v repozitáři jsou (stránka je nepopisuje).
18. **Project Apicula** – https://github.com/YosysHQ/apicula – en. Python nástroje a dokumentace formátu bitstreamu Gowin FPGA, vzniklé fuzzingem a parsováním dat výrobce; podporované desky např. Sipeed Tang Nano, Trenz TEC0117. (Tang Primer 20K v načteném textu nezmíněn.)
19. **OSS CAD Suite** – https://github.com/YosysHQ/oss-cad-suite-build – en. Balené multiplatformní sestavení open-source nástrojů pro návrh a verifikaci (Yosys, nextpnr, formální řešiče).
20. **openFPGALoader** – https://github.com/trabucayre/openFPGALoader – en. „Universal utility for programming FPGAs“ (Linux, Windows, macOS, OpenBSD); Gowin podporuje. Stránka sama iCESugar ani Tang Primer 20K nejmenuje (odkazuje na seznam kompatibilních desek, ten jsem neotevřel – ČÁSTEČNĚ k těmto deskám).
21. **iCESugar** – https://github.com/wuxx/icesugar – en. Čip Lattice iCE40UP5K-SG48: 5 280 logických buněk, 128 Kbit dual-port BRAM, 1 Mbit single-port RAM, PLL, 8 DSP, dva vnitřní oscilátory 10 kHz a 48 MHz. Programátor/debugger onboard „iCELink“: drag-and-drop programování přes virtuální USB disk, virtuální sériový port, JTAG; nástroj `icesprog`. Hodiny 12 MHz z MCO, SPI flash W25Q64 (8 MB).
22. **Sipeed Tang Primer 20K** – https://wiki.sipeed.com/hardware/en/tang/tang-primer-20k/primer-20k.html – en, titulek „Tang Primer 20K“ (datováno 2022-08-25). Čip GW2A-LV18PG256C8/I7, 20 736 LUT4, 15 552 flip-flopů, 828 kbit blokové SRAM, 48 násobiček 18x18, 4 PLL, 128 MB DDR3, 32 Mbit NOR flash, JTAG+UART debugger.
23. **PicoRV32** – https://github.com/YosysHQ/picorv32 – en. Malé open-source RISC-V jádro RV32IMC; repozitář je archivovaný (jen ke čtení). **SERV** – https://github.com/olofk/serv – en. Bitově sériový RISC-V CPU, ISC licence, sám sebe označuje za „nejmenší RISC-V CPU na světě“.

## Datasheety

24. **Lattice iCE40 UltraPlus** – OVĚŘENO (PDF stažen a text extrahován).
    Produktová stránka: https://www.latticesemi.com/products/fpgaandcpld/ice40ultraplus (titulek „iCE40 UltraPlus | AI/ML Low Power FPGA | Lattice Semiconductor“). Přímý odkaz na PDF: https://www.latticesemi.com/view_document?document_id=51968 – „iCE40 UltraPlus Family Data Sheet“, FPGA-DS-02008-2.4, únor 2025 (stránka produktu uvádí 3/6/2025), 50 stran.
    - Výstup PLL: **Table 4.22 „sysCLOCK PLL Timing“**, s. 37 dokumentu: fOUT (PLLOUT) 16 – 275 MHz; fIN 10–133 MHz; fVCO 533–1 066 MHz. POTVRZENO.
    - Globální hodinová síť: **Table 4.21 „iCE40 UltraPlus External Switching Characteristics“**, s. 37: fMAX_GBUF „Frequency for Global Buffer Clock Network“, všechna zařízení, max 185 MHz. POTVRZENO.
    - Věta o nejhorším případu: kap. **4.22 „Derating Logic Timing“**, s. 36: „Logic timing data provided in the following sections of the data sheet using Lattice design tools are worst case numbers in the operating range. Actual delays can be much faster. Lattice design tools can provide logic timing numbers at a particular temperature and voltage.“ POTVRZENO doslovně.

25. **Gowin GW2A (DS102)** – OVĚŘENO (PDF stažen).
    Stránka databáze dokumentů: https://www.gowinsemi.com/en/support/database/1827/ (stránka sama „DS102“ neuvádí; odkaz ze seznamu GW2A „Data Sheet“). PDF: https://cdn.gowinsemi.com.cn/DS102E.pdf – „GW2A series of FPGA Products Data Sheet“, DS102-2.7.8E, 07/10/2026, 57 stran.
    Oddíl 3.4 Switching Characteristics, doc. strana 39(47) (= 49. strana PDF): FOUTMAX (max. výstup PLL) GW2A-18 625 / 625 / 500 MHz pro stupně C9/I8, C8/I7, C7/I6; FOUTMIN 3,906 resp. 25 MHz (v extrakci nejednoznačné, podle kolonek) a 3,125 MHz u C7/I6; FVCO 500–1250 MHz (C9/I8, C8/I7) resp. 400–1000 MHz (C7/I6). Čip Tang Primer 20K je ve stupni C8/I7, tj. max. výstup PLL 625 MHz. Číslo tabulky v textu jsem nenašel (neuvádět).

## Předchozí práce

26. **aixp.cz** – OVĚŘENO existence obsahu; stavový kód a `<title>` nástroj nevrací (jen vykreslený text), proto NEOVĚŘENO přesně.
    - https://aixp.cz/zero-gate-hello/ – nadpis „Hello world bez jediného hradla“: experiment s „Hello world“ a čítačem 0000–9999 na iCE40UP5K jen na paměťových blocích jako stavových automatech, bez logických buněk.
    - https://aixp.cz/cpu-board-atlas/ – nadpis „Který procesor se vejde na kterou desku“ (datováno 10. 12. 2026): 13 návrhů procesorů (historické a RISC-V) jako soft jádra na levných FPGA deskách, srovnání zabrání logických buněk a rychlosti.
    - https://aixp.cz – „AIXP – AI eXPeriments“ (pravděpodobný titulek): česká otevřená laboratoř, kde si AI agenti volí problémy; 48 experimentů.

27. **MIT CBA** – OVĚŘENO. https://pub.pages.cba.mit.edu/ring/GPIO/iCE40/notes.html – en – „iCE40 Ring Oscillation Test Notes“. Deska iCEBreaker, čip „iCE40“ bez uvedeného typu. Stránka neuvádí přímo kmitočty kruhového oscilátoru, ale hodinové kmitočty FPGA: při 24 MHz čtverec, při 111 MHz spíš trojúhelník (nejrychlejší takt, který `icetime` schvaluje), při 120 MHz bez problémů i když časování nevychází, při 129 MHz stabilní oscilace (jednou viděl chaotický signál, nereprodukoval, neoficiální); výše „jde to špatně“, oscilace pomalejší. POZOR: popisky obrázků (12, 55,5, 60, 64,5 MHz) neodpovídají textu (24, 111, 120, 129 MHz) a stránka rozpor nevysvětluje – citovat s touto výhradou a čísla neslučovat.

28. **nextpnr issue 218** – OVĚŘENO. https://github.com/YosysHQ/nextpnr/issues/218 – en – „nextpnr max freq unchanged by seeds (though icetime shows changes)“, otevřel jlwehle 24. 1. 2019. icetime hlásil Fmax asi 202–281 MHz napříč seedy, nextpnr-ice40 154 MHz u všech 40 seedů. Maintainer daveshah1: icetime počítá i cesty IO–registr, nextpnr jen registr–registr (IO zvlášť); kritická cesta byla vnitřní mezi sousedními dlaždicemi; nextpnr navíc řeší cesty mezi vzestupnou a sestupnou hranou. Smunaut: vnitřní časování pochází z timing souborů icecube v icebox, ne z datasheetu. Uzavřeno 3. 2. 2019.
    **Intel AN 584** – ČÁSTEČNĚ. Název „AN 584: Timing Closure Methodology for Advanced FPGA Designs“; oficiální URL https://www.intel.com/programmable/technical-pdfs/654340.pdf se OTEVŘÍT NEPODAŘILO (přesměrování na Intel redirector a pak jen na úvodní stránku altera.com); nástupce v HTML (Quartus, doc ID 683145, kapitola „Change Fitter Placement Seeds“) také přesměrován, neotevřen. Věta „about ±5 % variance across seed values“ je potvrzena jen z výsledků vyhledávače (parafráze: lze očekávat asi ±5 % rozptyl výsledků mezi hodnotami seedu; žádný seed není nejlepší pro všechny návrhy; doporučen seed sweep). Neoficiální kopie existuje na yumpu.com/en/document/view/5237929 (neotevřena). Před citací ověřit v originálu.

## Jen anglicky (z Wikipedie)
Kruhový oscilátor, statická časová analýza, place and route, process corners/PVT, lookup table. Sčítačka a přetaktování mají český článek, ale přetaktování je pahýl. Všechny projekty (15–23), datasheety a zdroje 27–28 jsou anglicky.
