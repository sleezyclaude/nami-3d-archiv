"""Phase A: Kopfvarianten. Kopiert die N5-Skripte aus clean/ (unveraendert) je Variante nach Vn/ und haengt einen Varianten-Patch an.
Original-Skripte in clean/ werden nicht veraendert."""
import os, shutil, json
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, "..", "clean")
V1 = dict(eye_r=0.025, muzzle_dy=-0.010, snout_ry=0.040, forehead=True, ears=dict(h=0.090, w=0.088, t=0.024, x=0.064, pitch=8, fold=False),
          lids=dict(neutral=(34, -50), freudig=(36, -34), redend=(36, -48), wow=(52, -56)), lid_tilt=10)
V2 = dict(eye_r=0.0213, muzzle_dy=-0.020, snout_ry=0.044, forehead=True, ears=dict(h=0.080, w=0.084, t=0.026, x=0.066, pitch=10, fold=False),
          lids=dict(neutral=(30, -46), freudig=(32, -30), redend=(32, -44), wow=(48, -52)), lid_tilt=12)
V3 = dict(V1); V3["ears"] = dict(V1["ears"], fold=True)
VARS = {"V0": {}, "V1": V1, "V2": V2, "V3": V3}
SDF_PATCH = r'''

# ---------------- Phase A Variantenpatch
_VP = os.path.join(OUT, "variant.json")
VAR = json.load(open(_VP)) if os.path.exists(_VP) else {}
if VAR.get("eye_r"): L["eye"]["r"] = VAR["eye_r"]
if VAR.get("muzzle_dy"):
    dy = VAR["muzzle_dy"]
    for k in ("snout", "jaw", "nose"): L[k]["c"][1] += dy
    L["bridge"]["c"][1] += dy * 0.5; L["bridge"]["r"][1] += abs(dy) * 0.5
if VAR.get("snout_ry"): L["snout"]["r"][1] = VAR["snout_ry"]
if VAR.get("forehead"): L["head"]["r"] = [0.104, 0.084, 0.073]   # breiter, flacherer Schaedel
if VAR.get("ears"):
    E_ = VAR["ears"]
    for k, sg in (("ear_up", -1), ("ear_fold", 1)):
        L[k]["h"] = E_["h"]; L[k]["w"] = E_["w"]; L[k]["t"] = E_["t"]; L[k]["base"][0] = sg * E_["x"]; L[k]["pitch"] = E_["pitch"]
    if not E_["fold"]: L["ear_fold"]["fold"] = None
    else: L["ear_fold"]["fold"] = [E_["h"] * 0.40, 160, 0.010]
_sdf0 = sdf
def sdf(p):
    d = _sdf0(p)
    if VAR.get("forehead"):   # breite, flache Shiba-Stirn, faellt zum Stop ab
        d = smin(d, ell(p, [0, -0.108, 0.268], [0.064, 0.034, 0.024]), 0.020)
    return d
_ear0 = ear_sdf
def ear_sdf(p, E, want_cav=False):
    if E.get("pitch"):
        b = np.array(E["base"], float); q = p - b; pa = np.radians(E["pitch"])
        y_ = q[..., 1] * np.cos(pa) + q[..., 2] * np.sin(pa); z_ = -q[..., 1] * np.sin(pa) + q[..., 2] * np.cos(pa)
        p = np.stack([p[..., 0], y_ + b[1], z_ + b[2]], -1)
    return _ear0(p, E, want_cav)
'''

TXT_PATCH = r"""        hb = tube_mesh("scarf_bandhem%d" % i, rows[i] + [rows[i][0]], 0.0011, nr=8); hb.data.materials.append(mats["scarf"]); hb.parent = band
    if X.get("scarf_text", "Nami"): scarf_text(fv, NU, NV, top_z, mats, flap)
    return band, flap

def scarf_text(fv, NU, NV, top_z, mats, flap):
    # Schriftzug als Stoff-Applikation: Textumriss auf das gefaltete Tuchraster abgebildet (folgt den Falten), leicht erhaben.
    cu = bpy.data.curves.new("nami_txt", "FONT"); cu.body = X.get("scarf_text", "Nami"); cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.offset = X.get("txt_bold", 0.035); cu.resolution_u = 6
    fp = X.get("txt_font")
    if fp and os.path.exists(fp): cu.font = bpy.data.fonts.load(fp)
    to = bpy.data.objects.new("nami_txt_src", cu); bpy.context.scene.collection.objects.link(to)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(to.evaluated_get(dg)); bpy.data.objects.remove(to)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(3): bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.04], cuts=1, use_grid_fill=True)
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; W = max(xs) - min(xs); cx = 0.5 * (max(xs) + min(xs)); cy_ = 0.5 * (max(ys) + min(ys))
    sc = X.get("txt_w", 0.052) / W; tc = X.get("txt_t", 0.30)
    G = [[fv[i * NU + j] for j in range(NU)] for i in range(NV + 1)]
    def grid(ti, sj):
        ti = min(max(ti, 0), NV - 1e-4); sj = min(max(sj, 0), NU - 1 - 1e-4); i0, j0 = int(ti), int(sj); a, b = ti - i0, sj - j0
        P = lambda i, j: G[i][j]
        p = (P(i0, j0) * (1 - a) + P(i0 + 1, j0) * a) * (1 - b) + (P(i0, j0 + 1) * (1 - a) + P(i0 + 1, j0 + 1) * a) * b
        du = P(i0, min(j0 + 1, NU - 1)) - P(i0, max(j0, 0)); dv = P(min(i0 + 1, NV), j0) - P(i0, j0); n = du.cross(dv).normalized()
        if n.y > 0: n = -n
        return p, n
    for v in bm.verts:
        X_ = (v.co.x - cx) * sc; Y_ = (v.co.y - cy_) * sc; t = tc - Y_ / 0.052; hw = 0.052 * (1 - t) + 0.011 * t; s = X_ / hw
        p, n = grid(t * NV, (s + 1) / 2 * (NU - 1)); v.co = p + n * 0.0011
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("scarf_text", me); bpy.context.scene.collection.objects.link(o); smooth(o)
    so = o.modifiers.new("thick", "SOLIDIFY"); so.thickness = 0.0009; so.offset = 1; ss = o.modifiers.new("sub", "SUBSURF"); ss.levels = 1; ss.render_levels = 1
    m = principled("scarf_txt", CREAM, rough=0.85, sheen=0.8); fabric(m, rough=0.85, sheen=0.9, sss=0.0, spec=0.08, kind="weave"); o.data.materials.append(m); o.parent = flap
    return o
"""

for v, P in VARS.items():
    D = os.path.join(HERE, v); os.makedirs(D, exist_ok=True)
    for f in ("sdf_mesh.py", "build_nami.py", "eyefill.py"): shutil.copy(os.path.join(SRC, f), D)
    s = open(os.path.join(D, "sdf_mesh.py"), encoding="utf8").read()
    i = s.index("def mirror(") if "def mirror(" in s else None
    # Patch nach allen Funktionsdefinitionen, vor dem __main__-Block
    j = s.index('if __name__ == "__main__":'); s = s[:j] + SDF_PATCH + "\n" + s[j:]
    open(os.path.join(D, "sdf_mesh.py"), "w", encoding="utf8").write(s)
    b = open(os.path.join(D, "build_nami.py"), encoding="utf8").read()
    b = b.replace('''def set_expr(nm):
    E = EXPR[nm]''', '''VARJ = json.load(open(os.path.join(HERE, "variant.json"))) if os.path.exists(os.path.join(HERE, "variant.json")) else {}
for k_, (u_, l_) in VARJ.get("lids", {}).items(): EXPR[k_] = dict(EXPR[k_], up=u_, lo=l_)
def set_expr(nm):
    E = EXPR[nm]''')
    b = b.replace('''        set_lid(tag, "up", E["up"]); set_lid(tag, "lo", E["lo"]); eye_look(tag, *E["look"])''', '''        tl_ = VARJ.get("lid_tilt", 0) * (1 if tag == "L" else -1)
        set_lid(tag, "up", E["up"], tl_); set_lid(tag, "lo", E["lo"], tl_ * 0.5); eye_look(tag, *E["look"])''')
    a_ = """        hb = tube_mesh("scarf_bandhem%d" % i, rows[i] + [rows[i][0]], 0.0011, nr=8); hb.data.materials.append(mats["scarf"]); hb.parent = band
    return band, flap
"""
    assert a_ in b; b = b.replace(a_, TXT_PATCH)
    assert "VARJ" in b and "tl_ = " in b
    open(os.path.join(D, "build_nami.py"), "w", encoding="utf8").write(b)
    b2 = open(os.path.join(D, "build_nami.py"), encoding="utf8").read()
    a2 = """    rng = np.random.default_rng(hash(o.name) % 1000); me = o.data; me.calc_loop_triangles()"""
    assert a2 in b2; b2 = b2.replace(a2, a2 + """
    if len(me.loop_triangles) == 0: return None""")
    open(os.path.join(D, "build_nami.py"), "w", encoding="utf8").write(b2)
    if P.get("eye_r"):
        ef = open(os.path.join(D, "eyefill.py"), encoding="utf8").read(); a3 = "keep_v = ds > 0.00025"; assert a3 in ef
        open(os.path.join(D, "eyefill.py"), "w", encoding="utf8").write(ef.replace(a3, "keep_v = ds > 0.00002"))
    json.dump(P, open(os.path.join(D, "variant.json"), "w"), indent=1)
    print("ok", v)
