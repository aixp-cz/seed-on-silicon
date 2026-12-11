#!/usr/bin/env bash
# build2.sh SEED FMHZ -> out/s<SEED>_f<FMHZ>.{bin,asc,log}; radek do builds.csv (dvoukolova varianta, -DTWOROUND)
# Env: CLKC (omezeni clkf), OUTD (vystupni adresar, vychozi out), CSV (vychozi builds.csv)
set -e
SEED=${1:?seed}; F=${2:?fmhz}
CLKC=${CLKC:-34}
cd "$(dirname "$0")"
OUTD=${OUTD:-out}; CSV=${CSV:-builds.csv}
export PATH="/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin:/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/lib:$PATH"
W=$OUTD/tmp_${SEED}_${F}
mkdir -p $OUTD $W
export TMP=$(cygpath -w $PWD/$W) TEMP=$(cygpath -w $PWD/$W) TMPDIR=$PWD/$W
P=$(icepll -i 12 -o "$F" 2>&1)
DIVR=$(echo "$P" | awk '/^DIVR:/{print $2}'); DIVF=$(echo "$P" | awk '/^DIVF:/{print $2}')
DIVQ=$(echo "$P" | awk '/^DIVQ:/{print $2}'); FR=$(echo "$P" | awk '/^FILTER_RANGE:/{print $2}')
FA=$(echo "$P" | awk '/achieved/{print $2}')
B=$OUTD/s${SEED}_f${F}
J=$W/top.json   # vlastni JSON pro kazdou dvojici seed+kmitocet
yosys -q -l $W/yosys.log -p "read_verilog -DTWOROUND -DPLL_DIVR=$DIVR -DPLL_DIVF=$DIVF -DPLL_DIVQ=$DIVQ -DPLL_FR=$FR ../top.v; synth_ice40 -top top -json $J" >/dev/null
cat > $W/prepack.py <<PY
ctx.addClock("clkf", $CLKC)
ctx.addClock("clk", 12)
PY
nextpnr-ice40 --up5k --package sg48 --json $J --pcf ../top.pcf --asc $B.asc \
  --seed $SEED --pre-pack $W/prepack.py --timing-allow-fail -l $B.log -q >/dev/null 2>&1
icepack $B.asc $B.bin
FMAX=$(grep -E "Max frequency for clock +'clkf'" $B.log | tail -1 | sed -E 's/.*: ([0-9.]+) MHz.*/\1/')
LC=$(grep -E 'ICESTORM_LC:' $B.log | tail -1 | sed -E 's/.*ICESTORM_LC: *([0-9]+).*/\1/')
rm -rf $W
until mkdir $CSV.lock 2>/dev/null; do sleep 0.1; done
[ -f $CSV ] || echo "seed,f_set_mhz,f_achieved_mhz,fmax_clkf_mhz,lc,clk_constraint_mhz" > $CSV
echo "$SEED,$F,$FA,$FMAX,$LC,$CLKC" >> $CSV
rmdir $CSV.lock
echo "$B.bin seed=$SEED f=$FA fmax=$FMAX lc=$LC"
