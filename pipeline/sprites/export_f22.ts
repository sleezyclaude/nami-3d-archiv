// SPRITE-EXPORT F22 (13.12.2026): Nami am Fussende, Choreografie im Takt von f22_10s.wav. Rig unveraendert (dog_dev.ts).
// view: "front" (sitzend) oder "lie_top" (liegend, Karte flach aufs Bett legen fuer die Aufsicht). visible=false = Kamera draussen.
import { drawMochi, DogOpts, ANCH } from "../../lib/dog_dev";
import { Pen } from "../../lib/toon";
declare const SPEC: any;
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const sstep = (u: number) => { u = clamp(u); return u * u * (3 - 2 * u); };
const B = SPEC.beats, HM = SPEC.hm;
const talk = (t: number) => { for (const [a, b] of SPEC.words) if (t >= a && t <= b) { const u = (t - a) / Math.max(0.08, b - a); return 0.55 * Math.sin(Math.PI * u) * (0.75 + 0.25 * Math.sin(t * 31)); } return 0; };
const blinkAt = (t: number, off = 0) => { const u = (t + off) % 2.7; return u > 2.55 ? 1 : 0; };
export const namiAt = (t: number): { o: DogOpts; view: string; visible: boolean } => {
  const visible = t < B.window_end || t >= B.clearing_end;
  if (t >= B.clearing_end && t < B.top_end) {   // Aufsicht: liegt wach dort, wo der Waechter lag
    return { view: "lie_top", visible, o: { pose: "lie", side: true, expr: "happy", eyeExpr: "sniff", blink: blinkAt(t), ear: 0.25, tail: 0.15 * Math.sin(t * 3), look: 0 } as DogOpts };
  }
  if (t < B.window_end) {   // Z1: "Warum ich am Fussende schlafe? Ich halte Wache. Und du merkst es nicht mal."
    // 0-1.7 in die Kamera (Frage), 1.9-3.0 Blick zur Tuer (Bild-links) bei "Ich halte Wache", ab 3.1 zurueck zu dir
    const away = sstep((t - 1.75) / 0.25) * (1 - sstep((t - 3.0) / 0.3));
    const headY = -0.35 * away - 0.15;              // aufmerksam, Kinn leicht hoch
    const tilt = t > 3.4 ? 7 * sstep((t - 3.4) / 0.4) : 0;   // "...merkst es nicht mal" = kleiner Nami-Tilt
    return { view: "front", visible, o: { pose: "sit", expr: "happy", eyeExpr: t > 3.2 ? "sneaky" : away > 0.05 ? "sniff" : "innocent", mouth: talk(t), look: -0.7 * away, lookY: -0.1 * away,
      headY, tilt, blink: away > 0.5 ? 0 : blinkAt(t), ear: 0.12 + 0.08 * away, fold: 0, tail: 0.5 * Math.sin(t * 5), yaw: -0.12 * away } as DogOpts };
  }
  // Ende (ab top_end): sie BLEIBT liegen (Seitenansicht). Die Karte dreht sich beim Kamera-Abstieg um ihre Koerperachse
  // immer zur Kamera (nie flach/gestaucht von schraeg oben). Kopf zeigt zur Tuer; bei "Vom Fussende seh ich die Tuer" hebt sie die Ohren.
  const u = t - B.top_end, alert = sstep((u - 0.5) / 0.3);
  return { view: "lie_side", visible, o: { pose: "lie", side: true, expr: "happy", eyeExpr: "sniff", mouth: talk(t), blink: alert > 0.5 ? 0 : blinkAt(t, 1),
    ear: 0.25 + 0.15 * alert, tail: 0.2 * Math.sin(t * 4), look: 0.3 * alert, tilt: -3 * alert } as DogOpts };
};
const SZ = SPEC.sprite_size_px, BX = SPEC.card_box;
export const W = Math.round(SZ * (BX.l + BX.r)), H = Math.round(SZ * (BX.t + BX.b));
const CV = document.createElement("canvas"); CV.width = W; CV.height = H;
export const drawSprite = (f: number) => {
  const t = f / SPEC.fps, { o, view, visible } = namiAt(t), g = CV.getContext("2d")!;
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, W, H);
  const ax = SZ * BX.l, ay = SZ * BX.t, k = SZ / 1000;
  for (const key in ANCH) delete ANCH[key];
  g.save(); g.translate(ax, ay); g.scale(k, k); g.translate(-500, -975); drawMochi(new Pen(g), o); g.restore();
  const A0: Record<string, [number, number]> = {}; for (const key in ANCH) A0[key] = [ANCH[key][0], ANCH[key][1]];
  (window as any).CONT_check?.(o, t, "sprite");
  const anch: Record<string, [number, number, number]> = {};
  for (const key in A0) { const [dx, dy] = A0[key]; const ry = (dy - ay) / k + 975; anch[key] = [dx / W, dy / H, Math.max(0, (975 - ry) / 1000 * HM)]; }
  const meta = { f, t, view, visible, opts: o, foot: SPEC.foot, heading: -Math.PI / 2, anch, anchor: [BX.l / (BX.l + BX.r), BX.t / (BX.t + BX.b)], card_m: [HM * (BX.l + BX.r), HM * (BX.t + BX.b)] };
  return { url: CV.toDataURL("image/png"), meta, layers: {} };
};
(window as any).SPR = { drawSprite, FRAMES: Math.round(SPEC.duration * SPEC.fps), W, H };
