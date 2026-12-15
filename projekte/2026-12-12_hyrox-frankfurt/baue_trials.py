#!/usr/bin/env python3
"""Hyrox Frankfurt: 10 Trial Reels (v2, André 13.12.: länger, mehr Material, mehr Text-Beats).
Nutzt Schnitt/Farbe/Text aus baue_breakdown.py. Aufruf: python3 baue_trials.py [--vorschau] [nur=03,07]"""
import os, subprocess, sys, tempfile
import baue_breakdown as bb

HIER = bb.HIER
T = 58            # Textgröße Trend-Stil
Y = 470           # erste Textzeile oben
START = 8 * 3600 + 59 * 60 + 56   # Startzeit (Uhrzeit der Kamera), aus Zieleinlauf zurückgerechnet


def zeilen(*z, y=Y, gr=T, abstand=74):
    return [(t, gr, y + k * abstand, 0) for k, t in enumerate(z) if t]


def gross(t, y=900, gr=130):
    return [(t, gr, y, 0)]


def minute(uhr, a):
    h, m, s_ = (int(x) for x in uhr.split())
    return int((h * 3600 + m * 60 + s_ + a - START) // 60) + 1


# Baustein: (Clip, Start, Dauer, Zoom von/bis, Mitte von/bis, Tempo)
def B(uhr, a, d, z=(1.0, 1.0), m=((0.5, 0.5), (0.5, 0.5)), tempo=1.0):
    return (uhr, a, d, z, m, tempo)


RUN1 = B("09 01 28", 0.3, 2.5, (1.0, 1.08), ((0.5, 0.5), (0.55, 0.5)))
RUN2_WEIT = B("09 10 01", 3.0, 1.8)
RUN3 = B("09 18 39", 2.4, 2.0, (1.25, 1.15), ((0.74, 0.50), (0.70, 0.55)))
RUN4 = B("09 20 17", 0.2, 1.8)
RUN_FARMERS = B("09 47 53", 1.0, 2.0)
RUN7 = B("09 50 28", 3.8, 1.8)
SKI = B("09 03 38", 0.5, 2.0, (1.2, 1.3), ((0.47, 0.42), (0.45, 0.45)))
PUSH = B("09 12 44", 9.6, 2.0, (1.2, 1.3), ((0.47, 0.58), (0.45, 0.60)))
PULL = B("09 20 45", 1.0, 2.0, (1.15, 1.25), ((0.52, 0.62), (0.60, 0.66)))
BBJ = B("09 32 11", 10.9, 2.0, (1.35, 1.45), ((0.32, 0.56), (0.50, 0.58)))
BBJ_LIEGEN = B("09 32 11", 0.6, 2.2, (1.35, 1.45), ((0.52, 0.58), (0.50, 0.60)))
ROW = B("09 39 30", 0.0, 2.0)
ROW_SEITE = B("09 41 31", 1.0, 2.0)
ROW_SEITE2 = B("09 41 40", 0.5, 3.0)
ROW_GESICHT = B("09 39 30", 0.0, 4.0, (1.1, 1.35), ((0.62, 0.50), (0.60, 0.48)), 0.6)
FARMERS = B("09 47 53", 17.2, 2.0, (1.4, 1.5), ((0.58, 0.62), (0.52, 0.72)))
LUNGES = B("09 57 52", 1.0, 2.0)
LUNGES_NAH = B("09 56 02", 8.0, 2.0)
WB = B("10 05 02", 1.0, 2.0)
ZIEL = B("10 09 26", 2.6, 2.4, (1.25, 1.4), ((0.64, 0.50), (0.76, 0.55)))
TAFEL = B("10 10 07", 2.1, 1.6)
LIEGEN = B("10 10 07", 0.6, 3.9, (1.35, 1.6), ((0.42, 0.52), (0.33, 0.74)), 0.33)


def mit(b, d=None, a=None, tempo=None):
    uhr, a0, d0, z, m, t0 = b
    return (uhr, a0 if a is None else a, d0 if d is None else d, z, m, t0 if tempo is None else tempo)


def s(b, texte):
    uhr, a, d, z, m, tempo = b
    return (uhr, a, d, z, m, texte, tempo)


def beats(uhr, a, schritte, z=1.0, m=(0.5, 0.5), tempo=1.0):
    """Ein durchgehender Clip, aufgeteilt in Abschnitte mit wechselndem Text: [(Dauer, Texte), ...]"""
    out = []
    for d, texte in schritte:
        out.append((uhr, a, d, (z, z), (m, m), texte, tempo))
        a += d * tempo
    return out


def zeitstrahl(b):
    return s(b, zeilen("Hyrox Frankfurt") + gross(f"Minute {minute(b[0], b[1])}", y=600, gr=96))


REELS = {
    # 1) Zeitstrahl: jede Station mit Rennminute, Ende am Boden
    "01_minute_fuer_minute": [zeitstrahl(mit(x, d=1.8)) for x in
                              [RUN1, SKI, PUSH, PULL, BBJ, ROW_SEITE, FARMERS, LUNGES, WB]]
                             + [zeitstrahl(mit(ZIEL, d=2.2)),
                                s(LIEGEN, zeilen("Hyrox Frankfurt") + gross("Minute 71", y=600, gr=96))],

    # 2) Ratespiel mit Auflösung über die Anzeigetafel
    "02_rate_meine_zeit": [s(mit(RUN1, d=2.2), zeilen("Rate meine Hyrox-Zeit", "(Auflösung am Ende)"))]
                          + [s(mit(x, d=1.5), zeilen("Rate meine Hyrox-Zeit")) for x in [SKI, PUSH, PULL, BBJ]]
                          + [s(mit(x, d=1.5), zeilen("Schreib deinen Tipp", "in die Kommentare")) for x in
                             [ROW_SEITE, FARMERS, LUNGES, WB]]
                          + [s(ZIEL, zeilen("Gleich…")), s(TAFEL, gross("1:09:44", y=1300)),
                             s(LIEGEN, gross("1:09:44", y=600) + zeilen("Hast du richtig getippt?", y=730))],

    # 3) Rudern: wie es aussieht vs. wie es sich anfühlt
    "03_rudern_aussehen_vs_gefuehl": [s(ROW_SEITE2, zeilen("1000 m Rudern", "nach 40 Minuten Hyrox")),
                                      s(mit(ROW_SEITE, d=3.0, a=1.0), zeilen("Wie es aussieht:", "ganz entspannt")),
                                      s(ROW_GESICHT, zeilen("Wie es sich anfühlt:")),
                                      s(mit(FARMERS, d=2.2), zeilen("Und danach direkt", "Farmers Carry"))],

    # 4) Anatomie eines Burpee Broad Jumps (durchgehender Clip mit Text-Beats)
    "04_anatomie_burpee_broad_jump": [s(mit(B("09 32 08", 0.3, 2.0), d=2.0),
                                        zeilen("Anatomie eines", "Burpee Broad Jumps", "nach 30 Minuten Hyrox"))]
                                     + beats("09 32 11", 0.0, [
                                         (1.1, zeilen("1. Hinlegen")),
                                         (1.8, zeilen("2. Kurz überlegen,", "einfach liegen zu bleiben")),
                                         (2.0, zeilen("3. Doch wieder aufstehen")),
                                         (1.4, zeilen("4. Springen"))], z=1.3, m=(0.5, 0.58))
                                     + beats("09 32 11", 7.2, [(3.8, zeilen("Und das Ganze", "80 Meter lang"))],
                                             z=1.3, m=(0.45, 0.58), tempo=1.5),

    # 5) POV Physio
    "05_pov_physio": beats("09 01 28", 0.2, [(2.2, zeilen("POV: Du bist Physio", "und läufst Hyrox")),
                                              (2.0, zeilen("Minute 2:", "Bloß nicht overpacen.", "Sag ich meinen Patienten auch."))])
                     + [s(PUSH, zeilen(f"Minute {minute('09 12 44', 9.6)}:", "Belastung dosieren.", "Theoretisch.")),
                        s(RUN3, zeilen(f"Minute {minute('09 18 39', 2.4)}:", "Ø 4:08 pro km.", "So viel zum Thema overpacen.")),
                        s(BBJ_LIEGEN, zeilen(f"Minute {minute('09 32 11', 0.6)}:", "Pausen gehören", "zum Training dazu.")),
                        s(WB, zeilen(f"Minute {minute('10 05 02', 1.0)}:", "Schmerz ist ein Signal.", "Meins ist gerade sehr laut.")),
                        s(ZIEL, zeilen("Minute 70:")),
                        s(LIEGEN, zeilen("Ich brauche selbst", "einen Physio"))],

    # 6) Stationen von schnell bis langsam
    "06_stationen_ranking": [s(mit(RUN1, d=2.2), zeilen("Meine 8 Hyrox-Stationen", "von schnell bis langsam"))]
                            + [s(mit(b, d=1.7), zeilen(f"{k}. {n}", t)) for k, (b, n, t) in enumerate([
                                (FARMERS, "Farmers Carry", "2:03"), (PUSH, "Sled Push", "3:02"),
                                (PULL, "Sled Pull", "3:30"), (LUNGES, "Sandbag Lunges", "3:45"),
                                (SKI, "SkiErg", "4:23"), (ROW_SEITE, "Rowing", "4:30"),
                                (BBJ, "Burpee Broad Jumps", "4:47")], 1)]
                            + [s(mit(WB, d=3.2), zeilen("8. Wall Balls", "5:21", "", "Welche ist für dich",
                                                        "die härteste?"))],

    # 7) Sled Push komplett im Zeitraffer, Ende in Echtzeit
    "07_sled_push_komplett": [s(B("09 12 44", 0.0, 3.6, (1.3, 1.3), ((0.5, 0.56), (0.47, 0.58)), 3.0),
                                zeilen("50 m Sled Push", "in 3:02", "", "(3x schneller)")),
                              s(B("09 15 00", 0.0, 4.6, (1.4, 1.4), ((0.5, 0.56), (0.5, 0.56)), 3.0),
                                zeilen("50 m Sled Push", "in 3:02", "", "(3x schneller)")),
                              s(B("09 15 00", 14.3, 2.9), zeilen("Die letzten Meter", "in Echtzeit")),
                              s(mit(PUSH, d=2.0), gross("3:02", y=600) + zeilen("Sled Push", y=720))],

    # 8) Hyrox in 30 Sekunden (Lauf + Station im Wechsel)
    "08_hyrox_in_30_sekunden": [s(mit(x, d=1.6), zeilen("Hyrox in 30 Sekunden", t)) for x, t in [
        (RUN1, "1 km"), (SKI, "1/8 · SkiErg"), (RUN2_WEIT, "2 km"), (PUSH, "2/8 · Sled Push"),
        (RUN3, "3 km"), (PULL, "3/8 · Sled Pull"), (RUN4, "4 km"), (BBJ, "4/8 · Burpee Broad Jumps"),
        (RUN7, "5 km"), (ROW_SEITE, "5/8 · Rowing"), (RUN_FARMERS, "6 km"), (FARMERS, "6/8 · Farmers Carry"),
        (mit(RUN7, a=9.2), "7 km"), (LUNGES, "7/8 · Sandbag Lunges"), (mit(RUN3, a=0.4), "8 km"),
        (WB, "8/8 · Wall Balls")]]
                               + [s(ZIEL, zeilen("Ziel")), s(LIEGEN, gross("1:09:44", y=600))],

    # 9) Zahlen zum Rennen
    "09_zweites_rennen_in_zahlen": [s(mit(RUN1, d=2.2), zeilen("Mein zweites Hyrox", "in Zahlen"))]
                                   + [s(mit(b, d=1.9), zeilen(a, z)) for b, a, z in [
                                       (RUN3, "Laufen", "33:06"), (RUN_FARMERS, "Ø pro km", "4:08"),
                                       (PUSH, "Stationen", "31:21"), (PULL, "Roxzone", "5:24"),
                                       (ROW_SEITE, "Gesamt", "1:09:44"), (WB, "Top", "6,7 %"),
                                       (ZIEL, "Altersklasse", "Platz 18")]]
                                   + [s(TAFEL, zeilen("Frankfurt, danke.")),
                                      s(LIEGEN, zeilen("Und so ging's mir danach:"))],

    # 10) Lunges als kleine Geschichte
    "10_lunges_geschichte": [s(B("09 56 02", 0.0, 3.0), zeilen("100 m Sandbag Lunges", "nach 55 Minuten Hyrox")),
                             s(mit(LUNGES_NAH, d=3.0), zeilen("Erste Hälfte:", "geht noch")),
                             s(B("09 57 52", 1.0, 3.5), zeilen("Zweite Hälfte:", "Gespräch mit mir selbst")),
                             s(B("10 05 02", 1.0, 3.0), zeilen("Danach:", "100 Wall Balls. Super."))],
}


def bauen(name, segmente):
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp"))
    teile, total = [], 0.0
    for i, sg in enumerate(segmente):
        p, d = bb.segment(i, sg, tmp)
        teile.append(p); total += d
    liste = os.path.join(tmp, "liste.txt")
    open(liste, "w").write("".join(f"file '{p}'\n" for p in teile))
    ziel = os.path.join(HIER, "reels", "trials", f"{name}.mp4")
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste,
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", ziel], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", "0.5", "-i", ziel, "-frames:v", "1",
                    ziel.replace(".mp4", ".cover.jpg")], check=True)
    print(f"-> {name} ({total:.1f}s)")


def main():
    nur = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("nur=")), None)
    for name, seg in REELS.items():
        if nur and name[:2] not in nur:
            continue
        bauen(name, seg)


if __name__ == "__main__":
    main()
