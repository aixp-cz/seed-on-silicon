# Tang Primer 20K + dok (GW2A-LV18PG256C8/I7) – poznámky (2026-12-11)

## Stav
- Nahrání do SRAM: FUNGUJE. `openFPGALoader -b tangprimer20k -m X.fs` (bez -f, flash se nedotýká), 2,6 s.
- UART: FUNGUJE na **COM16**, 115200 8N1 (ověřeno: řádky HELLO z FPGA dorazily).
- PLL rPLL: FUNGUJE, změřeno 102,6 / 199,8 / 226,8 / 253,8 / 265,5 / 270 / 275,4 / 280,8 / 302,4 / 405 / 499,5 / 540 / 567 / 594 MHz,
  měřič sedí na kHz (±8 kHz = kvantum měřiče), L=1 všude.
- Měřený obvod (port board/top.v -> top_gw.v): FUNGUJE, kontrola umí selhat.

## Piny (zdroj: sipeed/TangPrimer-20K-example, UART/UART_HELLO/src/uart_Hello.cst, Part GW2A-LV18PG256C8/I7)
- clk 27 MHz = H11, uart_tx (FPGA->PC) = M11, uart_rx = T13. Viz dock.cst.
- LED: nepoužito (nemám ověřený pin z dokumentace pro dok). DIP přepínač zjevně v pořádku – FPGA po nahrání běží.

## PLL (gowin_pll z Apiculy je v balíku: `gowin_pll -d "GW2A-LV18PG256C8/I7" -i 27 -o 300`)
- CLKOUT = 27/(IDIV_SEL+1)*(FBDIV_SEL+1), VCO = CLKOUT*ODIV_SEL; IDIV,FBDIV 0..63; ODIV 2,4,8,16,...
- Rozsahy (gowin_pll i DS102-2.7.x pro C8/I7): PFD 3–500, VCO 500–1250, CLKOUT 3,90625–625 MHz.
- Mřížka 100–500 MHz: 206 bodů, medián kroku 1,29 MHz, max mezera 9 MHz. Ve 250–285: 252,0 253,8 256,5 259,2 261,0 263,25 264,6 265,5 270,0 274,5 275,4 276,75 279,0 280,8 283,5.
- Max GCLK sítě v datasheetu: NENALEZENO/neověřeno.

## Měřený obvod, seed 1, --freq 100
- nextpnr Fmax clkf = 224,92 MHz; kritická cesta 4,45 ns (2,69 logika / 1,75 routing): fp.lf (LFSR) -> sčítačka v rnd() (ALU carry chain) -> MUX2_LUT5 -> fp.t (DFFE).
- 27MHz doména Fmax 104 MHz (při --freq 100).
- Deska (raw/m*.txt): 199,8 E=0; 226,8 E=0; 253,8 E=0; 265,5 E=0; 270,0 E=0; 275,4 E=0; **280,8 E=1–5 S=1**; 302,4/405/499,5/540 E=32768 (saturace) S=1;
  567 E=48–112 (klesá!); **594 E=0 S=0 = falešný negativ** (rozpadá se i řídicí logika čítače chyb).
  => práh seedu 1 v (275,4; 280,8] MHz = 1,22–1,25 × Fmax. Nad ~550 MHz je E nemonotónní – půlení držet pod ~520 MHz.
- TWOROUND (two*.txt): Fmax 145,65 MHz; deska 172,8 E=0, 199,8 E=144–202. Práh v (172,8; 199,8].
- Seed 2 (stejný návrh): Fmax 195,66 MHz; deska (raw/s2m*.txt) 226,8/253,8/270,0/280,8 E=0; 302,4 E≈21000; 324 E=32768.
  => práh seedu 2 v (280,8; 302,4] – VYŠŠÍ než seed 1, ač hlášená Fmax NIŽŠÍ (jen 2 seedy, hrubé intervaly).
- Pozor: raw/s2m227-*.txt obsahuje na začátku zbytek řádků z předchozí konfigurace (275,4); opraveno v load_read.ps1
  (po nahrání 400 ms čekání + zahození bufferu). Při vyhodnocení stejně brát jen poslední řádky.

## Pevné omezení nezávislé na PLL
- `--freq 100` platí pro všechny hodiny bez vlastního omezení; nextpnr nepropaguje kmitočet z rPLL (log: "clkf ... PASS at 100.00 MHz" i pro 594 MHz PLL).
- Důkaz: seed 1, m200 vs m594 – 0 z 2035 buněk má jiný NEXTPNR_BEL v out/*.pnr.json; Fmax clkf 224,92 u všech 11 sestavení; .fs se liší jen v 25–27 bajtech (konfig PLL).

## Příkazy
- Sestavení: `bash gowin/build.sh top_gw.v <jmeno> <seed> 100 -DIDIV=i -DFBDIV=f -DODIV=o [-DTWOROUND]` (~12–19 s, jdou paralelně)
- Nahrání+čtení: `powershell -File gowin\load_read.ps1 -Fs gowin\out\<jmeno>.fs -Sec 3` (2,6 s nahrání, celkem ~6 s + Sec)
