# PRODUCTION BIBLE – Projekt B (Blender 3D)
Zentrales Produktionshandbuch. Gilt nur für Projekt B. Stand: V2 (F22 v2, 14.12.2026).
Status-Kennzeichen: **[REGEL]** = bewährt, mehrfach geprüft · **[EXPERIMENT]** = funktioniert in einem Test, noch nicht bestätigt · **[OFFEN]** = noch nicht gelöst.
Änderungen hier nur mit Eintrag in CHANGELOG.md. Begründungen stehen in LESSONS_LEARNED.md.

---
## 1. Visueller Stil und Qualitätsmaßstab
- Referenz: Rick's Clips (10 Shorts, Messwerte in `analysis/`, Beobachtungen in `reference/ricks-clips/REFERENCE.md`). Wir übernehmen Kamerasprache und Erzählweise, NIE Strichmännchen oder Redesign. **[REGEL]**
- Look: 2D-Figur mit Tusche-Kontur in filmischer 3D-Welt. Nacht-Themen im Nacht-Look (blau, warme Lampen als Akzent). **[REGEL]**
- Messziel Bild (HSV, 270x480, 1 Bild/s): Helligkeit V 40–48, dunkelste 5 % ≥ 8, Sättigung ≤ 60. V2 lag bei V 24 = Fehler. **[REGEL ab V3]**
- Rick-Spanne Bewegung (Fluss-Messung, 10 Clips): tempo_mittel 0,128–0,383, statisch 0,11–0,55, Ruck-Median ≤ 1,29. Dunkle Szenen werden von der Fluss-Messung unterschätzt → analytische Kamerawerte immer mit ausweisen. **[REGEL]**
- Bewertung: QUALITY_CONTROL.md, 10 Kategorien, 1–10. V2 = 5/10.

## 2. Charakterdesign Nami
- Nami ist eine Shiba-Hündin ("sie"), Design aus Projekt A unverändert: Knick-Ohr rechts, Blume links, türkises Halstuch mit Pfote, große braune Augen mit Brauen, keine Haare auf dem Kopf. **[REGEL]**
- Kopf nie vom Körper getrennt (continuity.ts, CONT_check pro Bild, 0 Fehler Pflicht). **[REGEL]**
- Quelle: eigene Rig-Kopie `lib/dog_dev.ts` (Projekt-A-Original wird nie angefasst). Sicherungen: `lib/dog_dev_vor_profilmund_1412.ts`. **[REGEL]**
- Ansichten heute: frontal (sit/stand), Profil (lie, walk, run). Kopf-Yaw max. ±0,3. 3/4- und Rückansicht: nicht vorhanden **[OFFEN]**.
- Posen im Rig: sit, stand, walk, run, sneak, wobble, lie, lieSick, chewSlipper. Ausdrücke: happy, joy, innocent, sneaky, chew, guilty, dizzy, sick, sleep, shock, content, sniff (+ talk/bark/grin/scream/wow/huh/think/smug als Mund).

## 3. Nami in Blender (Modell, Material, "Rig")
- Nami ist **kein 3D-Modell**, sondern eine **Volumen-Karte**: unterteilte Plane, pro Bild ein Sprite (1111 Sprites für F22), dazu Normal-Map, AO-Map und 16-bit-Tiefenkarte. **[REGEL]**
- Tiefenkarte v2 (`pipeline/sprites/maps.py`, DEPTH=1): äußerer Konturring (1,8 % der Spritegröße) bleibt flach, Wölbung innen `prof^1.3`, 2-px-Weichzeichnung. Displace 0,06 (Wölfe/Schläfer 0,055). Verhindert gedehnte Kontur. **[REGEL]**
- Karte dreht zur Kamera nur um die Hochachse; seitlicher Track an frontaler Karte verboten (wirkt als Aufsteller). **[REGEL]**
- Motion Blur auf Karten AUS (verschmiert die Displace-Geometrie): `nami_mblur_off` in `f22_render.py` schaltet `cycles.use_motion_blur` für alle `nami*` und `ov_*` aus, die Welt behält Motion Blur 0,4. **[REGEL]**
- Nami-Shader: Diffuse mit Tangent-Normalmap (nstr), Fresnel-Kantenlicht (rim), Emission 0,12–0,30, Sättigung vorkompensiert (nami_sat 1,2 gegen AgX). Fill-Licht nur für Nami per **Light Linking**. Object-Index 7 fürs Compositing. **[REGEL, V2]**
- Schatten über eigene **Caster-Karte** zur Sonne; die Karte selbst wirft keinen Schatten auf Nami (Sun-Split-Collections). Posenwechsel per **Ghost-Karte** (Kopie mit eigener Überblendung). **[REGEL, V2]**
- Schatten: Kontaktschatten + Schlagschatten über Schattenfänger, Bauch-AO. **[REGEL]**
- 2,5D-Ebenen (Variante C/D, getrennte Beine) für Seitenansichten GESPERRT (Beine lösen sich vom Körper). **[REGEL]**
- Methode C (Karten-Yaw folgt Kamera) verworfen: überdreht, Blume wird abgeschnitten. **[REGEL]**

## 4. Mimik und Lippensync
- Nami redet IMMER sichtbar mit Lippensync (Hauptmerkmal des Kanals). `export_f22full.ts` setzt `mouth = talk(t)` aus den Wortzeiten in jedem sichtbaren Bild. **[REGEL]**
- Profil-Lippensync (liegend, auch mit geschlossenen Augen): eigener Profil-Mund "talk" in `lib/dog_dev.ts`, Kiefer öffnet nach `open`. **[EXPERIMENT, in V2 bestätigt lesbar ab Box ≥ 0,19]**
- Augen-Ausdrücke: wach/aufmerksam = sniff, in die Kamera = innocent, frech = sneaky; "happy" allein hat geschlossene ^^-Augen. **[REGEL]**
- Beim Reden Nami-Box ≥ ~0,25 (Fläche ≥ ~15 %), sonst ist der Mund nicht lesbar. V2 verletzt das bei 10–15 s und 25–27 s. **[REGEL ab V3]**
- Mimik-Bandbreite zu klein (meist offenes Lächeln) **[OFFEN]**.

## 5. Menschen und Antagonisten
- Menschen: 2D-Karten im Stil von Projekt A, Oberkörper-Karten mit Volumen (du_koerper_a-c, er_koerper_*), Köpfe flach. Wirken puppenhaft und zu klein **[OFFEN]**.
- Wölfe: Rig mit Grau-Palette, Halskrause, buschige Rute (`pipeline/f22/src_1412/wolf2.ts`). Wächter sitzend, gelbe Augen. Gesicht = Nami-Gesicht in Grau → wirkt wie Nami-Kopie **[OFFEN]**.

## 6. Kamera-Grammatik
- Ein Beat = ein Gedanke = EINE Bewegung (push, pull, track, crane, flythrough, whip, hold-drift, cut). Beat-Start auf Wort-Einsatz. **[REGEL]**
- Ease 25 % / Gleiten / 25 %, Geschwindigkeitsübergabe zwischen Beats, kein Richtungswechsel im Beat, eine Spline pro Abschnitt. **[REGEL]**
- Anfang: EINE Rückfahrt mit großem Maßstabswechsel, Kamera in Bewegung ab Bild 1 (v0 ≥ 0,6 der Spitze). **[REGEL]**
- Übergänge: Fenster-Durchflug (bewährt), Match-Cut (bewährt), Reißschwenk ≤ 0,7 s, Ziel früh im Bild, nie dunkle Leerbilder **[REGEL]**; Vordergrund-Wischer max. 1 pro Folge, max. 4–6 Bilder, nie Schwarzbild **[REGEL ab V3]**.
- Verboten: Kreisen/Bögen ohne Motiv, sitzende Front-Karte von oben (Neigung ≤ 15°), Nami halb am Rand, gleicher Ausschnitt nach Rückkehr, Rückenansicht beim Reden. **[REGEL]**
- Kamera reagiert auf Ereignisse: Push-Ruck 2–2,5 % in 0,2 s (Wächter, Klingel). **[REGEL]**
- Werkzeug: `camera_beats.py` (PC), sensor_fit VERTICAL. Presets: `library/CameraPresets` (siehe Abschnitt 11).

## 7. Animationsstandards
- Sprites werden pro Bild aus dem Rig gerendert (`run.cjs`, esbuild + Playwright). Choreografie in `export_f22full.ts`, Zeitachse über WARP an die Stimme gekoppelt. **[REGEL]**
- Posenwechsel ohne Doppelbild: max. 3–4 Bilder Blende, im schnellsten Kameramoment oder hinter Verdeckung. **[REGEL]**
- Handlung kommt von Nami (Ohren, Blick, Rute, Hüpfer), nicht nur von der Kamera. **[REGEL]**
- Sprung: Kamera tief, nie von oben, kein Unschärfe-Schwebebild (V2-Fehler bei 22,6 s). **[REGEL ab V3]**

## 8. Licht und Rendering
- Vorschau: Eevee 540×960, 24 Samples, 2–5 s/Bild (ca. 20–40 min ganze Folge). Final: Cycles 64 Samples GPU, ~16–18 s/Bild, ~5,6 h für 37 s. Cycles erst nach abgenommener Vorschau. **[REGEL]**
- Grade nur auf die Welt, Nami per Maske ungegradet. **[REGEL]**
- Look-Grade V3 (`look_grade.py`, PC): Belichtung im Linearraum mit Schulter, Mondlicht-Weißabgleich außerhalb warmer Lichter, blauer Schatten-Fill, Sättigung ×1,35 nur für kühle Töne, Auto-Belichtung pro Einstellung auf V 44. Getestet an 6 Bildern: V 20–27 → 43–45. **[EXPERIMENT]**
- Render-Einstellungen V2: AgX, Look "Medium High Contrast", exposure 0,3 (+ exp_keys); Bloom über CompositorNodeGlare (Schwelle 1,0 in K1); Cycles Denoise OptiX mit Albedo+Normal, Prefilter ACCURATE, max_bounces 6, transparent 32; Eevee Raytracing an, shadow_ray_count 2, shadow_step_count 8; film_transparent an. **[REGEL, V2]**
- Look-Grade exakte Testwerte: gain 6,5 linear, Schulter x/(1+0,35x); Weißabgleich B ×(1+1,4·0,12), R ×(1−1,2·0,12) außerhalb von Glühflächen (max > 0,35); Schatten-Lift 0,014·(1−L)⁴ blau gewichtet (1,5/0,9/0,6); Sättigung ×1,35 nur nicht-warme Töne, Deckel 58 %; Cyan-Dämpfung (Hue 80–100, S > 90) S −45 %, V −25 %; Auto-Belichtung 2 Iterationen auf V 44; Nami-Maske weich (σ 1,5). Verworfen: grauer Lift 0,05 (Sättigung fiel auf 16), ohne Weißabgleich (Wände lachsrosa). **[EXPERIMENT]**
- Masken-Pass (Cryptomatte, 540x960) für jede Folge, daraus `nami_bbox.json`. Technik: `P["mask_pass"]=1` + `"samples":4`, Matte aus `nami_card` + allen `ov_*` ersetzt den Compositor-Ausgang. PNG grau, **ungespiegelt** → vor der Box `[:, ::-1]`. Box aus Alpha > 127, unsichtbar bei < 30 Pixeln. Werkzeug PC `tests\v2\v2_bbox.py` (Ordner:Bereich, `--cams`, `--check`). Projizierte Box (`tools\nami_area.py`) ist bei kleinen Ansichten 1,3–1,6× zu groß. **[REGEL]**

## 9. VFX-Standards
- Erklärungen als Licht/Objekt in der Welt statt als Karte: Lichtlinie aus Namis Blick, Lichtkeil, Lichtring, Ohr-Wellen, Uhr im Raum, Zeitraffer mit wanderndem Mondlicht. **[REGEL]**
- Röntgen: 45 % Hülle in Namis Silhouette + Gehirn 95 %. In V2 liest sich das als lila Klecks **[OFFEN]**.
- Zzz, Sterne, Staubring bei Landung. **[REGEL]**
- Gras nie durch Objekte. **[REGEL]**

## 10. Szenenaufbau und räumliche Integration
- Sets heute prozedural (Schlafzimmer, Lichtung, Garten) ohne externe Assets → eher leer **[OFFEN]**.
- Figuren: Kontaktschatten, Verdeckung vorn (Gras, Bettkante, Korbrand), gleiches Licht wie das Set. **[REGEL]**
- Nami ≤ 40 % Bild (Ausnahme Close-up am Anfang ≤ 0,8 s), über oder unter ihr ≥ 8 % Bildhöhe frei für Untertitel. **[REGEL]**

## 11. Post (Ton, Untertitel)
- Ton: `pipeline/f22/post/f22_audio.py` (Musik A1, SFX auf Ereignisse), loudnorm −15 LUFS, Peak ≤ −1 dBFS. **[REGEL]**
- Untertitel: `captions_bbox.py`, max. 2 Wörter, Inter ExtraBold, weiß mit Kontur, aktives Wort gelb, Platz aus Masken-Bbox. Problem V2: Größe und Position springen **[OFFEN]**.
- Selbstcheck vor jeder Präsentation: Kontaktbogen mit Untertiteln, Lautheit, Bbox-Stichprobe. **[REGEL]**

## 12. Bibliothek und Versionen
- Eigene Bibliothek: `library/` (Cloud) bzw. `Nami-Blender\library\` (PC), Struktur in ASSET_LIBRARY.md.
- Versionen: V1 = F22 Final 14.12. morgens (`episodes/f22/v1/`), V2 = F22 v2 Final 14.12. 20:14 (`episodes/f22/nami_22_blender_v2.mp4`). **Aktuell stabil: V2.**
