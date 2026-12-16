import { drawMochi, DogOpts } from "../../lib/dog_dev"; import { Pen } from "../../lib/toon";
// Nami Studio · HEAD-TO-BODY CONTINUITY CHECK per rendered frame (concatenable; needs drawMochi, Pen, DogOpts).
// Every time Nami is drawn, call CONT_check(o, t, label). It redraws her WITHOUT bandana/flower (plain) on a small
// transparent canvas, erodes the silhouette by ~1 % of her size (a hairline outline can't fake a connection) and
// counts connected pieces. More than one piece = detached head -> console "CONT_FAIL t label" + window.CONT_FAILS.
// Run a QA pass: render all frames (any S, e.g. 0.25) and grep the log for CONT_FAIL. Zero tolerance.
const CONT_FAILS: string[] = []; (window as any).CONT_FAILS = CONT_FAILS;
let CONT_CV: HTMLCanvasElement | null = null;
const CONT_check = (o: DogOpts, t: number, label = "nami") => {
  const N = 220; if (!CONT_CV) { CONT_CV = document.createElement("canvas"); CONT_CV.width = CONT_CV.height = N; }
  const g = CONT_CV.getContext("2d", { willReadFrequently: true } as any) as CanvasRenderingContext2D;
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, N, N);
  const k = (N * 0.8) / 1000; g.setTransform(k, 0, 0, k, N * 0.1, N * 0.1); drawMochi(new Pen(g), { ...o, plain: true } as DogOpts);
  const d = g.getImageData(0, 0, N, N).data, m = new Uint8Array(N * N);
  for (let i = 0; i < N * N; i++) m[i] = d[i * 4 + 3] > 128 ? 1 : 0;
  const e = new Uint8Array(N * N);   // erosion r = 2 px
  for (let y = 2; y < N - 2; y++) for (let x = 2; x < N - 2; x++) { let ok = 1; for (let dy = -2; dy <= 2 && ok; dy++) for (let dx = -2; dx <= 2; dx++) if (!m[(y + dy) * N + x + dx]) { ok = 0; break; } e[y * N + x] = ok; }
  const seen = new Uint8Array(N * N); let big = 0; const st: number[] = [];
  for (let i = 0; i < N * N; i++) {
    if (!e[i] || seen[i]) continue; let n = 0; st.push(i); seen[i] = 1;
    while (st.length) { const j = st.pop()!; n++; const x = j % N, y = (j / N) | 0;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const q = (y + dy) * N + x + dx; if (x + dx >= 0 && x + dx < N && y + dy >= 0 && y + dy < N && e[q] && !seen[q]) { seen[q] = 1; st.push(q); } } }
    if (n >= 25) big++;
  }
  if (big !== 1) { const s = `CONT_FAIL t=${t.toFixed(2)} ${label} pose=${o.pose} pieces=${big}`; CONT_FAILS.push(s); console.log(s); }
  return big === 1;
};
(window as any).CONT_check = CONT_check;
import "./export_f22full";
