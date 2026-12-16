# Nami 3D – Runde 11 (15.12.2026)

Isoliert in `tests/nami3d/`. Sicherung in `rounds/r11/`: `nami_r11.blend`, Skripte, `c3/`, `prep_r11.json`.

## Gesamt R11: **7,5 / 10** (R10: 7,5)

Die Gesamtnote ist der schwächste Einzelpunkt, jetzt nur noch S5 Profil.

| Punkt | R10 | **R11** | Messwert R11 |
|---|---|---|---|
| S1 Front-Silhouette | 10,0 | 10,0 | IoU 0,984 |
| S2 Gesicht frontal | 8,7 | 8,7 | SSIM 0,860 |
| S3 Farben | 9,9 | 9,9 | |
| S4 3/4, nur Kopf | 8,3 | 8,3 | |
| S5 Profil | 7,5 | 7,5 | Kopf-IoU 0,826 (nur Umriss) |
| S6 Rücken | 10,0 | 10,0 | IoU 0,955 |
| S7 Zusätze | 9,0 | 9,0 | |
| S8 Rute | 8 | 8 | Urteil |
| S9 Linien | 7,5 | **8** | Urteil |
| S10 Mimik und Sprechen | 9,3 | 9,3 | |
| S11 Kamerafahrt | 7,5 | **8** | Urteil (Orbit-Kontaktbogen) |

**Die drei schwächsten Punkte:**
1. S5 Profil (7,5)
2. S8, S9 und S11 (je 8)
3. S2 Gesicht frontal (8,7)

## Änderungen und Gründe
1. **Profil-Auge als gezeichnetes Auge.**
   - Bisher wurde das Front-Auge bei 90° verzerrt aufgetragen.
   - Jetzt kommt das Auge aus der Seitenzeichnung: Es ist auf die Augenhöhe der Frontzeichnung skaliert (Faktor 0,86) und sitzt genau dort, wo das Front-Auge auf dem 3D-Kopf liegt (Tiefe aus der Tiefenkarte).
   - Es wird nur nahe der reinen Seitenansicht eingeblendet (Blick 12–30° von der Seitenachse).
   - **Abgrenzung zum Fehlversuch R5:** Damals wurde der ganze Kopf der Seitenzeichnung projiziert. Ihre Proportionen (stehender Hund, lange Schnauze) passen nicht, das Auge saß zu weit vorn und war zu groß. Jetzt wird nur das Auge übertragen, und Größe und Lage kommen aus unserem eigenen Modell.
   - Erster Versuch: Das Auge war unsichtbar, weil die Normalen-Sperre die nach vorn geneigte Augenpartie ausschloss. Die Sperre ist jetzt gelockert (`vps_n0` -1,0, `vps_n1` -0,7).
2. **Nase wächst weich ein:** Die 3D-Nase skaliert zwischen 44° und 60° mit Smoothstep. Bisher sprang sie bei 52° auf.

## Was fehlt
- **Profil (S5 7,5):**
  - Die gemessene Profil-IoU ist ein reiner Umriss-Wert, das neue Auge verändert ihn nicht.
  - Der Umriss weicht vor allem an den Ohren und am fehlenden Mund ab. Die Seitenzeichnung zeigt einen offenen Mund mit Zunge, das Modell nicht.
- **Rücken-Schrägen:** Ohr und Hinterkopf sind etwas streifig.
- **Rute:** hinten ca. 25 % seitlich.
- **Gesicht frontal:** Blütenblätter nicht einzeln umrandet (SSIM 0,86).
