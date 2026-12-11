#!/bin/bash
# pouziti: bash build.sh [jmeno] [extra nextpnr prepinace]
set -e
export PATH="/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin:/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/lib:$PATH"
cd "$(dirname "$0")"; N=${1:-ring}; shift || true
yosys -q -l out/$N.ys.log -p "read_verilog ring.v; synth_gowin -top top -json out/$N.json"
nextpnr-himbaechel --device GW2A-LV18PG256C8/I7 --vopt family=GW2A-18 --vopt cst=../dock.cst --json out/$N.json --write out/$N.pnr.json --seed ${SEED:-1} --freq 27 -l out/$N.pnr.log -q --sdf out/$N.sdf --report out/$N.rep.json --detailed-timing-report "$@"
gowin_pack -d GW2A-18 -o out/$N.fs out/$N.pnr.json
