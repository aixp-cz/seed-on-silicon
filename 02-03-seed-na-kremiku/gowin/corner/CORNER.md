# Z jakého rohu počítá nextpnr-himbaechel 0.11.1 (GW2A-18, C8/I7) Fmax

Sestavení: top_gw.v, seed 1, -DTWOROUND, PLL 4/18/8, --freq 100, --sdf --report --detailed-timing-report (out/c.pnr.log, out/c.sdf; rozbor an.py).
Fmax clkf = 145,65 MHz (shodně s NOTES.md).

## Odpověď (zjištěno)
Fmax a zpoždění v časové zprávě se počítají z rohu MAX. Součet kritické cesty clkf (37 spojů, 37 kroků logiky) z SDF:
min 5143 ps, "typ" 5988 ps, max 6866 ps; log hlásí 6,87 ns => 1000/6,866 = 145,645 MHz (log 145,65). Sedí jen max.
(Fmax z min = 194,4 MHz, z "typ" = 167,0 MHz.)

## Důkaz po krocích (log [ns] / SDF min:typ:max [ps])
| krok | počet | log | SDF |
|---|---|---|---|
| DFFE clk->Q | 1 | 0,23 | 201:216:231 |
| LUT4 I3->F (průchozí LUT před D) | 2 | 0,37 | 231:300:370 |
| ALU I0->COUT | 1 | 0,55 | 344:446:549 |
| ALU I1->COUT | 1 | 0,57 | 363:466:569 |
| ALU CIN->COUT (carry) | 29 | 0,04 (součet 1,16) | 20:27:35 (součet 580:783:1015) |
| ALU CIN->SUM | 2 | 0,47 | 231:350:469 |
| MUX2_LUT5 S0->O | 1 | 0,27 | 175:221:268 |
| setup (D vs CLK) | 1 | 0,04 | SETUPHOLD 35:35:35 (jedna hodnota) |
| spoje (INTERCONNECT) | 37 | 2,52 | 2521:2521:2521 (min=typ=max) |
Každá položka v logu = max z SDF (zaokrouhleno na 10 ps). Žádná nesedí s min ani "typ".

Součty cesty [ps]: clk->Q 201/216/231; logika 2386/3216/4079; spoje 2521 ve všech rozích; setup 35.
Celkem min 5143 / "typ" 5988 / max 6866.

## Poměry (vypočteno)
- Celá kritická cesta: max/typ = 1,147; typ/min = 1,164; max/min = 1,335. Spoje (37 % cesty) se s rohem nemění, proto je poměr nižší než u buněk.
- Jen buňky (clk->Q + logika + setup): max/typ = 1,253 (4345/3467).
- Podle typu (max/typ ; typ/min): LUT 1,233 ; 1,299. ALU I->COUT/SUM 1,231 ; 1,297. carry CIN->COUT 1,296 ; 1,35. ALU CIN->SUM 1,34 ; 1,515. MUX2_LUT5 S0->O 1,213 ; 1,263. DFF clk->Q 1,069 ; 1,075. setup: konstantní 35 ps.

## Důležitý vedlejší nález (zjištěno z dat SDF)
"Typ" v SDF není samostatná typická hodnota: je to střed min a max, zaokrouhlený dolů (344,549 -> 446; 231,469 -> 350; 201,231 -> 216; 20,35 -> 27; 175,268 -> 221). Takže jde o dvě hodnoty (min, max) na buňku a rozcházet se "typ vs. deska" nemá fyzikální oporu; reálné hradlo může být kdekoli mezi min a max. Spoje mají jedinou hodnotu.

## Domněnka uživatele
- "Fmax z rohu max": POTVRZENO (tabulka výše).
- "rezerva ~1,23x je max/typ": pro samotnou LUT/ALU platí (1,23), ale pro celou cestu je max/typ 1,147 (spoje jsou rohově neutrální) a "typ" je jen střed. Pozorovaných 1,22-1,25x u seedu 1 bez TWOROUND jsem tu nepřepočítával (jiné sestavení, 224,92 MHz).
  Pro TWOROUND: práh na desce v (172,8; 199,8] MHz = 1,19-1,37x Fmax(max); Fmax z min by byla 194,4 (1,335x) - leží v intervalu, ale interval je hrubý.

## Přepínače a zdroje (zjištěno)
- nextpnr-himbaechel --help: žádný přepínač rohu/rychlostního stupně; jediné --vopt: family, cst, ireg_in_iob, oreg_in_iob, ioreg_in_iob, disable_gp_clock_routing, sspi_as_gpio, i2c_as_gpio. Rychlostní stupeň je dán jménem zařízení (--device GW2A-LV18PG256C8/I7).
- SDF (--sdf) zapisuje min:typ:max; je to jediný způsob, jak vidět všechny role.
- Apicula (lib/python3.11/site-packages/apycula/tm_parser.py): časová data pocházejí z Gowin IDE souboru <zařízení>.tm, osm "timing classes" (třída podle rychlostního stupně, C8/I7 uvedeno v seznamu), každá cesta má 4 floaty. Co přesně 4 čísla znamenají (min/max rise/fall?), v balíku nenalezeno. Dokumentace o rohu v balíku není (README/doc neexistuje; grep na "corner" nenašel nic relevantního; doc/agent/timing.md zmiňovaný v komentáři v balíku není).
- Zdroj nextpnr (C++), kde se volí maxDelay, není v balíku (jen binárka) - volba "max" je odvozena z výsledků (součet sedí na 6866), ne ze zdroje.

## Neověřeno
- Zdrojový kód výběru rohu; význam 4 floatů v .tm; proč SDF "typ" = střed (odvozeno z 6 hodnot, ne ze zdroje).
- Jiný seed/návrh (jen seed 1 TWOROUND; chování je ale systémové - IOPATH tabulky jsou stejné pro všechny buňky téhož typu).
- Absolutní přesnost vůči skutečné desce (tato analýza porovnává jen model s logem).
