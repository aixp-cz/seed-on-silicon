#!/usr/bin/env bash
# build.sh SEED [extra nextpnr args] -> out/s<SEED>.{json,asc,bin,sdf,log}
set -e; S=${1:?seed}; shift
cd "$(dirname "$0")"
export PATH="/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin:/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/lib:$PATH"
[ -f out/ring.json ] || yosys -q -l out/yosys.log -p "read_verilog ring.v; synth_ice40 -top top -json out/ring.json" >/dev/null
nextpnr-ice40 --up5k --package sg48 --json out/ring.json --pcf ring.pcf --asc out/s$S.asc --sdf out/s$S.sdf \
  --seed $S --freq 12 --no-promote-globals --timing-allow-fail -l out/s$S.log -q "$@" >/dev/null 2>&1 || { echo FAIL; tail -5 out/s$S.log; exit 1; }
icepack out/s$S.asc out/s$S.bin
echo out/s$S.bin
