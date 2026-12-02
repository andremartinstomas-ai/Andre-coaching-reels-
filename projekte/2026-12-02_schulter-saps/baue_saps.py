#!/usr/bin/env python3
"""Schulter-Übungsbuffet (subakromiales Schmerzsyndrom): Teil 1 Beginner, Teil 2 Fortgeschritten."""
import json
from pathlib import Path

P = Path(__file__).resolve().parent
SICHER = "Wenn etwas wehtut, nicht tiefer in die Bewegung gehen."
HOOK_ZEIT, INTRO_ZEIT, PRO = 3.0, 2.6, 4.6

# (Clip, Start, Name, Dosierung)
BEGINNER = [  # Startzeiten so gewaehlt, dass die Uebung sichtbar ist und der Blick nach vorn geht
    (7, 66.5, "Rolle nach vorn-oben schieben", "3 × 8–10"),
    (3, 19.2, "Außenrotation mit Band halten", "isometrisch · 4 × 30–45 Sek"),
    (2, 31.0, "Außenrotation gegen die Wand", "isometrisch · 4 × 30–45 Sek"),
    (2, 8.0, "Abduktion gegen die Wand", "isometrisch, Arm gestreckt · 4 × 30–45 Sek"),
    (3, 38.8, "Einarmiges Rudern mit Band", "3 × 12–15 pro Seite"),
    (1, 62.0, "Wand-Liegestütz", "3 × 10–15"),
    (1, 80.5, "Wand-Liegestütz, ein Arm oben", "schwerer · 3 × 8–12"),
    (6, 6.0, "Liegestütz auf den Knien", "3 × 8–12"),
    (7, 98.0, "Liegestütz mit Hand auf der Rolle", "mehr Streckung im Schultergelenk · 3 × 6–10"),
]
FORTGESCHRITTEN = [  # (Clip, Start, Name, Dosierung[, Laenge])
    (4, 15.0, "Face Pulls", "mit Band · 3 × 12–15"),
    (6, 62.0, "Reverse Butterfly", "mit Band · 3 × 12–15"),
    (5, 22.0, "Exzentrische Außenrotation", "liegend, langsam ablassen · 3 × 8–10"),
    (4, 97.0, "Exzentrische Innenrotation", "sitzend, langsam ablassen · 3 × 8–10"),
    (4, 61.5, "Seitheben", "3 × 10–12"),
    (5, 57.5, "Einarmig über Kopf drücken", "sitzend · 3 × 8–10 pro Seite"),
    (6, 13.0, "Liegestütz", "3 × 6–10"),
    (5, 99.2, "Liegestütz in den Hund", "3 × 6–8", 7.0),
]
INTRO_STANDBILD = {}  # kein Standbild am Anfang (André): Hook laeuft ueber die erste Uebung mit Zoom-out

QUELLEN = [
    {"text": "Übungstherapie ist die Erstlinienbehandlung bei subakromialen Schulterschmerzen; eine beste Übung oder Dosierung ist nicht belegt.",
     "quelle": "Pieters L et al. Update of systematic reviews on conservative physical therapy interventions for subacromial shoulder pain. J Orthop Sports Phys Ther 2020;50(3):131–141",
     "status": "belegt"},
    {"text": "Subakromiales Schmerzsyndrom bevorzugt konservativ behandeln, spezifische Übungen mit niedriger Intensität und hoher Frequenz.",
     "quelle": "Diercks R et al. Guideline for diagnosis and treatment of subacromial pain syndrome. Acta Orthop 2014;85(3):314–322",
     "status": "konsens"},
]


def baue(name, uebungen, hook, unter, intro, ende_label, ende_titel, caption, tags):
    segs, kapitel, t = [], [], 0.0
    n = len(uebungen)
    standbild = INTRO_STANDBILD.get(name)
    if standbild:
        segs.append({"quelle": f"../roh/clip_{standbild[0]}.mov", "start": standbild[1], "ende": standbild[1] + HOOK_ZEIT + INTRO_ZEIT,
                     "ton": False, "standbild": True, "zoom": 1.42, "fokus_y": 0.0})
        t = HOOK_ZEIT + INTRO_ZEIT
    for i, u in enumerate(uebungen):
        clip, start, titel, dosis = u[:4]
        laenge = (u[4] if len(u) > 4 else PRO) + (HOOK_ZEIT + INTRO_ZEIT if i == 0 and not standbild else 0)
        seg = {"quelle": f"../roh/clip_{clip}.mov", "start": start, "ende": round(start + laenge, 2), "ton": False, "zoom": 1.0}
        if titel == "Reverse Butterfly":
            seg.update(zoom=1.42, fokus_y=0.0)
        segs.append(seg)
        k0 = t + (HOOK_ZEIT + INTRO_ZEIT if i == 0 and not standbild else 0)
        kapitel.append({"start": round(k0, 2), "ende": round(t + laenge, 2), "label": f"Option {i + 1} von {n}",
                        "titel": titel, "info": dosis})
        t += laenge
    # Schlusskarte: letztes Bild einfrieren
    last = segs[-1]
    segs.append({"quelle": last["quelle"], "start": round(last["ende"] - 0.05, 2), "ende": round(last["ende"] + 2.45, 2),
                 "ton": False, "standbild": True, "zoom": 1.0})
    kapitel.append({"start": round(t, 2), "ende": round(t + 2.5, 2), "label": ende_label, "titel": ende_titel,
                    "fortschritt": False})
    t += 2.5
    spec = {
        "titel": name, "ausgabe": f"../reels/{name}.mp4", "uebung": True,
        "skript": {"hook": hook.replace("*", "").replace("\n", " "),
                   "aufbau": "Übungsauswahl statt fester Plan: jede Option mit Dosierung, man nimmt, was sich gut anfühlt.",
                   "payoff": "Fertiges Übungs-Buffet zum Speichern."},
        "hook": {"text": hook, "unterzeile": unter, "dauer": HOOK_ZEIT, "animation": "slam", "punch_in": True,
                 "zoom_out_staerke": 0.7, "zoom_out_dauer": 1.1,
                 "visuell": "Punch-in auf die erste Übung (Bewegung im ersten Frame)"},
        "segmente": segs, "untertitel": False,
        "einblendungen": [{"start": HOOK_ZEIT, "ende": HOOK_ZEIT + INTRO_ZEIT, "text": intro, "y": 700}],
        "kapitel": kapitel,
        "untertitel_manuell": [{"start": HOOK_ZEIT + INTRO_ZEIT, "ende": round(t, 2), "text": SICHER, "groesse": 52}],
        "aussagen": QUELLEN, "caption": caption, "hashtags": tags,
        "hinweise": ["Keine Soundeffekte; Trend-Sound in Instagram darunterlegen.",
                     "Übungsnamen bitte prüfen (aus dem Bild erschlossen)."]}
    (P / "specs" / f"{name}.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2))
    return t


CAP1 = ("Schulter zickt beim Heben? Hier ist dein Übungs-Buffet für den Einstieg, alles unter Schulterhöhe.\n\n"
        "Kein fester Plan: Such dir die Übungen aus, die sich gut anfühlen. Was gerade nicht geht, lässt du einfach weg. "
        "Ein leichtes Ziehen ist okay, solange es danach nicht schlimmer wird.\n\n"
        "Wenn etwas wehtut, nicht tiefer in die Bewegung gehen.\n\n"
        "Speicher dir das Reel. Teil 2 mit der fortgeschrittenen Auswahl kommt.")
CAP2 = ("Teil 2 vom Schulter-Buffet: die fortgeschrittene Auswahl, jetzt auch mit Übungen über Kopf.\n\n"
        "Gleiches Prinzip: Nimm, was sich gut anfühlt, und steigere langsam. Was noch nicht geht, kommt später.\n\n"
        "Wenn etwas wehtut, nicht tiefer in die Bewegung gehen.\n\n"
        "Speicher dir beide Teile.")
d1 = baue("01_schulter_buffet_beginner", BEGINNER, "Schulter zickt?\n*Bedien dich am Übungs-Buffet*",
          "Nimm nur, was sich gut anfühlt", "Kein fester Plan.\nNimm, was sich gut anfühlt.\n*Was nicht geht, lässt du weg.*",
          "Teil 2", "Nachschlag folgt", CAP1,
          ["#schulterschmerzen", "#impingement", "#physiotherapie", "#schultertraining", "#rotatorenmanschette"])
d2 = baue("02_schulter_buffet_fortgeschritten", FORTGESCHRITTEN, "Schulter läuft wieder?\n*Zeit für Nachschlag*",
          "Übungs-Buffet · Teil 2", "Wieder kein fester Plan.\nNimm, was geht.\n*Steigere in deinem Tempo.*",
          "Kurz merken", "Beide Teile\nspeichern", CAP2,
          ["#schulterschmerzen", "#impingement", "#physiotherapie", "#schultertraining", "#krafttraining"])
print(f"Teil 1: {d1:.1f}s  Teil 2: {d2:.1f}s")
