(() => {
  // ../../lib/toon.ts
  var INK = "#241726";
  var rad = (d) => d * Math.PI / 180;
  var mix = (a, b, t) => {
    const A = parseInt(a.slice(1), 16), B = parseInt(b.slice(1), 16);
    const ch = (s) => Math.round((A >> s & 255) * (1 - t) + (B >> s & 255) * t).toString(16).padStart(2, "0");
    return `#${ch(16)}${ch(8)}${ch(0)}`;
  };
  var RIFLEMAN = { jacket: "#357650", pants: "#3d4440", boots: INK, hat: "shako", belt: "#f1efe6", buttons: "#d9dde0", rifle: true };
  var OFFICER = { ...RIFLEMAN, hat: "shako_tall", buttons: "#e8c45a", sash: "#c0353a", sword: true, moustache: "#4a3020", rifle: false, belt: null, build: "stout" };
  var Pen = class {
    g;
    ol = 12;
    /** [angle, cx, cy] rotation about (cx, cy), optional post-translation [.., dx, dy] */
    rot = null;
    /** 3/4 turn (Studio 13.12.): the part is treated as a sphere of radius R around cx; a = turn in rad (|a| < 0.75),
     *  z > 1 = sticks out in front (muzzle). Silhouette edges stay put, the front moves -> real turned head/body. null = off. */
    yw = null;
    constructor(g) {
      this.g = g;
    }
    P(x, y) {
      if (this.yw) {
        const w = this.yw, u = (x - w.cx) / w.R;
        if (Math.abs(u) < 1) {
          const th = Math.asin(u), H = Math.PI / 2, t2 = th + w.a * (1 - th / H * (th / H));
          x = w.cx + w.R * Math.sin(t2) + (w.z ? (w.z - 1) * w.R * Math.sin(w.a) * Math.cos(th) : 0);
        }
      }
      if (!this.rot) return [x, y];
      const r = this.rot, a = r[0], cx = r[1], cy = r[2], dx = r.length > 3 ? r[3] : 0, dy = r.length > 4 ? r[4] : 0, c = Math.cos(a), s = Math.sin(a);
      return [cx + (x - cx) * c - (y - cy) * s + dx, cy + (x - cx) * s + (y - cy) * c + dy];
    }
    path(pts, close) {
      const g = this.g;
      g.beginPath();
      pts.forEach((p, i) => {
        const [x, y] = this.P(p[0], p[1]);
        if (i) g.lineTo(x, y);
        else g.moveTo(x, y);
      });
      if (close) g.closePath();
    }
    /** filled shape with an ink outline; fill=null draws the outline only */
    poly(pts, fill, ol) {
      const g = this.g, w = ol ?? this.ol;
      this.path(pts, true);
      if (fill) {
        g.fillStyle = fill;
        g.fill();
      }
      if (w) {
        g.lineWidth = w;
        g.strokeStyle = INK;
        g.lineJoin = "round";
        g.stroke();
      }
    }
    ell(cx, cy, rx, ry, fill, ol, a0 = 0, a1 = 360, rot = 0) {
      this.poly(ellPts(cx, cy, rx, ry, a0, a1, rot), fill, ol);
    }
    /** thick round-capped limb with an ink rim (effects, rope) */
    line(pts, fill, w, ink2 = true) {
      const g = this.g;
      g.lineCap = "round";
      g.lineJoin = "round";
      if (ink2) {
        this.path(pts, false);
        g.strokeStyle = INK;
        g.lineWidth = w + 2 * this.ol * 0.9;
        g.stroke();
      }
      this.path(pts, false);
      g.strokeStyle = fill;
      g.lineWidth = w;
      g.stroke();
    }
    stroke(pts, w, fill = INK) {
      const g = this.g;
      g.lineCap = "round";
      g.lineJoin = "round";
      this.path(pts, false);
      g.strokeStyle = fill;
      g.lineWidth = w;
      g.stroke();
    }
    arc(cx, cy, rx, ry, a0, a1, w, fill = INK) {
      const pts = [];
      for (let i = 0; i <= 24; i++) pts.push([cx + rx * Math.cos(rad(a0 + (a1 - a0) * i / 24)), cy + ry * Math.sin(rad(a0 + (a1 - a0) * i / 24))]);
      this.stroke(pts, w, fill);
    }
    dot(cx, cy, r, fill = INK) {
      const [x, y] = this.P(cx, cy);
      this.g.beginPath();
      this.g.arc(x, y, r, 0, Math.PI * 2);
      this.g.fillStyle = fill;
      this.g.fill();
    }
    /** draw with a closed shape as clip */
    clip(pts, fn) {
      const g = this.g;
      g.save();
      this.path(pts, true);
      g.clip();
      fn();
      g.restore();
    }
    /** flat fill + soft crescent on the side away from the light (light = canvas angle the light comes FROM).
     *  Radial ramp centred `shift` R toward the light: flat out to ~0.6 R on the far side, full shadow by ~0.8 R. */
    shadedFill(pts, base, shadow, light, R, shift = 0.45, r0 = 1.05, r1 = 1.25) {
      const g = this.g, n = pts.length;
      let cx = 0, cy = 0;
      for (const [x, y] of pts) {
        cx += x / n;
        cy += y / n;
      }
      const [gx, gy] = this.P(cx + Math.cos(light) * shift * R, cy + Math.sin(light) * shift * R);
      const gr = g.createRadialGradient(gx, gy, 0, gx, gy, r1 * R);
      gr.addColorStop(0, base);
      gr.addColorStop(r0 / r1, base);
      gr.addColorStop(1, shadow);
      this.path(pts, true);
      g.fillStyle = gr;
      g.fill();
    }
    /** broad gradient across a shape along the light: lit edge = base, far edge = shadow (torsos, coats) */
    gradFill(pts, base, shadow, light, flat2 = 0.22) {
      const g = this.g, dx = Math.cos(light), dy = Math.sin(light), n = pts.length;
      let cx = 0, cy = 0, lo = Infinity, hi = -Infinity;
      for (const [x, y] of pts) {
        cx += x / n;
        cy += y / n;
        const d = x * dx + y * dy;
        lo = Math.min(lo, d);
        hi = Math.max(hi, d);
      }
      const dc = cx * dx + cy * dy;
      const [ax, ay] = this.P(cx + dx * (hi - dc), cy + dy * (hi - dc)), [bx, by] = this.P(cx + dx * (lo - dc), cy + dy * (lo - dc));
      const gr = g.createLinearGradient(ax, ay, bx, by);
      gr.addColorStop(0, base);
      gr.addColorStop(flat2, base);
      gr.addColorStop(1, shadow);
      this.path(pts, true);
      g.fillStyle = gr;
      g.fill();
    }
    /** thick-thin ink ring: w(θ) = w0 (1 + k cos(θ − thick)), θ from the contour centroid (canvas angles) */
    inkRing(pts, w0, thick, k = 0.45, col = INK) {
      const n = pts.length;
      let cx = 0, cy = 0;
      for (const [x, y] of pts) {
        cx += x / n;
        cy += y / n;
      }
      const out = [], inn = [];
      pts.forEach((q, i) => {
        const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n];
        let nx = b[1] - a[1], ny = a[0] - b[0];
        const l = Math.hypot(nx, ny) || 1;
        nx /= l;
        ny /= l;
        const h = 0.5 * w0 * (1 + k * Math.cos(Math.atan2(q[1] - cy, q[0] - cx) - thick));
        out.push([q[0] + nx * h, q[1] + ny * h]);
        inn.push([q[0] - nx * h, q[1] - ny * h]);
      });
      const g = this.g;
      const trace = (r) => {
        r.forEach(([x0, y0], i) => {
          const [x, y] = this.P(x0, y0);
          if (i) g.lineTo(x, y);
          else g.moveTo(x, y);
        });
        g.closePath();
      };
      g.beginPath();
      trace(out);
      trace(inn.reverse());
      g.fillStyle = col;
      g.fill("evenodd");
    }
    /** flat strap with a thin ink rim (cross belts, sash, rifle, handles) */
    band(pts, fill, w, rim, cap = "butt") {
      const g = this.g;
      g.lineCap = cap;
      g.lineJoin = "round";
      this.path(pts, false);
      g.strokeStyle = INK;
      g.lineWidth = w + 2 * rim;
      g.stroke();
      this.path(pts, false);
      g.strokeStyle = fill;
      g.lineWidth = w;
      g.stroke();
      g.lineCap = "round";
    }
  };
  var ellPts = (cx, cy, rx, ry, a0 = 0, a1 = 360, rot = 0, n = 48) => {
    const r = rad(rot), pts = [];
    for (let i = 0; i <= n; i++) {
      const a = rad(a0 + (a1 - a0) * i / n), x = rx * Math.cos(a), y = ry * Math.sin(a);
      pts.push([cx + x * Math.cos(r) - y * Math.sin(r), cy + x * Math.sin(r) + y * Math.cos(r)]);
    }
    return pts;
  };
  var DEF_LIGHT = rad(-120);

  // ../../lib/dog_dev.ts
  var MOCHI = {
    fur: "#f59a45",
    furSh: "#d9773a",
    furDeep: "#b45d26",
    cream: "#fff4e2",
    creamSh: "#efd8bd",
    earIn: "#f6c3a6",
    nose: "#2a1a24",
    tongue: "#f27c86",
    mouth: "#5a1e28",
    teal: "#1fb0a0",
    tealSh: "#14857a",
    blush: "#ff7f9a",
    white: "#ffffff",
    pink: "#ff6fa5",
    pinkSh: "#e04d88",
    petal: "#ffd23f",
    iris: "#6e3418",
    irisLt: "#c4732f",
    pad: "#ff9fb4"
  };
  var C = MOCHI;
  var PLAIN = false;
  var GREY = 0;
  var PUP = 0;
  var TONGUE = 0;
  var TSWAY = 0;
  var PK = () => 1 - 0.24 * PUP;
  var HF = () => 1 + 0.16 * PUP;
  var OL = 11;
  var ANCH = {};
  var mark = (p, name, x, y) => {
    const [px, py] = p.P(x, y);
    const m = p.g.getTransform();
    ANCH[name] = [m.a * px + m.c * py + m.e, m.b * px + m.d * py + m.f];
  };
  var sstep = (a, b, x) => {
    const t = Math.max(0, Math.min(1, (x - a) / (b - a)));
    return t * t * (3 - 2 * t);
  };
  var rad2 = (d) => d * Math.PI / 180;
  var spline = (cp, closed = true, n = 16) => {
    const out = [], N = cp.length, m = closed ? N : N - 1;
    const at = (i) => closed ? cp[(i + N) % N] : cp[Math.max(0, Math.min(N - 1, i))];
    for (let i = 0; i < m; i++) {
      const p0 = at(i - 1), p1 = at(i), p2 = at(i + 1), p3 = at(i + 2);
      for (let k = 0; k < n; k++) {
        const t = k / n, t2 = t * t, t3 = t2 * t;
        out.push([0, 1].map((j) => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
      }
    }
    if (!closed) out.push(cp[N - 1]);
    return out;
  };
  var ell = (cx, cy, rx, ry, rot = 0, n = 72) => {
    const r = rad2(rot), o = [];
    for (let i = 0; i < n; i++) {
      const a = i / n * Math.PI * 2, x = rx * Math.cos(a), y = ry * Math.sin(a);
      o.push([cx + x * Math.cos(r) - y * Math.sin(r), cy + x * Math.sin(r) + y * Math.cos(r)]);
    }
    return o;
  };
  var part = (p, pts, base, sh, light, R, ol = OL) => {
    p.shadedFill(pts, base, sh, light, R, 0.5, 1, 1.35);
    if (ol) p.poly(pts, null, ol);
  };
  var flat = (p, pts, col, ol = 0) => p.poly(pts, col, ol);
  var inside = (p, clipPts, fn) => p.clip(clipPts, fn);
  var frost = (p, cx, cy, s, side) => {
    if (GREY <= 0.01) return;
    const g = p.g, k = GREY;
    const blob = (x, y, rx, ry, a) => {
      const [px, py] = p.P(x, y);
      const gr = g.createRadialGradient(px, py, 0, px, py, rx);
      gr.addColorStop(0, `rgba(242,238,234,${a})`);
      gr.addColorStop(0.62, `rgba(236,231,226,${a * 0.75})`);
      gr.addColorStop(1, "rgba(236,231,226,0)");
      g.save();
      g.translate(px, py);
      g.scale(1, ry / rx);
      g.translate(-px, -py);
      g.fillStyle = gr;
      g.beginPath();
      g.arc(px, py, rx, 0, 7);
      g.fill();
      g.restore();
    };
    if (!side) {
      blob(cx, cy + 66 * s, 200 * s * (0.6 + 0.4 * k), 132 * s, 1 * k);
      for (const sd of [-1, 1]) blob(cx + sd * 82 * s, cy - 62 * s, 52 * s, 30 * s, 0.75 * k);
      blob(cx, cy - 20 * s, 40 * s, 60 * s, 0.6 * k);
      const ticks = [[-150, 20], [-130, 70], [-170, 60], [150, 20], [130, 70], [170, 60], [-110, -40], [110, -40]];
      for (const [dx, dy] of ticks) p.stroke([[cx + dx * s, cy + dy * s], [cx + (dx + Math.sign(dx) * 14) * s, cy + (dy + 16) * s]], 4 * s, `rgba(255,255,255,${0.8 * k})`);
    } else {
      blob(cx + 120 * s, cy + 40 * s, 120 * s * (0.6 + 0.4 * k), 90 * s, 0.9 * k);
      blob(cx + 50 * s, cy - 62 * s, 46 * s, 26 * s, 0.7 * k);
    }
  };
  var SHUT = ["happy", "joy", "sleep", "content", "chew", "scream", "grin"];
  var eyes = (p, F, expr, blink, look, lookY = 0, wet = 0) => {
    const { cx, cy, s } = F, ex = 82 * s, ey = cy - 2 * s, r = 40 * s;
    const xs = F.side ? [cx + 50 * s] : [cx - ex, cx + ex];
    if (expr === "think") lookY = Math.min(lookY, -0.8), look = look || 0.6;
    for (const [i, x0] of xs.entries()) {
      const x = x0, sd = F.side ? 1 : i ? 1 : -1;
      const shut = blink >= 1 || SHUT.includes(expr);
      if (expr === "dizzy") {
        const sp = [];
        for (let t = 0; t < 28; t++) sp.push([x + Math.cos(t * 0.62 + i * 3) * t * 1.1 * s, ey + Math.sin(t * 0.62 + i * 3) * t * 1.1 * s]);
        p.stroke(sp, 6.5 * s, INK);
        continue;
      }
      if (shut) {
        if (expr === "sleep") p.arc(x, ey - 4 * s, 24 * s, 12 * s, 20, 160, 8 * s, INK);
        else if (expr === "chew" || expr === "scream") {
          const k = expr === "scream" ? 1.15 : 1;
          p.stroke([[x - 22 * s * sd * k, ey - 16 * s * k], [x + 16 * s * sd * k, ey], [x - 22 * s * sd * k, ey + 16 * s * k]], 9 * s);
        } else {
          p.arc(x, ey + 12 * s, 25 * s, 21 * s, 200, 340, 9 * s, INK);
          if (!F.side || sd > 0) p.stroke([[x + sd * 24 * s, ey + 2 * s], [x + sd * 36 * s, ey - 8 * s]], 6 * s);
        }
        continue;
      }
      if (expr === "shock") {
        p.ell(x, ey, 32 * s, 35 * s, C.white, 6 * s);
        p.dot(x + look * 4 * s, ey + 2 * s + lookY * 4 * s, 10 * s, INK);
        continue;
      }
      const big = expr === "innocent" || expr === "wow" ? 1.15 : expr === "huh" ? i ? 0.9 : 1.08 : 1;
      const R = r * big, RY = R * 1.12;
      const shape = ell(x, ey, R, RY);
      p.poly(shape, INK, 0);
      const ix = x + look * 7 * s, iy = ey + lookY * 7 * s;
      p.clip(shape, () => {
        p.ell(ix, iy + 4 * s, R * 0.8, RY * 0.8, C.iris, 0);
        p.ell(ix, iy + RY * 0.42, R * 0.62, RY * 0.36, C.irisLt, 0);
        p.ell(ix, iy + 2 * s, R * 0.42, RY * 0.44, INK, 0);
      });
      if (expr === "wow") {
        const star = (sx, sy, k) => {
          const pts = [];
          for (let q = 0; q < 8; q++) {
            const a2 = q * Math.PI / 4, rr = q % 2 ? k * 0.32 : k;
            pts.push([sx + Math.cos(a2) * rr, sy + Math.sin(a2) * rr]);
          }
          p.poly(pts, C.white, 0);
        };
        star(x - 12 * s, ey - 12 * s, 20 * s);
        star(x + 13 * s, ey + 14 * s, 9 * s);
      } else {
        if (wet > 0) {
          p.clip(shape, () => {
            const g = p.g;
            g.save();
            const top = ey + RY * (0.62 - 0.5 * wet), bot = ey + RY * 1.1;
            const gr = g.createLinearGradient(0, top, 0, bot);
            gr.addColorStop(0, "rgba(170,225,255,0)");
            gr.addColorStop(0.25, `rgba(170,225,255,${0.32 * wet})`);
            gr.addColorStop(1, `rgba(220,245,255,${0.72 * wet})`);
            g.fillStyle = gr;
            g.fillRect(x - R * 1.3, top, R * 2.6, bot - top);
            g.restore();
            p.arc(x, top - RY * 0.35, R * 0.86, RY * 0.5, 22, 158, 5 * s * wet, "#ffffff");
            const g2 = p.g;
            g2.save();
            g2.globalAlpha = 0.45 * wet;
            p.arc(x, top - RY * 0.2, R * 0.7, RY * 0.5, 40, 140, 3 * s, "#ffffff");
            g2.restore();
          });
          p.dot(x + 16 * s * big, ey + RY * (0.72 - 0.3 * wet), 4.5 * s * big * wet, C.white);
          p.dot(x - 6 * s * big, ey + RY * (0.82 - 0.3 * wet), 3 * s * big * wet, C.white);
          p.dot(x + 6 * s * big, ey - 24 * s * big, 5 * s * big * wet, C.white);
        }
        const gl = 1 + 0.35 * wet;
        p.dot(x - 13 * s * big + look * 3 * s, ey - 14 * s * big + lookY * 3 * s, 13 * s * big * gl, C.white);
        p.dot(x + 13 * s * big + look * 2 * s, ey + 13 * s * big, 6 * s * big, C.white);
        p.dot(x - 20 * s * big, ey + 6 * s * big, 3 * s * big, C.white);
      }
      const lid = Math.max(blink, expr === "sick" ? 0.55 : expr === "sneaky" || expr === "smug" ? 0.45 : expr === "guilty" ? 0.3 : 0);
      if (lid > 0) {
        const top = ey - RY * 1.05, cut = top + lid * 2.1 * RY;
        const tilt = expr === "sneaky" || expr === "smug" ? -sd * 8 * s : expr === "sick" || expr === "guilty" ? -sd * 9 * s : 0;
        p.clip(ell(x, ey, R + 1, RY + 1), () => {
          p.poly([[x - 50 * s, top - 30 * s], [x + 50 * s, top - 30 * s], [x + 50 * s, cut - tilt], [x - 50 * s, cut + tilt]], C.fur, 0);
        });
        p.stroke([[x - (R + 4 * s), cut + tilt * 1.1], [x + (R + 4 * s), cut - tilt * 1.1]], 7 * s);
      }
      if (wet > 0.02 && lid < 0.6) {
        const g = p.g;
        g.save();
        g.globalAlpha = Math.min(1, wet * 1.4);
        p.arc(x, ey + 2 * s, R + 4 * s, RY + 5 * s, 28, 152, (4 + 6 * wet) * s, "#bde9ff");
        p.arc(x, ey + 1 * s, R + 2 * s, RY + 3 * s, 55, 125, 2.6 * s * wet, "#ffffff");
        g.restore();
      }
      if (lid < 0.9) {
        const ly = ey - RY * 0.55 + lid * RY;
        p.stroke([[x + sd * R * 0.82, ly], [x + sd * (R + 14 * s), ly - 12 * s]], 6 * s);
        p.stroke([[x + sd * R * 0.95, ly + 16 * s], [x + sd * (R + 15 * s), ly + 10 * s]], 5 * s);
      }
    }
  };
  var BROW = {
    shock: [1, 0.2],
    wow: [1, 0],
    innocent: [0.5, 0.6],
    guilty: [0.3, 1],
    sick: [0.1, 1],
    sneaky: [-0.5, -1],
    smug: [-0.2, -0.8],
    think: [0.6, 0.5],
    huh: [0.6, 0],
    scream: [0.8, 0.9],
    joy: [0.3, 0],
    grin: [0.1, -0.4],
    dizzy: [0.4, 0.6],
    talk: [0.2, 0]
  };
  var brows = (p, F, expr, o) => {
    const { cx, cy, s } = F, d = BROW[expr] ?? [0, 0];
    const up = o.brow ?? d[0], tl = o.browTilt ?? d[1];
    const xs = F.side ? [[cx + 56 * s, 1]] : [[cx - 76 * s, -1], [cx + 76 * s, 1]];
    for (const [x, sd] of xs) {
      const uu = expr === "huh" && o.brow === void 0 ? sd > 0 ? 1.2 : -0.4 : up;
      const y = cy - 74 * s - uu * 18 * s;
      const rot = sd * (-8 + tl * 22);
      p.ell(x, y, 23 * s, 13 * s, C.cream, 0, 0, 360, F.side ? -10 + tl * 18 : rot);
      p.ell(x, y, 23 * s, 13 * s, null, 3.5 * s, 0, 360, F.side ? -10 + tl * 18 : rot);
    }
  };
  var muzzle = (p, F, expr0, chew, open = 0.6) => {
    const { cx, cy, s } = F;
    let expr = expr0;
    if (F.side) {
      if (expr === "talk") expr = open > 0.12 ? "joy" : "happy";
      else if (expr === "grin") expr = "joy";
      else if (expr === "scream" || expr === "wow" || expr === "huh") expr = "shock";
      else if (expr === "smug" || expr === "think") expr = "content";
    }
    const mx = F.side ? cx + 140 * s : cx, my = cy + (F.side ? 40 : 52) * s;
    const nose = F.side ? spline([[mx + 22 * s, my - 22 * s], [mx + 40 * s, my - 18 * s], [mx + 38 * s, my - 2 * s], [mx + 18 * s, my - 4 * s]]) : spline([[mx - 24 * s, my - 18 * s], [mx + 24 * s, my - 18 * s], [mx + 14 * s, my + 2 * s], [mx, my + 8 * s], [mx - 14 * s, my + 2 * s]]);
    p.poly(nose, C.nose, 0);
    if (!F.side) p.ell(mx - 8 * s, my - 11 * s, 7 * s, 4 * s, "#6b5560", 0);
    const nx = F.side ? mx + 26 * s : mx, ny = my + (F.side ? -2 : 8) * s, w = 6 * s;
    if (!F.side && expr === "bark") {
      expr = "talk";
      open = Math.max(open, 0.75);
    }
    if (F.side && expr === "bark") {
      const m = Math.max(0.2, Math.min(1, open));
      const o = spline([[nx + 8 * s, ny + 6 * s], [nx - 36 * s, ny + 12 * s], [nx - 80 * s, ny + 24 * s], [nx - 44 * s, ny + (30 + 44 * m) * s], [nx - 2 * s, ny + (22 + 76 * m) * s]]);
      p.poly(o, C.mouth, 0);
      p.clip(o, () => p.ell(nx - 30 * s, ny + (30 + 70 * m) * s, 34 * s, 22 * s, C.tongue, 0));
      p.poly([[nx - 6 * s, ny + 8 * s], [nx - 20 * s, ny + 9 * s], [nx - 13 * s, ny + 26 * s]], C.white, 0);
      p.poly(o, null, w);
      return;
    }
    if (F.side && expr0 === "talk") {
      const m = Math.max(0, Math.min(1, open));
      if (m < 0.1) {
        p.stroke(spline([[nx - 2 * s, ny + 16 * s], [nx - 30 * s, ny + 22 * s], [nx - 58 * s, ny + 18 * s]], false, 6), w);
        return;
      }
      const o = spline([[nx + 4 * s, ny + 10 * s], [nx - 30 * s, ny + 16 * s], [nx - 64 * s, ny + 20 * s], [nx - 40 * s, ny + (24 + 38 * m) * s], [nx - 4 * s, ny + (18 + 58 * m) * s]]);
      p.poly(o, C.mouth, 0);
      p.clip(o, () => p.ell(nx - 26 * s, ny + (26 + 54 * m) * s, 28 * s, 18 * s, C.tongue, 0));
      p.poly(o, null, w);
      return;
    }
    if (!F.side && expr === "talk" && open < 0.1) expr = "content";
    if (!F.side && (expr === "talk" || expr === "grin" || expr === "scream")) {
      const m = expr === "grin" ? 0.75 : expr === "scream" ? 1.6 : Math.max(0.15, Math.min(1, open));
      const hw = (expr === "grin" ? 36 : expr === "scream" ? 30 : 22 + 8 * m) * s, h = (10 + 40 * m) * s;
      const o = expr === "grin" ? spline([[nx - hw, ny + 6 * s], [nx, ny + 14 * s], [nx + hw, ny + 6 * s], [nx + hw * 0.6, ny + h * 0.9], [nx, ny + h + 10 * s], [nx - hw * 0.6, ny + h * 0.9]]) : spline([[nx - hw, ny + 12 * s], [nx, ny + 14 * s], [nx + hw, ny + 12 * s], [nx + hw * 0.8, ny + 12 * s + h * 0.7], [nx, ny + 14 * s + h], [nx - hw * 0.8, ny + 12 * s + h * 0.7]]);
      p.poly(o, C.mouth, 0);
      p.clip(o, () => p.ell(nx, ny + 18 * s + h, hw * 0.75, 6 * s + h * 0.42, C.tongue, 0));
      if (expr === "grin") p.poly([[nx - 22 * s, ny + 10 * s], [nx - 12 * s, ny + 11 * s], [nx - 17 * s, ny + 22 * s]], C.white, 0);
      p.poly(o, null, w);
      p.stroke([[nx, ny], [nx, ny + 12 * s]], w);
      return;
    }
    if (!F.side && expr === "wow") {
      p.stroke([[nx, ny], [nx, ny + 10 * s]], w);
      p.ell(nx, ny + 28 * s, 13 * s, 16 * s, C.mouth, w);
      return;
    }
    if (!F.side && expr === "huh") {
      p.stroke([[nx, ny], [nx, ny + 10 * s]], w);
      p.ell(nx + 8 * s, ny + 26 * s, 10 * s, 8 * s, C.mouth, w * 0.9, 0, 360, -15);
      return;
    }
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
      const o = F.side ? spline([[nx - 4 * s, ny + 16 * s], [nx - 10 * s, ny + 40 * s], [nx - 40 * s, ny + 44 * s], [nx - 62 * s, ny + 22 * s]]) : spline([[nx - 30 * s, ny + 10 * s], [nx + 30 * s, ny + 10 * s], [nx + 20 * s, ny + 40 * s], [nx, ny + 48 * s], [nx - 20 * s, ny + 40 * s]]);
      p.poly(o, C.mouth, 0);
      p.clip(o, () => p.ell(F.side ? nx - 30 * s : nx, ny + 46 * s, 20 * s, 16 * s, C.tongue, 0));
      p.poly(o, null, w);
      if (TONGUE > 0.02) {
        const k = TONGUE, tx = F.side ? nx - 28 * s : nx, ty = F.side ? ny + 38 * s : ny + 40 * s, sw = TSWAY * 6 * s;
        const tg = spline([[tx - 15 * s, ty], [tx + 15 * s, ty], [tx + 16 * s + sw, ty + (14 + 22 * k) * s], [tx + sw, ty + (22 + 26 * k) * s], [tx - 16 * s + sw, ty + (14 + 22 * k) * s]]);
        p.poly(tg, C.tongue, w * 0.8);
        p.stroke([[tx + sw * 0.3, ty + 6 * s], [tx + sw * 0.7, ty + (14 + 18 * k) * s]], 3 * s, mix(C.tongue, INK, 0.35));
      }
      if (!F.side) p.stroke([[nx, ny], [nx, ny + 10 * s]], w);
      return;
    }
    if (expr === "shock") {
      p.ell(F.side ? nx - 14 * s : nx, ny + 24 * s, 12 * s, 16 * s, C.mouth, w);
      return;
    }
    if (expr === "chew") {
      const c = Math.sin(chew * Math.PI * 2);
      p.stroke([[nx, ny], [nx, ny + 8 * s]], w);
      const q = 6 * c * s;
      p.stroke([[nx - 28 * s, ny + 12 * s - q], [nx - 12 * s, ny + 20 * s + q], [nx, ny + 12 * s], [nx + 12 * s, ny + 20 * s + q], [nx + 28 * s, ny + 12 * s - q]], w);
      return;
    }
    if (expr === "sick" || expr === "guilty" || expr === "dizzy") {
      p.stroke([[nx, ny], [nx, ny + 10 * s]], w);
      const wv = [];
      for (let i = 0; i <= 10; i++) wv.push([nx - 24 * s + i * 4.8 * s, ny + 22 * s + 4 * s * Math.sin(i * 1.4)]);
      p.stroke(wv, w * 0.9);
      if (expr === "dizzy") p.ell(nx + 14 * s, ny + 34 * s, 8 * s, 11 * s, C.tongue, 4 * s);
      return;
    }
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
  var flower = (p, x, y, s, rot = 0) => {
    for (let k = 0; k < 5; k++) {
      const a = rot + k / 5 * Math.PI * 2;
      p.ell(x + Math.cos(a) * 20 * s, y + Math.sin(a) * 20 * s, 17 * s, 14 * s, C.pink, 5 * s, 0, 360, a * 180 / Math.PI);
    }
    p.ell(x, y, 12 * s, 12 * s, C.petal, 4 * s);
    p.dot(x - 6 * s, y - 6 * s, 4 * s, C.white);
  };
  var headFront = (p, cx, cy, s, o, light) => {
    const expr = o.expr ?? "happy", ear = o.ear ?? 0, F = { cx, cy, s, side: false };
    for (const sd of [-1, 1]) {
      const back = Math.max(-0.4, Math.min(1, ear)) * 0.35;
      const folded = sd > 0 && !PLAIN ? 1 - (o.fold ?? 0) : 0;
      const base0 = [cx + sd * 70 * s, cy - 110 * s], base1 = [cx + sd * 172 * s, cy - 58 * s];
      const tip = [cx + sd * (156 + 80 * back - 22 * PUP) * s, cy - (238 - 100 * back - 40 * folded - 46 * PUP) * s];
      const e = spline([base0, [tip[0] - sd * 20 * s, tip[1] + 10 * s], tip, [tip[0] + sd * 8 * s, tip[1] + 22 * s], base1, [cx + sd * 120 * s, cy - 70 * s]]);
      part(p, e, C.fur, C.furSh, light, 120 * s);
      const ei = spline([[cx + sd * 95 * s, cy - 105 * s], [tip[0] - sd * 6 * s, tip[1] + 30 * s], [cx + sd * 150 * s, cy - 72 * s]]);
      flat(p, ei, C.earIn);
      if (folded > 0.05) {
        const k = folded;
        const fl = spline([
          [tip[0] - sd * 38 * s, tip[1] + 14 * s],
          [tip[0] - sd * 6 * s, tip[1] - 8 * s],
          [tip[0] + sd * 30 * s, tip[1] + 12 * s],
          [tip[0] + sd * (18 + 12 * k) * s, tip[1] + (40 + 44 * k) * s],
          [tip[0] - sd * 6 * s, tip[1] + (36 + 30 * k) * s],
          [tip[0] - sd * 22 * s, tip[1] + 30 * s]
        ], true, 14);
        part(p, fl, C.fur, C.furDeep, light + Math.PI, 60 * s, OL * 0.9);
      } else p.stroke([[tip[0] - sd * 4 * s, tip[1] + 44 * s], [tip[0] - sd * 18 * s, tip[1] + 74 * s]], 4 * s, mix(C.earIn, INK, 0.25));
    }
    const hp = spline([
      [cx, cy - 150 * s],
      [cx + 95 * s, cy - 138 * s],
      [cx + 165 * s, cy - 70 * s],
      [cx + 190 * s, cy + 10 * s],
      [cx + 205 * s, cy + 52 * s],
      [cx + 178 * s, cy + 70 * s],
      [cx + 150 * s, cy + 112 * s],
      [cx + 70 * s, cy + 140 * s],
      [cx, cy + 146 * s],
      [cx - 70 * s, cy + 140 * s],
      [cx - 150 * s, cy + 112 * s],
      [cx - 178 * s, cy + 70 * s],
      [cx - 205 * s, cy + 52 * s],
      [cx - 190 * s, cy + 10 * s],
      [cx - 165 * s, cy - 70 * s],
      [cx - 95 * s, cy - 138 * s]
    ], true, 14);
    p.shadedFill(hp, C.fur, C.furSh, light, 190 * s, 0.4, 1, 1.3);
    inside(p, hp, () => {
      const m = spline([
        [cx, cy - 12 * s],
        [cx + 26 * s, cy + 2 * s],
        [cx + 60 * s, cy + 10 * s],
        [cx + 130 * s, cy + 6 * s],
        [cx + 215 * s, cy + 30 * s],
        [cx + 200 * s, cy + 160 * s],
        [cx, cy + 170 * s],
        [cx - 200 * s, cy + 160 * s],
        [cx - 215 * s, cy + 30 * s],
        [cx - 130 * s, cy + 6 * s],
        [cx - 60 * s, cy + 10 * s],
        [cx - 26 * s, cy + 2 * s]
      ], true, 14);
      p.shadedFill(m, C.cream, C.creamSh, light, 200 * s, 0.4, 1, 1.4);
      p.ell(cx, cy + 74 * s, 78 * s, 56 * s, C.cream, 0);
      p.arc(cx, cy + 74 * s, 78 * s, 56 * s, 20, 160, 3.5 * s, mix(C.creamSh, INK, 0.25));
      frost(p, cx, cy, s, false);
      for (const sd of [-1, 1]) {
        p.ell(cx + sd * 128 * s, cy + 44 * s, 30 * s, 16 * s, mix(C.cream, C.blush, 0.75), 0);
        for (const k of [-1, 0, 1]) p.stroke([[cx + sd * 128 * s + k * 12 * s - 3 * s, cy + 40 * s], [cx + sd * 128 * s + k * 12 * s + 3 * s, cy + 48 * s]], 3 * s, mix(C.blush, INK, 0.2));
      }
    });
    p.inkRing(hp, OL * 1.05, rad2(70), 0.5);
    if (!PLAIN) flower(p, cx - 132 * s, cy - 122 * s, s * 1.45, 0.3);
    brows(p, F, o.eyeExpr ?? expr, o);
    eyes(p, F, o.eyeExpr ?? expr, o.blink ?? 0, o.look ?? 0, o.lookY ?? 0, o.wet ?? 0);
    {
      const yw0 = p.yw;
      if (yw0) p.yw = { ...yw0, z: 1.28 };
      muzzle(p, F, expr, o.chew ?? 0, o.mouth ?? 0.6);
      p.yw = yw0;
    }
    mark(p, "nose", cx, cy + 40 * s);
    mark(p, "head", cx, cy - 150 * s);
    mark(p, "face", cx, cy);
    mark(p, "earL", cx - 150 * s, cy - 210 * s);
    mark(p, "earR", cx + 150 * s, cy - 190 * s);
    if (expr === "chew") {
      p.ell(cx + 112 * s, cy + 70 * s, 30 * s, 22 * s, mix(C.cream, C.creamSh, 0.25), 0);
      p.arc(cx + 112 * s, cy + 70 * s, 30 * s, 22 * s, -30, 120, 4.5 * s, mix(C.creamSh, INK, 0.35));
    }
    if (expr === "sick") {
      p.poly(spline([[cx + 178 * s, cy - 100 * s], [cx + 196 * s, cy - 62 * s], [cx + 178 * s, cy - 48 * s], [cx + 162 * s, cy - 62 * s]]), "#a9dcff", 4 * s);
    }
    return hp;
  };
  var bandana = (p, cx, top, s, light, flap = 0) => {
    const f = flap * 26 * s;
    const b = spline([[cx - 150 * s, top], [cx, top + 22 * s], [cx + 150 * s, top], [cx + 70 * s + f * 0.5, top + 80 * s], [cx + f, top + 140 * s - Math.abs(f) * 0.3], [cx - 70 * s + f * 0.5, top + 80 * s]], true, 14);
    part(p, b, C.teal, C.tealSh, light, 140 * s, OL * 0.9);
    const px = cx + f * 0.45, py = top + 66 * s;
    p.ell(px, py + 8 * s, 15 * s, 12 * s, C.white, 0);
    for (const [dx, dy] of [[-17, -10], [-6, -20], [6, -20], [17, -10]]) p.ell(px + dx * s, py + dy * s, 5.5 * s, 7 * s, C.white, 0);
    p.stroke([[cx + 150 * s, top - 2 * s], [cx + 172 * s, top - 14 * s]], 14 * s, C.tealSh);
  };
  var turn = (p, a, x, y, fn) => {
    if (!a) {
      fn();
      return;
    }
    const g = p.g;
    g.save();
    g.translate(x, y);
    g.rotate(a);
    g.translate(-x, -y);
    fn();
    g.restore();
  };
  var frontLeg = (p, x, light, raise, sd) => {
    const piv = [x, 742];
    turn(p, -sd * rad2(150) * raise, piv[0], piv[1], () => {
      const leg = spline([[x - 36, 760], [x + 36, 760], [x + 38, 940], [x + 40, 968], [x, 976], [x - 40, 968], [x - 38, 940]]);
      part(p, leg, C.cream, C.creamSh, light, 60, OL * 0.9);
      if (raise > 0.35) {
        p.ell(x, 950, 20, 15, C.pad, 4);
        for (const dx of [-24, -8, 8, 24]) p.ell(x + dx, 926 - Math.abs(dx) * 0.25, 7, 8, C.pad, 3);
      } else {
        p.stroke([[x - 10, 958], [x - 10, 972]], 5);
        p.stroke([[x + 10, 958], [x + 10, 972]], 5);
      }
    });
  };
  var raisedPaw = (p, x, light, raise) => {
    const piv = [x, 742], a = -rad2(140) * sstep(0, 1, raise), k = sstep(0.18, 0.62, raise);
    const bot = 968 - 58 * k;
    turn(p, a, piv[0], piv[1], () => {
      const leg = spline([[x - 40, 756], [x + 40, 756], [x + 42, 880], [x + 42, bot - 12], [x, bot + 6], [x - 42, bot - 12], [x - 42, 880]]);
      part(p, leg, C.cream, C.creamSh, light, 62, OL * 0.9);
      if (k < 0.5) {
        p.stroke([[x - 10, bot - 12], [x - 10, bot + 2]], 5);
        p.stroke([[x + 10, bot - 12], [x + 10, bot + 2]], 5);
      }
    });
    const ca = Math.cos(a), sa = Math.sin(a), ex = piv[0] + 0 * ca - (bot - 8 - piv[1]) * sa, ey = piv[1] + 0 * sa + (bot - 8 - piv[1]) * ca;
    if (k > 0.01) {
      const g = p.g, s = 1.14 * k, tilt = a * 0.25;
      const lobes = [[0, 14, 44, 38], [-36, -24, 19, 22], [-13, -43, 20, 23], [13, -43, 20, 23], [36, -24, 19, 22]];
      const at = (dx, dy) => [ex + (dx * Math.cos(tilt) - dy * Math.sin(tilt)) * s, ey + (dx * Math.sin(tilt) + dy * Math.cos(tilt)) * s];
      const blob = (dx, dy, rx, ry, grow) => {
        const [cx2, cy2] = at(dx, dy);
        return ell(cx2, cy2, (rx + grow) * s, (ry + grow) * s, tilt * 180 / Math.PI, 48);
      };
      for (const [dx, dy, rx, ry] of lobes) p.poly(blob(dx, dy, rx, ry, OL * 0.45 / Math.max(s, 0.3)), INK, 0);
      for (const [dx, dy, rx, ry] of lobes) p.poly(blob(dx, dy, rx, ry, 0), C.cream, 0);
      p.poly(blob(14, 22, 28, 22, 0), mix(C.cream, C.creamSh, 0.55), 0);
      const mp = [[0, 4], [14, -2], [26, 10], [22, 28], [0, 34], [-22, 28], [-26, 10], [-14, -2]].map(([dx, dy]) => at(dx, dy + 6));
      p.poly(spline(mp), C.pad, 3.5 * s);
      for (const [dx, dy, rx, ry] of lobes.slice(1)) {
        const [cx2, cy2] = at(dx, dy + 3);
        p.poly(ell(cx2, cy2, rx * 0.5 * s, ry * 0.55 * s, tilt * 180 / Math.PI, 32), C.pad, 3 * s);
      }
      const gl = at(-8, 14);
      p.ell(gl[0], gl[1], 6 * s, 3.5 * s, "rgba(255,255,255,0.7)", 0);
      void g;
    }
    mark(p, "paw", ex, ey);
  };
  var sitFront = (p, o, light) => {
    const g0 = p.g, k0 = PK();
    if (PUP > 0) {
      g0.save();
      g0.translate(500, 975);
      g0.scale(k0, k0);
      g0.translate(-500, -975);
    }
    sitFront0(p, o, light);
    if (PUP > 0) g0.restore();
  };
  var hyK = () => 38;
  var sitFront0 = (p, o, light) => {
    const yaw = Math.max(-0.7, Math.min(0.7, o.yaw ?? 0)), YB = yaw ? { a: yaw * 0.75, cx: 500, R: 230 } : null;
    p.yw = YB;
    sitFront1(p, o, light, yaw, YB);
    p.yw = null;
  };
  var sitFront1 = (p, o, light, yaw, YB) => {
    const cx = 500, tail = o.tail ?? 0, two = Math.PI * 2, raise = Math.max(0, Math.min(1, o.paw ?? 0));
    const td = Math.max(-1, Math.min(1, o.tailDrop ?? 0));
    LY(p, "far", () => turn(p, rad2(16 * Math.sin(tail * two) + (td > 0 ? 62 * td : 18 * td)), 640, 770, () => {
      const tc = [712 - (td > 0 ? 40 * td : 0), 680 + (td > 0 ? 30 * td : 26 * td)];
      const t = ell(tc[0], tc[1], 96, 84, 10 * Math.sin(tail * two));
      part(p, t, C.fur, C.furSh, light, 90);
      p.ell(tc[0] - 6, tc[1] + 8, 48, 38, C.cream, 0);
      p.arc(tc[0] - 4, tc[1] + 4, 30, 22, 140, 420, 7, C.furSh);
    }));
    const hyN = Math.max(-1, Math.min(1, o.headY ?? 0)), tilt = rad2(o.tilt ?? 0), hy = hyN * (hyN < 0 ? 24 : hyK());
    LY(p, "body", () => {
      for (const sd of [-1, 1]) {
        const h = ell(cx + sd * 146, 885, 92, 80, sd * 10);
        part(p, h, C.fur, C.furSh, light, 92);
        const pw = ell(cx + sd * 182, 948, 52, 28);
        part(p, pw, C.cream, C.creamSh, light, 50, OL * 0.9);
      }
      {
        const chin0 = 352 + 146 * 1.24 + hy, rot = (x, y) => {
          const c = Math.cos(tilt), s2 = Math.sin(tilt), dx = x - cx, dy = y - 600;
          return [cx + dx * c - dy * s2, 600 + dx * s2 + dy * c];
        };
        const tl = rot(cx - 84, chin0 - 60), tr = rot(cx + 84, chin0 - 60), sl = [cx - 100, 592], sr = [cx + 100, 592];
        p.poly([[cx - 92, 650], sl, tl, tr, sr, [cx + 92, 650]], C.fur, 0);
        p.stroke([sl, tl], OL);
        p.stroke([sr, tr], OL);
      }
      const body = spline([[cx - 104, 580], [cx + 104, 580], [cx + 168, 720], [cx + 176, 872], [cx + 122, 962], [cx - 122, 962], [cx - 176, 872], [cx - 168, 720]]);
      part(p, body, C.fur, C.furSh, light, 180);
      inside(p, body, () => {
        const bib = spline([[cx - 98, 590], [cx + 98, 590], [cx + 96, 760], [cx + 62, 932], [cx, 972], [cx - 62, 932], [cx - 96, 760]]);
        p.shadedFill(bib, C.cream, C.creamSh, light, 140, 0.4);
        for (const [dx, dy] of [[-30, 700], [0, 716], [30, 700]]) p.stroke([[cx + dx - 8, dy], [cx + dx, dy + 14], [cx + dx + 8, dy]], 4, C.creamSh);
      });
      p.poly(body, null, OL);
      frontLeg(p, cx - 58, light, 0, -1);
      mark(p, "pawL", cx - 58, 975);
      mark(p, "pawR0", cx + 58, 975);
      if (raise < 0.5) raisedPaw(p, cx + 58, light, raise);
    });
    LY(p, "near", () => {
      turn(p, tilt, cx, 600, () => {
        if (!PLAIN) bandana(p, cx, 520 + hy * 0.45, 0.95, light, o.flap ?? 0);
        mark(p, "collar", cx, 560 + hy * 0.45);
        const hs = 1.24 * HF() / PK(), chin = 352 + 146 * 1.24 + hy;
        if (yaw) p.yw = { a: yaw, cx, R: 215 * hs };
        headFront(p, cx, chin - 146 * hs, hs, o, light);
        p.yw = YB;
      });
      if (raise >= 0.5) raisedPaw(p, cx + 58, light, raise);
    });
    mark(p, "chest", cx, 720);
  };
  var sideLeg = (p, hipX, hipY, footY, sw, lift, light, near, hind, name = "") => {
    const fx = hipX + sw, fy = footY - lift, w = hind ? 54 : 48;
    if (name) mark(p, name, fx, fy);
    const kx = (hipX + fx) / 2 + (hind ? -14 - 0.55 * lift : 8 + 0.55 * lift), ky = (hipY + fy) / 2 - 0.15 * lift;
    const col = near ? C.fur : mix(C.fur, C.furDeep, 0.45), sock = near ? C.cream : C.creamSh;
    const pts = spline([
      [hipX - w, hipY - 40],
      [hipX + w, hipY - 40],
      [kx + w * 0.8, ky],
      [fx + w * 0.62, fy - 34],
      [fx + w + 16, fy - 12],
      [fx + w + 6, fy + 2],
      [fx - w * 0.7, fy + 2],
      [fx - w * 0.72, fy - 30],
      [kx - w * 0.85, ky]
    ]);
    p.shadedFill(pts, col, C.furSh, light, 60, 0.4);
    p.clip(pts, () => p.poly([[fx - 90, fy - 82], [fx + 90, fy - 92], [fx + 90, fy + 40], [fx - 90, fy + 40]], sock, 0));
    p.poly(pts, null, OL * 0.9);
    p.stroke([[fx + w * 0.35, fy - 14], [fx + w * 0.35, fy]], 4.5);
  };
  var sideDog = (p, o, light) => {
    const g0 = p.g, k0 = PK();
    if (PUP > 0) {
      g0.save();
      g0.translate(470, 975);
      g0.scale(k0, k0);
      g0.translate(-470, -975);
    }
    sideDog0(p, o, light);
    if (PUP > 0) g0.restore();
  };
  var sideDog0 = (p, o, light) => {
    const pose = o.pose, ph = o.phase ?? 0, two = Math.PI * 2;
    const lie = pose === "lie" || pose === "lieSick" || pose === "chewSlipper";
    const sneak = pose === "sneak", run = pose === "run";
    const wob = pose === "wobble" ? o.wobble ?? 0 : 0;
    const ground = 975;
    const tail = o.tail ?? 0;
    const RUNX = pose === "run" && o.dist !== void 0 ? Math.cos(two * ((o.dist ?? 0) / 640)) * (1 - Math.max(0, Math.min(1, o.settle ?? 0))) : 0;
    const bx0 = 330 - 30 * RUNX, bx1 = 590 + 30 * RUNX;
    const locked = (pose === "walk" || run || sneak) && o.dist !== void 0;
    const settle = locked ? Math.max(0, Math.min(1, o.settle ?? 0)) : 1;
    const LW = run ? 640 : sneak ? 170 : 230 * (o.stride ?? 1), BETA = run ? 0.34 : 0.62, A = BETA * LW / 2, HL = run ? 110 : sneak ? 24 : 44;
    const gait = (off) => {
      const u = (((o.dist ?? 0) / LW + off) % 1 + 1) % 1;
      if (u < BETA) return [A - 2 * A * u / BETA, 0];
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
    const rear = Math.max(0, Math.min(1, o.rear ?? 0)), RA = -rad2(50) * rear + rad2(30) * BOW - rad2(9) * HST + (run && locked ? rad2(4) * Math.sin(two * (gu + 0.15)) * (1 - settle) : 0) + (locked && !run && !sneak ? rad2(1.6) * (o.weight ?? 0) * Math.sin(two * 2 * (gu + 0.08)) * (1 - settle) : 0);
    const piv = [bx0 + 15, bodyY + 34];
    const R = (fn) => turn(p, RA, piv[0], piv[1], fn);
    const RL = (fn) => turn(p, -rad2(50) * rear, piv[0], piv[1], fn);
    LY(p, "far", () => R(() => {
      if (!lie || pose !== "lieSick") {
        const tc = [bx0 - 10 + 8 * Math.sin(tail * two), bodyY - (lie ? 60 : 100)];
        const t = ell(tc[0], tc[1], 78, 70, 20 * Math.sin(tail * two));
        part(p, t, C.fur, C.furSh, light, 78);
        p.ell(tc[0] + 4, tc[1] + 6, 40, 30, C.cream, 0);
        p.arc(tc[0] + 2, tc[1] + 4, 24, 18, 160, 440, 7, C.furSh);
      } else {
        const t = spline([[bx0 - 20, bodyY + 10], [bx0 - 120, bodyY + 60], [bx0 - 190, bodyY + 90], [bx0 - 180, bodyY + 110], [bx0 - 100, bodyY + 90], [bx0 - 10, bodyY + 50]]);
        part(p, t, C.fur, C.furSh, light, 80);
      }
    }));
    const step = (k) => Math.sin((ph + k) * two);
    const lift = (k) => Math.max(0, Math.cos((ph + k) * two)) * (pose === "walk" ? 34 : sneak ? 20 : 0);
    const st = pose === "walk" ? 60 : sneak ? 44 : 0;
    const wl = (k) => pose === "wobble" ? Math.sin(wob * two + k * 3) * 40 : 0;
    const GU = (o.dist ?? 0) / LW, runOn = run && locked ? 1 - settle : 0;
    const FLY = runOn * 46 * Math.pow(Math.max(0, Math.cos(two * GU)), 2);
    const gallop = (off, hind) => {
      const u = two * (GU + off), Ar = hind ? 130 : 150;
      return [Ar * Math.cos(u) + (hind ? -10 : 10), HL * Math.max(0, -Math.sin(u)) + FLY];
    };
    const leg = (off, wk) => run && locked ? gallop(off, wk === 2 || wk === 3) : locked ? gait(off) : [st * step(off) + wl(wk), lift(off)];
    const pad = (k) => rear > 0 ? (o.paddle ?? 0) * 26 * Math.max(0, Math.sin((ph + k) * two)) : 0;
    const pt = Math.max(0, Math.min(1, o.point ?? 0));
    const front = (off, wk, near = false) => {
      const [sx, ly] = leg(off, wk);
      const k = near ? pt : 0;
      return [(sx * (1 - rear) + 14 * rear) * (1 - k) - 18 * k, (ly * (1 - rear) + 92 * rear + pad(off)) * (1 - k) + 96 * k];
    };
    if (!lie) {
      const O = run ? { fF: 0.07, fH: 0.57, nH: 0.5, nF: 0 } : { fF: 0.5, fH: 0, nH: 0.5, nF: 0 };
      const fF = front(O.fF, 1), fH = leg(O.fH, 2), nH = leg(O.nH, 3), nF = front(O.nF, 4, true);
      const RP = (x, y) => {
        const a = rad2(30) * BOW - rad2(9) * HST, c = Math.cos(a), s2 = Math.sin(a);
        return [piv[0] + (x - piv[0]) * c - (y - piv[1]) * s2, piv[1] + (x - piv[0]) * s2 + (y - piv[1]) * c];
      };
      const FR = (x, y, ft, name, near) => {
        if (BOW + HST <= 1e-3) {
          RL(() => sideLeg(p, x, y, ground, ft[0], ft[1], light, near, false, name));
          return;
        }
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
      const by = bodyY;
      const body = lie ? spline([[bx0 - 60, by - 40], [bx1 - 40, by - 80], [bx1 + 80, by - 40], [bx1 + 90, by + 60], [bx1, by + 112], [bx0 - 40, by + 112], [bx0 - 110, by + 50]]) : spline([[bx0 - 60, by - 70], [(bx0 + bx1) / 2, by - 98 + (sneak ? 20 : 0)], [bx1 + 40, by - 110], [bx1 + 115, by - 20], [bx1 + 80, by + 90], [(bx0 + bx1) / 2, by + 104], [bx0 - 40, by + 96], [bx0 - 105, by + 10]]);
      part(p, body, C.fur, C.furSh, light, 200);
      inside(p, body, () => {
        const belly = lie ? spline([[bx0 - 60, by + 90], [bx1 + 40, by + 60], [bx1 + 100, by + 20], [bx1 + 120, by + 140], [bx0 - 60, by + 140]]) : spline([[bx0 + 10, by + 70], [(bx0 + bx1) / 2, by + 54], [bx1 + 50, by + 10], [bx1 + 120, by - 40], [bx1 + 130, by + 120], [bx0, by + 130]]);
        p.shadedFill(belly, C.cream, C.creamSh, light, 160, 0.4);
      });
      p.poly(body, null, OL);
      if (lie) {
        for (const [dx, near] of [[0, false], [40, true]]) {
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
      const hx = lie ? bx1 + 110 : sneak ? bx1 + 120 : bx1 + 90, hy = (lie ? ground - 175 : by - 175 + lowered) + hbob;
      const tilt = (o.tilt ?? 0) + 24 * rear - 4 * BOW + 6 * HST + (pose === "wobble" ? 12 * Math.sin(wob * two) : 0) + (pose === "lieSick" ? 8 : 0);
      p.rot = [rad2(tilt), hx, hy];
      const band = spline([[nx - 50, ny - 40], [nx + 40, ny - 50], [nx + 60, ny + 20], [nx + 30, ny + 96], [nx - 20, ny + 40]], true, 8);
      if (!lie && !PLAIN) part(p, band, C.teal, C.tealSh, light, 90, OL * 0.9);
      mark(p, "collar", nx + 10, ny + 10);
      {
        const hs0 = lie ? 1 : 1.1, hs = hs0 * HF() / PK();
        headSide(p, hx + 20 * (hs - hs0), hy + 100 * (hs0 - hs), hs, o, light);
      }
      p.rot = null;
      mark(p, "hip", bx0, by);
    }));
  };
  var headSide = (p, cx, cy, s, o, light) => {
    const expr = o.expr ?? "happy", F = { cx, cy, s, side: true }, ear = o.ear ?? 0;
    const back = Math.max(-0.4, Math.min(1, ear)) * 0.6;
    for (const far of [true, false]) {
      const dx = far ? 60 : -10;
      const tip = [cx + (dx + 10 - 60 * back) * s, cy - (244 - 80 * back - 50 * PUP) * s];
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
    const hp = spline([
      [cx - 10 * s, cy - 150 * s],
      [cx + 80 * s, cy - 118 * s],
      [cx + 112 * s, cy - 40 * s],
      [cx + 150 * s, cy - 14 * s],
      [cx + 182 * s, cy + 18 * s],
      [cx + 176 * s, cy + 52 * s],
      [cx + 130 * s, cy + 72 * s],
      [cx + 70 * s, cy + 104 * s],
      [cx - 30 * s, cy + 126 * s],
      [cx - 130 * s, cy + 100 * s],
      [cx - 178 * s, cy + 40 * s],
      [cx - 160 * s, cy - 60 * s],
      [cx - 100 * s, cy - 128 * s]
    ], true, 14);
    p.shadedFill(hp, C.fur, C.furSh, light, 180 * s, 0.4, 1, 1.3);
    inside(p, hp, () => {
      const m = spline([[cx - 10 * s, cy + 6 * s], [cx + 60 * s, cy - 2 * s], [cx + 120 * s, cy - 24 * s], [cx + 220 * s, cy + 10 * s], [cx + 200 * s, cy + 160 * s], [cx - 80 * s, cy + 170 * s], [cx - 100 * s, cy + 70 * s]]);
      p.shadedFill(m, C.cream, C.creamSh, light, 160 * s, 0.4);
      frost(p, cx, cy, s, true);
      p.ell(cx + 14 * s, cy + 46 * s, 30 * s, 16 * s, mix(C.cream, C.blush, 0.75), 0);
    });
    p.inkRing(hp, OL * 1.05, rad2(70), 0.5);
    if (!PLAIN) flower(p, cx - 34 * s, cy - 128 * s, s * 1.35, 0.5);
    brows(p, F, o.eyeExpr ?? expr, o);
    eyes(p, F, o.eyeExpr ?? expr, o.blink ?? 0, o.look ?? 0, o.lookY ?? 0, o.wet ?? 0);
    {
      const yw0 = p.yw;
      if (yw0) p.yw = { ...yw0, z: 1.28 };
      muzzle(p, F, expr, o.chew ?? 0, o.mouth ?? 0.6);
      p.yw = yw0;
    }
    mark(p, "nose", cx + 175 * s, cy + 22 * s);
    mark(p, "head", cx - 10 * s, cy - 150 * s);
    mark(p, "face", cx + 60 * s, cy);
  };
  var LAYER = { sel: "all", seen: false };
  var LY = (p, name, fn) => {
    if (LAYER.sel === "all") {
      fn();
      return;
    }
    const g = p.g;
    g.save();
    if (name === LAYER.sel) LAYER.seen = true;
    else if (LAYER.seen) g.globalCompositeOperation = "destination-out";
    else g.globalAlpha = 0;
    fn();
    g.restore();
  };
  var gumStrip = (p, x, y, a, s = 1) => {
    p.rot = [rad2(a), x, y];
    p.poly([[x - 50 * s, y - 14 * s], [x + 50 * s, y - 14 * s], [x + 50 * s, y + 14 * s], [x - 50 * s, y + 14 * s]], "#f4f7fb", 7 * s);
    p.poly([[x - 50 * s, y - 14 * s], [x - 20 * s, y - 14 * s], [x - 20 * s, y + 14 * s], [x - 50 * s, y + 14 * s]], "#7fd7c9", 0);
    p.poly([[x - 50 * s, y - 14 * s], [x + 50 * s, y - 14 * s], [x + 50 * s, y + 14 * s], [x - 50 * s, y + 14 * s]], null, 7 * s);
    p.rot = null;
  };
  var slipper = (p, x, y, light) => {
    const sl = spline([[x - 150, y - 20], [x + 90, y - 50], [x + 160, y - 20], [x + 150, y + 30], [x - 140, y + 40]]);
    part(p, sl, "#6f8fd9", "#4f6bb0", light, 150);
    const strap = spline([[x - 10, y - 46], [x + 120, y - 60], [x + 150, y - 10], [x + 20, y]]);
    part(p, strap, "#8fb0f0", "#6f8fd9", light, 80, OL * 0.8);
    for (const [dx, dy] of [[-70, -10], [-30, 6], [10, -12]]) p.stroke([[x + dx, y + dy], [x + dx + 14, y + dy + 10]], 6, "#3e5797");
  };
  var drawMochi = (p, o) => {
    LAYER.seen = false;
    C = o.pal ? { ...MOCHI, ...o.pal } : MOCHI;
    PLAIN = !!o.plain;
    TONGUE = Math.max(0, Math.min(1, o.tongueOut ?? 0));
    TSWAY = o.tongueSway ?? 0;
    const gy = Math.max(0, Math.min(1, o.grey ?? 0));
    if (gy > 0) C = { ...C, fur: mix(C.fur, "#d9b89c", 0.34 * gy), furSh: mix(C.furSh, "#b5967f", 0.34 * gy), furDeep: mix(C.furDeep, "#97796a", 0.3 * gy), cream: mix(C.cream, "#f4f1ee", 0.5 * gy) };
    GREY = gy;
    PUP = Math.max(0, Math.min(1, o.pup ?? 0));
    const light = o.light ?? rad2(-120);
    const sq = o.sq ?? 0;
    if (sq) {
      const g = p.g;
      g.save();
      g.translate(500, 975);
      g.scale(1 + sq * 0.6, 1 - sq);
      g.translate(-500, -975);
    }
    drawPose(p, o, light);
    if (sq) p.g.restore();
  };
  var drawPose = (p, o, light) => {
    if (o.pose === "sit" || o.pose === "stand") {
      sitFront(p, o, light);
      if (o.prop === "gum") gumStrip(p, 640, 470, -24, 0.8);
      return;
    }
    if (o.pose === "wobble" && !o.side) {
      const w = o.wobble ?? 0;
      p.rot = [rad2(9 * Math.sin(w * Math.PI * 2)), 500, 975];
      const saved = p.rot;
      sitFront(p, { ...o, pose: "sit" }, light);
      p.rot = saved;
      p.rot = null;
      return;
    }
    sideDog(p, o, light);
    if (o.pose === "chewSlipper") slipper(p, 860, 930, light);
  };

  // export_f22full.ts
  var clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  var sstep2 = (u) => {
    u = clamp(u);
    return u * u * (3 - 2 * u);
  };
  var lerp = (a, b, u) => a + (b - a) * u;
  var L3 = (a, b, u) => [0, 1, 2].map((i) => lerp(a[i], b[i], u));
  var W = SPEC.words;
  var talk = (t) => {
    for (const [a, b] of W) if (t >= a && t <= b) {
      const u = (t - a) / Math.max(0.08, b - a);
      return 0.9 * Math.sin(Math.PI * u) * (0.8 + 0.2 * Math.sin(t * 31));
    }
    return 0;
  };
  var WARPK = [[0, 0], [13.4, 13.4], [16.36, 15.9], [17.43, 16.8], [18.18, 17.7], [18.867, 18.433], [40, 40 - 0.434]];
  var WARP = (t) => {
    for (let i = 1; i < WARPK.length; i++) {
      const [a, oa] = WARPK[i - 1], [b, ob] = WARPK[i];
      if (t <= b) return oa + (ob - oa) * (t - a) / (b - a);
    }
    return t - 0.434;
  };
  var blinkAt = (t, off = 0) => (t + off) % 2.7 > 2.55 ? 1 : 0;
  var P0 = SPEC.P0;
  var LND = SPEC.L;
  var BK = SPEC.B;
  var HEAD_DOOR = Math.PI;
  var HEAD_FWD = -Math.PI / 2;
  var namiAt = (t) => {
    if (t < 0.7) {
      const u = Math.min(1, 0.25 + 0.75 * t / 0.42), air = t < 0.42, land = air ? 0 : Math.exp(-(t - 0.42) / 0.07) * Math.cos((t - 0.42) * 30);
      const f = [P0[0], P0[1], P0[2] + (air ? 0.16 * 4 * u * (1 - u) : 0)];
      return { seg: "A", view: "front", visible: true, foot: f, heading: HEAD_FWD, o: {
        pose: air ? "stand" : "sit",
        expr: "happy",
        eyeExpr: air ? "joy" : "innocent",
        sq: air ? -0.12 * Math.sin(Math.PI * u) : 0.16 * land,
        ear: air ? 0.45 : 0.2 + 0.2 * land,
        fold: 0,
        tail: 0.6 * Math.sin(t * 12),
        headY: air ? -0.1 : 0.15 * land,
        tilt: air ? 5 * Math.sin(Math.PI * u) : 0,
        blink: 0
      } };
    }
    if (t < 4.9) {
      const away = sstep2((t - 1.75) / 0.2) * (1 - sstep2((t - 3) / 0.3));
      return { seg: "A", view: "front", visible: true, foot: P0, heading: HEAD_FWD, o: {
        pose: "sit",
        expr: "happy",
        eyeExpr: t > 3.2 ? "sneaky" : away > 0.05 ? "sniff" : "innocent",
        mouth: talk(t),
        look: 0.9 * away,
        headY: -0.35 * away - 0.15,
        tilt: t > 3.4 ? 7 * sstep2((t - 3.4) / 0.4) : 0,
        blink: away > 0.5 ? 0 : blinkAt(t),
        ear: 0.12 + 0.38 * away + 0.25 * Math.exp(-Math.pow((t - 0.12) / 0.1, 2)),
        fold: t < 0.3 ? 1 : 0,
        tail: 0.5 * Math.sin(t * 5) * (1 - 0.85 * away),
        yaw: 0.3 * away
      } };
    }
    const lieAwake = (t2, o = {}) => ({ pose: "lie", side: true, expr: "happy", eyeExpr: "sniff", blink: blinkAt(t2), ear: 0.25, tail: 0.15 * Math.sin(t2 * 3), look: 0, ...o });
    if (t < 8) return { seg: "B", view: "side", visible: false, foot: P0, heading: HEAD_DOOR, o: lieAwake(t) };
    if (t < 13.4) {
      const a = sstep2((t - 9.3) / 0.35) * (1 - sstep2((t - 12.5) / 0.3));
      return { seg: "C", view: "front", visible: true, foot: P0, heading: HEAD_FWD, o: {
        pose: "sit",
        expr: "happy",
        eyeExpr: a > 0.05 ? "sniff" : "innocent",
        look: 0.75 * a,
        headY: -0.3 * a - 0.1,
        yaw: 0.3 * a,
        blink: a > 0.5 ? 0 : blinkAt(t),
        ear: 0.15 + 0.1 * a,
        fold: 0,
        tail: 0.4 * Math.sin(t * 5),
        tilt: t > 12.7 ? 6 * sstep2((t - 12.7) / 0.3) : 0
      } };
    }
    if (t < 18.6) {
      const cyc = [[13.6, 14.3], [14.6, 15.2], [15.85, 17.6]];
      let awake = 0;
      for (const [a, b] of cyc) awake = Math.max(awake, sstep2((t - a) / 0.12) * (1 - sstep2((t - b) / 0.15)));
      const check = t > 16.75 && t < 17.5 ? Math.sin((t - 16.75) / 0.75 * Math.PI * 2) : 0;
      return { seg: "D", view: "side", visible: true, foot: P0, heading: HEAD_DOOR, o: {
        pose: "lie",
        side: true,
        expr: "happy",
        eyeExpr: awake > 0.5 ? "sniff" : "sleep",
        blink: 0,
        ear: lerp(-0.1, 0.45, awake),
        look: 0.6 * check,
        tail: 0,
        fold: awake > 0.5 && t > 15.9 && t < 16.2 ? 1 : 0
      } };
    }
    if (t < 21.1) {
      let tw = 0;
      for (const a of [19.35, 20.05, 20.55]) tw = Math.max(tw, Math.exp(-Math.pow((t - a) / 0.07, 2)));
      return { seg: "E", view: "side", visible: true, foot: P0, heading: HEAD_DOOR, o: { pose: "lie", side: true, expr: "sleep", eyeExpr: "sleep", blink: 0, ear: -0.1 + 0.45 * tw, tail: 0, fold: tw > 0.5 ? 1 : 0 } };
    }
    if (t < 24.2) {
      const EDGE = [0, -0.02, 0.557], LAND = [0.35, -0.4, 0];
      const base = { pose: "stand", expr: "happy", eyeExpr: "sniff", fold: 0, ear: 0.2, tail: 0.6 * Math.sin(t * 9) };
      if (t < 21.9) {
        const crouch = sstep2((t - 21.45) / 0.35);
        return { seg: "F", view: "front", visible: true, foot: EDGE, heading: HEAD_FWD, o: { ...base, sq: 0.14 * crouch, headY: 0.2 * crouch, lookY: 0.4 * crouch, ear: 0.2 + 0.2 * crouch } };
      }
      if (t < 22.45) {
        const u = (t - 21.9) / 0.55, f = L3(EDGE, LAND, u);
        f[2] = lerp(EDGE[2], LAND[2], u) + 0.28 * 4 * u * (1 - u);
        return { seg: "F", view: "front", visible: true, foot: f, heading: HEAD_FWD, o: { ...base, sq: -0.13 * Math.sin(Math.PI * u), eyeExpr: "joy", ear: 0.45, tilt: 4 * Math.sin(Math.PI * u) } };
      }
      const land = Math.exp(-(t - 22.45) / 0.09) * Math.cos((t - 22.45) * 28), back = sstep2((t - 22.9) / 0.3) * (1 - sstep2((t - 23.8) / 0.3));
      return { seg: "F", view: "front", visible: true, foot: LAND, heading: HEAD_FWD, o: { ...base, sq: 0.15 * land, look: -0.5 * back, lookY: -0.3 * back, yaw: -0.25 * back, eyeExpr: back > 0.3 ? "innocent" : "sniff", headY: -0.1 } };
    }
    if (t < 30.3) {
      const sl2 = sstep2((t - 27.8) / 0.4), lk = sstep2((t - 26.3) / 0.3) * (1 - sl2);
      return { seg: "G", view: "side", visible: true, foot: BK, heading: HEAD_DOOR, o: {
        pose: "lie",
        side: true,
        expr: sl2 > 0.5 ? "sleep" : "happy",
        eyeExpr: sl2 > 0.5 ? "sleep" : t < 26.3 ? "innocent" : "sniff",
        blink: sl2 > 0.5 ? 0 : blinkAt(t),
        ear: lerp(0.3, -0.1, sl2),
        look: 0.4 * lk,
        tail: 0.1 * Math.sin(t * 2)
      } };
    }
    if (t < 33.6) {
      const sb = sstep2((t - 31.3) / 0.2) * (1 - sstep2((t - 32.2) / 0.2));
      return { seg: "H", view: "front", visible: true, foot: BK, heading: HEAD_FWD, o: {
        pose: "sit",
        expr: "happy",
        eyeExpr: t > 32.2 ? "sneaky" : "sniff",
        mouth: talk(t),
        look: 0.7 * sb,
        lookY: -0.2 * sb,
        tilt: t > 32.3 ? 9 * sstep2((t - 32.3) / 0.35) : 0,
        blink: sb > 0.5 ? 0 : blinkAt(t, 0.4),
        ear: 0.15,
        fold: 0,
        tail: 0.4 * Math.sin(t * 5),
        yaw: 0.3 * sb,
        brow: t > 32.3 ? 0.3 : 0
      } };
    }
    const sl = sstep2((t - 34) / 0.8);
    return { seg: "I", view: "front", visible: true, foot: BK, heading: HEAD_FWD, o: { pose: "sit", expr: "happy", eyeExpr: sl > 0.5 ? "sleep" : "sneaky", blink: 0, headY: 0.6 * sl, tilt: 6 + 4 * sl, ear: 0.15 - 0.2 * sl, fold: 0, tail: 0.2 * Math.sin(t * 3) * (1 - sl) } };
  };
  var SZ = SPEC.sprite_size_px;
  var BX = SPEC.card_box;
  var HM = SPEC.hm;
  var WD = Math.round(SZ * (BX.l + BX.r));
  var HT = Math.round(SZ * (BX.t + BX.b));
  var CV = document.createElement("canvas");
  CV.width = WD;
  CV.height = HT;
  var INK2 = "#261724";
  var OV = document.createElement("canvas");
  OV.width = WD;
  OV.height = HT;
  var TMP = document.createElement("canvas");
  TMP.width = WD;
  TMP.height = HT;
  var ink = (g, fill, w = 9) => {
    g.fillStyle = fill;
    g.fill();
    g.lineWidth = w;
    g.strokeStyle = INK2;
    g.lineJoin = "round";
    g.stroke();
  };
  var xrayAt = (t) => sstep2((t - 18.8) / 0.3) * (1 - sstep2((t - 20.95) / 0.2));
  var ringGlow = (t) => {
    let v = 0;
    for (const a of [19.35, 20.05, 20.55]) v = Math.max(v, Math.exp(-Math.max(0, t - a - 0.05) / 0.25) * (t > a ? 1 : 0));
    return v;
  };
  var drawXray = (t, o, A, draw) => {
    const k = xrayAt(t);
    if (k <= 0 || !A.head || !A.face) return null;
    const g = OV.getContext("2d"), h = TMP.getContext("2d");
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, WD, HT);
    const cx = A.head[0] * 0.4 + A.face[0] * 0.6, cy = A.head[1] * 0.45 + A.face[1] * 0.55 - 10, R = 190;
    h.setTransform(1, 0, 0, 1, 0, 0);
    h.clearRect(0, 0, WD, HT);
    draw(h);
    h.globalCompositeOperation = "source-in";
    const gr = h.createRadialGradient(cx, cy, 20, cx, cy, R);
    gr.addColorStop(0, "rgba(90,160,255,0.85)");
    gr.addColorStop(0.8, "rgba(60,110,230,0.75)");
    gr.addColorStop(1, "rgba(60,110,230,0)");
    h.fillStyle = gr;
    h.fillRect(0, 0, WD, HT);
    h.globalCompositeOperation = "source-over";
    g.globalAlpha = k;
    g.drawImage(TMP, 0, 0);
    const gl = ringGlow(t), bx = cx - 4, by = cy + 2, s = 0.74;
    g.save();
    g.translate(bx, by);
    g.scale(s, s);
    g.beginPath();
    g.ellipse(0, 0, 78, 56, -0.1, 0, 7);
    ink(g, `rgb(${255},${200 + 40 * gl},${215 + 30 * gl})`, 7);
    g.lineWidth = 5;
    g.strokeStyle = "rgba(38,23,36,0.55)";
    g.lineCap = "round";
    for (const [x0, y0, x1, y1, cxp, cyp] of [[-55, -20, -15, -35, -40, -50], [-10, -40, 35, -25, 15, -55], [-60, 10, -10, 0, -40, 30], [0, 5, 55, -5, 30, 25], [-30, 35, 30, 30, 0, 50]]) {
      g.beginPath();
      g.moveTo(x0, y0);
      g.quadraticCurveTo(cxp, cyp, x1, y1);
      g.stroke();
    }
    if (gl > 0.02) {
      g.globalCompositeOperation = "lighter";
      const rg = g.createRadialGradient(28, -8, 4, 28, -8, 70);
      rg.addColorStop(0, `rgba(255,230,120,${0.95 * gl})`);
      rg.addColorStop(1, "rgba(255,200,80,0)");
      g.fillStyle = rg;
      g.beginPath();
      g.arc(28, -8, 70, 0, 7);
      g.fill();
      g.globalCompositeOperation = "source-over";
    }
    g.restore();
    g.globalAlpha = 1;
    h.setTransform(1, 0, 0, 1, 0, 0);
    h.clearRect(0, 0, WD, HT);
    draw(h);
    g.globalCompositeOperation = "destination-in";
    g.drawImage(TMP, 0, 0);
    g.globalCompositeOperation = "source-over";
    return OV.toDataURL("image/png");
  };
  var bubbleAt = (t) => sstep2((t - 16.55) / 0.2) * (1 - sstep2((t - 17.75) / 0.2));
  var drawBubble = (t, A) => {
    const k = bubbleAt(t);
    if (k <= 0 || !A.head) return null;
    const g = OV.getContext("2d");
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, WD, HT);
    g.globalAlpha = k;
    const hx = A.head[0], hy = A.head[1] - 40, bx = Math.min(WD - 330, hx + 120), by = Math.max(230, hy - 380), pop = 0.85 + 0.15 * sstep2((t - 16.55) / 0.25);
    for (const [u, r] of [[0.25, 16], [0.5, 24], [0.72, 32]]) {
      g.beginPath();
      g.arc(lerp(hx + 20, bx - 180, u), lerp(hy - 30, by + 120, u), r * pop, 0, 7);
      ink(g, "#f4f1ff", 6);
    }
    g.save();
    g.translate(bx, by);
    g.scale(pop, pop);
    g.beginPath();
    for (let i = 0; i < 9; i++) {
      const a = i / 9 * Math.PI * 2;
      g.moveTo(0, 0);
    }
    g.beginPath();
    const lobes = 10;
    for (let i = 0; i <= lobes; i++) {
      const a = i / lobes * Math.PI * 2, x = Math.cos(a) * 300, y = Math.sin(a) * 160;
      if (i === 0) g.moveTo(x * 1, y);
      const a2 = (i + 0.5) / lobes * Math.PI * 2;
      g.quadraticCurveTo(Math.cos(a2) * 360, Math.sin(a2) * 205, Math.cos(a + Math.PI * 2 / lobes) * 300, Math.sin(a + Math.PI * 2 / lobes) * 160);
    }
    ink(g, "#f4f1ff", 8);
    const icons = [
      [16.8, (g2) => {
        g2.beginPath();
        g2.rect(-38, -62, 76, 124);
        ink(g2, "#a9744f", 7);
        g2.beginPath();
        g2.arc(22, 4, 7, 0, 7);
        g2.fillStyle = INK2;
        g2.fill();
      }],
      [17.05, (g2) => {
        g2.beginPath();
        g2.rect(-50, -50, 100, 100);
        ink(g2, "#9fc4ff", 7);
        g2.beginPath();
        g2.moveTo(0, -50);
        g2.lineTo(0, 50);
        g2.moveTo(-50, 0);
        g2.lineTo(50, 0);
        g2.lineWidth = 6;
        g2.strokeStyle = INK2;
        g2.stroke();
        g2.beginPath();
        g2.arc(22, -24, 10, 0, 7);
        g2.fillStyle = "#fff6c8";
        g2.fill();
      }],
      [17.3, (g2) => {
        g2.beginPath();
        g2.arc(0, -18, 30, 0, 7);
        ink(g2, "#f4c7a6", 7);
        g2.beginPath();
        g2.ellipse(0, 40, 48, 26, 0, Math.PI, 0);
        ink(g2, "#7d93d6", 7);
        g2.lineWidth = 5;
        g2.strokeStyle = INK2;
        g2.beginPath();
        g2.arc(-11, -18, 6, 0.15 * Math.PI, 0.85 * Math.PI);
        g2.stroke();
        g2.beginPath();
        g2.arc(11, -18, 6, 0.15 * Math.PI, 0.85 * Math.PI);
        g2.stroke();
      }]
    ];
    icons.forEach(([ta, fn], i) => {
      const u = sstep2((t - ta) / 0.15);
      if (u <= 0) return;
      g.save();
      g.translate(-180 + i * 180, 0);
      g.scale(0.7 + 0.3 * u, 0.7 + 0.3 * u);
      g.globalAlpha = k * u;
      fn(g);
      const c = sstep2((t - ta - 0.12) / 0.12);
      if (c > 0) {
        g.translate(42, 42);
        g.beginPath();
        g.arc(0, 0, 30 * c, 0, 7);
        ink(g, "#3fbf5a", 6);
        g.beginPath();
        g.moveTo(-13, 0);
        g.lineTo(-3, 11);
        g.lineTo(15, -10);
        g.lineWidth = 8;
        g.strokeStyle = "#fff";
        g.lineCap = "round";
        g.stroke();
      }
      g.restore();
    });
    g.restore();
    g.globalAlpha = 1;
    return OV.toDataURL("image/png");
  };
  var drawSprite = (f) => {
    const tr = f / SPEC.fps, t = WARP(tr), r = namiAt(t), g = CV.getContext("2d");
    if (r.visible) r.o = { ...r.o, mouth: talk(tr) };
    if (r.visible && r.o.side && talk(tr) > 0.02) r.o = { ...r.o, expr: "talk" };
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, WD, HT);
    const ax = SZ * BX.l, ay = SZ * BX.t, k = SZ / 1e3;
    for (const key in ANCH) delete ANCH[key];
    g.save();
    g.translate(ax, ay);
    g.scale(k, k);
    g.translate(-500, -975);
    drawMochi(new Pen(g), r.o);
    g.restore();
    const A0 = {};
    for (const key in ANCH) A0[key] = [ANCH[key][0], ANCH[key][1]];
    window.CONT_check?.(r.o, t, "sprite");
    const anch = {};
    for (const key in A0) {
      const [dx, dy] = A0[key];
      const ry = (dy - ay) / k + 975;
      anch[key] = [dx / WD, dy / HT, Math.max(0, (975 - ry) / 1e3 * HM)];
    }
    const meta = { f, t: tr, tw: t, seg: r.seg, view: r.view, visible: r.visible, opts: r.o, foot: r.foot, heading: r.heading, anch, anchor: [BX.l / (BX.l + BX.r), BX.t / (BX.t + BX.b)], card_m: [HM * (BX.l + BX.r), HM * (BX.t + BX.b)] };
    const url = CV.toDataURL("image/png"), layers = {};
    const xr = drawXray(t, r.o, A0, (h) => {
      h.save();
      h.translate(ax, ay);
      h.scale(k, k);
      h.translate(-500, -975);
      drawMochi(new Pen(h), r.o);
      h.restore();
    });
    if (xr) layers.xray = xr;
    const bu = drawBubble(t, A0);
    if (bu) layers.bubble = bu;
    meta.overlays = Object.keys(layers);
    return { url, meta, layers };
  };
  window.SPR = { drawSprite, FRAMES: Math.round(SPEC.duration * SPEC.fps), W: WD, H: HT };

  // _entry.ts
  var CONT_FAILS = [];
  window.CONT_FAILS = CONT_FAILS;
  var CONT_CV = null;
  var CONT_check = (o, t, label = "nami") => {
    const N = 220;
    if (!CONT_CV) {
      CONT_CV = document.createElement("canvas");
      CONT_CV.width = CONT_CV.height = N;
    }
    const g = CONT_CV.getContext("2d", { willReadFrequently: true });
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, N, N);
    const k = N * 0.8 / 1e3;
    g.setTransform(k, 0, 0, k, N * 0.1, N * 0.1);
    drawMochi(new Pen(g), { ...o, plain: true });
    const d = g.getImageData(0, 0, N, N).data, m = new Uint8Array(N * N);
    for (let i = 0; i < N * N; i++) m[i] = d[i * 4 + 3] > 128 ? 1 : 0;
    const e = new Uint8Array(N * N);
    for (let y = 2; y < N - 2; y++) for (let x = 2; x < N - 2; x++) {
      let ok = 1;
      for (let dy = -2; dy <= 2 && ok; dy++) for (let dx = -2; dx <= 2; dx++) if (!m[(y + dy) * N + x + dx]) {
        ok = 0;
        break;
      }
      e[y * N + x] = ok;
    }
    const seen = new Uint8Array(N * N);
    let big = 0;
    const st = [];
    for (let i = 0; i < N * N; i++) {
      if (!e[i] || seen[i]) continue;
      let n = 0;
      st.push(i);
      seen[i] = 1;
      while (st.length) {
        const j = st.pop();
        n++;
        const x = j % N, y = j / N | 0;
        for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
          const q = (y + dy) * N + x + dx;
          if (x + dx >= 0 && x + dx < N && y + dy >= 0 && y + dy < N && e[q] && !seen[q]) {
            seen[q] = 1;
            st.push(q);
          }
        }
      }
      if (n >= 25) big++;
    }
    if (big !== 1) {
      const s = `CONT_FAIL t=${t.toFixed(2)} ${label} pose=${o.pose} pieces=${big}`;
      CONT_FAILS.push(s);
      console.log(s);
    }
    return big === 1;
  };
  window.CONT_check = CONT_check;
})();
