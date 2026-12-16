// NAMI SITZEND IM PROFIL (15.12.2026), Massstab fuer den 3D-Test (Maurice waehlte "Neue sitzende Profilzeichnung").
// Kopf = unveraenderter Rig-Kopf headSide (Scale 1.3, passend zur Front-Kopfgroesse), Beine = Rig-sideLeg, Palette MOCHI. Neu ist nur der
// sitzende Koerper: grosse Keule hinten, Ruecken steigt zur Schulter, Brust mit Creme-Latz vorn, Vorderbeine senkrecht.
// Blickrichtung Bild-rechts (wie alle Rig-Seitenansichten), Blume sichtbar.
import { Pen } from "../../../lib/toon";
import { MOCHI, spline, DogOpts, _INTERN } from "../../../lib/dog_dev";
type P2 = [number, number];
const C = MOCHI, { headSide, sideLeg, part, ell, OL } = _INTERN;

export type SitSideOpts = { o?: Partial<DogOpts>; tail?: number };
export const drawNamiSitSide = (p: Pen, so: SitSideOpts = {}) => {
  const light = (-120 * Math.PI) / 180, ground = 975;
  const o = { pose: "stand", side: true, expr: "happy", eyeExpr: "innocent", ...(so.o ?? {}) } as DogOpts;
  // ferne Seite: Vorderbein dahinter
  sideLeg(p, 625, 720, ground, 8, 0, light, false, false);
  // Koerper: sitzende Birne, Keule unten hinten, Schulter oben vorn
  const body = spline([[300, 860], [305, 760], [370, 680], [470, 620], [570, 585], [650, 610], [672, 700], [640, 800], [600, 900], [520, 962], [380, 968], [300, 930]]);
  part(p, body, C.fur, C.furSh, light, 210);
  p.clip(body, () => {
    // Creme-Latz an Brust und Bauch, Creme-Hose an der Keule unten
    p.shadedFill(spline([[600, 600], [690, 640], [690, 820], [630, 930], [560, 900], [585, 760]]), C.cream, C.creamSh, light, 140, 0.4);
    p.ell(330, 950, 70, 36, C.cream, 0);
  });
  p.poly(body, null, OL);
  // Rute: Ringel-Rolle oben auf der Kruppe, liegt UEBER dem Ruecken (Shiba)
  const tc: P2 = [330 + 8 * Math.sin((so.tail ?? 0) * 6.28), 700];
  part(p, ell(tc[0], tc[1], 84, 72, 20), C.fur, C.furSh, light, 84);
  p.ell(tc[0] + 4, tc[1] + 8, 42, 30, C.cream, 0);
  p.arc(tc[0] + 2, tc[1] + 6, 26, 18, 160, 440, 7, C.furSh);
  // Keule (Oberschenkel) als eigene runde Form, Hinterpfote vorn darunter flach am Boden
  part(p, ell(395, 860, 112, 100, -10), C.fur, C.furSh, light, 110);
  const hp = spline([[400, 935], [520, 930], [545, 958], [530, 976], [400, 976]]);
  part(p, hp, C.cream, C.creamSh, light, 60, OL * 0.9);
  p.stroke([[505, 958], [505, 975]], 4.5);
  // nahes Vorderbein, senkrecht unter der Schulter
  sideLeg(p, 580, 740, ground, 0, 0, light, true, false);
  // Halstuch + Kopf: Kopf 1.3 (Front-Kopf ist 1.24 x Frontbreite; Profil sonst kleiner als die Front), hoeher auf dem Hals
  const HS = 1.3, nx = 640, ny = 580, hx = 650, hy = 372;
  const band = spline([[nx - 50, ny - 40], [nx + 40, ny - 50], [nx + 60, ny + 20], [nx + 30, ny + 96], [nx - 20, ny + 40]], true, 8);
  part(p, band, C.teal, C.tealSh, light, 90, OL * 0.9);
  headSide(p, hx, hy, HS, o, light);
};
