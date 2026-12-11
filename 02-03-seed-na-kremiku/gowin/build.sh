#!/bin/bash
# pouziti: ./build.sh <top.v> <jmeno> [seed] [freqMHz] [-D... pro yosys]
set -e
export PATH="/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin:/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/lib:$PATH"
cd "$(dirname "$0")"; mkdir -p out
SRC=$1; N=$2; SEED=${3:-1}; F=${4:-27}; shift 4 || true; DEFS="$*"
yosys -q -l out/$N.ys.log -p "read_verilog $DEFS $SRC; synth_gowin -top top -json out/$N.json"
nextpnr-himbaechel --device GW2A-LV18PG256C8/I7 --vopt family=GW2A-18 --vopt cst=dock.cst --json out/$N.json --write out/$N.pnr.json --seed $SEED --freq $F -l out/$N.pnr.log -q
gowin_pack -d GW2A-18 -o out/$N.fs out/$N.pnr.json
grep -E "Max frequency" out/$N.pnr.log | tail -4
