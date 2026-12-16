# 2x2-Vergleichsvideo der Varianten (13.12.2026). Aufruf: blender.exe -b --python compare_grid.py -- <out.mp4> <dirA> <dirB> <dirC> <dirD>
# Jeder Ordner enthaelt f_0001.png ... ; Ausgabe 1080x1920 (jede Variante halb gross), Beschriftung A/B/C/D.
import bpy, sys, os
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; DIRS = A[1:5]; NAMES = ["A", "B", "C", "D"]
sc = bpy.data.scenes.new("grid"); se = sc.sequence_editor_create()
n = None
for i, d in enumerate(DIRS):
    fs = sorted(f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".png")); n = len(fs) if n is None else min(n, len(fs))
    st = se.strips.new_image("v" + NAMES[i], os.path.join(d, fs[0]), channel=i + 1, frame_start=1)
    for f in fs[1:]: st.elements.append(f)
    st.blend_type = "ALPHA_OVER"
    tr = st.transform; tr.scale_x = tr.scale_y = 0.5
    W, H = 1080, 1920; tr.offset_x = (-W / 4 if i % 2 == 0 else W / 4); tr.offset_y = (H / 4 if i < 2 else -H / 4)
    try:
        tx = se.strips.new_effect("t" + NAMES[i], "TEXT", channel=5 + i, frame_start=1, length=n)
    except TypeError:
        tx = se.strips.new_effect("t" + NAMES[i], "TEXT", channel=5 + i, frame_start=1, frame_end=n + 1)
    tx.text = NAMES[i]; tx.font_size = 70; tx.location = ((0.04 if i % 2 == 0 else 0.54), (0.95 if i < 2 else 0.45)); tx.use_shadow = True
sc.frame_start, sc.frame_end = 1, n; sc.render.fps = 30; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 100
try: sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
except Exception as e: print("view", e)
r = sc.render; r.image_settings.media_type = "VIDEO"; r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.filepath = OUT
bpy.ops.render.render(animation=True, scene=sc.name); print("GRID_DONE", OUT)
