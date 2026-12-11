#!/usr/bin/env bash
# nejvys 3 soubezne behy
cd "$(dirname "$0")"
for S in 1 8; do for F in 48 54 60 66 72 78 84 90 96 102 108 114; do echo "$S $F"; done; done | xargs -P 3 -n 2 bash build_w.sh > build_all.log 2>&1
echo HOTOVO >> build_all.log
