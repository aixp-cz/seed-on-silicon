# Rohy min/typ/max pro kritickou cestu clkf (sčítačka), seedy 1, 8, 136, 180, 126
Metoda: cesta z `icetime -T <síť>` nad out/s<SEED>_f96.asc (poslední LC sčítače, in3->lcout), kroky přiřazeny k timings_up5k.txt;
poslední spoj (do DFF) a setup z logu nextpnr; skript corner/corner.py, výstup corner/corner_out.txt, cesty corner/ice_path_s*.txt.
Kontrola rohu max (horší hrana): 49,97/54,44/51,02/47,09/47,09 MHz vs nextpnr 49,50/54,45/51,03/46,29/46,29 (seed 180 a 126 o 1,7 % jinak, seed 1 o 0,9 %).
Tabulka: v UP5K je poměr max:typ:min u KAŽDÉHO prvku stejný (1 : 0,649 : 0,374), tedy typ/max = 1,541 a min/max = 2,694 pro libovolnou cestu (hrana worst).
Podrobnosti (Fmax max/typ/min, typ/max, min/max, měření/typ, měření/min) viz corner_out.txt.
