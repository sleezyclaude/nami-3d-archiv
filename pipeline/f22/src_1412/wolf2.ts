import { drawMochi, ANCH } from "../../mnt/project-files/studio/lib/dog_dev";
import { Pen } from "../../mnt/project-files/studio/lib/toon";
const PAL: any = { fur: "#7f8696", furSh: "#5e6474", furDeep: "#434857", cream: "#dfe3ea", creamSh: "#b7bcc8", earIn: "#9b98a6",
  nose: "#1d1a22", blush: "#dfe3ea", iris: "#d99a22", irisLt: "#ffd25a", tongue: "#d9707c", mouth: "#3a1820" };
const GLOW: any = { ...PAL, iris: "#00ff00", irisLt: "#00ff00" };
const out: Record<string, string> = {}; const meta: any = {};
const INK = "#261724";
const ruff = (g: CanvasRenderingContext2D, cx: number, cy: number, r: number) => {
  // Wangen-/Halsfell: zackige Mähne seitlich hinter dem Kopf (wolfiger Umriss), HINTER der Figur
  for (const sgn of [-1, 1]) { g.beginPath(); g.moveTo(cx + sgn * r * 0.35, cy - r * 0.55);
    const pts = [[0.95, -0.35], [0.8, -0.2], [1.12, 0.02], [0.86, 0.12], [1.05, 0.36], [0.72, 0.4], [0.78, 0.66], [0.4, 0.6]];
    for (const [x, y] of pts) g.lineTo(cx + sgn * r * x, cy + r * y);
    g.closePath(); g.fillStyle = "#6a7080"; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke(); }
};
const bushTail = (g: CanvasRenderingContext2D, W: number, H: number, k: number) => {
  // buschige Wolfsrute, haengt rechts am Hinterlauf herab, Spitze liegt vorn auf dem Boden; deckt die Shiba-Ringelrute ab
  const X = (u: number) => W / 2 + u * k, Y = (v: number) => H - (975 - v) * k;
  const outer: number[][] = [[165, 600], [235, 610], [262, 650], [300, 668], [298, 720], [330, 750], [312, 800], [338, 840], [305, 880], [320, 925], [270, 950], [262, 978], [200, 972], [160, 985], [110, 972], [70, 978]];
  const inner: number[][] = [[95, 948], [150, 935], [205, 915], [220, 860], [205, 780], [180, 700]];
  const path = () => { g.beginPath(); g.moveTo(X(outer[0][0]), Y(outer[0][1]));
  for (let i = 1; i < outer.length; i++) { const [x0, y0] = outer[i - 1], [x1, y1] = outer[i]; g.quadraticCurveTo(X((x0 + x1) / 2 + 10), Y((y0 + y1) / 2 + 4), X(x1), Y(y1)); }
  for (const [x, y] of inner) g.lineTo(X(x), Y(y)); g.closePath(); }; path();
  const gr = g.createLinearGradient(X(180), 0, X(330), 0); gr.addColorStop(0, "#565b6a"); gr.addColorStop(1, "#7a8090");
  g.fillStyle = gr; g.fill();
  g.save(); g.clip(); g.beginPath(); g.ellipse(X(90), Y(965), 75 * k, 45 * k, 0, 0, 7); g.fillStyle = "#353945"; g.fill();
  g.beginPath(); g.ellipse(X(230), Y(940), 60 * k, 70 * k, 0, 0, 7); g.fillStyle = "rgba(223,227,234,0.55)"; g.fill(); g.restore();
  path(); g.lineWidth = 9 * k / 0.9; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke();
  g.lineWidth = 5 * k / 0.9; g.lineCap = "round"; g.strokeStyle = "rgba(38,23,36,0.45)";
  for (const [x0, y0, x1, y1] of [[285, 740, 262, 760], [300, 830, 275, 848], [285, 905, 262, 918]]) { g.beginPath(); g.moveTo(X(x0), Y(y0)); g.lineTo(X(x1), Y(y1)); g.stroke(); }
};
const mk = (name: string, o: any, opt: { glow?: boolean; ruffOn?: boolean; W?: number; H?: number; k?: number } = {}) => {
  const W = opt.W ?? 900, H = opt.H ?? 1000, k = opt.k ?? 0.9;
  const c = document.createElement("canvas"); c.width = W; c.height = H; const g = c.getContext("2d")!;
  g.save(); g.translate(W / 2, H); g.scale(k, k); g.translate(-500, -975);
  // erst Probe-Zeichnung fuer Anker
  const t = document.createElement("canvas"); t.width = W; t.height = H; const tg = t.getContext("2d")!; tg.setTransform(g.getTransform());
  drawMochi(new Pen(tg), { ...o, pal: PAL, plain: true });
  const A = { ...ANCH } as any;
  g.setTransform(1, 0, 0, 1, 0, 0);
  if (opt.ruffOn && !opt.glow) { ruff(g, A.face[0], A.face[1] + 10 * k, 250 * k); }
  g.restore(); g.save(); g.translate(W / 2, H); g.scale(k, k); g.translate(-500, -975);
  drawMochi(new Pen(g), { ...o, pal: opt.glow ? GLOW : PAL, plain: true }); g.restore();
  if (!opt.glow) bushTail(g, W, H, k);
  if (opt.glow) { const d = g.getImageData(0, 0, W, H); for (let i = 0; i < d.data.length; i += 4) { const r = d.data[i], gg = d.data[i + 1], b = d.data[i + 2], a = d.data[i + 3];
      const on = a > 0 && gg > 150 && r < 120 && b < 120; d.data[i] = d.data[i + 1] = d.data[i + 2] = on ? 255 : 0; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); }
  out[name] = c.toDataURL(); meta[name] = { nose: A.nose, face: A.face, head: A.head, W, H };
};
const base = { pose: "sit", tail: 0, tailDrop: 1, look: 0, headY: -0.25, blink: 0, ear: 0.45, expr: "content" };
const V: any = { wolf_guard_sit: { eyeExpr: "sneaky" }, wolf_guard_sit_alert: { eyeExpr: "sniff", ear: 0.6, headY: -0.4 }, wolf_guard_sit_look: { eyeExpr: "sniff", look: 0.6, yaw: 0.25, ear: 0.6 }, wolf_guard_sit_blink: { eyeExpr: "sneaky", blink: 1 } };
for (const n in V) { mk(n, { ...base, ...V[n] }, { ruffOn: true }); if (!n.endsWith("blink")) mk(n + "_glow", { ...base, ...V[n] }, { glow: true }); }
(window as any).OUT = out; (window as any).META = meta;
