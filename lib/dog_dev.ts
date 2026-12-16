// MOCHI: the channel mascot, a red-sesame Shiba Inu girl, drawn flat on a canvas in the cast style of toon.ts
// (plum ink, thick-thin outline, soft painted crescent), but cuter: big round eyes with ONE catchlight, cream "maro"
// eyebrow dots, a tiny blush, and her signature teal bandana with a white paw print.
// Design space 1000 x 1000 units, paws on y = 975, card centre x = 500. Side views face screen-right.
// Character sheet: /mnt/project-files/videos/MOCHI_CHARACTER.md (keep every value here in sync with it).
import { Pen, INK, mix } from "./toon";

type P2 = [number, number];
export const MOCHI = {
  fur: "#f59a45", furSh: "#d9773a", furDeep: "#b45d26",
  cream: "#fff4e2", creamSh: "#efd8bd",
  earIn: "#f6c3a6", nose: "#2a1a24", tongue: "#f27c86", mouth: "#5a1e28",
  teal: "#1fb0a0", tealSh: "#14857a", blush: "#ff7f9a", white: "#ffffff",
  pink: "#ff6fa5", pinkSh: "#e04d88", petal: "#ffd23f", iris: "#6e3418", irisLt: "#c4732f", pad: "#ff9fb4",
};
let C = MOCHI; let PLAIN = false; let GREY = 0; let PUP = 0; let TONGUE = 0, TSWAY = 0;
/** puppy: body shrinks around the paws, head grows (chin stays on the neck) */
const PK = () => 1 - 0.24 * PUP, HF = () => (1 + 0.16 * PUP);
const OL = 11; // base outline width (design units)

export type DogExpr = "happy" | "joy" | "innocent" | "sneaky" | "chew" | "guilty" | "dizzy" | "sick" | "sleep" | "shock" | "content" | "sniff"
  | "talk" | "blep" | "grin" | "smug" | "scream" | "wow" | "think" | "huh" | "bark";
export type DogPose = "sit" | "stand" | "walk" | "run" | "sneak" | "wobble" | "lie" | "lieSick" | "chewSlipper";
export type DogOpts = {
  pose: DogPose; expr?: DogExpr; phase?: number; blink?: number; look?: number; tilt?: number; tail?: number;
  ear?: number; chew?: number; wobble?: number; light?: number; prop?: "gum" | "slipper" | "drip" | null; side?: boolean;
  // v2 "lebendig" controls (all optional, 0 = rest):
  brow?: number;    // maro brows up (+1 surprised) / down (-1 grumpy); default comes from the expression
  browTilt?: number;// +1 worried (inner ends up), -1 cheeky/angry (inner ends down)
  lookY?: number;   // pupils up (-1) / down (+1)
  mouth?: number;   // 0..1 mouth opening for "talk" (lip sync)
  paw?: number;     // 0..1 raise her right front paw (presenter / wave)
  sq?: number;      // squash (+) / stretch (-) around the paws, ~ -0.15..0.15
  bounce?: number;  // -1..1 bend of the signature hair tuft (secondary motion)
  flap?: number;    // -1..1 bandana tip flutter
  fold?: number;    // 0..1 flick of the folded ear (0 = folded, 1 = briefly perked)
  wet?: number;
  dist?: number;   // side walk: distance travelled in design units (foot-locked gait)
  settle?: number; // 0 walking .. 1 all four paws planted (use at a stop)
  stride?: number; // walk: stride length multiplier (1 = old 230 units); longer stride = calmer cadence (Cinematic 13.12.)
  weight?: number; // walk: 0..1 weight shift (body bob + pitch, head counter-bob)
  rear?: number;   // 0..1 rear up on the hind legs (jumping up at a person)
  paddle?: number; // 0..1 front paws paddling while reared
  point?: number;  // 0..1 Folge 13: near front paw lifted and held (pointing / fixating)
  tongueOut?: number; // 0..1 Folge 15: tongue hangs a little out of the open (joy) mouth; tongueSway = -1..1
  tongueSway?: number;
  bow?: number;      // Folge 19: 0..1 front stretch / play bow (chest down, front legs flat forward, rear up)
  hstretch?: number; // Folge 19: 0..1 back stretch (hind legs pushed far back, chest up)
  // Studio Acting 2.0 (13.12.2026), all 0 = identical to the locked design:
  tailDrop?: number; // front sit: +1 tail tucked down behind the haunch (fear, sadness), -1 tail carried high (pride, joy)
  yaw?: number;      // front sit/stand: 3/4 turn in rad (-0.7..0.7), + = turns to the viewer's right. 0 = locked design (pixel identical)
  headY?: number;    // front sit: +1 head sinks into the shoulders (sad, scared), -1 head lifted / chin up (proud, alert)

  eyeExpr?: DogExpr; // eyes + brows from this expression, mouth from expr (lip sync with any look)     // 0..1 eyes filling with (happy) tears: glossy pool + glints, never a running tear
  /** other dogs: palette override, no flower/bandana/tuft/folded ear */
  pal?: Partial<typeof MOCHI>; plain?: boolean;
  /** Folge 12: puppy proportions (0 adult .. 1 small body, big head, short ears) and grey muzzle (0..1) */
  pup?: number; grey?: number;
};

// ---------- anchors: named points recorded in DEVICE pixels while drawing (scene maps them back) ----------
export const ANCH: Record<string, P2> = {};
const mark = (p: Pen, name: string, x: number, y: number) => {
  const [px, py] = p.P(x, y); const m = p.g.getTransform();
  ANCH[name] = [m.a * px + m.c * py + m.e, m.b * px + m.d * py + m.f];
};
const sstep = (a: number, b: number, x: number) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
// ---------- geometry helpers ----------
const rad = (d: number) => (d * Math.PI) / 180;
/** closed Catmull-Rom spline through control points -> smooth polyline */
export const spline = (cp: P2[], closed = true, n = 16): P2[] => {
  const out: P2[] = [], N = cp.length, m = closed ? N : N - 1;
  const at = (i: number) => (closed ? cp[(i + N) % N] : cp[Math.max(0, Math.min(N - 1, i))]);
  for (let i = 0; i < m; i++) {
    const p0 = at(i - 1), p1 = at(i), p2 = at(i + 1), p3 = at(i + 2);
    for (let k = 0; k < n; k++) {
      const t = k / n, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map((j) => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)) as P2);
    }
  }
  if (!closed) out.push(cp[N - 1]);
  return out;
};
const ell = (cx: number, cy: number, rx: number, ry: number, rot = 0, n = 72): P2[] => {
  const r = rad(rot), o: P2[] = [];
  for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, x = rx * Math.cos(a), y = ry * Math.sin(a); o.push([cx + x * Math.cos(r) - y * Math.sin(r), cy + x * Math.sin(r) + y * Math.cos(r)]); }
  return o;
};
const tr = (pts: P2[], dx: number, dy: number): P2[] => pts.map(([x, y]) => [x + dx, y + dy]);
const rotP = (pts: P2[], a: number, cx: number, cy: number): P2[] => pts.map(([x, y]) => [cx + (x - cx) * Math.cos(a) - (y - cy) * Math.sin(a), cy + (x - cx) * Math.sin(a) + (y - cy) * Math.cos(a)]);
const mirX = (pts: P2[], cx = 500): P2[] => pts.map(([x, y]) => [2 * cx - x, y]);

/** filled + shaded + inked part. light = canvas angle the light comes FROM */
const part = (p: Pen, pts: P2[], base: string, sh: string, light: number, R: number, ol = OL) => {
  p.shadedFill(pts, base, sh, light, R, 0.5, 1.0, 1.35);
  if (ol) p.poly(pts, null, ol);
};
const flat = (p: Pen, pts: P2[], col: string, ol = 0) => p.poly(pts, col, ol);
/** clip a fill to a shape (cream mask inside the head, socks inside legs) */
const inside = (p: Pen, clipPts: P2[], fn: () => void) => p.clip(clipPts, fn);
/** grey muzzle (Folge 12): soft frost over the muzzle and above the eyes, plus a few silver hair ticks */
const frost = (p: Pen, cx: number, cy: number, s: number, side: boolean) => {
  if (GREY <= 0.01) return;
  const g = p.g, k = GREY;
  const blob = (x: number, y: number, rx: number, ry: number, a: number) => {
    const [px, py] = p.P(x, y); const gr = g.createRadialGradient(px, py, 0, px, py, rx);
    gr.addColorStop(0, `rgba(242,238,234,${a})`); gr.addColorStop(0.62, `rgba(236,231,226,${a * 0.75})`); gr.addColorStop(1, "rgba(236,231,226,0)");
    g.save(); g.translate(px, py); g.scale(1, ry / rx); g.translate(-px, -py); g.fillStyle = gr; g.beginPath(); g.arc(px, py, rx, 0, 7); g.fill(); g.restore();
  };
  if (!side) {
    blob(cx, cy + 66 * s, 200 * s * (0.6 + 0.4 * k), 132 * s, 1.0 * k);
    for (const sd of [-1, 1]) blob(cx + sd * 82 * s, cy - 62 * s, 52 * s, 30 * s, 0.75 * k);
    blob(cx, cy - 20 * s, 40 * s, 60 * s, 0.6 * k);
    const ticks: [number, number][] = [[-150, 20], [-130, 70], [-170, 60], [150, 20], [130, 70], [170, 60], [-110, -40], [110, -40]];
    for (const [dx, dy] of ticks) p.stroke([[cx + dx * s, cy + dy * s], [cx + (dx + Math.sign(dx) * 14) * s, cy + (dy + 16) * s]], 4 * s, `rgba(255,255,255,${0.8 * k})`);
  } else {
    blob(cx + 120 * s, cy + 40 * s, 120 * s * (0.6 + 0.4 * k), 90 * s, 0.9 * k);
    blob(cx + 50 * s, cy - 62 * s, 46 * s, 26 * s, 0.7 * k);
  }
};

// ---------- face ----------
type Face = { cx: number; cy: number; s: number; side: boolean };
const SHUT: DogExpr[] = ["happy", "joy", "sleep", "content", "chew", "scream", "grin"];
const eyes = (p: Pen, F: Face, expr: DogExpr, blink: number, look: number, lookY = 0, wet = 0) => {
  const { cx, cy, s } = F, ex = 82 * s, ey = cy - 2 * s, r = 40 * s;
  const xs = F.side ? [cx + 50 * s] : [cx - ex, cx + ex];
  if (expr === "think") lookY = Math.min(lookY, -0.8), look = look || 0.6;
  for (const [i, x0] of xs.entries()) {
    const x = x0, sd = F.side ? 1 : i ? 1 : -1;
    const shut = blink >= 1 || SHUT.includes(expr);
    if (expr === "dizzy") {
      const sp: P2[] = [];
      for (let t = 0; t < 28; t++) sp.push([x + Math.cos(t * 0.62 + i * 3) * t * 1.1 * s, ey + Math.sin(t * 0.62 + i * 3) * t * 1.1 * s]);
      p.stroke(sp, 6.5 * s, INK);
      continue;
    }
    if (shut) {
      if (expr === "sleep") p.arc(x, ey - 4 * s, 24 * s, 12 * s, 20, 160, 8 * s, INK);
      else if (expr === "chew" || expr === "scream") { const k = expr === "scream" ? 1.15 : 1; p.stroke([[x - 22 * s * sd * k, ey - 16 * s * k], [x + 16 * s * sd * k, ey], [x - 22 * s * sd * k, ey + 16 * s * k]], 9 * s); }
      else { p.arc(x, ey + 12 * s, 25 * s, 21 * s, 200, 340, 9 * s, INK); if (!F.side || sd > 0) p.stroke([[x + sd * 24 * s, ey + 2 * s], [x + sd * 36 * s, ey - 8 * s]], 6 * s); }
      continue;
    }
    if (expr === "shock") {
      p.ell(x, ey, 32 * s, 35 * s, C.white, 6 * s);
      p.dot(x + look * 4 * s, ey + 2 * s + lookY * 4 * s, 10 * s, INK);
      continue;
    }
    const big = expr === "innocent" || expr === "wow" ? 1.15 : expr === "huh" ? (i ? 0.9 : 1.08) : 1;
    const R = r * big, RY = R * 1.12;
    const shape = ell(x, ey, R, RY);
    // eye white ring + dark sclera-less toon eye: ink base, honey iris, deep pupil
    p.poly(shape, INK, 0);
    const ix = x + look * 7 * s, iy = ey + lookY * 7 * s;
    p.clip(shape, () => {
      p.ell(ix, iy + 4 * s, R * 0.8, RY * 0.8, C.iris, 0);
      p.ell(ix, iy + RY * 0.42, R * 0.62, RY * 0.36, C.irisLt, 0);
      p.ell(ix, iy + 2 * s, R * 0.42, RY * 0.44, INK, 0);
    });
    if (expr === "wow") { // sparkle star catchlights
      const star = (sx: number, sy: number, k: number) => { const pts: P2[] = []; for (let q = 0; q < 8; q++) { const a2 = (q * Math.PI) / 4, rr = q % 2 ? k * 0.32 : k; pts.push([sx + Math.cos(a2) * rr, sy + Math.sin(a2) * rr]); } p.poly(pts, C.white, 0); };
      star(x - 12 * s, ey - 12 * s, 20 * s); star(x + 13 * s, ey + 14 * s, 9 * s);
    } else {
      if (wet > 0) { // episode 05: eyes WELL UP (no running tear): a clear water layer rising from the lower lid, glossy waterline
        p.clip(shape, () => {
          const g = p.g; g.save();
          const top = ey + RY * (0.62 - 0.5 * wet), bot = ey + RY * 1.1;
          const gr = g.createLinearGradient(0, top, 0, bot);
          gr.addColorStop(0, "rgba(170,225,255,0)"); gr.addColorStop(0.25, `rgba(170,225,255,${0.32 * wet})`); gr.addColorStop(1, `rgba(220,245,255,${0.72 * wet})`);
          g.fillStyle = gr; g.fillRect(x - R * 1.3, top, R * 2.6, bot - top); g.restore();
          // the waterline: a bright curved highlight across the lower iris, plus a softer echo below it
          p.arc(x, top - RY * 0.35, R * 0.86, RY * 0.5, 22, 158, 5 * s * wet, "#ffffff");
          const g2 = p.g; g2.save(); g2.globalAlpha = 0.45 * wet;
          p.arc(x, top - RY * 0.2, R * 0.7, RY * 0.5, 40, 140, 3 * s, "#ffffff"); g2.restore();
        });
        // glisten: small sparkles riding on the water
        p.dot(x + 16 * s * big, ey + RY * (0.72 - 0.3 * wet), 4.5 * s * big * wet, C.white);
        p.dot(x - 6 * s * big, ey + RY * (0.82 - 0.3 * wet), 3 * s * big * wet, C.white);
        p.dot(x + 6 * s * big, ey - 24 * s * big, 5 * s * big * wet, C.white);
      }
      const gl = 1 + 0.35 * wet;
      p.dot(x - 13 * s * big + look * 3 * s, ey - 14 * s * big + lookY * 3 * s, 13 * s * big * gl, C.white);
      p.dot(x + 13 * s * big + look * 2 * s, ey + 13 * s * big, 6 * s * big, C.white);
      p.dot(x - 20 * s * big, ey + 6 * s * big, 3 * s * big, C.white);
    }
    // lids
    const lid = Math.max(blink, expr === "sick" ? 0.55 : expr === "sneaky" || expr === "smug" ? 0.45 : expr === "guilty" ? 0.3 : 0);
    if (lid > 0) {
      const top = ey - RY * 1.05, cut = top + lid * 2.1 * RY;
      const tilt = expr === "sneaky" || expr === "smug" ? -sd * 8 * s : expr === "sick" || expr === "guilty" ? -sd * 9 * s : 0;
      p.clip(ell(x, ey, R + 1, RY + 1), () => {
        p.poly([[x - 50 * s, top - 30 * s], [x + 50 * s, top - 30 * s], [x + 50 * s, cut - tilt], [x - 50 * s, cut + tilt]], C.fur, 0);
      });
      p.stroke([[x - (R + 4 * s), cut + tilt * 1.1], [x + (R + 4 * s), cut - tilt * 1.1]], 7 * s);
    }
    if (wet > 0.02 && lid < 0.6) { // brimming tear film on the lower rim: glossy pale-blue crescent hugging the eye, thin white shine on top
      const g = p.g; g.save(); g.globalAlpha = Math.min(1, wet * 1.4);
      p.arc(x, ey + 2 * s, R + 4 * s, RY + 5 * s, 28, 152, (4 + 6 * wet) * s, "#bde9ff");
      p.arc(x, ey + 1 * s, R + 2 * s, RY + 3 * s, 55, 125, 2.6 * s * wet, "#ffffff");
      g.restore();
    }
    // girly lash flicks at the outer upper corner
    if (lid < 0.9) {
      const ly = ey - RY * 0.55 + lid * RY;
      p.stroke([[x + sd * R * 0.82, ly], [x + sd * (R + 14 * s), ly - 12 * s]], 6 * s);
      p.stroke([[x + sd * R * 0.95, ly + 16 * s], [x + sd * (R + 15 * s), ly + 10 * s]], 5 * s);
    }
  }
};

/** maro eyebrows: the main acting tool. Cream ovals with a soft rim, they lift, drop and tilt. */
const BROW: Partial<Record<DogExpr, [number, number]>> = {
  shock: [1, 0.2], wow: [1, 0], innocent: [0.5, 0.6], guilty: [0.3, 1], sick: [0.1, 1], sneaky: [-0.5, -1], smug: [-0.2, -0.8],
  think: [0.6, 0.5], huh: [0.6, 0], scream: [0.8, 0.9], joy: [0.3, 0], grin: [0.1, -0.4], dizzy: [0.4, 0.6], talk: [0.2, 0],
};
const brows = (p: Pen, F: Face, expr: DogExpr, o: DogOpts) => {
  const { cx, cy, s } = F, d = BROW[expr] ?? [0, 0];
  const up = o.brow ?? d[0], tl = o.browTilt ?? d[1];
  const xs: [number, number][] = F.side ? [[cx + 56 * s, 1]] : [[cx - 76 * s, -1], [cx + 76 * s, 1]];
  for (const [x, sd] of xs) {
    // "huh": one brow way up, one down
    const uu = expr === "huh" && o.brow === undefined ? (sd > 0 ? 1.2 : -0.4) : up;
    const y = cy - 74 * s - uu * 18 * s;
    const rot = sd * (-8 + tl * 22);
    p.ell(x, y, 23 * s, 13 * s, C.cream, 0, 0, 360, F.side ? -10 + tl * 18 : rot);
    p.ell(x, y, 23 * s, 13 * s, null, 3.5 * s, 0, 360, F.side ? -10 + tl * 18 : rot);
  }
};

const muzzle = (p: Pen, F: Face, expr0: DogExpr, chew: number, open = 0.6) => {
  const { cx, cy, s } = F;
  let expr = expr0;
  if (F.side) { // profile: map the new mouths onto the profile set
    if (expr === "talk") expr = open > 0.12 ? "joy" : "happy";
    else if (expr === "grin") expr = "joy";
    else if (expr === "scream" || expr === "wow" || expr === "huh") expr = "shock";
    else if (expr === "smug" || expr === "think") expr = "content";
  }
  const mx = F.side ? cx + 140 * s : cx, my = cy + (F.side ? 40 : 52) * s;
  // nose
  const nose = F.side ? spline([[mx + 22 * s, my - 22 * s], [mx + 40 * s, my - 18 * s], [mx + 38 * s, my - 2 * s], [mx + 18 * s, my - 4 * s]])
    : spline([[mx - 24 * s, my - 18 * s], [mx + 24 * s, my - 18 * s], [mx + 14 * s, my + 2 * s], [mx, my + 8 * s], [mx - 14 * s, my + 2 * s]]);
  p.poly(nose, C.nose, 0);
  if (!F.side) p.ell(mx - 8 * s, my - 11 * s, 7 * s, 4 * s, "#6b5560", 0);
  const nx = F.side ? mx + 26 * s : mx, ny = my + (F.side ? -2 : 8) * s, w = 6 * s;
  if (!F.side && expr === "bark") { expr = "talk"; open = Math.max(open, 0.75); }
  if (F.side && expr === "bark") {
    // profile bark: jaw drops open from the mouth corner, tongue inside, one small fang
    const m = Math.max(0.2, Math.min(1, open));
    const o: P2[] = spline([[nx + 8 * s, ny + 6 * s], [nx - 36 * s, ny + 12 * s], [nx - 80 * s, ny + 24 * s], [nx - 44 * s, ny + (30 + 44 * m) * s], [nx - 2 * s, ny + (22 + 76 * m) * s]]);
    p.poly(o, C.mouth, 0);
    p.clip(o, () => p.ell(nx - 30 * s, ny + (30 + 70 * m) * s, 34 * s, 22 * s, C.tongue, 0));
    p.poly([[nx - 6 * s, ny + 8 * s], [nx - 20 * s, ny + 9 * s], [nx - 13 * s, ny + 26 * s]], C.white, 0);
    p.poly(o, null, w);
    return;
  }
  if (F.side && expr0 === "talk") {
    // Projekt B 14.12.: Profil-Lippensync. Kiefer oeffnet vom Mundwinkel, Hoehe folgt open (wie bark, kleiner, ohne Zahn)
    const m = Math.max(0, Math.min(1, open));
    if (m < 0.1) { p.stroke(spline([[nx - 2 * s, ny + 16 * s], [nx - 30 * s, ny + 22 * s], [nx - 58 * s, ny + 18 * s]], false, 6), w); return; }
    const o: P2[] = spline([[nx + 4 * s, ny + 10 * s], [nx - 30 * s, ny + 16 * s], [nx - 64 * s, ny + 20 * s], [nx - 40 * s, ny + (24 + 38 * m) * s], [nx - 4 * s, ny + (18 + 58 * m) * s]]);
    p.poly(o, C.mouth, 0);
    p.clip(o, () => p.ell(nx - 26 * s, ny + (26 + 54 * m) * s, 28 * s, 18 * s, C.tongue, 0));
    p.poly(o, null, w);
    return;
  }
  if (!F.side && expr === "talk" && open < 0.1) expr = "content";
  if (!F.side && (expr === "talk" || expr === "grin" || expr === "scream")) {
    const m = expr === "grin" ? 0.75 : expr === "scream" ? 1.6 : Math.max(0.15, Math.min(1, open));
    const hw = (expr === "grin" ? 36 : expr === "scream" ? 30 : 22 + 8 * m) * s, h = (10 + 40 * m) * s;
    const o: P2[] = expr === "grin"
      ? spline([[nx - hw, ny + 6 * s], [nx, ny + 14 * s], [nx + hw, ny + 6 * s], [nx + hw * 0.6, ny + h * 0.9], [nx, ny + h + 10 * s], [nx - hw * 0.6, ny + h * 0.9]])
      : spline([[nx - hw, ny + 12 * s], [nx, ny + 14 * s], [nx + hw, ny + 12 * s], [nx + hw * 0.8, ny + 12 * s + h * 0.7], [nx, ny + 14 * s + h], [nx - hw * 0.8, ny + 12 * s + h * 0.7]]);
    p.poly(o, C.mouth, 0);
    p.clip(o, () => p.ell(nx, ny + 18 * s + h, hw * 0.75, 6 * s + h * 0.42, C.tongue, 0));
    if (expr === "grin") p.poly([[nx - 22 * s, ny + 10 * s], [nx - 12 * s, ny + 11 * s], [nx - 17 * s, ny + 22 * s]], C.white, 0); // cheeky fang
    p.poly(o, null, w);
    p.stroke([[nx, ny], [nx, ny + 12 * s]], w);
    return;
  }
  if (!F.side && expr === "wow") { p.stroke([[nx, ny], [nx, ny + 10 * s]], w); p.ell(nx, ny + 28 * s, 13 * s, 16 * s, C.mouth, w); return; }
  if (!F.side && expr === "huh") { p.stroke([[nx, ny], [nx, ny + 10 * s]], w); p.ell(nx + 8 * s, ny + 26 * s, 10 * s, 8 * s, C.mouth, w * 0.9, 0, 360, -15); return; }
  if (!F.side && expr === "think") {
    p.stroke([[nx, ny], [nx, ny + 10 * s]], w);
    p.stroke(spline([[nx - 4 * s, ny + 22 * s], [nx + 10 * s, ny + 18 * s], [nx + 26 * s, ny + 22 * s]], false, 6), w * 0.9);
    return;
  }
  if (!F.side && expr === "smug") {
    p.stroke([[nx, ny], [nx, ny + 10 * s]], w);
    p.stroke(spline([[nx - 26 * s, ny + 12 * s], [nx - 12 * s, ny + 20 * s], [nx, ny + 12 * s]], false, 6), w);
    p.stroke(spline([[nx, ny + 12 * s], [nx + 18 * s, ny + 16 * s], [nx + 36 * s, ny + 2 * s]], false, 6), w);
    p.stroke([[nx + 34 * s, ny - 4 * s], [nx + 42 * s, ny + 6 * s]], w * 0.7);
    return;
  }
  if (expr === "joy" || expr === "happy") {
    // open smile with tongue
    const o: P2[] = F.side ? spline([[nx - 4 * s, ny + 16 * s], [nx - 10 * s, ny + 40 * s], [nx - 40 * s, ny + 44 * s], [nx - 62 * s, ny + 22 * s]])
      : spline([[nx - 30 * s, ny + 10 * s], [nx + 30 * s, ny + 10 * s], [nx + 20 * s, ny + 40 * s], [nx, ny + 48 * s], [nx - 20 * s, ny + 40 * s]]);
    p.poly(o, C.mouth, 0);
    p.clip(o, () => p.ell(F.side ? nx - 30 * s : nx, ny + 46 * s, 20 * s, 16 * s, C.tongue, 0));
    p.poly(o, null, w);
    if (TONGUE > 0.02) {
      // a little tongue hanging out over the lower lip (soft, rounded, gentle sway)
      const k = TONGUE, tx = F.side ? nx - 28 * s : nx, ty = F.side ? ny + 38 * s : ny + 40 * s, sw = TSWAY * 6 * s;
      const tg = spline([[tx - 15 * s, ty], [tx + 15 * s, ty], [tx + 16 * s + sw, ty + (14 + 22 * k) * s], [tx + sw, ty + (22 + 26 * k) * s], [tx - 16 * s + sw, ty + (14 + 22 * k) * s]]);
      p.poly(tg, C.tongue, w * 0.8);
      p.stroke([[tx + sw * 0.3, ty + 6 * s], [tx + sw * 0.7, ty + (14 + 18 * k) * s]], 3 * s, mix(C.tongue, INK, 0.35));
    }
    if (!F.side) p.stroke([[nx, ny], [nx, ny + 10 * s]], w);
    return;
  }
  if (expr === "shock") { p.ell(F.side ? nx - 14 * s : nx, ny + 24 * s, 12 * s, 16 * s, C.mouth, w); return; }
  if (expr === "chew") {
    const c = Math.sin(chew * Math.PI * 2);
    p.stroke([[nx, ny], [nx, ny + 8 * s]], w);
    const q = 6 * c * s;
    p.stroke([[nx - 28 * s, ny + 12 * s - q], [nx - 12 * s, ny + 20 * s + q], [nx, ny + 12 * s], [nx + 12 * s, ny + 20 * s + q], [nx + 28 * s, ny + 12 * s - q]], w);
    return;
  }
  if (expr === "sick" || expr === "guilty" || expr === "dizzy") {
    p.stroke([[nx, ny], [nx, ny + 10 * s]], w);
    const wv: P2[] = [];
    for (let i = 0; i <= 10; i++) wv.push([nx - 24 * s + i * 4.8 * s, ny + 22 * s + 4 * s * Math.sin(i * 1.4)]);
    p.stroke(wv, w * 0.9);
    if (expr === "dizzy") p.ell(nx + 14 * s, ny + 34 * s, 8 * s, 11 * s, C.tongue, 4 * s);
    return;
  }
  // classic shiba "w" smile
  if (F.side) {
    p.stroke([[nx, ny + 2 * s], [nx - 10 * s, ny + 16 * s], [nx - 30 * s, ny + 14 * s]], w);
    if (expr === "blep") p.poly(spline([[nx - 12 * s, ny + 12 * s], [nx + 2 * s, ny + 12 * s], [nx + 4 * s, ny + 30 * s], [nx - 8 * s, ny + 34 * s], [nx - 14 * s, ny + 24 * s]]), C.tongue, w * 0.8);
    return;
  }
  p.stroke([[nx, ny], [nx, ny + 10 * s]], w);
  p.stroke(spline([[nx - 30 * s, ny + 6 * s], [nx - 15 * s, ny + 20 * s], [nx, ny + 10 * s]], false, 6), w);
  p.stroke(spline([[nx, ny + 10 * s], [nx + 15 * s, ny + 20 * s], [nx + 30 * s, ny + 6 * s]], false, 6), w);
  if (expr === "blep") {
    const tg = spline([[nx - 13 * s, ny + 14 * s], [nx + 13 * s, ny + 14 * s], [nx + 14 * s, ny + 34 * s], [nx, ny + 42 * s], [nx - 14 * s, ny + 34 * s]]);
    p.poly(tg, C.tongue, w * 0.8);
    p.stroke([[nx, ny + 20 * s], [nx, ny + 32 * s]], 3 * s, mix(C.tongue, INK, 0.35));
  }
  if (expr === "sniff") for (const sd of [-1, 1]) p.arc(nx + sd * 52 * s, ny - 20 * s, 10 * s, 10 * s, sd > 0 ? -60 : 120, sd > 0 ? 60 : 240, 4 * s);
};


/** Nami's signature: a pink flower clip on her ear */
const flower = (p: Pen, x: number, y: number, s: number, rot = 0) => {
  for (let k = 0; k < 5; k++) {
    const a = rot + (k / 5) * Math.PI * 2;
    p.ell(x + Math.cos(a) * 20 * s, y + Math.sin(a) * 20 * s, 17 * s, 14 * s, C.pink, 5 * s, 0, 360, (a * 180) / Math.PI);
  }
  p.ell(x, y, 12 * s, 12 * s, C.petal, 4 * s);
  p.dot(x - 6 * s, y - 6 * s, 4 * s, C.white);
};

/** Nami's signature hair tuft: one fat flame-curl of fur standing on her crown, cream-tipped.
 *  bend -1..1 swings it (secondary motion: lags behind head moves, springs back). Drawn BEHIND the head. */
const tuft = (p: Pen, bx: number, by: number, s: number, bend: number, light: number) => {
  const a = rad(-6 + bend * 22);
  const R = (pts: P2[]) => rotP(pts.map(([x, y]) => [bx + x * s, by + y * s] as P2), a, bx, by);
  // three short, pointed licks of fur (a small cowlick, not a curl: the old curl read as a second tail)
  const licks: P2[][] = [
    [[-40, 30], [-46, -10], [-30, -46], [-22, -10], [-10, 30]],
    [[-16, 30], [-14, -30], [4, -70], [14, -28], [22, 30]],
    [[14, 30], [24, -6], [44, -40], [42, -4], [40, 30]],
  ];
  for (const L of licks) { const g = R(spline(L, true, 8)); part(p, g, C.fur, C.furSh, light, 36 * s, OL * 0.9); }
};

// ---------- head (front) ----------
/** big round shiba head, centre (cx, cy), scale s (1 = 300 units wide cheeks to cheeks ~ 360) */
const headFront = (p: Pen, cx: number, cy: number, s: number, o: DogOpts, light: number) => {
  const expr = o.expr ?? "happy", ear = o.ear ?? 0, F: Face = { cx, cy, s, side: false };
  // signature hair tuft ("Tolle") behind the crown: a curl that springs with every move
  // (hair tufts removed 30.11.2026: Maurice does not want hair on her head)
  // ears (behind the head outline): her left ear (viewer's left) stands, the right one has a folded tip
  for (const sd of [-1, 1]) {
    const back = Math.max(-0.4, Math.min(1, ear)) * 0.35; // ears back = flatten outward (guilty / sick); Folge 15: never flatter than -0.4 so they stay visible
    const folded = sd > 0 && !PLAIN ? 1 - (o.fold ?? 0) : 0;
    const base0: P2 = [cx + sd * 70 * s, cy - 110 * s], base1: P2 = [cx + sd * 172 * s, cy - 58 * s];
    const tip: P2 = [cx + sd * (156 + 80 * back - 22 * PUP) * s, cy - (238 - 100 * back - 40 * folded - 46 * PUP) * s];
    const e = spline([base0, [tip[0] - sd * 20 * s, tip[1] + 10 * s], tip, [tip[0] + sd * 8 * s, tip[1] + 22 * s], base1, [cx + sd * 120 * s, cy - 70 * s]]);
    part(p, e, C.fur, C.furSh, light, 120 * s);
    const ei = spline([[cx + sd * 95 * s, cy - 105 * s], [tip[0] - sd * 6 * s, tip[1] + 30 * s], [cx + sd * 150 * s, cy - 72 * s]]);
    flat(p, ei, C.earIn);
    if (folded > 0.05) {
      // the flopped-over tip, hanging forward and outward
      const k = folded;
      const fl = spline([[tip[0] - sd * 38 * s, tip[1] + 14 * s], [tip[0] - sd * 6 * s, tip[1] - 8 * s], [tip[0] + sd * 30 * s, tip[1] + 12 * s],
        [tip[0] + sd * (18 + 12 * k) * s, tip[1] + (40 + 44 * k) * s], [tip[0] - sd * 6 * s, tip[1] + (36 + 30 * k) * s], [tip[0] - sd * 22 * s, tip[1] + 30 * s]], true, 14);
      part(p, fl, C.fur, C.furDeep, light + Math.PI, 60 * s, OL * 0.9);
    } else p.stroke([[tip[0] - sd * 4 * s, tip[1] + 44 * s], [tip[0] - sd * 18 * s, tip[1] + 74 * s]], 4 * s, mix(C.earIn, INK, 0.25));
  }
  // head shape: wide fluffy cheeks
  const hp = spline([
    [cx, cy - 150 * s], [cx + 95 * s, cy - 138 * s], [cx + 165 * s, cy - 70 * s], [cx + 190 * s, cy + 10 * s],
    [cx + 205 * s, cy + 52 * s], [cx + 178 * s, cy + 70 * s], [cx + 150 * s, cy + 112 * s], [cx + 70 * s, cy + 140 * s],
    [cx, cy + 146 * s], [cx - 70 * s, cy + 140 * s], [cx - 150 * s, cy + 112 * s], [cx - 178 * s, cy + 70 * s],
    [cx - 205 * s, cy + 52 * s], [cx - 190 * s, cy + 10 * s], [cx - 165 * s, cy - 70 * s], [cx - 95 * s, cy - 138 * s],
  ], true, 14);
  p.shadedFill(hp, C.fur, C.furSh, light, 190 * s, 0.4, 1.0, 1.3);
  // urajiro cream mask: cheeks + muzzle, notch of orange down the nose bridge
  inside(p, hp, () => {
    const m = spline([
      [cx, cy - 12 * s], [cx + 26 * s, cy + 2 * s], [cx + 60 * s, cy + 10 * s], [cx + 130 * s, cy + 6 * s], [cx + 215 * s, cy + 30 * s],
      [cx + 200 * s, cy + 160 * s], [cx, cy + 170 * s], [cx - 200 * s, cy + 160 * s], [cx - 215 * s, cy + 30 * s],
      [cx - 130 * s, cy + 6 * s], [cx - 60 * s, cy + 10 * s], [cx - 26 * s, cy + 2 * s],
    ], true, 14);
    p.shadedFill(m, C.cream, C.creamSh, light, 200 * s, 0.4, 1.0, 1.4);
    // muzzle puff
    p.ell(cx, cy + 74 * s, 78 * s, 56 * s, C.cream, 0);
    p.arc(cx, cy + 74 * s, 78 * s, 56 * s, 20, 160, 3.5 * s, mix(C.creamSh, INK, 0.25));
    frost(p, cx, cy, s, false);
    // blush
    for (const sd of [-1, 1]) { p.ell(cx + sd * 128 * s, cy + 44 * s, 30 * s, 16 * s, mix(C.cream, C.blush, 0.75), 0); for (const k of [-1, 0, 1]) p.stroke([[cx + sd * 128 * s + k * 12 * s - 3 * s, cy + 40 * s], [cx + sd * 128 * s + k * 12 * s + 3 * s, cy + 48 * s]], 3 * s, mix(C.blush, INK, 0.2)); }
  });
  p.inkRing(hp, OL * 1.05, rad(70), 0.5);
  if (!PLAIN) flower(p, cx - 132 * s, cy - 122 * s, s * 1.45, 0.3);
  brows(p, F, o.eyeExpr ?? expr, o);
  eyes(p, F, o.eyeExpr ?? expr, o.blink ?? 0, o.look ?? 0, o.lookY ?? 0, o.wet ?? 0);
  { const yw0 = p.yw; if (yw0) p.yw = { ...yw0, z: 1.28 }; muzzle(p, F, expr, o.chew ?? 0, o.mouth ?? 0.6); p.yw = yw0; }
  mark(p, "nose", cx, cy + 40 * s); mark(p, "head", cx, cy - 150 * s); mark(p, "face", cx, cy); mark(p, "earL", cx - 150 * s, cy - 210 * s); mark(p, "earR", cx + 150 * s, cy - 190 * s);
  if (expr === "chew") { // bulging cheek with gum
    p.ell(cx + 112 * s, cy + 70 * s, 30 * s, 22 * s, mix(C.cream, C.creamSh, 0.25), 0);
    p.arc(cx + 112 * s, cy + 70 * s, 30 * s, 22 * s, -30, 120, 4.5 * s, mix(C.creamSh, INK, 0.35));
  }
  if (expr === "sick") { // cold sweat drop
    p.poly(spline([[cx + 178 * s, cy - 100 * s], [cx + 196 * s, cy - 62 * s], [cx + 178 * s, cy - 48 * s], [cx + 162 * s, cy - 62 * s]]), "#a9dcff", 4 * s);
  }
  return hp;
};

const bandana = (p: Pen, cx: number, top: number, s: number, light: number, flap = 0) => {
  const f = flap * 26 * s;
  const b = spline([[cx - 150 * s, top], [cx, top + 22 * s], [cx + 150 * s, top], [cx + 70 * s + f * 0.5, top + 80 * s], [cx + f, top + 140 * s - Math.abs(f) * 0.3], [cx - 70 * s + f * 0.5, top + 80 * s]], true, 14);
  part(p, b, C.teal, C.tealSh, light, 140 * s, OL * 0.9);
  // white paw print
  const px = cx + f * 0.45, py = top + 66 * s;
  p.ell(px, py + 8 * s, 15 * s, 12 * s, C.white, 0);
  for (const [dx, dy] of [[-17, -10], [-6, -20], [6, -20], [17, -10]] as P2[]) p.ell(px + dx * s, py + dy * s, 5.5 * s, 7 * s, C.white, 0);
  // knot hint
  p.stroke([[cx + 150 * s, top - 2 * s], [cx + 172 * s, top - 14 * s]], 14 * s, C.tealSh);
};

// ---------- front sit / stand ----------
/** run fn with a canvas rotation about (x, y) */
const turn = (p: Pen, a: number, x: number, y: number, fn: () => void) => {
  if (!a) { fn(); return; }
  const g = p.g; g.save(); g.translate(x, y); g.rotate(a); g.translate(-x, -y); fn(); g.restore();
};
const frontLeg = (p: Pen, x: number, light: number, raise: number, sd: number) => {
  const piv: P2 = [x, 742];
  turn(p, -sd * rad(150) * raise, piv[0], piv[1], () => {
    const leg = spline([[x - 36, 760], [x + 36, 760], [x + 38, 940], [x + 40, 968], [x, 976], [x - 40, 968], [x - 38, 940]]);
    part(p, leg, C.cream, C.creamSh, light, 60, OL * 0.9);
    if (raise > 0.35) { // show the toe beans to the viewer
      p.ell(x, 950, 20, 15, C.pad, 4);
      for (const dx of [-24, -8, 8, 24]) p.ell(x + dx, 926 - Math.abs(dx) * 0.25, 7, 8, C.pad, 3);
    } else { p.stroke([[x - 10, 958], [x - 10, 972]], 5); p.stroke([[x + 10, 958], [x + 10, 972]], 5); }
  });
};
/** her right front leg lifting toward the viewer: chunky fur arm, cream sock, and a round paw that turns its
 *  toe beans to the camera as it rises (redrawn 02.12.2026: the old one was a thin pale stick) */
const raisedPaw = (p: Pen, x: number, light: number, raise: number) => {
  const piv: P2 = [x, 742], a = -rad(140) * sstep(0, 1, raise), k = sstep(0.18, 0.62, raise);
  const bot = 968 - 58 * k;
  turn(p, a, piv[0], piv[1], () => {
    const leg = spline([[x - 40, 756], [x + 40, 756], [x + 42, 880], [x + 42, bot - 12], [x, bot + 6], [x - 42, bot - 12], [x - 42, 880]]);
    part(p, leg, C.cream, C.creamSh, light, 62, OL * 0.9);
    if (k < 0.5) { p.stroke([[x - 10, bot - 12], [x - 10, bot + 2]], 5); p.stroke([[x + 10, bot - 12], [x + 10, bot + 2]], 5); }
  });
  const ca = Math.cos(a), sa = Math.sin(a), ex = piv[0] + (0) * ca - (bot - 8 - piv[1]) * sa, ey = piv[1] + (0) * sa + (bot - 8 - piv[1]) * ca;
  if (k > 0.01) {
    // a real cartoon paw (03.12.2026, Maurice: "not a circle"): soft palm + four toe lobes as ONE silhouette
    // (ink pass of every lobe first, then the cream fills on top = clean union outline), tilted with the arm
    const g = p.g, s = 1.14 * k, tilt = a * 0.25;
    const lobes: [number, number, number, number][] = [[0, 14, 44, 38], [-36, -24, 19, 22], [-13, -43, 20, 23], [13, -43, 20, 23], [36, -24, 19, 22]];
    const at = (dx: number, dy: number): P2 => [ex + (dx * Math.cos(tilt) - dy * Math.sin(tilt)) * s, ey + (dx * Math.sin(tilt) + dy * Math.cos(tilt)) * s];
    const blob = (dx: number, dy: number, rx: number, ry: number, grow: number) => { const [cx2, cy2] = at(dx, dy); return ell(cx2, cy2, (rx + grow) * s, (ry + grow) * s, (tilt * 180) / Math.PI, 48); };
    for (const [dx, dy, rx, ry] of lobes) p.poly(blob(dx, dy, rx, ry, OL * 0.45 / Math.max(s, 0.3)), INK, 0);
    for (const [dx, dy, rx, ry] of lobes) p.poly(blob(dx, dy, rx, ry, 0), C.cream, 0);
    // fur shading toward the shadow side + the little gaps between the toes
    p.poly(blob(14, 22, 28, 22, 0), mix(C.cream, C.creamSh, 0.55), 0);
    // pads: heart-shaped main pad + four beans
    const mp = [[0, 4], [14, -2], [26, 10], [22, 28], [0, 34], [-22, 28], [-26, 10], [-14, -2]].map(([dx, dy]) => at(dx, dy + 6));
    p.poly(spline(mp as P2[]), C.pad, 3.5 * s);
    for (const [dx, dy, rx, ry] of lobes.slice(1)) { const [cx2, cy2] = at(dx, dy + 3); p.poly(ell(cx2, cy2, rx * 0.5 * s, ry * 0.55 * s, (tilt * 180) / Math.PI, 32), C.pad, 3 * s); }
    const gl = at(-8, 14); p.ell(gl[0], gl[1], 6 * s, 3.5 * s, "rgba(255,255,255,0.7)", 0);
    void g;
  }
  mark(p, "paw", ex, ey);
};
const sitFront = (p: Pen, o: DogOpts, light: number) => {
  const g0 = p.g, k0 = PK(); if (PUP > 0) { g0.save(); g0.translate(500, 975); g0.scale(k0, k0); g0.translate(-500, -975); }
  sitFront0(p, o, light);
  if (PUP > 0) g0.restore();
};
/** head sink / lift in design units for headY = +-1 (sink is deeper than lift) */
const hyK = () => 38;
const sitFront0 = (p: Pen, o: DogOpts, light: number) => {
  const yaw = Math.max(-0.7, Math.min(0.7, o.yaw ?? 0)), YB = yaw ? { a: yaw * 0.75, cx: 500, R: 230 } : null;
  p.yw = YB;
  sitFront1(p, o, light, yaw, YB);
  p.yw = null;
};
const sitFront1 = (p: Pen, o: DogOpts, light: number, yaw: number, YB: { a: number; cx: number; R: number } | null) => {
  const cx = 500, tail = o.tail ?? 0, two = Math.PI * 2, raise = Math.max(0, Math.min(1, o.paw ?? 0));
  // tail curl peeking at the right hip: wags as a whole from its root
  const td = Math.max(-1, Math.min(1, o.tailDrop ?? 0));
  LY(p, "far", () => turn(p, rad(16 * Math.sin(tail * two) + (td > 0 ? 62 * td : 18 * td)), 640, 770, () => {
    const tc: P2 = [712 - (td > 0 ? 40 * td : 0), 680 + (td > 0 ? 30 * td : 26 * td)];
    const t = ell(tc[0], tc[1], 96, 84, 10 * Math.sin(tail * two));
    part(p, t, C.fur, C.furSh, light, 90);
    p.ell(tc[0] - 6, tc[1] + 8, 48, 38, C.cream, 0);
    p.arc(tc[0] - 4, tc[1] + 4, 30, 22, 140, 420, 7, C.furSh);
  }));
  const hyN = Math.max(-1, Math.min(1, o.headY ?? 0)), tilt = rad(o.tilt ?? 0), hy = hyN * (hyN < 0 ? 24 : hyK());
  LY(p, "body", () => {
  // haunches
  for (const sd of [-1, 1]) {
    const h = ell(cx + sd * 146, 885, 92, 80, sd * 10);
    part(p, h, C.fur, C.furSh, light, 92);
    const pw = ell(cx + sd * 182, 948, 52, 28);
    part(p, pw, C.cream, C.creamSh, light, 50, OL * 0.9);
  }
  // NECK (head-to-body continuity, Maurice 13.12.): one fur piece BEHIND the body from inside the shoulders up into the head base,
  // its top follows the head (tilt + headY), its bottom stays in the body -> no gap is possible, the bandana is NOT the bridge.
  {
    const chin0 = 352 + 146 * 1.24 + hy, rot = (x: number, y: number): P2 => { const c = Math.cos(tilt), s2 = Math.sin(tilt), dx = x - cx, dy = y - 600; return [cx + dx * c - dy * s2, 600 + dx * s2 + dy * c]; };
    const tl = rot(cx - 84, chin0 - 60), tr = rot(cx + 84, chin0 - 60), sl: P2 = [cx - 100, 592], sr: P2 = [cx + 100, 592];
    p.poly([[cx - 92, 650], sl, tl, tr, sr, [cx + 92, 650]], C.fur, 0);
    p.stroke([sl, tl], OL); p.stroke([sr, tr], OL);
  }
  // body: a rounder, shorter pear (chibi proportions: head ~ body)
  const body = spline([[cx - 104, 580], [cx + 104, 580], [cx + 168, 720], [cx + 176, 872], [cx + 122, 962], [cx - 122, 962], [cx - 176, 872], [cx - 168, 720]]);
  part(p, body, C.fur, C.furSh, light, 180);
  inside(p, body, () => {
    const bib = spline([[cx - 98, 590], [cx + 98, 590], [cx + 96, 760], [cx + 62, 932], [cx, 972], [cx - 62, 932], [cx - 96, 760]]);
    p.shadedFill(bib, C.cream, C.creamSh, light, 140, 0.4);
    // fluffy chest fur ticks
    for (const [dx, dy] of [[-30, 700], [0, 716], [30, 700]] as P2[]) p.stroke([[cx + dx - 8, dy], [cx + dx, dy + 14], [cx + dx + 8, dy]], 4, C.creamSh);
  });
  p.poly(body, null, OL);
  // front legs (her right front paw = viewer's left? no: viewer's right, the presenter paw)
  frontLeg(p, cx - 58, light, 0, -1);
  mark(p, "pawL", cx - 58, 975); mark(p, "pawR0", cx + 58, 975);
  if (raise < 0.5) raisedPaw(p, cx + 58, light, raise);
  });
  // head + bandana tilt together around the neck
  LY(p, "near", () => { turn(p, tilt, cx, 600, () => {
    if (!PLAIN) bandana(p, cx, 520 + hy * 0.45, 0.95, light, o.flap ?? 0);
    mark(p, "collar", cx, 560 + hy * 0.45);
    const hs = 1.24 * HF() / PK(), chin = 352 + 146 * 1.24 + hy;
    if (yaw) p.yw = { a: yaw, cx, R: 215 * hs };
    headFront(p, cx, chin - 146 * hs, hs, o, light);
    p.yw = YB;
  });
  if (raise >= 0.5) raisedPaw(p, cx + 58, light, raise); // raised paw goes in front of the bandana
  });
  mark(p, "chest", cx, 720);
};

// ---------- side view (facing right) ----------
type Legs = { fx: number; bx: number; lift: [number, number, number, number]; swing: [number, number, number, number] };
const sideLeg = (p: Pen, hipX: number, hipY: number, footY: number, sw: number, lift: number, light: number, near: boolean, hind: boolean, name = "") => {
  const fx = hipX + sw, fy = footY - lift, w = hind ? 54 : 48;
  if (name) mark(p, name, fx, fy);
  // knee / wrist bends with the lift (front wrist folds forward, hind hock backward) so swinging legs never look like sticks
  const kx = (hipX + fx) / 2 + (hind ? -14 - 0.55 * lift : 8 + 0.55 * lift), ky = (hipY + fy) / 2 - 0.15 * lift;
  const col = near ? C.fur : mix(C.fur, C.furDeep, 0.45), sock = near ? C.cream : C.creamSh;
  const pts = spline([[hipX - w, hipY - 40], [hipX + w, hipY - 40], [kx + w * 0.8, ky], [fx + w * 0.62, fy - 34],
    [fx + w + 16, fy - 12], [fx + w + 6, fy + 2], [fx - w * 0.7, fy + 2], [fx - w * 0.72, fy - 30], [kx - w * 0.85, ky]]);
  p.shadedFill(pts, col, C.furSh, light, 60, 0.4);
  p.clip(pts, () => p.poly([[fx - 90, fy - 82], [fx + 90, fy - 92], [fx + 90, fy + 40], [fx - 90, fy + 40]], sock, 0));
  p.poly(pts, null, OL * 0.9);
  p.stroke([[fx + w * 0.35, fy - 14], [fx + w * 0.35, fy]], 4.5);
};

const sideDog = (p: Pen, o: DogOpts, light: number) => {
  const g0 = p.g, k0 = PK(); if (PUP > 0) { g0.save(); g0.translate(470, 975); g0.scale(k0, k0); g0.translate(-470, -975); }
  sideDog0(p, o, light);
  if (PUP > 0) g0.restore();
};
const sideDog0 = (p: Pen, o: DogOpts, light: number) => {
  const pose = o.pose, ph = o.phase ?? 0, two = Math.PI * 2;
  const lie = pose === "lie" || pose === "lieSick" || pose === "chewSlipper";
  const sneak = pose === "sneak", run = pose === "run";
  const wob = pose === "wobble" ? (o.wobble ?? 0) : 0;
  const ground = 975;
  const tail = o.tail ?? 0;
  // Folge 13 v2: in the gallop the spine stretches (extension) and gathers (feet under the body) once per stride
  const RUNX = pose === "run" && o.dist !== undefined ? Math.cos(two * ((o.dist ?? 0) / 640)) * (1 - Math.max(0, Math.min(1, o.settle ?? 0))) : 0;
  const bx0 = 330 - 30 * RUNX, bx1 = 590 + 30 * RUNX; // hip / shoulder x
  // ---- foot-locked gait (02.12.2026): a stance foot slides backwards at EXACTLY the travel speed, so it stays glued
  // to the floor; a swing foot lifts and eases forward. Phase = distance / stride, diagonal pairs (trot).
  const locked = (pose === "walk" || run || sneak) && o.dist !== undefined;
  const settle = locked ? Math.max(0, Math.min(1, o.settle ?? 0)) : 1;
  // Folge 13: "run" = gallop (long stride, short stance, high swing), "sneak" = short creeping steps, both foot-locked
  const LW = run ? 640 : sneak ? 170 : 230 * (o.stride ?? 1), BETA = run ? 0.34 : 0.62, A = (BETA * LW) / 2, HL = run ? 110 : sneak ? 24 : 44;
  const gait = (off: number): [number, number] => {
    const u = ((((o.dist ?? 0) / LW + off) % 1) + 1) % 1;
    if (u < BETA) return [A - (2 * A * u) / BETA, 0];
    const q = (u - BETA) / (1 - BETA), e = q * q * (3 - 2 * q);
    return [-A + 2 * A * e, HL * Math.sin(Math.PI * q) * (1 - settle)];
  };
  const dip = locked ? (1 + Math.cos(2 * two * ((o.dist ?? 0) / LW - 0.31))) / 2 : 0;
  const gu = (o.dist ?? 0) / LW;
  const runLift = run && locked ? (14 + 10 * Math.cos(two * gu)) * (1 - settle) + 46 * Math.pow(Math.max(0, Math.cos(two * gu)), 2) * (1 - settle) : 0;
  const bob = (pose === "walk" || sneak) && locked ? 0 : pose === "walk" ? 10 * Math.abs(Math.cos(ph * two)) : sneak ? 5 * Math.abs(Math.cos(ph * two)) : 0;
  const BOW = Math.max(0, Math.min(1, o.bow ?? 0)), HST = Math.max(0, Math.min(1, o.hstretch ?? 0));
  const bodyY0 = lie ? 860 : sneak ? 735 + (locked ? 4 * dip * (1 - settle) : 0) : 690 - bob - runLift + (locked && !run ? (-6 + (9 + 10 * (o.weight ?? 0)) * dip) * (1 - settle) : 0);
  const bodyY = bodyY0 - 40 * BOW + 46 * HST;
  const rear = Math.max(0, Math.min(1, o.rear ?? 0)), RA = -rad(50) * rear + rad(30) * BOW - rad(9) * HST + (run && locked ? rad(4) * Math.sin(two * (gu + 0.15)) * (1 - settle) : 0) + (locked && !run && !sneak ? rad(1.6) * (o.weight ?? 0) * Math.sin(two * 2 * (gu + 0.08)) * (1 - settle) : 0);
  const piv: P2 = [bx0 + 15, bodyY + 34];
  const R = (fn: () => void) => turn(p, RA, piv[0], piv[1], fn);
  const RL = (fn: () => void) => turn(p, -rad(50) * rear, piv[0], piv[1], fn);   // legs never pitch with the gallop (feet stay on the floor)
  // ---- tail: curled donut over the hips
  LY(p, "far", () => R(() => {
    if (!lie || pose !== "lieSick") {
      const tc: P2 = [bx0 - 10 + 8 * Math.sin(tail * two), bodyY - (lie ? 60 : 100)];
      const t = ell(tc[0], tc[1], 78, 70, 20 * Math.sin(tail * two));
      part(p, t, C.fur, C.furSh, light, 78);
      p.ell(tc[0] + 4, tc[1] + 6, 40, 30, C.cream, 0);
      p.arc(tc[0] + 2, tc[1] + 4, 24, 18, 160, 440, 7, C.furSh);
    } else {
      const t = spline([[bx0 - 20, bodyY + 10], [bx0 - 120, bodyY + 60], [bx0 - 190, bodyY + 90], [bx0 - 180, bodyY + 110], [bx0 - 100, bodyY + 90], [bx0 - 10, bodyY + 50]]);
      part(p, t, C.fur, C.furSh, light, 80);
    }
  }));
  const step = (k: number) => Math.sin((ph + k) * two);
  const lift = (k: number) => Math.max(0, Math.cos((ph + k) * two)) * (pose === "walk" ? 34 : sneak ? 20 : 0);
  const st = pose === "walk" ? 60 : sneak ? 44 : 0;
  const wl = (k: number) => (pose === "wobble" ? Math.sin(wob * two + k * 3) * 40 : 0);
  // Folge 13 v3: cartoon gallop. Extension (u=0): front legs reach forward, hind legs push back, all four feet in the air;
  // gathering (u=0.5): front legs back, hind legs forward under the belly. Feet lift only while swinging forward.
  const GU = (o.dist ?? 0) / LW, runOn = run && locked ? 1 - settle : 0;
  const FLY = runOn * 46 * Math.pow(Math.max(0, Math.cos(two * GU)), 2);
  const gallop = (off: number, hind: boolean): [number, number] => {
    const u = two * (GU + off), Ar = hind ? 130 : 150;
    return [Ar * Math.cos(u) + (hind ? -10 : 10), (HL * Math.max(0, -Math.sin(u)) + FLY)];
  };
  const leg = (off: number, wk: number): [number, number] => run && locked ? gallop(off, wk === 2 || wk === 3) : locked ? gait(off) : [st * step(off) + wl(wk), lift(off)];
  // front legs while reared: reach forward, paws a little raised, optional paddling
  const pad = (k: number) => rear > 0 ? (o.paddle ?? 0) * 26 * Math.max(0, Math.sin((ph + k) * two)) : 0;
  const pt = Math.max(0, Math.min(1, o.point ?? 0));
  const front = (off: number, wk: number, near = false): [number, number] => { const [sx, ly] = leg(off, wk); const k = near ? pt : 0; return [(sx * (1 - rear) + 14 * rear) * (1 - k) - 18 * k, (ly * (1 - rear) + 92 * rear + pad(off)) * (1 - k) + 96 * k]; };
  if (!lie) {
    // gallop: hind pair close together, front pair half a cycle later (rotary gallop)
    const O = run ? { fF: 0.07, fH: 0.57, nH: 0.5, nF: 0.0 } : { fF: 0.5, fH: 0, nH: 0.5, nF: 0 };
    const fF = front(O.fF, 1), fH = leg(O.fH, 2), nH = leg(O.nH, 3), nF = front(O.nF, 4, true);
    // Folge 19: shoulders follow the bow/back-stretch pitch; front feet slide forward flat, hind feet push back
    const RP = (x: number, y: number): P2 => { const a = rad(30) * BOW - rad(9) * HST, c = Math.cos(a), s2 = Math.sin(a); return [piv[0] + (x - piv[0]) * c - (y - piv[1]) * s2, piv[1] + (x - piv[0]) * s2 + (y - piv[1]) * c]; };
    const FR = (x: number, y: number, ft: [number, number], name: string, near: boolean) => {
      if (BOW + HST <= 0.001) { RL(() => sideLeg(p, x, y, ground, ft[0], ft[1], light, near, false, name)); return; }
      const [sx, sy] = RP(x, y), fx = x + ft[0] + 175 * BOW + 30 * HST;
      sideLeg(p, sx, sy, ground, fx - sx, ft[1] * (1 - BOW), light, near, false, name);
    };
    LY(p, "far", () => {
    FR(bx1 + 10, bodyY + 30, fF, "fF", false);
    sideLeg(p, bx0 + 30, bodyY + 30, ground, fH[0] - 150 * HST - 20 * BOW, fH[1] * (1 - HST), light, false, true, "fH");
    });
    LY(p, "near", () => {
    sideLeg(p, bx0 + 0, bodyY + 40, ground, nH[0] - 170 * HST - 20 * BOW, nH[1] * (1 - HST), light, true, true, "nH");
    FR(bx1 - 10, bodyY + 40, nF, "nF", true);
    });
  }
  LY(p, "body", () => R(() => {
    // ---- body bean
    const by = bodyY;
    const body = lie
      ? spline([[bx0 - 60, by - 40], [bx1 - 40, by - 80], [bx1 + 80, by - 40], [bx1 + 90, by + 60], [bx1, by + 112], [bx0 - 40, by + 112], [bx0 - 110, by + 50]])
      : spline([[bx0 - 60, by - 70], [(bx0 + bx1) / 2, by - 98 + (sneak ? 20 : 0)], [bx1 + 40, by - 110], [bx1 + 115, by - 20], [bx1 + 80, by + 90], [(bx0 + bx1) / 2, by + 104], [bx0 - 40, by + 96], [bx0 - 105, by + 10]]);
    part(p, body, C.fur, C.furSh, light, 200);
    inside(p, body, () => {
      const belly = lie
        ? spline([[bx0 - 60, by + 90], [bx1 + 40, by + 60], [bx1 + 100, by + 20], [bx1 + 120, by + 140], [bx0 - 60, by + 140]])
        : spline([[bx0 + 10, by + 70], [(bx0 + bx1) / 2, by + 54], [bx1 + 50, by + 10], [bx1 + 120, by - 40], [bx1 + 130, by + 120], [bx0, by + 130]]);
      p.shadedFill(belly, C.cream, C.creamSh, light, 160, 0.4);
    });
    p.poly(body, null, OL);
    if (lie) {
      for (const [dx, near] of [[0, false], [40, true]] as [number, boolean][]) {
        const pw = spline([[bx1 + 40 + dx, ground - 70], [bx1 + 190 + dx, ground - 60], [bx1 + 210 + dx, ground - 20], [bx1 + 180 + dx, ground], [bx1 + 40 + dx, ground - 6]]);
        part(p, pw, near ? C.cream : C.creamSh, C.creamSh, light, 80, OL * 0.9);
      }
      const hl = ell(bx0 + 10, ground - 70, 90, 62, -8);
      part(p, hl, C.fur, C.furSh, light, 90);
      p.ell(bx0 + 80, ground - 18, 50, 22, C.cream, OL * 0.9);
    }
    const nx = bx1 + 70, ny = by - 30;
    const lowered = sneak ? 90 : lie ? 120 : pose === "wobble" ? 30 : 0;
    const hbob = locked && !run && !sneak ? (o.weight ?? 0) * (1 - settle) * 7 * Math.cos(2 * two * (gu - 0.12)) : 0;
    const hx = (lie ? bx1 + 110 : sneak ? bx1 + 120 : bx1 + 90), hy = (lie ? ground - 175 : by - 175 + lowered) + hbob;
    const tilt = (o.tilt ?? 0) + 24 * rear - 4 * BOW + 6 * HST + (pose === "wobble" ? 12 * Math.sin(wob * two) : 0) + (pose === "lieSick" ? 8 : 0);
    p.rot = [rad(tilt), hx, hy];
    const band = spline([[nx - 50, ny - 40], [nx + 40, ny - 50], [nx + 60, ny + 20], [nx + 30, ny + 96], [nx - 20, ny + 40]], true, 8);
    if (!lie && !PLAIN) part(p, band, C.teal, C.tealSh, light, 90, OL * 0.9);
    mark(p, "collar", nx + 10, ny + 10);
    { const hs0 = lie ? 1.0 : 1.1, hs = hs0 * HF() / PK(); headSide(p, hx + 20 * (hs - hs0), hy + 100 * (hs0 - hs), hs, o, light); }
    p.rot = null;
    mark(p, "hip", bx0, by);
  }));
};

const headSide = (p: Pen, cx: number, cy: number, s: number, o: DogOpts, light: number) => {
  const expr = o.expr ?? "happy", F: Face = { cx, cy, s, side: true }, ear = o.ear ?? 0;
  // ear (far ear peeks behind); the near ear is the folded one
  const back = Math.max(-0.4, Math.min(1, ear)) * 0.6;
  for (const far of [true, false]) {
    const dx = far ? 60 : -10;
    const tip: P2 = [cx + (dx + 10 - 60 * back) * s, cy - (244 - 80 * back - 50 * PUP) * s];
    const e = spline([[cx + (dx - 70) * s, cy - 100 * s], [tip[0] - 10 * s, tip[1] + 12 * s], tip, [tip[0] + 14 * s, tip[1] + 20 * s], [cx + (dx + 60) * s, cy - 110 * s]]);
    part(p, e, far ? C.furSh : C.fur, C.furSh, light, 110 * s);
    if (!far) {
      flat(p, spline([[cx + (dx - 40) * s, cy - 110 * s], [tip[0] - 2 * s, tip[1] + 40 * s], [cx + (dx + 34) * s, cy - 116 * s]]), C.earIn);
      const k = PLAIN ? 0 : 1 - (o.fold ?? 0);
      if (k > 0.05) {
        const fl = spline([[tip[0] - 26 * s, tip[1] + 30 * s], [tip[0] + 4 * s, tip[1] + 4 * s], [tip[0] + 30 * s, tip[1] + 30 * s], [tip[0] + (34 + 26 * k) * s, tip[1] + (60 + 30 * k) * s], [tip[0] + 6 * s, tip[1] + 46 * s]], true, 14);
        part(p, fl, C.fur, C.furDeep, light + Math.PI, 50 * s, OL * 0.9);
      }
    }
  }

  // skull + short snout (profile): round crown, clear stop, button nose at the tip, fluffy cheek at the back
  const hp = spline([
    [cx - 10 * s, cy - 150 * s], [cx + 80 * s, cy - 118 * s], [cx + 112 * s, cy - 40 * s], [cx + 150 * s, cy - 14 * s],
    [cx + 182 * s, cy + 18 * s], [cx + 176 * s, cy + 52 * s], [cx + 130 * s, cy + 72 * s], [cx + 70 * s, cy + 104 * s],
    [cx - 30 * s, cy + 126 * s], [cx - 130 * s, cy + 100 * s], [cx - 178 * s, cy + 40 * s], [cx - 160 * s, cy - 60 * s],
    [cx - 100 * s, cy - 128 * s],
  ], true, 14);
  p.shadedFill(hp, C.fur, C.furSh, light, 180 * s, 0.4, 1.0, 1.3);
  inside(p, hp, () => {
    const m = spline([[cx - 10 * s, cy + 6 * s], [cx + 60 * s, cy - 2 * s], [cx + 120 * s, cy - 24 * s], [cx + 220 * s, cy + 10 * s], [cx + 200 * s, cy + 160 * s], [cx - 80 * s, cy + 170 * s], [cx - 100 * s, cy + 70 * s]]);
    p.shadedFill(m, C.cream, C.creamSh, light, 160 * s, 0.4);
    frost(p, cx, cy, s, true);
    p.ell(cx + 14 * s, cy + 46 * s, 30 * s, 16 * s, mix(C.cream, C.blush, 0.75), 0);
  });
  p.inkRing(hp, OL * 1.05, rad(70), 0.5);
  if (!PLAIN) flower(p, cx - 34 * s, cy - 128 * s, s * 1.35, 0.5);
  // cheek tuft at the back of the jaw
  brows(p, F, o.eyeExpr ?? expr, o);
  eyes(p, F, o.eyeExpr ?? expr, o.blink ?? 0, o.look ?? 0, o.lookY ?? 0, o.wet ?? 0);
  { const yw0 = p.yw; if (yw0) p.yw = { ...yw0, z: 1.28 }; muzzle(p, F, expr, o.chew ?? 0, o.mouth ?? 0.6); p.yw = yw0; }
  mark(p, "nose", cx + 175 * s, cy + 22 * s); mark(p, "head", cx - 10 * s, cy - 150 * s); mark(p, "face", cx + 60 * s, cy);
};


// ---------- 2.5D layers (Blender test 13.12.): draw only one depth group; groups drawn LATER erase it (destination-out),
// groups drawn earlier are invisible. The layers are disjoint, so stacking them at ANY depth reproduces the original.
// LAYER.sel = "all" (default) draws exactly as before.
export const LAYER = { sel: "all" as string, seen: false };
const LY = (p: Pen, name: string, fn: () => void) => {
  if (LAYER.sel === "all") { fn(); return; }
  const g = p.g; g.save();
  if (name === LAYER.sel) LAYER.seen = true;
  else if (LAYER.seen) g.globalCompositeOperation = "destination-out";
  else g.globalAlpha = 0;
  fn(); g.restore();
};

// ---------- props ----------
const gumStrip = (p: Pen, x: number, y: number, a: number, s = 1) => {
  p.rot = [rad(a), x, y];
  p.poly([[x - 50 * s, y - 14 * s], [x + 50 * s, y - 14 * s], [x + 50 * s, y + 14 * s], [x - 50 * s, y + 14 * s]], "#f4f7fb", 7 * s);
  p.poly([[x - 50 * s, y - 14 * s], [x - 20 * s, y - 14 * s], [x - 20 * s, y + 14 * s], [x - 50 * s, y + 14 * s]], "#7fd7c9", 0);
  p.poly([[x - 50 * s, y - 14 * s], [x + 50 * s, y - 14 * s], [x + 50 * s, y + 14 * s], [x - 50 * s, y + 14 * s]], null, 7 * s);
  p.rot = null;
};
const slipper = (p: Pen, x: number, y: number, light: number) => {
  const sl = spline([[x - 150, y - 20], [x + 90, y - 50], [x + 160, y - 20], [x + 150, y + 30], [x - 140, y + 40]]);
  part(p, sl, "#6f8fd9", "#4f6bb0", light, 150);
  const strap = spline([[x - 10, y - 46], [x + 120, y - 60], [x + 150, y - 10], [x + 20, y]]);
  part(p, strap, "#8fb0f0", "#6f8fd9", light, 80, OL * 0.8);
  for (const [dx, dy] of [[-70, -10], [-30, 6], [10, -12]] as P2[]) p.stroke([[x + dx, y + dy], [x + dx + 14, y + dy + 10]], 6, "#3e5797");
};

/** main entry: draw Mochi in the 1000 x 1000 design space */
export const drawMochi = (p: Pen, o: DogOpts) => {
  LAYER.seen = false;
  C = o.pal ? { ...MOCHI, ...o.pal } : MOCHI; PLAIN = !!o.plain; TONGUE = Math.max(0, Math.min(1, o.tongueOut ?? 0)); TSWAY = o.tongueSway ?? 0;
  const gy = Math.max(0, Math.min(1, o.grey ?? 0));
  if (gy > 0) C = { ...C, fur: mix(C.fur, "#d9b89c", 0.34 * gy), furSh: mix(C.furSh, "#b5967f", 0.34 * gy), furDeep: mix(C.furDeep, "#97796a", 0.3 * gy), cream: mix(C.cream, "#f4f1ee", 0.5 * gy) };
  GREY = gy; PUP = Math.max(0, Math.min(1, o.pup ?? 0));
  const light = o.light ?? rad(-120);
  const sq = o.sq ?? 0;
  if (sq) { const g = p.g; g.save(); g.translate(500, 975); g.scale(1 + sq * 0.6, 1 - sq); g.translate(-500, -975); }
  drawPose(p, o, light);
  if (sq) p.g.restore();
};
const drawPose = (p: Pen, o: DogOpts, light: number) => {
  if (o.pose === "sit" || o.pose === "stand") { sitFront(p, o, light); if (o.prop === "gum") gumStrip(p, 640, 470, -24, 0.8); return; }
  if (o.pose === "wobble" && !o.side) {
    const w = o.wobble ?? 0;
    // front wobble: whole drawing rocks around the paws
    p.rot = [rad(9 * Math.sin(w * Math.PI * 2)), 500, 975];
    const saved = p.rot;
    sitFront(p, { ...o, pose: "sit" }, light);
    p.rot = saved; p.rot = null;
    return;
  }
  sideDog(p, o, light);
  if (o.pose === "chewSlipper") slipper(p, 860, 930, light);
};

// 15.12.2026 (Projekt B, Nami-3D-Massstab): interne Bausteine nur LESEND exportiert, fuer die sitzende Profilzeichnung
// (tests/nami3d/sprites/nami_sit_side.ts). Zeichnung/Design unveraendert. Sicherung: dog_dev_vor_export_1512.ts
export const _INTERN = { headSide: (p: Pen, cx: number, cy: number, s: number, o: DogOpts, light: number) => headSide(p, cx, cy, s, o, light),
  sideLeg: (p: Pen, hipX: number, hipY: number, footY: number, sw: number, lift: number, light: number, near: boolean, hind: boolean) => sideLeg(p, hipX, hipY, footY, sw, lift, light, near, hind),
  part: (p: Pen, pts: P2[], base: string, sh: string, light: number, R: number, ol?: number) => part(p, pts, base, sh, light, R, ol), ell, OL };
