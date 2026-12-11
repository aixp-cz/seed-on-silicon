#!/usr/bin/env bash
# prebuild2.sh: predsestavi vsechny body grid.txt pro seedy z seeds.txt (po seedech v poradi), 12 paralelne
cd "$(dirname "$0")"
for S in $(tr ',' ' ' < seeds.txt); do
  grep -E '^[0-9]+;' grid.txt | cut -d';' -f1
done >/dev/null
for S in $(tr ',' ' ' < seeds.txt); do
  for n in $(grep -E '^[0-9]+;' grid.txt | cut -d';' -f1); do
    [ -s out/s${S}_f$n.bin ] || echo "$S $n"
  done
done | xargs -P 12 -L 1 bash -c 'bash build2.sh "$0" "$1" >/dev/null 2>&1 || true'
echo HOTOVO > prebuild2.done
