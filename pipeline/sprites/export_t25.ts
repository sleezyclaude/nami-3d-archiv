// 2,5D-TEST (14.12.2026): sitzende Nami, redet, 5 s. yaw folgt dem Kamera-Azimut (blickabhaengige Zeichnung).
// Kamera-Konvention fuer den PC: az(t) = -40..+40 Grad, weich (smoothstep). yaw = 0.3 * az/40.
// yaw > 0 = Kopf/Koerper zeigen im (ungespiegelten) Sprite nach Bild-rechts = passt zu einer Kamera, die im ungespiegelten Bild nach LINKS um Nami herumfaehrt.
import { drawMochi, DogOpts, ANCH } from "../../lib/dog_dev";
import { Pen } from "../../lib/toon";
declare const SPEC: any;
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const sstep = (u: number) => { u = clamp(u); return u * u * (3 - 2 * u); };
const W = SPEC.words as number[][];
const talk = (t: number) => { for (const [a, b] of W) if (t >= a && t <= b) { const u = (t - a) / Math.max(0.08, b - a); return 0.9 * Math.sin(Math.PI * u) * (0.8 + 0.2 * Math.sin(t * 31)); } return 0; };
const blinkAt = (t: number) => ((t + 0.6) % 2.7) > 2.55 ? 1 : 0;
export const AZ = (t: number) => -40 + 80 * sstep(t / SPEC.duration);
const SZ = SPEC.sprite_size_px, BX = SPEC.card_box;
const WD = Math.round(SZ * (BX.l + BX.r)), HT = Math.round(SZ * (BX.t + BX.b));
const CV = document.createElement("canvas"); CV.width = WD; CV.height = HT;
const drawSprite = (f: number) => {
  const t = f / SPEC.fps, az = AZ(t), yaw = SPEC.yawOn ? 0.3 * clamp(az / 40, -1, 1) : 0;
  const o = { pose: "sit", expr: "happy", eyeExpr: "innocent", mouth: talk(t), blink: blinkAt(t), ear: 0.15, fold: 0, tail: 0.4 * Math.sin(t * 5), yaw, tilt: 0 } as DogOpts;
  const g = CV.getContext("2d")!; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, WD, HT);
  const k = SZ / 1000; g.save(); g.translate(SZ * BX.l, SZ * BX.t); g.scale(k, k); g.translate(-500, -975); drawMochi(new Pen(g), o); g.restore();
  (window as any).CONT_check?.(o, t, "sprite");
  return { url: CV.toDataURL("image/png"), meta: { f, t, az, yaw, seg: "T", view: "front", visible: true, foot: SPEC.P0, heading: -Math.PI / 2, opts: o, anchor: [BX.l / (BX.l + BX.r), BX.t / (BX.t + BX.b)], card_m: [SPEC.hm * (BX.l + BX.r), SPEC.hm * (BX.t + BX.b)] } };
};
(window as any).SPR = { FRAMES: Math.round(SPEC.duration * SPEC.fps), drawSprite };
