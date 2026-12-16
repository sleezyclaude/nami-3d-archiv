type G = CanvasRenderingContext2D; const INK = "#261724";
const inkFill = (g: G, fill: string | CanvasGradient, w = 8) => { g.fillStyle = fill; g.fill(); if (w) { g.lineWidth = w; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke(); } };
type FaceO = { man?: boolean; sleep?: number; smile?: number; snore?: number; tilt?: number; hair?: string };
const faceF = (g: G, x: number, y: number, r: number, o: FaceO = {}) => {
  const skin = "#f4c7a6", hair = o.hair ?? (o.man ? "#3a2c2a" : "#7a4a32");
  g.save(); g.translate(x, y); if (o.tilt) g.rotate(o.tilt); g.scale(r / 100, r / 100);
  if (!o.man) { g.beginPath(); g.ellipse(0, 6, 116, 118, 0, 0, 7); inkFill(g, hair, 7); g.beginPath(); g.arc(0, -112, 46, 0, 7); inkFill(g, hair, 7); }
  g.beginPath(); g.ellipse(-100, 14, 18, 26, 0, 0, 7); inkFill(g, skin, 6); g.beginPath(); g.ellipse(100, 14, 18, 26, 0, 0, 7); inkFill(g, skin, 6);
  g.beginPath(); g.ellipse(0, 10, 96, 104, 0, 0, 7); inkFill(g, skin, 8);
  // hair cap
  g.save(); g.beginPath(); g.ellipse(0, 10, 96, 104, 0, 0, 7); g.clip(); g.fillStyle = hair;
  if (o.man) { g.beginPath(); g.moveTo(-110, -20); g.quadraticCurveTo(-90, -110, 0, -112); g.quadraticCurveTo(90, -110, 110, -20); g.quadraticCurveTo(60, -60, -10, -58); g.quadraticCurveTo(-70, -56, -110, -20); g.fill();
}
  else { g.beginPath(); g.moveTo(-110, 40); g.quadraticCurveTo(-110, -110, 0, -110); g.quadraticCurveTo(110, -110, 110, 40); g.quadraticCurveTo(80, -40, 10, -50); g.quadraticCurveTo(-60, -40, -110, 40); g.fill(); }
  g.restore(); g.beginPath(); g.ellipse(0, 10, 96, 104, 0, 0, 7); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
  // eyes
  const sl = o.sleep ?? 1; g.lineCap = "round"; g.strokeStyle = INK; g.lineWidth = 7;
  for (const ex of [-38, 38]) { if (sl > 0.5) { g.beginPath(); g.arc(ex, 6, 16, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); } else { g.beginPath(); g.ellipse(ex, 10, 10, 13, 0, 0, 7); g.fillStyle = INK; g.fill(); } }
  // blush + mouth
  g.fillStyle = "rgba(255,127,154,0.45)"; for (const ex of [-56, 56]) { g.beginPath(); g.ellipse(ex, 40, 17, 10, 0, 0, 7); g.fill(); }
  const sn = o.snore ?? 0, sm = o.smile ?? 0.6;
  if (sn > 0.05) { g.beginPath(); g.ellipse(0, 62, 16 + 6 * sn, 10 + 18 * sn, 0, 0, 7); inkFill(g, "#7a2e3a", 6); }
  else { g.beginPath(); g.moveTo(-22, 56); g.quadraticCurveTo(0, 56 + 22 * sm, 22, 56); g.lineWidth = 7; g.stroke(); }
  g.restore();
};
const out: Record<string, string> = {};
// Oberkoerper-Karte 14.12.: Schultern im Pyjama, Deckensaum quer ueber der Brust, ein Arm liegt AUF der Decke (Hand sichtbar).
// Unterkante der Karte = Deckensaum + Arm. Kopf auf Kissen, leicht geneigt.
const torso = (g: G, o: { man?: boolean; tilt: number; breathe?: number }) => {
  const pj = o.man ? "#6f8fc9" : "#c9a3d9", pjSh = o.man ? "#56709f" : "#a783b8", skin = "#f4c7a6";
  const sx = o.man ? 1.12 : 1.0, br = 1 + 0.03 * (o.breathe ?? 0);
  g.save(); g.translate(500, 560); g.scale(sx, br);
  // Schultern/Oberkoerper
  g.beginPath(); g.moveTo(-300, 330); g.bezierCurveTo(-310, 120, -220, 40, -90, 30); g.lineTo(90, 30); g.bezierCurveTo(220, 40, 310, 120, 300, 330); g.closePath(); inkFill(g, pj, 9);
  // Kragen
  g.beginPath(); g.moveTo(-95, 32); g.lineTo(0, 120); g.lineTo(95, 32); g.lineWidth = 8; g.strokeStyle = INK; g.stroke();
  g.beginPath(); g.moveTo(-60, 30); g.quadraticCurveTo(0, 70, 60, 30); g.lineTo(0, 100); g.closePath(); inkFill(g, skin, 7);
  if (o.man) { g.save(); g.beginPath(); g.moveTo(-300, 330); g.bezierCurveTo(-310, 120, -220, 40, -90, 30); g.lineTo(90, 30); g.bezierCurveTo(220, 40, 310, 120, 300, 330); g.closePath(); g.clip();
    g.strokeStyle = pjSh; g.lineWidth = 14; for (let x = -300; x <= 300; x += 56) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 340); g.stroke(); } g.restore();
    g.beginPath(); g.moveTo(-300, 330); g.bezierCurveTo(-310, 120, -220, 40, -90, 30); g.lineTo(90, 30); g.bezierCurveTo(220, 40, 310, 120, 300, 330); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); }
  else { g.fillStyle = "#fff4fb"; for (const [x, y] of [[-200, 150], [-120, 230], [150, 160], [220, 250], [40, 200]]) { g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); } }
  // Deckensaum (Umschlag) quer ueber der Brust
  g.beginPath(); g.moveTo(-340, 250); g.bezierCurveTo(-150, 225, 150, 235, 340, 250); g.lineTo(340, 340); g.lineTo(-340, 340); g.closePath(); inkFill(g, "#f3efe6", 9);
  g.lineWidth = 5; g.strokeStyle = "rgba(38,23,36,0.35)"; g.beginPath(); g.moveTo(-320, 285); g.bezierCurveTo(-150, 265, 150, 272, 320, 285); g.stroke();
  // Arm liegt auf der Decke, Hand entspannt
  const side = o.man ? -1 : 1;
  g.save(); g.scale(side, 1);
  const tube = () => { g.beginPath(); g.moveTo(255, 150); g.bezierCurveTo(285, 230, 250, 285, 170, 292); g.lineTo(0, 290); };
  g.lineCap = "round"; g.lineJoin = "round"; tube(); g.lineWidth = 92; g.strokeStyle = INK; g.stroke(); tube(); g.lineWidth = 76; g.strokeStyle = pj; g.stroke();
  g.beginPath(); g.moveTo(10, 254); g.lineTo(10, 326); g.lineWidth = 7; g.strokeStyle = INK; g.stroke();
  g.beginPath(); g.ellipse(-55, 278, 52, 34, 0.1, 0, 7); inkFill(g, skin, 8);
  g.lineWidth = 5; g.strokeStyle = INK; g.lineCap = "round"; for (const dy of [-12, 2, 16]) { g.beginPath(); g.moveTo(-95, 278 + dy); g.lineTo(-75, 280 + dy); g.stroke(); }
  g.restore(); g.restore();
};
const mk = (name: string, o: any) => { const c = document.createElement("canvas"); c.width = 1000; c.height = 900; const g = c.getContext("2d")!;
  const nx = 500 + (o.man ? -10 : 10); g.beginPath(); g.roundRect(nx - 48, 470, 96, 140, 30); inkFill(g, "#f4c7a6", 8);
  torso(g, { man: o.man, tilt: o.tilt, breathe: o.breathe }); faceF(g, nx, 365, 200, o); out[name] = c.toDataURL(); };
mk("er_koerper_a", { man: true, sleep: 1, smile: 0.3, tilt: 0.2 });
mk("er_koerper_schnarcht_b", { man: true, sleep: 1, snore: 0.5, tilt: 0.2, breathe: 0.5 });
mk("er_koerper_schnarcht_c", { man: true, sleep: 1, snore: 1.0, tilt: 0.2, breathe: 1 });
mk("du_koerper_a", { sleep: 1, smile: 0.5, tilt: -0.25 });
mk("du_koerper_b", { sleep: 1, snore: 0.35, tilt: -0.25, breathe: 0.6 });
mk("du_koerper_c", { sleep: 1, smile: 0.5, tilt: -0.25, breathe: 1 });
(window as any).OUT = out;
