#!/bin/bash
# baut sprites.js (Rig + Kopf-Koerper-Test + Export). Aufruf: bash build.sh
set -e; cd "$(dirname "$0")"
{ echo 'import { drawMochi, DogOpts } from "../../lib/dog_dev"; import { Pen } from "../../lib/toon";'
  cat ../../lib/continuity.ts
  echo '(window as any).CONT_check = CONT_check;'
  echo 'import "./export_f22full";'; } > _entry.ts
~/tools/node_modules/.bin/esbuild _entry.ts --bundle --format=iife --outfile=sprites.js --log-level=warning
echo built sprites.js
