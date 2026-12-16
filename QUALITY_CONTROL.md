# QUALITY CONTROL – Projekt B (Blender 3D)
Pflicht vor jeder Präsentation einer Vorschau oder eines Finals. Ergebnis pro Version unten eintragen.
Prioritäten: **P1** = zerstört Retention/Verstehen · **P2** = deutlich sichtbar · **P3** = Feinschliff. Status: offen / in Arbeit / gelöst (Version) / verworfen.

## Checkliste (jede Version)
| # | Kategorie | Prüfung | Messung / Werkzeug |
|---|---|---|---|
| 1 | Charaktere aus verschiedenen Winkeln | keine Papier-Wirkung, Neigung ≤ 15°, keine Rückenansicht beim Reden, kein Anschnitt | Kontaktbogen 0,2 s, Kamera-CSV |
| 2 | Mimik und Mund | Nami redet in jedem Stimmbild, Mund lesbar (Box ≥ 0,25), Ausdruck passt zum Satz | Sprite-meta mouth, Nami-Box pro Beat |
| 3 | Körperbewegung | kein Schweben/Rutschen, Posenwechsel ≤ 4 Bilder, kein Doppelbild | Bild-für-Bild an Wechseln |
| 4 | Räumliche Integration | Kontaktschatten, Verdeckung vorn, gleiches Licht, Gras nie durch Objekte | Stichproben 1:1 |
| 5 | Schatten und Licht | V 40–48, dunkelste 5 % ≥ 8, Sättigung ≤ 60, Nami ungegradet | HSV-Messung 1 Bild/s |
| 6 | Kamerafahrten | 1 Idee/Beat, 0 Richtungswechsel im Beat, Rick-Spanne Tempo/statisch/Ruck | camflow.py / eval_cam.py + Analytik |
| 7 | Übergänge | keine Schwarzbilder, Wischer ≤ 1 pro Folge, Reißschwenk ≤ 0,7 s | Pixeldifferenz an Nähten |
| 8 | VFX | Erklärung lesbar ohne Ton, Ziel der Lichtlinie im Bild | Auge |
| 9 | Renderqualität | kein Rauschen, keine Fehlbilder, 1111/1111 Bilder, CONT_FAILS 0 | ffprobe, Logs |
| 10 | Originaltreue | Nami-Design unverändert (Knick-Ohr, Blume, Halstuch), Stil der Referenz | Vergleich mit Referenz-Sprite |
| + | Untertitel | nie auf Nami, gleiche Größe, ruhige Position, Safe-Zone | Bbox-Stichprobe, Kontaktbogen |
| + | Ton | −15 LUFS ±0,5, Peak ≤ −1, Sync < 40 ms | ebur128 |

---
## Bewertung V2 (F22 v2 Final, 14.12. 21:50) – Gesamt 5/10
Hook 3 · Kamera 7 · Licht/Look 3 · Nami-Spiel 4 · Integration 5 · Bild erklärt 6 · Untertitel 4 · Übergänge 6 · Ton 8 · Retention 4.
Gemessen: V 24, dunkelste 5 % ≈ 4, Sättigung 63 (Mittel 1 Bild/s); tempo_mittel 0,120.

## Fehlerliste
| ID | Zeit | Problem | Prio | Status |
|---|---|---|---|---|
| Q1 | ganze Folge | viel zu dunkel (V 24 statt 40–48), Mitte braun/matschig | P1 | V03-Vorschau gelöst außer Lichtung/Hook (Eevee, Cycles offen) |
| Q2 | 0–4 s | Hook ohne Handlung, Nami sitzt nur | P1 | V03-Vorschau: Hüpfer + Rückfahrt; V 52,7 zu hell |
| Q3 | 10–15 s, 25–27 s | Nami beim Reden 2–8 % Bild, Mund unlesbar | P1 | V03-Vorschau: Box proj. 0,35–0,5 (Maske offen) |
| Q4 | 30,4–31,0 s | ~1 s Schwarzbild (Wischer), Untertitel auf Schwarz | P1 | gelöst V03-Vorschau (Schnitt auf Aktion) |
| Q5 | ganze Folge | Untertitel springen in Größe/Position, teils winzig (66–72 px) | P2 | offen |
| Q6 | 22,6 s | Sprung: Nami unscharf schwebend, Kopf angeschnitten | P2 | Eevee ok, Cycles-Prüfung offen |
| Q7 | 17–18 s | Namis Kopf links angeschnitten, Wecker dominiert | P2 | gelöst V03-Vorschau |
| Q8 | 26,8–29,5 s | Rückenansicht/flache Karte, Gesicht fehlt, Lichtlinie wirkt als Laser | P2 | gelöst V03-Vorschau (Gesichtsseite, Tür-Spot); Laser 10–12 s noch offen |
| Q9 | 31–37 s | Ende 6 s gleiche Halbtotale, kein Punch, kein Loop | P2 | offen |
| Q10 | ganze Folge | Nami fast immer frontal, Mimik meist gleich | P2 | offen (braucht neue Ansichten/Ausdrücke) |
| Q11 | 19–21 s | Röntgen liest sich als lila Klecks, Gehirn unklar | P2 | offen |
| Q12 | 5–9 s | Wächter = Nami in Grau, liegende Wölfe = Klumpen | P2 | offen |
| Q13 | 5–9 s | grelle türkise Nebelkante quer durchs Bild | P2 | offen (Re-Render Lichtung nötig) |
| Q14 | Bett | Menschen puppenhaft, Köpfe flach, zu klein | P2 | offen |
| Q15 | 4,5 s | Reißschwenk über leere Wand | P3 | offen |
| Q16 | 24,6 + 30,8 s | zweimal derselbe Wischer | P3 | gelöst V03-Vorschau |
| Q17 | Messung | tempo_mittel 0,120 < 0,128; Fluss unterschätzt Dunkelheit | P3 | offen |
| Q18 | Welt | Sets prozedural und leer, keine Texturen | P2 | offen (Assets) |

## Ergänzende Fehleranalyse Maurice (14.12. 23:54) – Regie-Perspektive
Leitsatz: wie ein Animationsfilm-Regisseur denken. Figuren leben glaubwürdig, Kamera transportiert Emotion, Welt wirkt wie eine zusammenhängende Filmproduktion. Umgebung nie Selbstzweck, Nami bleibt visuelle Hauptfigur.
| ID | Bereich | Problem | Prio | Status |
|---|---|---|---|---|
| M1 | Nami | in manchen Einstellungen zu klein, Fokus zu stark auf Umgebung (vgl. Q3, Q7) | P1 | in Arbeit (Stufe 1) |
| M2 | Nami | Emotionen nicht deutlich genug, Körperhaltung stützt Handlung zu wenig | P1 | in Arbeit (Stufe 1) |
| M3 | Nami | zu wenige Perspektiven/Körperhaltungen, flache Darstellung muss weg (vgl. Q10) | P1 | in Arbeit (Nami-Test A/B/C) |
| M4 | Integration | Kontaktpunkte, Schatten, Lichtreaktion, Perspektive, Größenverhältnisse, Interaktion mit Möbeln für ALLE Figuren | P2 | offen |
| M5 | Menschen | dürfen vollständig 3D werden, wenn Integration dadurch besser (vgl. Q14) | P2 | offen (nach Stufe 1) |
| M6 | Wölfe | eigenes Charakterdesign: Anatomie, Gesicht, Proportionen, Fell, Bewegung (vgl. Q12) | P2 | offen |
| M7 | VFX | erzählen über Körper/Gehirn/Gedanken/Wahrnehmung, filmisch und räumlich; keine Standard-Partikel, kein Deko-Leuchten (vgl. Q11) | P2 | offen |
| M8 | Kamera | jede Fahrt mit klarer Absicht, Fokus auf Figuren | P1 | Regel (siehe BIBLE §6) |

**Freigabe Stufe 1 (Bedingungen):** kritische Fehler zuerst; Schwarzbild (Q4), Sprungbild (Q6), Rückenansicht Tür (Q8), Hook (Q2), Nami größer/emotionaler bei Dialog (Q3/M1/M2), Licht grundlegend (Q1). Nur kurze Vorschau der korrigierten Szenen, keine Endproduktion, jede Änderung mit Vorher-Nachher.
**Freigabe Nami-Test:** isolierter Vergleich A (2D + bessere Tiefenebenen), B (2,5D mit räumlicher Geometrie), C (stilisiertes 3D-Modell). Gleiches Licht, gleiche Kamera. Front, Seite, 3/4, Rücken, Kopfbewegung, Mimik, Sprechen, Licht/Schatten, Kamerafahrt. KEINE Freigabe zum Ersetzen; bestehende Nami/2D-Assets unangetastet.
**Stufe 2 (Assets):** erst nach Maurices Prüfung der Vorschau. Assets müssen stilistisch zur stilisierten Welt passen, nicht maximal realistisch.
