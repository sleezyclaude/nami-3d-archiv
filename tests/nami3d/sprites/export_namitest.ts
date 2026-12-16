// SPRITE-SATZ fuer den Nami-Vergleichstest A/B/C (15.12.2026). Rig unveraendert (lib/dog_dev.ts, Projekt-B-Kopie).
// Jeder Eintrag = ein PNG 900x900 (Karte), Fusspunkt bei y 975 der Design-Flaeche. Namen sprechend fuer die Blender-Seite.
import { drawMochi, DogOpts } from "../../../lib/dog_dev";
import { Pen } from "../../../lib/toon";
import { drawNamiBack } from "./nami_back";
type E = { name: string; o?: DogOpts; back?: any };
const sit = (x: Partial<DogOpts>): DogOpts => ({ pose: "sit", expr: "happy", eyeExpr: "innocent", ...x } as DogOpts);
const L: E[] = [];
// 1 Ansichten (Turnaround): Front, 3/4 beide Seiten (yaw 0.3 = erprobt, 0.7 = Rig-Maximum), Seite stehend, Seite liegend, Ruecken
L.push({ name: "view_front", o: sit({}) });
for (const y of [0.3, 0.5, 0.7]) { L.push({ name: `view_q34_r${y}`, o: sit({ yaw: y }) }); L.push({ name: `view_q34_l${y}`, o: sit({ yaw: -y }) }); }
L.push({ name: "view_side_stand", o: { pose: "walk", side: true, expr: "happy", eyeExpr: "innocent", settle: 1, dist: 0 } as DogOpts });
L.push({ name: "view_side_lie", o: { pose: "lie", side: true, expr: "happy", eyeExpr: "innocent" } as DogOpts });
L.push({ name: "view_back", back: {} });
L.push({ name: "view_back_headL", back: { head: -0.8 } });
L.push({ name: "view_back_headR", back: { head: 0.8 } });
// 2 Kopfbewegung: Yaw-Sweep -0.7..0.7 (15 Bilder), Neigung, Kopf heben/senken
for (let i = 0; i <= 14; i++) { const y = -0.7 + 1.4 * i / 14; L.push({ name: `head_yaw_${String(i).padStart(2, "0")}`, o: sit({ yaw: y, look: y * 0.6 }) }); }
for (const t of [-10, 10]) L.push({ name: `head_tilt_${t}`, o: sit({ tilt: t }) });
for (const h of [-1, 1]) L.push({ name: `head_y_${h}`, o: sit({ headY: h }) });
// 3 Mimik (Front)
for (const [nm, e, ey] of [["happy", "happy", "innocent"], ["joy", "joy", "joy"], ["sneaky", "smug", "sneaky"], ["alert", "happy", "sniff"], ["shock", "shock", "shock"],
  ["sleep", "sleep", "sleep"], ["think", "think", "think"], ["guilty", "guilty", "guilty"], ["wow", "wow", "wow"]] as [string, any, any][])
  L.push({ name: `expr_${nm}`, o: sit({ expr: e, eyeExpr: ey }) });
// 4 Sprechen: 2 s Lippensync-Zyklus 30 fps, Front und 3/4 (yaw 0.3) und Profil liegend
const mo = (i: number) => Math.max(0, 0.9 * Math.sin(i * 0.9) * (0.8 + 0.2 * Math.sin(i * 2.3)));
for (let i = 0; i < 60; i++) {
  L.push({ name: `talk_front_${String(i).padStart(2, "0")}`, o: sit({ expr: "talk", mouth: mo(i), eyeExpr: "innocent" }) });
  L.push({ name: `talk_q34_${String(i).padStart(2, "0")}`, o: sit({ expr: "talk", mouth: mo(i), eyeExpr: "innocent", yaw: 0.3 }) });
  L.push({ name: `talk_side_${String(i).padStart(2, "0")}`, o: { pose: "lie", side: true, expr: "talk", mouth: mo(i), eyeExpr: "innocent" } as DogOpts });
}
export const FRAMES = L.length;
export const NAMES = L.map((e) => e.name);
export const drawSprite = (i: number) => {
  const W = 900, cv = document.createElement("canvas"); cv.width = W; cv.height = W; const g = cv.getContext("2d")!;
  const k = W / 1000; g.save(); g.scale(k, k);
  const e = L[i]; if (e.back) drawNamiBack(new Pen(g), e.back); else drawMochi(new Pen(g), e.o!);
  g.restore();
  return { url: cv.toDataURL("image/png"), name: e.name, meta: { name: e.name, opts: e.o ?? null, back: e.back ?? null } };
};
(window as any).NT = { FRAMES, NAMES, drawSprite };
