// SPRITE-EXPORT fuer Blender (13.12.2026): zeichnet Nami pro Bild aus dem UNVERAENDERTEN Rig (dog_dev.ts) als PNG mit
// Alpha und schreibt pro Bild Metadaten (Fusspunkt in Metern, Blickrichtung, Ansicht, Pfoten-Anker + Hubhoehe).
// Choreografie + Kamera kommen aus derselben Szenen-Datei wie render_shot.py (shots/<name>.json), damit yaw und Kamera
// nie auseinanderlaufen. Kopf-Koerper-Test (CONT_check) laeuft fuer jedes Bild mit.
import { drawMochi, DogOpts, ANCH, LAYER } from "../../lib/dog_dev";
import { Pen } from "../../lib/toon";
declare const SPEC: any;
type V3 = [number, number, number];
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const sstep = (u: number) => { u = clamp(u); return u * u * (3 - 2 * u); };
const ease = (x: number) => { x = clamp(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
// ---------- world: same path as garden_bl.py / garden.ts ----------
const pathX = (y: number) => 0.55 * Math.sin(y * 0.45) + 0.12 * y;
const pathDX = (y: number) => 0.55 * 0.45 * Math.cos(y * 0.45) + 0.12;
const GROUND_Z = 0.006;
const N = SPEC.nami, HM = SPEC.hm;
const T_STOP = N.t_stop, T_WE = N.t_walk_end, DEC = T_STOP - T_WE;
const yAt = (t: number) => {
  if (t <= T_WE) return N.y0 + N.v * t;
  const d = Math.min(t, T_STOP) - T_WE; return N.y0 + N.v * T_WE + N.v * d - N.v * d * d / (2 * DEC);
};
const arcLen = (y0: number, y1: number) => { let s = 0; const n = 200; for (let i = 0; i < n; i++) { const y = y0 + (y1 - y0) * (i + 0.5) / n; s += Math.hypot(1, pathDX(y)) * (y1 - y0) / n; } return s; };
export const footAt = (t: number): V3 => { const y = yAt(t); return [pathX(y), y, GROUND_Z]; };
const headingAt = (t: number) => { const y = yAt(t); return Math.atan2(1, pathDX(y)); };   // angle of the walking direction in the XY plane
// ---------- camera (identical maths in render_shot.py: cam_at) ----------
const shotAt = (t: number) => { const S = SPEC.shots; for (let i = 0; i < S.length; i++) if (t < S[i].t1 || i === S.length - 1) return S[i]; return S[S.length - 1]; };
export const camAt = (t: number): { pos: V3; look: V3; lens: number } => {
  const s = shotAt(t), c = s.cam;
  if (c.mode === "track") {
    const f = footAt(Math.max(0, t - c.lag)), fl = footAt(t);
    return { pos: [f[0] + c.offset[0], f[1] + c.offset[1], f[2] + c.offset[2]], look: [fl[0] + c.look_offset[0], fl[1] + c.look_offset[1], fl[2] + c.look_offset[2]], lens: c.lens };
  }
  const P = footAt(T_STOP), u = ease((t - s.t0) / (s.t1 - s.t0)), k0 = c.keys[0], k1 = c.keys[c.keys.length - 1];
  const L = (a: number[], b: number[]) => [0, 1, 2].map((i) => P[i] + lerp(a[i], b[i], u)) as V3;
  return { pos: L(k0[1], k1[1]), look: L(k0[2], k1[2]), lens: lerp(k0[3], k1[3], u) };
};
// yaw of the front drawing from where the camera stands (+ = turns to the viewer's right; checked in the doc's maths)
const yawFor = (t: number) => {
  const f = footAt(t), c = camAt(t).pos, h = headingAt(t);
  const az = Math.atan2(c[1] - f[1], c[0] - f[0]);            // direction foot -> camera
  let rel = h - az; while (rel > Math.PI) rel -= 2 * Math.PI; while (rel < -Math.PI) rel += 2 * Math.PI;
  return clamp(rel * 0.8, -0.3, 0.3);   // >0.3 verzerrt Blume und Ohr (Test 13.12.)
};
// ---------- choreography ----------
export const namiAt = (t: number): { o: DogOpts; view: string } => {
  const s = shotAt(t);
  if (s.view === "side") {
    const y = yAt(t), dist = arcLen(N.y0, y) / HM * 1000, settle = clamp((t - (T_STOP - 0.35)) / 0.5), mv = 1 - settle;
    const gu = dist / (230 * N.stride);
    return { view: "side", o: { pose: "walk", dist, settle, stride: N.stride, weight: 1, expr: "happy", blink: 0, look: 0,
      ear: 0.1 + 0.16 * mv * Math.sin(2 * Math.PI * 2 * (gu - 0.18)), tail: 0.35 * mv * Math.sin(2 * Math.PI * (gu - 0.1)) + settle * 0.4 * Math.sin(t * 9),
      tilt: 2 * mv * Math.sin(2 * Math.PI * 2 * (gu - 0.25)) + settle * 6 } as DogOpts };
  }
  const u = t - s.t0, yaw = yawFor(t), blink = (u % 2.3 > 2.15) ? 1 : 0;
  if (s.view === "front_stand") {
    const tilt = 10 * sstep((u - 0.5) / 0.4) * (1 - sstep((u - 2.2) / 0.4));
    return { view: "front", o: { pose: "stand", expr: u > 1.4 ? "joy" : "happy", yaw, tilt, blink, look: 0, tail: Math.sin(t * 10) * 0.8, ear: 0.08 * Math.sin(t * 3) } as DogOpts };
  }
  const look = u < 1.2 ? 0 : u < 2.0 ? -0.6 * sstep((u - 1.2) / 0.3) : -0.6 * (1 - sstep((u - 2.0) / 0.4));
  return { view: "front", o: { pose: "sit", expr: "happy", yaw, look, blink, tilt: 4 * Math.sin(u * 1.3), tail: Math.sin(t * 8) * 0.9 } as DogOpts };
};
// ---------- drawing ----------
const B = SPEC.card_box, SZ = SPEC.sprite_size_px;
export const W = Math.round(SZ * (B.l + B.r)), H = Math.round(SZ * (B.t + B.b));
const CV = document.createElement("canvas"); CV.width = W; CV.height = H;
export const drawSprite = (f: number) => {
  const t = f / SPEC.fps, { o, view } = namiAt(t), g = CV.getContext("2d")!;
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
  const ax = SZ * B.l, ay = SZ * B.t, k = SZ / 1000;
  for (const key in ANCH) delete ANCH[key];
  g.save(); g.translate(ax, ay); g.scale(k, k); g.translate(-500, -975); drawMochi(new Pen(g), o); g.restore();
  const A0: Record<string, [number, number]> = {}; for (const key in ANCH) A0[key] = [ANCH[key][0], ANCH[key][1]];   // copy BEFORE the check redraws
  (window as any).CONT_check?.(o, t, "sprite");
  const anch: Record<string, [number, number, number]> = {};   // u, v (0..1 in the card, v from top), lift in metres
  for (const key in A0) { const [dx, dy] = A0[key]; const ry = (dy - ay) / k + 975; anch[key] = [dx / W, dy / H, Math.max(0, (975 - ry) / 1000 * HM)]; }
  const c = camAt(t);
  const meta = { f, t, view, opts: o, foot: footAt(t), heading: headingAt(t), cam: c, shot: shotAt(t).name, anch, anchor: [B.l / (B.l + B.r), B.t / (B.t + B.b)], card_m: [HM * (B.l + B.r), HM * (B.t + B.b)] };
  const url = CV.toDataURL("image/png"), layers: Record<string, string> = {};
  if (SPEC.layers) {   // 2.5D: disjoint depth layers (far legs+tail / body / near legs) of the SAME drawing
    for (const L of ["far", "body", "near"]) {
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H); LAYER.sel = L;
      g.save(); g.translate(ax, ay); g.scale(k, k); g.translate(-500, -975); drawMochi(new Pen(g), o); g.restore();
      layers[L] = CV.toDataURL("image/png");
    }
    LAYER.sel = "all";
  }
  return { url, meta, layers };
};
(window as any).SPR = { drawSprite, FRAMES: Math.round(SPEC.duration * SPEC.fps), W, H, camAt, footAt };
