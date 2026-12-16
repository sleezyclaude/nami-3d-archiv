// SPRITE-EXPORT F22 ganze Folge (13.12.2026 nachts). Rig unveraendert (dog_dev.ts). Takt = f22_full.wav.
// view: "front" (Karte frontal zur Kamera), "side" (liegend/laufend; Karte um Koerperachse zur Kamera rollen; Kopf zeigt in heading),
// visible=false = Nami nicht im Bild. foot = Fusspunkt (Welt, m).
import { drawMochi, DogOpts, ANCH } from "../../lib/dog_dev";
import { Pen } from "../../lib/toon";
declare const SPEC: any;
type V3 = [number, number, number];
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const sstep = (u: number) => { u = clamp(u); return u * u * (3 - 2 * u); };
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const L3 = (a: number[], b: number[], u: number) => [0, 1, 2].map((i) => lerp(a[i], b[i], u)) as V3;
const W = SPEC.words as number[][];
const talk = (t: number) => { for (const [a, b] of W) if (t >= a && t <= b) { const u = (t - a) / Math.max(0.08, b - a); return 0.9 * Math.sin(Math.PI * u) * (0.8 + 0.2 * Math.sin(t * 31)); } return 0; };
// Neue Stimme 14.12. (Zeile 4 "jede Nacht", +0.434 s): Choreografie laeuft auf alter Zeitachse, tw = WARP(t). Mund laeuft auf echter Zeit.
const WARPK = [[0, 0], [13.4, 13.4], [16.36, 15.9], [17.43, 16.8], [18.18, 17.7], [18.867, 18.433], [40, 40 - 0.434]];
const WARP = (t: number) => { for (let i = 1; i < WARPK.length; i++) { const [a, oa] = WARPK[i - 1], [b, ob] = WARPK[i]; if (t <= b) return oa + (ob - oa) * (t - a) / (b - a); } return t - 0.434; };
const blinkAt = (t: number, off = 0) => ((t + off) % 2.7) > 2.55 ? 1 : 0;
const P0 = SPEC.P0, LND = SPEC.L, BK = SPEC.B, HEAD_DOOR = Math.PI, HEAD_FWD = -Math.PI / 2;
type R = { o: DogOpts; view: string; visible: boolean; foot: V3; heading: number; seg: string };
export const namiAt = (t: number): R => {
  // A0 0-0.7 (14.12. v3 Hook): Bild 1 = Handlung. Nami huepft auf dem Fussende (Bild 1 in der Luft), landet mit Squash, setzt sich.
  if (t < 0.7) {
    const u = Math.min(1, 0.25 + 0.75 * t / 0.42), air = t < 0.42, land = air ? 0 : Math.exp(-(t - 0.42) / 0.07) * Math.cos((t - 0.42) * 30);
    const f: V3 = [P0[0], P0[1], P0[2] + (air ? 0.16 * 4 * u * (1 - u) : 0)];  // Huepfer auf der Stelle, Bild 1 schon in der Luft
    return { seg: "A", view: "front", visible: true, foot: f, heading: HEAD_FWD, o: { pose: air ? "stand" : "sit", expr: "happy", eyeExpr: air ? "joy" : "innocent",
      sq: air ? -0.12 * Math.sin(Math.PI * u) : 0.16 * land, ear: air ? 0.45 : 0.2 + 0.2 * land, fold: 0, tail: 0.6 * Math.sin(t * 12), headY: air ? -0.1 : 0.15 * land, tilt: air ? 5 * Math.sin(Math.PI * u) : 0, blink: 0 } as DogOpts };
  }
  // A 0-4.9: sitzt wach am Fussende, Frage in die Kamera, Knarzen 1.8 -> Kopf zur Tuer, ab 3.1 frech zu dir
  if (t < 4.9) {
    const away = sstep((t - 1.75) / 0.2) * (1 - sstep((t - 3.0) / 0.3)); // 14.12. r5: Ohren hoch + Rute steif bei "Ich halte Wache"
    return { seg: "A", view: "front", visible: true, foot: P0 as V3, heading: HEAD_FWD, o: { pose: "sit", expr: "happy",
      eyeExpr: t > 3.2 ? "sneaky" : away > 0.05 ? "sniff" : "innocent", mouth: talk(t), look: 0.9 * away, headY: -0.35 * away - 0.15,
      tilt: t > 3.4 ? 7 * sstep((t - 3.4) / 0.4) : 0, blink: away > 0.5 ? 0 : blinkAt(t), ear: 0.12 + 0.38 * away + 0.25 * Math.exp(-Math.pow((t - 0.12) / 0.1, 2)), fold: t < 0.3 ? 1 : 0, tail: 0.5 * Math.sin(t * 5) * (1 - 0.85 * away), yaw: 0.3 * away } as DogOpts };
  }
  const lieAwake = (t: number, o: Partial<DogOpts> = {}) => ({ pose: "lie", side: true, expr: "happy", eyeExpr: "sniff", blink: blinkAt(t), ear: 0.25, tail: 0.15 * Math.sin(t * 3), look: 0, ...o } as DogOpts);
  // B 4.9-8.0: draussen bei den Woelfen
  if (t < 8.0) return { seg: "B", view: "side", visible: false, foot: P0 as V3, heading: HEAD_DOOR, o: lieAwake(t) };
  // C 8.0-13.4: SITZT frontal am Fussende (= sitzender Waechter), redet, Kopf/Blick zur Tuer (Bild-rechts), "Revier" 12.7 kurz zurueck zu dir
  if (t < 13.4) { const a = sstep((t - 9.3) / 0.35) * (1 - sstep((t - 12.5) / 0.3));
    return { seg: "C", view: "front", visible: true, foot: P0 as V3, heading: HEAD_FWD, o: { pose: "sit", expr: "happy", eyeExpr: a > 0.05 ? "sniff" : "innocent",
      look: 0.75 * a, headY: -0.3 * a - 0.1, yaw: 0.3 * a, blink: a > 0.5 ? 0 : blinkAt(t), ear: 0.15 + 0.1 * a, fold: 0, tail: 0.4 * Math.sin(t * 5), tilt: t > 12.7 ? 6 * sstep((t - 12.7) / 0.3) : 0 } as DogOpts }; }
  // D 13.4-18.6: Zeitraffer der Nacht. 4 Aufwach-Zyklen; Woerter: Ohren hoch 15.9, alles checken 16.8, weiterschlafen 17.7
  if (t < 18.6) {
    const cyc = [[13.6, 14.3], [14.6, 15.2], [15.85, 17.6]];
    let awake = 0; for (const [a, b] of cyc) awake = Math.max(awake, sstep((t - a) / 0.12) * (1 - sstep((t - b) / 0.15)));
    const check = t > 16.75 && t < 17.5 ? Math.sin((t - 16.75) / 0.75 * Math.PI * 2) : 0;
    return { seg: "D", view: "side", visible: true, foot: P0 as V3, heading: HEAD_DOOR, o: { pose: "lie", side: true, expr: "happy",
      eyeExpr: awake > 0.5 ? "sniff" : "sleep", blink: 0, ear: lerp(-0.1, 0.45, awake), look: 0.6 * check, tail: 0, fold: awake > 0.5 && t > 15.9 && t < 16.2 ? 1 : 0 } as DogOpts };
  }
  // E 18.6-21.1: Tiefschlaf, das Ohr zuckt bei den Geraeusch-Ringen (19.3, 20.0, 20.5), Augen bleiben zu
  if (t < 21.1) { let tw = 0; for (const a of [19.35, 20.05, 20.55]) tw = Math.max(tw, Math.exp(-Math.pow((t - a) / 0.07, 2)));
    return { seg: "E", view: "side", visible: true, foot: P0 as V3, heading: HEAD_DOOR, o: { pose: "lie", side: true, expr: "sleep", eyeExpr: "sleep", blink: 0, ear: -0.1 + 0.45 * tw, tail: 0, fold: tw > 0.5 ? 1 : 0 } as DogOpts }; }
  // F 21.15-24.2 (harter Schnitt auf Aktion): steht FRONTAL an der Bettkante, Ausholen (Squash), Sprung zur Kamera, weiche Landung, Blick zurueck zur Frau
  if (t < 24.2) {
    const EDGE: V3 = [0, -0.02, 0.557], LAND: V3 = [0.35, -0.40, 0];
    const base = { pose: "stand", expr: "happy", eyeExpr: "sniff", fold: 0, ear: 0.2, tail: 0.6 * Math.sin(t * 9) } as any;
    if (t < 21.9) { const crouch = sstep((t - 21.45) / 0.35);
      return { seg: "F", view: "front", visible: true, foot: EDGE, heading: HEAD_FWD, o: { ...base, sq: 0.14 * crouch, headY: 0.2 * crouch, lookY: 0.4 * crouch, ear: 0.2 + 0.2 * crouch } as DogOpts }; }
    if (t < 22.45) { const u = (t - 21.9) / 0.55, f = L3(EDGE, LAND, u); f[2] = lerp(EDGE[2], LAND[2], u) + 0.28 * 4 * u * (1 - u);
      return { seg: "F", view: "front", visible: true, foot: f, heading: HEAD_FWD, o: { ...base, sq: -0.13 * Math.sin(Math.PI * u), eyeExpr: "joy", ear: 0.45, tilt: 4 * Math.sin(Math.PI * u) } as DogOpts }; }
    const land = Math.exp(-(t - 22.45) / 0.09) * Math.cos((t - 22.45) * 28), back = sstep((t - 22.9) / 0.3) * (1 - sstep((t - 23.8) / 0.3));
    return { seg: "F", view: "front", visible: true, foot: LAND, heading: HEAD_FWD, o: { ...base, sq: 0.15 * land, look: -0.5 * back, lookY: -0.3 * back, yaw: -0.25 * back, eyeExpr: back > 0.3 ? "innocent" : "sniff", headY: -0.1 } as DogOpts };
  }
  // G 24.2-30.3: im Koerbchen, Kopf zur Tuer. "Tuer sehe" 26.4 Blick, "abschalten" 27.8 Augen zu, entspannt
  if (t < 30.3) { const sl = sstep((t - 27.8) / 0.4), lk = sstep((t - 26.3) / 0.3) * (1 - sl);
    return { seg: "G", view: "side", visible: true, foot: BK as V3, heading: HEAD_DOOR, o: { pose: "lie", side: true, expr: sl > 0.5 ? "sleep" : "happy", eyeExpr: sl > 0.5 ? "sleep" : (t < 26.3 ? "innocent" : "sniff"),
      blink: sl > 0.5 ? 0 : blinkAt(t), ear: lerp(0.3, -0.1, sl), look: 0.4 * lk, tail: 0.1 * Math.sin(t * 2) } as DogOpts }; }
  // H 30.3-33.6: sitzt im Koerbchen auf (Wechsel versteckt hinter Vordergrund-Wischer 30.3), "Schnarcht" 31.4 Seitenblick zum Bett, "Ich sag ja nur" 32.3 frech in die Kamera
  if (t < 33.6) { const sb = sstep((t - 31.3) / 0.2) * (1 - sstep((t - 32.2) / 0.2));
    return { seg: "H", view: "front", visible: true, foot: BK as V3, heading: HEAD_FWD, o: { pose: "sit", expr: "happy", eyeExpr: t > 32.2 ? "sneaky" : "sniff", mouth: talk(t), look: 0.7 * sb, lookY: -0.2 * sb,
      tilt: t > 32.3 ? 9 * sstep((t - 32.3) / 0.35) : 0, blink: sb > 0.5 ? 0 : blinkAt(t, 0.4), ear: 0.15, fold: 0, tail: 0.4 * Math.sin(t * 5), yaw: 0.3 * sb, brow: t > 32.3 ? 0.3 : 0 } as DogOpts }; }
  // I 33.6-36.6: Kamera zurueck auf dein Gesicht (Loop). Nami bleibt sitzen und nickt ein (kein Posensprung)
  const sl = sstep((t - 34.0) / 0.8);
  return { seg: "I", view: "front", visible: true, foot: BK as V3, heading: HEAD_FWD, o: { pose: "sit", expr: "happy", eyeExpr: sl > 0.5 ? "sleep" : "sneaky", blink: 0, headY: 0.6 * sl, tilt: 6 + 4 * sl, ear: 0.15 - 0.2 * sl, fold: 0, tail: 0.2 * Math.sin(t * 3) * (1 - sl) } as DogOpts };
};
const SZ = SPEC.sprite_size_px, BX = SPEC.card_box, HM = SPEC.hm;
export const WD = Math.round(SZ * (BX.l + BX.r)), HT = Math.round(SZ * (BX.t + BX.b));
const CV = document.createElement("canvas"); CV.width = WD; CV.height = HT;
// ---------- Erklaer-Overlays (gleiche Kartengroesse, als zweite Karte direkt vor Nami) ----------
const INK = "#261724";
const OV = document.createElement("canvas"); OV.width = WD; OV.height = HT;
const TMP = document.createElement("canvas"); TMP.width = WD; TMP.height = HT;
const ink = (g: CanvasRenderingContext2D, fill: string, w = 9) => { g.fillStyle = fill; g.fill(); g.lineWidth = w; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke(); };
const xrayAt = (t: number) => sstep((t - 18.8) / 0.3) * (1 - sstep((t - 20.95) / 0.2));
const ringGlow = (t: number) => { let v = 0; for (const a of [19.35, 20.05, 20.55]) v = Math.max(v, Math.exp(-Math.max(0, t - a - 0.05) / 0.25) * (t > a ? 1 : 0)); return v; };
const drawXray = (t: number, o: DogOpts, A: Record<string, [number, number]>, draw: (g: CanvasRenderingContext2D) => void) => {
  const k = xrayAt(t); if (k <= 0 || !A.head || !A.face) return null;
  const g = OV.getContext("2d")!, h = TMP.getContext("2d")!; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, WD, HT);
  const cx = (A.head[0] * 0.4 + A.face[0] * 0.6), cy = (A.head[1] * 0.45 + A.face[1] * 0.55) - 10, R = 190;
  h.setTransform(1, 0, 0, 1, 0, 0); h.clearRect(0, 0, WD, HT); draw(h);
  h.globalCompositeOperation = "source-in"; const gr = h.createRadialGradient(cx, cy, 20, cx, cy, R);
  gr.addColorStop(0, "rgba(90,160,255,0.85)"); gr.addColorStop(0.8, "rgba(60,110,230,0.75)"); gr.addColorStop(1, "rgba(60,110,230,0)"); h.fillStyle = gr; h.fillRect(0, 0, WD, HT); h.globalCompositeOperation = "source-over";
  g.globalAlpha = k; g.drawImage(TMP, 0, 0);
  // Gehirn
  const gl = ringGlow(t), bx = cx - 4, by = cy + 2, s = 0.74;
  g.save(); g.translate(bx, by); g.scale(s, s);
  g.beginPath(); g.ellipse(0, 0, 78, 56, -0.1, 0, 7); ink(g, `rgb(${255},${200 + 40 * gl},${215 + 30 * gl})`, 7);
  g.lineWidth = 5; g.strokeStyle = "rgba(38,23,36,0.55)"; g.lineCap = "round";
  for (const [x0, y0, x1, y1, cxp, cyp] of [[-55, -20, -15, -35, -40, -50], [-10, -40, 35, -25, 15, -55], [-60, 10, -10, 0, -40, 30], [0, 5, 55, -5, 30, 25], [-30, 35, 30, 30, 0, 50]] as number[][]) { g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(cxp, cyp, x1, y1); g.stroke(); }
  // Hoer-Areal leuchtet bei jedem Ring
  if (gl > 0.02) { g.globalCompositeOperation = "lighter"; const rg = g.createRadialGradient(28, -8, 4, 28, -8, 70); rg.addColorStop(0, `rgba(255,230,120,${0.95 * gl})`); rg.addColorStop(1, "rgba(255,200,80,0)"); g.fillStyle = rg; g.beginPath(); g.arc(28, -8, 70, 0, 7); g.fill(); g.globalCompositeOperation = "source-over"; }
  g.restore(); g.globalAlpha = 1;
  // alles bleibt innerhalb von Namis Umriss (Gehirn nie ueber den Kopf hinaus)
  h.setTransform(1, 0, 0, 1, 0, 0); h.clearRect(0, 0, WD, HT); draw(h); g.globalCompositeOperation = "destination-in"; g.drawImage(TMP, 0, 0); g.globalCompositeOperation = "source-over";
  return OV.toDataURL("image/png");
};
const bubbleAt = (t: number) => sstep((t - 16.55) / 0.2) * (1 - sstep((t - 17.75) / 0.2));
const drawBubble = (t: number, A: Record<string, [number, number]>) => {
  const k = bubbleAt(t); if (k <= 0 || !A.head) return null;
  const g = OV.getContext("2d")!; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, WD, HT); g.globalAlpha = k;
  const hx = A.head[0], hy = A.head[1] - 40, bx = Math.min(WD - 330, hx + 120), by = Math.max(230, hy - 380), pop = 0.85 + 0.15 * sstep((t - 16.55) / 0.25);
  for (const [u, r] of [[0.25, 16], [0.5, 24], [0.72, 32]]) { g.beginPath(); g.arc(lerp(hx + 20, bx - 180, u), lerp(hy - 30, by + 120, u), r * pop, 0, 7); ink(g, "#f4f1ff", 6); }
  g.save(); g.translate(bx, by); g.scale(pop, pop);
  g.beginPath(); for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2; g.moveTo(0, 0); } g.beginPath();
  const lobes = 10; for (let i = 0; i <= lobes; i++) { const a = i / lobes * Math.PI * 2, x = Math.cos(a) * 300, y = Math.sin(a) * 160; if (i === 0) g.moveTo(x * 1.0, y); const a2 = (i + 0.5) / lobes * Math.PI * 2; g.quadraticCurveTo(Math.cos(a2) * 360, Math.sin(a2) * 205, Math.cos(a + Math.PI * 2 / lobes) * 300, Math.sin(a + Math.PI * 2 / lobes) * 160); }
  ink(g, "#f4f1ff", 8);
  // Icons: Tuer, Fenster, Mensch (du) – je mit Haekchen
  const icons: [number, (g: CanvasRenderingContext2D) => void][] = [
    [16.8, (g) => { g.beginPath(); g.rect(-38, -62, 76, 124); ink(g, "#a9744f", 7); g.beginPath(); g.arc(22, 4, 7, 0, 7); g.fillStyle = INK; g.fill(); }],
    [17.05, (g) => { g.beginPath(); g.rect(-50, -50, 100, 100); ink(g, "#9fc4ff", 7); g.beginPath(); g.moveTo(0, -50); g.lineTo(0, 50); g.moveTo(-50, 0); g.lineTo(50, 0); g.lineWidth = 6; g.strokeStyle = INK; g.stroke(); g.beginPath(); g.arc(22, -24, 10, 0, 7); g.fillStyle = "#fff6c8"; g.fill(); }],
    [17.3, (g) => { g.beginPath(); g.arc(0, -18, 30, 0, 7); ink(g, "#f4c7a6", 7); g.beginPath(); g.ellipse(0, 40, 48, 26, 0, Math.PI, 0); ink(g, "#7d93d6", 7); g.lineWidth = 5; g.strokeStyle = INK; g.beginPath(); g.arc(-11, -18, 6, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); g.beginPath(); g.arc(11, -18, 6, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); }]];
  icons.forEach(([ta, fn], i) => { const u = sstep((t - ta) / 0.15); if (u <= 0) return; g.save(); g.translate(-180 + i * 180, 0); g.scale(0.7 + 0.3 * u, 0.7 + 0.3 * u); g.globalAlpha = k * u; fn(g);
    const c = sstep((t - ta - 0.12) / 0.12); if (c > 0) { g.translate(42, 42); g.beginPath(); g.arc(0, 0, 30 * c, 0, 7); ink(g, "#3fbf5a", 6); g.beginPath(); g.moveTo(-13, 0); g.lineTo(-3, 11); g.lineTo(15, -10); g.lineWidth = 8; g.strokeStyle = "#fff"; g.lineCap = "round"; g.stroke(); }
    g.restore(); });
  g.restore(); g.globalAlpha = 1;
  // alles bleibt innerhalb von Namis Umriss (Gehirn nie ueber den Kopf hinaus)
  return OV.toDataURL("image/png");
};

export const drawSprite = (f: number) => {
  const tr = f / SPEC.fps, t = WARP(tr), r = namiAt(t), g = CV.getContext("2d")!;
  if (r.visible) r.o = { ...r.o, mouth: talk(tr) } as DogOpts;
  // Profil (liegend D/E/G): waehrend der Stimme animierter Profilmund, auch mit geschlossenen Augen
  if (r.visible && (r.o as any).side && talk(tr) > 0.02) r.o = { ...r.o, expr: "talk" } as DogOpts;   // Nami spricht IMMER sichtbar (Maurice: Hauptmerkmal des Kanals)
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, WD, HT);
  const ax = SZ * BX.l, ay = SZ * BX.t, k = SZ / 1000;
  for (const key in ANCH) delete ANCH[key];
  g.save(); g.translate(ax, ay); g.scale(k, k); g.translate(-500, -975); drawMochi(new Pen(g), r.o); g.restore();
  const A0: Record<string, [number, number]> = {}; for (const key in ANCH) A0[key] = [ANCH[key][0], ANCH[key][1]];
  (window as any).CONT_check?.(r.o, t, "sprite");
  const anch: Record<string, [number, number, number]> = {};
  for (const key in A0) { const [dx, dy] = A0[key]; const ry = (dy - ay) / k + 975; anch[key] = [dx / WD, dy / HT, Math.max(0, (975 - ry) / 1000 * HM)]; }
  const meta = { f, t: tr, tw: t, seg: r.seg, view: r.view, visible: r.visible, opts: r.o, foot: r.foot, heading: r.heading, anch, anchor: [BX.l / (BX.l + BX.r), BX.t / (BX.t + BX.b)], card_m: [HM * (BX.l + BX.r), HM * (BX.t + BX.b)] };
  const url = CV.toDataURL("image/png"), layers: Record<string, string> = {};
  const xr = drawXray(t, r.o, A0, (h) => { h.save(); h.translate(ax, ay); h.scale(k, k); h.translate(-500, -975); drawMochi(new Pen(h), r.o); h.restore(); });
  if (xr) layers.xray = xr; const bu = drawBubble(t, A0); if (bu) layers.bubble = bu;
  (meta as any).overlays = Object.keys(layers);
  return { url, meta, layers };
};
(window as any).SPR = { drawSprite, FRAMES: Math.round(SPEC.duration * SPEC.fps), W: WD, H: HT };
