# Použité návrhy

Všechny zdroje jsou v `lottery/src/` (mělké git klony, `--depth 1`). Syntéza: `yosys` z OSS CAD Suite (0.71+220), `synth_ice40 -top top`, výstup `lottery/syn/<návrh>.json`.

| id | zdroj | commit | licence | top modul / konfigurace |
|---|---|---|---|---|
| `pico_default` | https://github.com/YosysHQ/picorv32 , `picorv32.v` | ef203c2b0a3fb793280f5114941416c425c5b461 | ISC (hlavička souboru) | `picorv32` s výchozími parametry (bez parametrů v instanci) |
| `acc64` | vlastní, `src/top_acc64.v` (pár řádků) | – | volné (vlastní) | 64bitový akumulátor `acc <= acc + b`, `b` je registr naplněný z 64bitového posuvného registru |
| `serv_ram` | https://github.com/olofk/serv , `rtl/*.v`, `servile/*.v`, `servant/{servant,servant_mux,servant_ram,servant_timer,servant_gpio}.v` | f200eb2ed7b69ac1c6b8eddd47654522aeee5ce8 | ISC (`LICENSE`) | `servant` (SERV + Wishbone + RAM 8 KiB + timer + GPIO), `memfile=blinky.hex` (z `serv/sw/blinky.hex`), `memsize=8192`, `width=1`, WITH_CSR=1, bez MDU |
| `pico_big` | stejný picorv32.v jako výše | ef203c2b0a3fb793280f5114941416c425c5b461 | ISC | `picorv32 #(.ENABLE_MUL(1), .ENABLE_DIV(1), .BARREL_SHIFTER(1), .COMPRESSED_ISA(1))` |

Poznámky ke konfiguracím (změřeno při ladění):
- `pico_big` s `ENABLE_IRQ(1)` (a QREGS) zvedl syntézu na ~5 650 LUT (regfile přestal jít do BRAM a skončil v klopných obvodech), tj. nevešlo by se do UP5K (5 280 LC). Proto bez IRQ: 3 773 LC = 71 % UP5K.
- Pro `serv_ram` je v `src/` navíc kopie `zephyr_hello.hex`: yosys při elaboraci `servant_ram` otevírá i výchozí `memfile` modulu `servant`, i když ho instance přepisuje na `blinky.hex`. Obsah paměti v návrhu je `blinky.hex`.
- Pro `pico_default` a `pico_big` je syntéza `synth_ice40 -noflatten`, následně `flatten; opt_clean -purge`. S běžným `synth_ice40` (flatten hned na začátku) yosys 0.71 u výchozího picorv32 v obalu odstranil celé jádro (výsledek: 0 buněk). Příčinu jsem nedohledal (domněnka: konstantní propagace přes hranici jádra, nepotvrzeno). Bez flatten se jádro syntetizuje normálně (1 707 LUT, 4 BRAM).

## Jednotný obal (`src/common.v` + `src/top_*.v`)

Modul `top(clk, din, dout)`, tři vývody (pin 35 clk, pin 4 din, pin 6 dout, soubor `src/<návrh>.pcf`):
- **Vstupy**: `lot_shift` – posuvný registr naplňovaný jediným pinem `din`; jeho bity pohánějí všechny vstupy jádra (`mem_rdata`, `irq`, `pcpi_rd`, `resetn`, `mem_ready`, `pcpi_wr`, `pcpi_ready` u PicoRV32; `wb_rst` u SERV; `b` u akumulátoru). Zbylé vstupy jsou konstanty (`pcpi_wait=0`).
- **Výstupy**: `lot_xor_tree` – všechny výstupy jádra se spojí do jednoho vektoru, ten se po 8 bitech XORuje do registrů (1. stupeň) a ty se XORují do výstupního registru `dout` (2. stupeň). Díky tomu syntéza jádro neodstraní a výstup je registrovaný.
- Hodinová síť: jediná (`clk`), takže „hlavní“ síť je vždy ta.
- Tím je výsledek měřen na jádře *včetně* obalu: posuvný registr (100 bitů) a XOR strom (~276 bitů u PicoRV32) přidávají k LC počtu jádra ~150–400 LC. Obal tedy mírně mění Fmax proti samostatnému jádru.

## Syntéza (ice40, yosys): LC a BRAM

LC je hodnota `ICESTORM_LC` z nextpnr po packu (včetně obalu). BRAM = `SB_RAM40_4K`.

| návrh | LC (nextpnr) | % UP5K | BRAM (SB_RAM40_4K) | LUT4 (yosys) |
|---|---|---|---|---|
| acc64 | 158 | 3 % | 0 | 91 (+63 SB_CARRY) |
| serv_ram | 730 | 14 % | 17 | 517 |
| pico_default | 2 002 | 38 % | 4 | 1 707 |
| pico_big | 3 773 | 71 % | 4 | 3 306 |

(Podrobný výpis: `syn/*.stat`, `syn/*.ylog`.)
