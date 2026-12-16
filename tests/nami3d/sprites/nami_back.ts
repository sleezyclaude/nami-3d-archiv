// NAMI RUECKANSICHT (sitzend), 15.12.2026, nur fuer den Nami-Vergleichstest (Projekt B).
// Neue Ansicht, KEIN Design-Eingriff: gleiche Masse wie die Front-Sitzpose in dog_dev.ts (Kopf cx 500 / cy 352, hs 1.24,
// Koerper-Birne 580..962, Keulen bei 885), gleiche Palette MOCHI. Von hinten gespiegelt: Knick-Ohr (ihr rechtes Ohr) liegt
// jetzt im Bild LINKS, die Blume (ihr linkes Ohr) im Bild RECHTS und schaut nur am Ohrrand hervor. Halstuch = Band + Knoten.
// Rute: Shiba-Ringelrute liegt oben auf dem Ruecken/Kruppe, Creme-Unterseite sichtbar.
import { Pen, INK, mix } from "../../../lib/toon";
import { MOCHI, spline } from "../../../lib/dog_dev";
type P2 = [number, number];
const C = MOCHI, OL = 11;
const ell = (cx: number, cy: number, rx: number, ry: number, rot = 0, n = 72): P2[] => {
  const r = (rot * Math.PI) / 180, o: P2[] = [];
  for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, x = rx * Math.cos(a), y = ry * Math.sin(a); o.push([cx + x * Math.cos(r) - y * Math.sin(r), cy + x * Math.sin(r) + y * Math.cos(r)]); }
  return o;
};
const part = (p: Pen, pts: P2[], base: string, sh: string, light: number, R: number, ol = OL) => { p.shadedFill(pts, base, sh, light, R, 0.5, 1.0, 1.35); if (ol) p.poly(pts, null, ol); };
const turn = (p: Pen, a: number, x: number, y: number, fn: () => void) => { if (!a) { fn(); return; } const g = p.g; g.save(); g.translate(x, y); g.rotate(a); g.translate(-x, -y); fn(); g.restore(); };

export type BackOpts = { tilt?: number; tail?: number; ear?: number; fold?: number; head?: number; light?: number };
/** head: -1..1 Kopf dreht nach links/rechts (von hinten), zeigt dann Wangen-/Schnauzenrand */
export const drawNamiBack = (p: Pen, o: BackOpts = {}) => {
  const cx = 500, light = o.light ?? (-60 * Math.PI) / 180, tilt = ((o.tilt ?? 0) * Math.PI) / 180, ear = o.ear ?? 0, hd = Math.max(-1, Math.min(1, o.head ?? 0));
  // Keulen + Pfotensohlen (hinten sieht man die Ballen der Hinterpfoten)
  for (const sd of [-1, 1]) {
    part(p, ell(cx + sd * 150, 888, 96, 82, sd * 10), C.fur, C.furSh, light, 96);
    const pw = ell(cx + sd * 176, 952, 50, 24);
    part(p, pw, C.cream, C.creamSh, light, 50, OL * 0.9);
    p.ell(cx + sd * 176, 950, 18, 11, C.pad, 0);
  }
  // Hals (hinter dem Kopf, verbindet immer: Kopf nie vom Koerper getrennt)
  p.poly([[cx - 96, 650], [cx - 104, 590], [cx - 88, 470], [cx + 88, 470], [cx + 104, 590], [cx + 96, 650]], C.fur, 0);
  // Koerper-Birne von hinten: Ruecken orange, Flanken etwas dunkler, Creme nur unten an den Hosen
  const body = spline([[cx - 104, 580], [cx + 104, 580], [cx + 168, 720], [cx + 176, 872], [cx + 122, 962], [cx - 122, 962], [cx - 176, 872], [cx - 168, 720]]);
  part(p, body, C.fur, C.furSh, light, 180);
  p.clip(body, () => {
    // Shiba-"Hosen": cremefarbene Befederung unten an der Kruppe
    p.poly(spline([[cx - 150, 900], [cx - 60, 870], [cx, 905], [cx + 60, 870], [cx + 150, 900], [cx + 120, 980], [cx - 120, 980]]), C.cream, 0);
    // Rueckenlinie (Wirbelsaeule) als weiche Schattenkante
    p.stroke(spline([[cx, 600], [cx + 4, 700], [cx, 790]], false, 8), 5, mix(C.furSh, C.fur, 0.4));
  });
  p.poly(body, null, OL);
  // Ringelrute auf der Kruppe (Shiba): Wulst mit Creme-Unterseite, wedelt um die Wurzel
  turn(p, ((o.tail ?? 0) * 14 * Math.PI) / 180, cx, 820, () => {
    // Ringelrute von hinten: dicker Fellwulst als Spirale, Creme nur als schmale Unterkante (kein "Loch")
    const t = spline([[cx - 96, 812], [cx - 78, 744], [cx - 4, 712], [cx + 76, 738], [cx + 100, 800], [cx + 60, 846], [cx - 46, 850]]);
    part(p, t, C.fur, C.furSh, light, 110);
    p.clip(t, () => { p.ell(cx + 2, 846, 90, 22, C.cream, 0); });
    p.stroke(spline([[cx - 60, 808], [cx - 44, 760], [cx + 6, 746], [cx + 50, 768], [cx + 46, 806], [cx + 8, 816], [cx - 14, 796]], false, 10), 7, C.furDeep);
    p.poly(t, null, OL);
  });
  // Halstuch von hinten: Band um den Hals + Knoten mit zwei Zipfeln
  const top = 520;
  turn(p, tilt, cx, 600, () => {
    p.poly(spline([[cx - 150, top + 6], [cx, top + 30], [cx + 150, top + 6], [cx + 140, top + 46], [cx, top + 66], [cx - 140, top + 46]], true, 12), C.teal, OL * 0.9);
    p.ell(cx, top + 44, 30, 24, C.tealSh, OL * 0.8);
    for (const sd of [-1, 1]) p.poly(spline([[cx + sd * 12, top + 56], [cx + sd * 46, top + 96], [cx + sd * 30, top + 118], [cx + sd * 4, top + 74]], true, 8), C.teal, OL * 0.8);
    // Kopf von hinten: gleiche Silhouette wie vorne (hs 1.24), Hinterkopf ganz orange
    const s = 1.24, hy = 352;
    for (const sd of [-1, 1]) {
      // von hinten: Bild-links = ihr rechtes Ohr = Knick-Ohr
      const folded = sd < 0 ? 1 - (o.fold ?? 0) : 0, back = Math.max(-0.4, Math.min(1, ear)) * 0.35;
      const b0: P2 = [cx + sd * 70 * s, hy - 110 * s], b1: P2 = [cx + sd * 172 * s, hy - 58 * s];
      const tip: P2 = [cx + sd * (156 + 80 * back) * s, hy - (238 - 100 * back - 40 * folded) * s];
      const e = spline([b0, [tip[0] - sd * 20 * s, tip[1] + 10 * s], tip, [tip[0] + sd * 8 * s, tip[1] + 22 * s], b1, [cx + sd * 120 * s, hy - 70 * s]]);
      part(p, e, C.fur, C.furSh, light, 120 * s);
      // Ohr-Rueckseite: Fellkante statt Innenohr
      p.stroke([[cx + sd * 100 * s, hy - 100 * s], [tip[0] - sd * 10 * s, tip[1] + 40 * s]], 4 * s, C.furSh);
      if (folded > 0.05) {
        // Knick-Ohr von hinten: die Spitze klappt nach vorn weg, man sieht die Ohrrueckseite mit deutlicher Knickkante
        const kx = tip[0] - sd * 6 * s, ky = tip[1] + 34 * s;
        p.poly(spline([[kx - sd * 40 * s, ky + 6 * s], [kx, ky - 14 * s], [kx + sd * 34 * s, ky + 4 * s], [kx + sd * 20 * s, ky + 22 * s], [kx - sd * 24 * s, ky + 24 * s]], true, 10), C.furDeep, OL * 0.9);
      }
    }
    const hp = spline([
      [cx, hy - 150 * s], [cx + 95 * s, hy - 138 * s], [cx + 165 * s, hy - 70 * s], [cx + 190 * s, hy + 10 * s],
      [cx + 205 * s, hy + 52 * s], [cx + 178 * s, hy + 70 * s], [cx + 150 * s, hy + 112 * s], [cx + 70 * s, hy + 140 * s],
      [cx, hy + 146 * s], [cx - 70 * s, hy + 140 * s], [cx - 150 * s, hy + 112 * s], [cx - 178 * s, hy + 70 * s],
      [cx - 205 * s, hy + 52 * s], [cx - 190 * s, hy + 10 * s], [cx - 165 * s, hy - 70 * s], [cx - 95 * s, hy - 138 * s],
    ], true, 14);
    p.shadedFill(hp, C.fur, C.furSh, light, 190 * s, 0.4, 1.0, 1.3);
    p.clip(hp, () => {
      // Creme-Wangen schauen seitlich am Hinterkopf vorbei (Urajiro), Kopfdrehung zeigt eine Seite mehr
      for (const sd of [-1, 1]) { const k = 1 + 0.9 * Math.max(0, sd * hd); p.ell(cx + sd * 214 * s, hy + 70 * s, 34 * s * k, 70 * s, C.cream, 0); }
      if (Math.abs(hd) > 0.2) { const sd = Math.sign(hd); p.ell(cx + sd * 236 * s, hy + 60 * s, 28 * s * Math.abs(hd), 30 * s, C.cream, 0); }
      // Haarwirbel am Hinterkopf
      p.arc(cx, hy + 10 * s, 30 * s, 22 * s, 200, 470, 4 * s, C.furSh);
    });
    p.inkRing(hp, OL * 1.05, (110 * Math.PI) / 180, 0.5);
    // Blume an ihrem linken Ohr: von hinten Bild-rechts, schaut am Ohrgrund hervor (Ruecken der Bluetenblaetter)
    const fx = cx + 132 * s, fy = hy - 122 * s, fs = 1.45 * s;
    for (const a of [-2.4, -1.6, -0.8, 0.0]) p.ell(fx + Math.cos(a) * 22 * fs, fy + Math.sin(a) * 18 * fs, 15 * fs, 12 * fs, C.pinkSh, 5 * fs, 0, 360, (a * 180) / Math.PI);
  });
};
