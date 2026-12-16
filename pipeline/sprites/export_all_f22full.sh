#!/bin/bash
# Sprites + Normal/AO-Maps + meta.json fuer eine Szenen-Datei. Aufruf: bash export_all.sh <spec.json> <outDir>
set -e; cd "$(dirname "$0")"; SPEC=$1; OUT=$2
bash build_f22full.sh >/dev/null; rm -rf "$OUT"; mkdir -p "$OUT"
for w in 0 1 2 3; do node run.cjs "$SPEC" "$OUT" $w 4 > "$OUT/log_w$w.txt" 2>&1 & done; wait
grep -h "done w" "$OUT"/log_w*.txt; grep -h "CONT_FAIL \|ERR" "$OUT"/log_w*.txt | head -3 || true
python3 - "$OUT" <<'PY'
import json,glob,sys,os
d=sys.argv[1]; M=[json.loads(l) for f in glob.glob(os.path.join(d,'meta_w*.jsonl')) for l in open(f)]
M.sort(key=lambda m:m['f']); json.dump(M,open(os.path.join(d,'meta.json'),'w')); print('meta',len(M))
for f in glob.glob(os.path.join(d,'meta_w*.jsonl')): os.remove(f)
PY
python3 maps.py "$OUT" $(python3 -c "import json;print(json.load(open('$SPEC'))['sprite_size_px'])")
