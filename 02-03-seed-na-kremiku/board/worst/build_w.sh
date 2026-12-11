#!/usr/bin/env bash
# build_w.sh SEED FMHZ -> worst/out/s<SEED>_f<FMHZ>.bin (+.asc,.log); radek do worst/builds.csv
# kopie board/build.sh: vlastni vystupni a docasny adresar, zdroj top_w.v
set -e
SEED=${1:?seed}; F=${2:?fmhz}
CLKC=${CLKC:-52}
cd "$(dirname "$0")"
export PATH="/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin:/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/lib:$PATH"
mkdir -p out out/tmp_${1}_${2}
export TMP=$(cygpath -w $PWD/out/tmp_${1}_${2}) TEMP=$(cygpath -w $PWD/out/tmp_${1}_${2}) TMPDIR=$PWD/out/tmp_${1}_${2}
P=$(icepll -i 12 -o "$F" 2>&1)
DIVR=$(echo "$P" | awk '/^DIVR:/{print $2}'); DIVF=$(echo "$P" | awk '/^DIVF:/{print $2}')
DIVQ=$(echo "$P" | awk '/^DIVQ:/{print $2}'); FR=$(echo "$P" | awk '/^FILTER_RANGE:/{print $2}')
FA=$(echo "$P" | awk '/achieved/{print $2}')
B=out/s${SEED}_f${F}
J=out/top_s${SEED}_f${F}.json
yosys -q -l out/yosys_s${SEED}_f${F}.log -p "read_verilog -DPLL_DIVR=$DIVR -DPLL_DIVF=$DIVF -DPLL_DIVQ=$DIVQ -DPLL_FR=$FR top_w.v; synth_ice40 -top top -json $J" >/dev/null
cat > out/prepack_${SEED}_${F}.py <<PY
ctx.addClock("clkf", $CLKC)
ctx.addClock("clk", 12)
PY
nextpnr-ice40 --up5k --package sg48 --json $J --pcf ../top.pcf --asc $B.asc \
  --seed $SEED --pre-pack out/prepack_${SEED}_${F}.py --timing-allow-fail -l $B.log -q >/dev/null 2>&1
icepack $B.asc $B.bin
FMAX=$(grep -E "Max frequency for clock +'clkf'" $B.log | tail -1 | sed -E 's/.*: ([0-9.]+) MHz.*/\1/')
LC=$(grep -E 'ICESTORM_LC:' $B.log | tail -1 | sed -E 's/.*ICESTORM_LC: *([0-9]+).*/\1/')
[ -f builds.csv ] || echo "seed,f_set_mhz,f_achieved_mhz,fmax_clkf_mhz,lc,clk_constraint_mhz" > builds.csv
echo "$SEED,$F,$FA,$FMAX,$LC,$CLKC" >> builds.csv
rm -rf out/tmp_${1}_${2}
echo "$B.bin seed=$SEED f=$FA fmax=$FMAX lc=$LC"
