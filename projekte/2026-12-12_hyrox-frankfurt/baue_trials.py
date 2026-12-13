#!/usr/bin/env python3
"""Hyrox Frankfurt: 10 Trial Reels aus dem Rennmaterial. Nutzt Schnitt/Farbe/Text aus baue_breakdown.py.
Aufruf: python3 baue_trials.py [--vorschau] [nur=03,07]"""
import os, subprocess, sys, tempfile
import baue_breakdown as bb

HIER = bb.HIER
T = 58          # Textgröße Trend-Stil
Y = 470         # erste Textzeile oben


def zeilen(*z, y=Y, gr=T, abstand=74):
    return [(t, gr, y + k * abstand, 0) for k, t in enumerate(z)]


def zeit_gross(t="1:09:44", y=900):
    return [(t, 130, y, 0)]


# Clip-Bausteine: (Clip, Start, Dauer, Zoom, Mitte, Tempo)
RUN1 = ("09 01 28", 0.3, 2.5, (1.0, 1.08), ((0.5, 0.5), (0.55, 0.5)), 1.0)
RUN3 = ("09 18 39", 2.4, 2.0, (1.25, 1.15), ((0.74, 0.50), (0.70, 0.55)), 1.0)
SKI = ("09 03 38", 0.5, 2.0, (1.2, 1.3), ((0.47, 0.42), (0.45, 0.45)), 1.0)
PUSH = ("09 12 44", 9.6, 2.0, (1.2, 1.3), ((0.47, 0.58), (0.45, 0.60)), 1.0)
PUSH_LANG = ("09 12 44", 6.0, 5.6, (1.35, 1.1), ((0.47, 0.56), (0.46, 0.60)), 1.0)
PULL = ("09 20 45", 1.0, 2.0, (1.15, 1.25), ((0.52, 0.62), (0.60, 0.66)), 1.0)
BBJ = ("09 32 11", 10.9, 2.0, (1.35, 1.45), ((0.32, 0.56), (0.50, 0.58)), 1.0)
BBJ_LIEGEN = ("09 32 11", 0.6, 2.6, (1.35, 1.5), ((0.52, 0.58), (0.50, 0.60)), 1.0)
ROW = ("09 39 30", 0.0, 2.0, (1.0, 1.0), ((0.5, 0.5), (0.5, 0.5)), 1.0)
ROW_GESICHT = ("09 39 30", 0.0, 3.4, (1.15, 1.35), ((0.62, 0.50), (0.60, 0.48)), 0.75)
FARMERS = ("09 47 53", 17.2, 2.0, (1.4, 1.5), ((0.58, 0.62), (0.52, 0.72)), 1.0)
LUNGES = ("09 56 02", 8.0, 2.0, (1.0, 1.0), ((0.5, 0.5), (0.5, 0.5)), 1.0)
LUNGES_LANG = ("09 56 02", 8.0, 4.0, (1.0, 1.08), ((0.5, 0.5), (0.6, 0.5)), 1.0)
WB = ("10 05 02", 1.0, 2.0, (1.0, 1.0), ((0.5, 0.5), (0.5, 0.5)), 1.0)
WB_LANG = ("10 05 02", 1.0, 5.0, (1.0, 1.1), ((0.5, 0.5), (0.45, 0.48)), 1.0)
ZIEL = ("10 09 26", 2.6, 2.4, (1.25, 1.4), ((0.64, 0.50), (0.76, 0.55)), 1.0)
LIEGEN = ("10 10 07", 0.6, 3.9, (1.35, 1.6), ((0.42, 0.52), (0.33, 0.74)), 0.33)


def kurz(b, dauer):
    """Baustein auf andere Länge kürzen."""
    return (b[0], b[1], dauer) + b[3:]


def s(b, texte):
    uhr, a, d, z, m, tempo = b
    return (uhr, a, d, z, m, texte, tempo)


STATIONEN = [SKI, PUSH, PULL, BBJ, ROW, FARMERS, LUNGES, WB]
NAMEN = ["Ski", "Sled Push", "Sled Pull", "Burpee Broad Jumps", "Row", "Farmers Carry", "Sandbag Lunges",
         "Wall Balls"]

REELS = {
    "01_minute_2_vs_70": [s(RUN1, zeilen("Hyrox", "Minute 2")), s(LIEGEN, zeilen("Hyrox", "Minute 70"))],
    "02_rate_meine_zeit": [s(kurz(RUN1, 1.2), zeilen("Rate meine Hyrox-Zeit", "(ohne zu spulen)"))]
                          + [s(kurz(b, 1.0), zeilen("Rate meine Hyrox-Zeit", "(ohne zu spulen)")) for b in STATIONEN]
                          + [s(LIEGEN, zeit_gross())],
    "03_rudern_gesicht": [s(ROW_GESICHT, zeilen("Mein Gesicht beim Rudern", "nach 40 Minuten Hyrox"))],
    "04_burpee_broad_jumps": [s(BBJ_LIEGEN, zeilen("Burpee Broad Jumps", "nach 30 Minuten Hyrox"))],
    "05_pov_physio": [s(kurz(RUN1, 1.4), zeilen("POV: Du bist Physio", "und läufst Hyrox"))]
                     + [s(kurz(b, 1.0), []) for b in STATIONEN]
                     + [s(LIEGEN, zeilen("…und brauchst danach", "selbst einen Physio"))],
    "06_haerteste_station": [s(WB_LANG, zeilen("Wall Balls nach", "über 1 Stunde Hyrox", "", "Welche Station ist",
                                              "für dich die härteste?"))],
    "07_sled_push": [s(PUSH_LANG, zeilen("Sled Push", "3:02"))],
    "08_hyrox_in_10_sekunden": [s(kurz(b, 1.1), zeilen("Hyrox in 10 Sekunden", f"{k + 1}/8 · {n}"))
                                for k, (b, n) in enumerate(zip(STATIONEN, NAMEN))]
                               + [s(kurz(LIEGEN, 2.4), zeilen("Hyrox in 10 Sekunden") + zeit_gross())],
    "09_zweites_rennen": [s(kurz(RUN1, 2.0), zeilen("Mein zweites Hyrox")),
                          s(kurz(SKI, 1.8), zeilen("Mein zweites Hyrox", "1:09:44")),
                          s(kurz(PUSH, 1.8), zeilen("Mein zweites Hyrox", "1:09:44", "Top 6,7 %")),
                          s(kurz(WB, 1.8), zeilen("Mein zweites Hyrox", "1:09:44", "Top 6,7 %",
                                                  "Platz 18 in meiner Altersklasse")),
                          s(LIEGEN, zeilen("Und so ging's mir danach:"))],
    "10_lunges": [s(LUNGES_LANG, zeilen("Sandbag Lunges", "nach 55 Minuten Hyrox", "", "Meine Beine: nicht mehr da"))],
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
