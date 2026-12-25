#!/usr/bin/env python3
"""Hyrox/Running: 20 weitere Trial Reels (11–30), jeweils Deutsch und Englisch.
Bausteine aus baue_trials.py (Hyrox Frankfurt, HDR) + Lauf-Handyclips aus story_roh/ (SDR, Präfix "story:").
Inhalte: Humor/Erfahrung + Andrés eigene Rennzahlen (Ergebnisliste) + offizielles Hyrox-Format (Distanzen).

Aufruf: python3 baue_trials2.py [--vorschau] [nur=11,14] [en]   -> reels/trials2/<name>.mp4 bzw. <name>_en.mp4"""
import os, subprocess, sys, tempfile
import baue_breakdown as bb
from baue_trials import (B, mit, s, beats, zeilen, gross, RUN1, RUN2_WEIT, RUN3, RUN4, RUN_FARMERS, RUN7, SKI, PUSH,
                         PULL, BBJ, BBJ_LIEGEN, ROW_SEITE, ROW_SEITE2, ROW_GESICHT, FARMERS, LUNGES, WB, ZIEL,
                         TAFEL, LIEGEN)

HIER = bb.HIER
EN = "en" in sys.argv[1:]
ZIEL_ORDNER = os.path.join(HIER, "reels", "trials2")

# --- Handyclips vom Training (SDR, kein Tonemapping) ---
_clip_hdr, _tonemap_hdr = bb.clip, bb.TONEMAP
STORY = os.path.join(HIER, "story_roh")


def _clip(uhr):
    return os.path.join(STORY, uhr[6:] + ".mov") if uhr.startswith("story:") else _clip_hdr(uhr)


bb.clip = _clip

GESICHT = B("story:IMG_4472", 3.8, 3.0, (1.0, 1.06))           # seitlich, Blick nach vorn
GESICHT2 = B("story:IMG_4472", 1.6, 2.2, (1.0, 1.06))
FUESSE = B("story:IMG_4474", 0.5, 2.5)
UHR_SCHWENK = B("story:IMG_4475", 1.4, 3.6)                     # gehen, Schwenk auf die Uhr (12,01 km)


def L(de, en):
    return en if EN else de


def z(de, en, **kw):
    return zeilen(*L(de, en), **kw)


def R(name):
    """Reel-Definitionen; Texte jeweils (deutsch, englisch)."""
    return {
        "11_plan_vs_adrenalin": [
            s(mit(RUN1, d=2.4), z(("Plan für Kilometer 1:", "locker anlaufen"), ("Plan for kilometer 1:", "start easy"))),
            s(mit(RUN3, d=1.6, tempo=1.5), z(("Adrenalin:", "nö"), ("Adrenaline:", "nope"))),
            s(mit(BBJ_LIEGEN, d=2.4), z(("Ich bei Kilometer 4:",), ("Me at kilometer 4:",))),
            s(mit(LIEGEN, d=2.6), z(("Halt dich an deinen Plan.", "Auch bei Kilometer 1."),
                                    ("Stick to your plan.", "Even at kilometer 1.")))],

        "12_was_keiner_sagt": [
            s(mit(RUN1, d=2.4), z(("Was dir vor deinem", "ersten Hyrox keiner sagt"),
                                  ("What nobody tells you", "before your first Hyrox"))),
            s(mit(RUN4, d=2.0), z(("Die Roxzone ist länger,", "als du denkst"), ("The Roxzone is longer", "than you think"))),
            s(mit(LUNGES, d=2.0), z(("Nach den Lunges läufst du", "wie ein Roboter"),
                                    ("After the lunges", "you run like a robot"))),
            s(mit(WB, d=2.0), z(("Wall Ball Nr. 70 wiegt", "gefühlt das Doppelte"), ("Wall ball no. 70", "feels twice as heavy"))),
            s(mit(ZIEL, d=2.4), z(("Und trotzdem willst du", "direkt das nächste"), ("And you still want", "to sign up for the next one")))],

        "13_nur_laufen": [
            s(mit(RUN1, d=2.2), z(("„Hyrox ist doch", "nur Laufen“"), ("\"Hyrox is just", "running\""))),
            s(mit(PUSH, d=1.4), z(("Sled Push",), ("Sled push",))),
            s(mit(PULL, d=1.4), z(("Sled Pull",), ("Sled pull",))),
            s(mit(BBJ, d=1.4), z(("Burpee Broad Jumps",), ("Burpee broad jumps",))),
            s(mit(FARMERS, d=1.4), z(("Farmers Carry",), ("Farmers carry",))),
            s(mit(WB, d=1.4), z(("100 Wall Balls",), ("100 wall balls",))),
            s(mit(LIEGEN, d=2.8), z(("Klar. Nur Laufen.",), ("Sure. Just running.",)))],

        "14_mein_kopf": [
            s(mit(RUN1, d=1.9), z(("Mein Kopf beim Hyrox", "km 1: Ich bin eine Maschine"),
                                  ("My brain during Hyrox", "km 1: I'm a machine"))),
            s(mit(PUSH, d=1.7), z(("Mein Kopf beim Hyrox", "Sled Push: okay, schwer"),
                                  ("My brain during Hyrox", "Sled push: okay, heavy"))),
            s(mit(RUN4, d=1.7), z(("Mein Kopf beim Hyrox", "km 4: Wer hat das geplant?"),
                                  ("My brain during Hyrox", "km 4: who planned this?"))),
            s(mit(BBJ_LIEGEN, d=1.9), z(("Mein Kopf beim Hyrox", "Burpees: Ich lieg nur kurz"),
                                        ("My brain during Hyrox", "Burpees: just lying here a sec"))),
            s(mit(LUNGES, d=1.7), z(("Mein Kopf beim Hyrox", "km 7: Warum mach ich das?"),
                                    ("My brain during Hyrox", "km 7: why do I do this?"))),
            s(mit(ZIEL, d=2.4), z(("Mein Kopf beim Hyrox", "Ziel: Wann ist das nächste?"),
                                  ("My brain during Hyrox", "Finish: when's the next one?")))],

        "15_regen_12km": [
            s(GESICHT, z(("Regen. 12 km.", "Allein."), ("Rain. 12 km.", "Alone."))),
            s(FUESSE, z(("Keiner schaut zu.",), ("Nobody's watching.",))),
            s(UHR_SCHWENK, z(("Genau da wird", "das Rennen entschieden."), ("That's where", "the race is decided.")))],

        "16_rate_meine_pace": [
            s(mit(RUN1, d=2.2), z(("Wie schnell lauf ich hier?", "Tipp in die Kommentare"),
                                  ("How fast am I running here?", "Guess in the comments"))),
            s(mit(RUN3, d=1.8), z(("Zwischen Sled Push", "und Sled Pull"), ("Between sled push", "and sled pull"))),
            s(mit(RUN7, d=1.8), z(("Nach 5 Stationen",), ("After 5 stations",))),
            s(mit(RUN_FARMERS, d=1.8), z(("Auflösung…",), ("Answer…",))),
            s(mit(TAFEL, d=1.6), gross("4:08", y=760) + z(("Ø pro Kilometer",), ("average per kilometer",), y=900)),
            s(mit(LIEGEN, d=2.4), z(("Lagst du richtig?",), ("Did you get it right?",)))],

        "17_was_hyrox_mir_beigebracht_hat": [
            s(mit(RUN1, d=2.2), z(("Was mir Hyrox", "beigebracht hat"), ("What Hyrox", "taught me"))),
            s(mit(PUSH, d=2.0), z(("Langsam ist auch vorwärts.",), ("Slow is still forward.",))),
            s(mit(BBJ_LIEGEN, d=2.2), z(("Aufstehen zählt mehr", "als liegen bleiben."), ("Getting up counts", "more than staying down."))),
            s(mit(ROW_SEITE, d=2.0), z(("Atmen. Einfach atmen.",), ("Breathe. Just breathe.",))),
            s(mit(ZIEL, d=2.4), z(("Ankommen ist auch", "ein Sieg."), ("Finishing", "is a win too.")))],

        "18_vorher_nachher": [
            s(mit(RUN1, d=2.6), z(("Ich vor Hyrox",), ("Me before Hyrox",))),
            s(LIEGEN, z(("Ich nach Hyrox",), ("Me after Hyrox",)))],

        "19_sled_erwartung_realitaet": [
            s(B("09 12 44", 0.0, 3.0, (1.3, 1.3), ((0.5, 0.56), (0.47, 0.58)), 3.0),
              z(("So dachte ich, sieht", "mein Sled Push aus"), ("How I thought", "my sled push would look"))),
            s(B("09 15 00", 14.3, 3.4, (1.3, 1.4), ((0.5, 0.56), (0.5, 0.58)), 0.6),
              z(("So sah er wirklich aus",), ("How it actually looked",))),
            s(mit(PUSH, d=2.0), gross("3:02", y=600) + z(("für 50 Meter",), ("for 50 meters",), y=720))],

        "20_doubles_partner": [
            s(mit(RUN1, d=2.0), z(("Such dir einen", "Doubles-Partner, der…"), ("Find a doubles", "partner who…"))),
            s(mit(RUN3, d=1.8), z(("…dein Tempo mitgeht",), ("…matches your pace",))),
            s(mit(PUSH, d=1.8), z(("…beim Sled nicht aufgibt",), ("…doesn't quit on the sled",))),
            s(mit(BBJ, d=1.8), z(("…die Burpees nicht abkürzt",), ("…doesn't cut the burpees short",))),
            s(mit(LIEGEN, d=2.6), z(("…und dich danach", "vom Boden hebt"), ("…and picks you up", "off the floor after"))),
            s(mit(TAFEL, d=1.6), z(("Markier ihn.",), ("Tag them.",)))],

        "21_wall_balls_phasen": beats("10 05 02", 0.0, [
            (1.9, z(("Wall Balls", "Satz 1: easy"), ("Wall balls", "Set 1: easy"))),
            (1.9, z(("Wall Balls", "Satz 4: Ich zähl jede Wdh."), ("Wall balls", "Set 4: counting every rep"))),
            (2.2, z(("Wall Balls", "Satz 8: Verhandlungen", "mit mir selbst"), ("Wall balls", "Set 8: negotiating", "with myself")))],
            z=1.0) + [s(mit(TAFEL, d=1.8), gross("5:21", y=600) + z(("später",), ("later",), y=720))],

        "22_roxzone": [
            s(mit(RUN1, d=2.2), z(("Die Station, über die", "keiner redet"), ("The station", "nobody talks about"))),
            s(mit(RUN4, d=1.8), gross("Roxzone", y=600, gr=110)),
            s(mit(PULL, d=2.0), z(("Bei mir: 5:24",), ("Mine: 5:24",))),
            s(mit(WB, d=2.2), z(("Länger als meine", "Wall Balls (5:21)"), ("Longer than", "my wall balls (5:21)"))),
            s(mit(RUN7, d=2.4), z(("Wechsel üben", "lohnt sich."), ("Practice", "your transitions.")))],

        "23_nur_noch_ein_km": [
            s(mit(RUN1, d=1.7), z(("„Nur noch 1 km“", "(1/8)"), ("\"Just 1 more km\"", "(1/8)"))),
            s(mit(RUN2_WEIT, d=1.5), z(("„Nur noch 1 km“", "(2/8)"), ("\"Just 1 more km\"", "(2/8)"))),
            s(mit(RUN4, d=1.5), z(("„Nur noch 1 km“", "(4/8)"), ("\"Just 1 more km\"", "(4/8)"))),
            s(mit(RUN7, d=1.5, a=9.2), z(("„Nur noch 1 km“", "(7/8)"), ("\"Just 1 more km\"", "(7/8)"))),
            s(mit(RUN3, d=1.8, a=0.4), z(("8/8: Diesmal stimmt's",), ("8/8: this time it's true",))),
            s(mit(ZIEL, d=2.2), [])],

        "24_burpees_zeitlupe": [
            s(mit(BBJ, d=3.4, tempo=0.5), z(("80 m Burpee Broad Jumps", "in Zeitlupe"), ("80 m of burpee broad jumps", "in slow motion"))),
            s(mit(BBJ, d=2.4, a=12.6, tempo=0.5), z(("Sieht fast elegant aus",), ("Looks almost elegant",))),
            s(mit(BBJ_LIEGEN, d=2.4), z(("In Echtzeit:", "eher nicht"), ("In real time:", "not so much")))],

        "25_training_vs_rennen": [
            s(GESICHT2, z(("Training:", "allein im Regen"), ("Training:", "alone in the rain"))),
            s(mit(FUESSE, d=2.0), z(("Training:", "allein im Regen"), ("Training:", "alone in the rain"))),
            s(mit(RUN1, d=2.0), z(("Rennen:", "Halle, Musik, Publikum"), ("Race:", "arena, music, crowd"))),
            s(mit(ZIEL, d=2.4), z(("Das eine gibt's nicht", "ohne das andere."), ("You don't get one", "without the other.")))],

        "26_was_hinter_der_zeit_steckt": [
            s(mit(RUN1, d=1.8), z(("Was hinter", "1:09:44 steckt"), ("What's behind", "1:09:44"))),
            s(mit(RUN3, d=1.3), z(("8 km Laufen",), ("8 km running",))),
            s(mit(SKI, d=1.3), z(("1000 m SkiErg",), ("1000 m SkiErg",))),
            s(mit(PUSH, d=1.3), z(("50 m Sled Push",), ("50 m sled push",))),
            s(mit(PULL, d=1.3), z(("50 m Sled Pull",), ("50 m sled pull",))),
            s(mit(BBJ, d=1.3), z(("80 m Burpee Broad Jumps",), ("80 m burpee broad jumps",))),
            s(mit(ROW_SEITE, d=1.3), z(("1000 m Rudern",), ("1000 m row",))),
            s(mit(FARMERS, d=1.3), z(("200 m Farmers Carry",), ("200 m farmers carry",))),
            s(mit(LUNGES, d=1.3), z(("100 m Sandbag Lunges",), ("100 m sandbag lunges",))),
            s(mit(WB, d=1.3), z(("100 Wall Balls",), ("100 wall balls",))),
            s(TAFEL, gross("1:09:44", y=1300))],

        "27_dieser_moment": [
            s(mit(ZIEL, d=3.6, tempo=0.6), z(("Dieser Moment.",), ("This moment.",))),
            s(mit(LIEGEN, d=3.4), z(("Dafür die ganzen", "Monate Training."), ("That's what all", "the months of training were for.")))],

        "28_ist_hyrox_hart": [
            s(mit(RUN1, d=2.0), z(("Wenn mich jemand fragt,", "ob Hyrox hart ist:"), ("When someone asks me", "if Hyrox is hard:"))),
            s(LIEGEN, z(("Nächste Frage.",), ("Next question.",), y=1300))],

        "29_rudern_gesicht": [
            s(mit(ROW_SEITE2, d=1.8), z(("Coach: „Beim Rudern", "Gesicht entspannt lassen“"),
                                       ("Coach: \"Keep your face", "relaxed on the rower\""))),
            s(ROW_GESICHT, z(("Mein Gesicht:",), ("My face:",)))],

        "30_farmers_carry": [
            s(mit(FARMERS, d=2.4), z(("Die einzige Station,", "die sich gut anfühlt"), ("The only station", "that feels good"))),
            s(mit(FARMERS, d=2.0, a=19.4), z(("Farmers Carry",), ("Farmers carry",))),
            s(mit(RUN_FARMERS, d=2.2), gross("2:03", y=600) + z(("meine schnellste Station",), ("my fastest station",), y=720)),
            s(mit(LUNGES, d=2.0), z(("Danach: Lunges.", "Gefühl weg."), ("Next up: lunges.", "Feeling gone.")))],
    }[name]


NAMEN = ["11_plan_vs_adrenalin", "12_was_keiner_sagt", "13_nur_laufen", "14_mein_kopf", "15_regen_12km",
         "16_rate_meine_pace", "17_was_hyrox_mir_beigebracht_hat", "18_vorher_nachher", "19_sled_erwartung_realitaet",
         "20_doubles_partner", "21_wall_balls_phasen", "22_roxzone", "23_nur_noch_ein_km", "24_burpees_zeitlupe",
         "25_training_vs_rennen", "26_was_hinter_der_zeit_steckt", "27_dieser_moment", "28_ist_hyrox_hart",
         "29_rudern_gesicht", "30_farmers_carry"]


def bauen(name, segmente):
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp"))
    teile, total = [], 0.0
    for i, sg in enumerate(segmente):
        bb.TONEMAP = "null" if sg[0].startswith("story:") else _tonemap_hdr
        p, d = bb.segment(i, sg, tmp)
        teile.append(p); total += d
    bb.TONEMAP = _tonemap_hdr
    liste = os.path.join(tmp, "liste.txt")
    open(liste, "w").write("".join(f"file '{p}'\n" for p in teile))
    ziel = os.path.join(ZIEL_ORDNER, f"{name}{'_en' if EN else ''}.mp4")
    os.makedirs(ZIEL_ORDNER, exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste,
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", ziel], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", "0.5", "-i", ziel, "-frames:v", "1",
                    ziel.replace(".mp4", ".cover.jpg")], check=True)
    print(f"-> {os.path.basename(ziel)} ({total:.1f}s)", flush=True)


def main():
    nur = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("nur=")), None)
    for name in NAMEN:
        if nur and name[:2] not in nur:
            continue
        bauen(name, R(name))


if __name__ == "__main__":
    main()
