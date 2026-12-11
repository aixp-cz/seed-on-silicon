#!/usr/bin/env bash
# prebuild.sh: predsestavi vsechny body mrizky 84..126 pro seedy; po seedech, uvnitr seedu 8 paralelne
cd "$(dirname "$0")/.."
export PATH="/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/bin:/d/servers/weby/aixp/_arena/claude/tools/oss-cad-suite/lib:$PATH"
# mapovani: pro kazdy bod mrizky jedno cele FMHZ (existujici .bin ma prednost)
declare -A ACH
for n in $(seq 83 127); do ACH[$n]=$(icepll -i 12 -o $n 2>&1 | awk '/achieved/{print $2}'); done
for S in ${SEEDS:-126 8 136 1 33 76 61 14 34 105 63 180 184 38}; do
  JOBS=()
  for g in $(seq 84 1.5 126); do
    pick=""
    for n in $(seq 83 127); do
      if [ "$(echo "${ACH[$n]} $g" | awk '{print ($1==$2)?1:0}')" = 1 ]; then
        [ -z "$pick" ] && pick=$n
        [ -s out/s${S}_f$n.bin ] && { pick=$n; break; }
      fi
    done
    [ -s out/s${S}_f$pick.bin ] || JOBS+=("$S $pick")
  done
  echo "seed $S: ${#JOBS[@]} k sestaveni"
  printf '%s\n' "${JOBS[@]}" | xargs -P 8 -L 1 bash -c '[ -n "$0" ] && bash build.sh "$0" "$1" >/dev/null 2>&1 || true'
done
echo HOTOVO
