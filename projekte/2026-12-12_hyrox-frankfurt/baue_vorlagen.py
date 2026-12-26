#!/usr/bin/env python3
"""Vier virale Vorlagen mit Andrés Hyrox-Material (André, 15.12.): Original-Clips der Vorlage bleiben,
nur die Clips der Influencer werden durch Andrés Material ersetzt.
1 goat        – Original: Kind „It's a f*cking goat“ (0–5,8 s) → André beim Laufen statt des Läufers
2 rest_day    – „Ausdauertraining hat mir gezeigt, dass ins Gym gehen eigentlich wie ein Rest Day ist.“
3 wall_balls  – André bei den Wall Balls + Text → Original: „There's a man in the back of this place“
5 tipps       – Schnelle Montage mit 5 Hyrox-Tipps (eigenes Format, keine Vorlage)
6 pov_doubles – „POV: Ich versuche, meinen Kollegen zu überreden …“ → Original-Hase Patrick, Ton der Vorlage
7 entspannt   – „Wenn Bro sagt, wir machen heute eine ganz entspannte Hyrox-Simulation“ → Reportage-Clip
8 genie       – Lauf-POV + „Genie: you have 3 wishes …“ → Original-Mourinho-Clips
4 kukla       – Schnelle Hyrox-Montage im Kukla-Schnitt: bis 15,68 s rückwärts (Ziel → Start), dann vorwärts
Länge und Schnittpunkte wie die Vorlagen, damit der Original-Sound in Instagram synchron läuft.
Fremde Instagram-Handles (Repost-Seiten) werden aus den übernommenen Clips retuschiert.
Ausgabe stumm + „_mit_originalton“ nur zum Prüfen der Synchronität.
Aufruf: python3 baue_vorlagen.py [--vorschau] [nur=1,3] [en]   (en = englische Texte, Dateien *_en)"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import baue_breakdown as bb

HIER, W, H, FPS = bb.HIER, bb.W, bb.H, bb.FPS
FONTS = os.path.join(bb.REPO, "fonts")
BEBAS = os.path.join(FONTS, "BebasNeue-Regular.ttf")
INTER_M = os.path.join(FONTS, "Inter-Medium.otf")
INTER_SB = os.path.join(FONTS, "Inter-SemiBold.otf")
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
ZIEL = os.path.join(HIER, "reels", "vorlagen")
EN = "en" in sys.argv[1:]          # englische Version: Texte übersetzt, Dateien mit Endung _en


def T(de, en):
    return en if EN else de


def NAME(n):
    return n + "_en" if EN else n
ENC = ["-c:v", "libx264", "-preset", "veryfast" if bb.VORSCHAU else "slow", "-crf", "22" if bb.VORSCHAU else "17",
       "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]


# ---------- Text-PNGs ----------
def _leer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def _mit_schatten(img, blur=6, alpha=150, dx=2, dy=3):
    a = img.split()[3].point(lambda v: v * alpha // 255)
    sch = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sch.putalpha(a)
    sch = sch.transform((W, H), Image.AFFINE, (1, 0, -dx, 0, 1, -dy)).filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(sch, img)


def block(zeilen, font, gr, y, abstand=1.18, farbe=(255, 255, 255, 255), schatten=True):
    """Mehrzeiliger Text, zentriert, y = Mitte des Blocks."""
    img = _leer(); d = ImageDraw.Draw(img); f = ImageFont.truetype(font, gr)
    lh = gr * abstand
    y0 = y - lh * len(zeilen) / 2
    for k, z in enumerate(zeilen):
        d.text((W / 2, y0 + k * lh + lh / 2), z, font=f, fill=farbe, anchor="mm")
    return _mit_schatten(img) if schatten else img


def karaoke(woerter, aktiv, y=960, gr=84):
    """Bebas, Großbuchstaben, aktives Wort auf Magenta-Box (wie Vorlage 1)."""
    img = _leer(); d = ImageDraw.Draw(img); f = ImageFont.truetype(BEBAS, gr)
    luecke = f.getlength(" ")
    breiten = [f.getlength(w) for w in woerter]
    x = (W - sum(breiten) - luecke * (len(woerter) - 1)) / 2
    for k, (w, b) in enumerate(zip(woerter, breiten)):
        if k == aktiv:
            d.rounded_rectangle((x - 12, y - gr * 0.52, x + b + 12, y + gr * 0.50), 8, fill=(196, 0, 170, 255))
        x += b + luecke
    sch = _leer(); ds = ImageDraw.Draw(sch)
    x = (W - sum(breiten) - luecke * (len(woerter) - 1)) / 2
    for w, b in zip(woerter, breiten):
        ds.text((x, y), w, font=f, fill=(255, 255, 255, 255), anchor="lm")
        x += b + luecke
    return Image.alpha_composite(img, _mit_schatten(sch, blur=4, alpha=120))


# ---------- Clips ----------
def seg(tmp, n, uhr, a, d, z=(1.0, 1.0), m=((0.5, 0.5), (0.5, 0.5)), tempo=1.0):
    return bb.segment(n, (uhr, a, d, z, m, [], tempo), tmp)


def letterbox(tmp, n, uhr, a, d, mitte, z=(1.0, 1.15), tempo=1.0, hoehe=608):
    """Querformat-Ausschnitt mit schwarzen Balken (Meme-Look, wie Teil 2 von Vorlage 3)."""
    (x0, y0), (x1, y1) = mitte
    D = d
    zz = f"({z[0]}+({z[1]}-{z[0]})*min(t/{D},1))"
    cx = f"({x0}+({x1}-{x0})*min(t/{D},1))"
    cy = f"({y0}+({y1}-{y0})*min(t/{D},1))"
    vf = ([f"setpts=PTS/{tempo}"] if tempo != 1.0 else []) + [
        f"fps={FPS}",
        f"scale=w='trunc({W}*{zz}/2)*2':h='trunc({H}*{zz}/2)*2':eval=frame:flags=bicubic",
        f"crop={W}:{hoehe}:x='max(0,min(iw-{W},{cx}*iw-{W}/2))':y='max(0,min(ih-{hoehe},{cy}*ih-{hoehe}/2))'",
        bb.TONEMAP, bb.GRADE, f"pad={W}:{H}:0:(oh-ih)/2:black", f"trim=duration={D}", "setpts=PTS-STARTPTS"]
    out = os.path.join(tmp, f"lb{n:02d}.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(a), "-t", str(d * tempo + 0.1),
                    "-i", bb.clip(uhr), "-vf", ",".join(vf), "-an", *ENC, out], check=True)
    return out, D


VORLAGE = os.path.join(HIER, "vorlagen_roh")
# Instagram-Handles der Repost-Seiten im 720x1280-Original: (x, y, w, h, von, bis)
LOGO_GOAT = [(536, 318, 168, 100, 0, 99)]
LOGO_BACKFLIP = [(505, 318, 195, 100, 0, 9.1), (48, 690, 165, 102, 9.1, 99)]


def vorlage(tmp, n, datei, a, d, logos):
    """Clip aus der Vorlage übernehmen: auf 1080x1920 hochrechnen, fremde Handles retuschieren."""
    vf = [f"delogo=x={x}:y={y}:w={w}:h={h}:enable='between(t,{t0 - a},{t1 - a})'" for x, y, w, h, t0, t1 in logos]
    vf += [f"fps={FPS}", f"scale={W}:{H}:flags=lanczos", "unsharp=5:5:0.4", "setsar=1", f"trim=duration={d}",
           "setpts=PTS-STARTPTS"]
    out = os.path.join(tmp, f"vl{n:02d}.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(a), "-t", str(d + 0.1),
                    "-i", os.path.join(VORLAGE, datei), "-vf", ",".join(vf), "-an", *ENC, out], check=True)
    return out, d


def seg_rueck(tmp, n, uhr, a, d, z=(1.0, 1.0), m=((0.5, 0.5), (0.5, 0.5))):
    """Wie seg, aber rückwärts abgespielt."""
    p, D = seg(tmp, n, uhr, a, d, z, m)
    out = p.replace(".mp4", "_r.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", p, "-vf", "reverse", "-an", *ENC, out],
                   check=True)
    return out, D


# Dunkler, epischer Look (André 15.12.: „episch, aber nicht zu extrem“): dunkler, mehr Kontrast, etwas entsättigt,
# Schatten leicht kühl, Lichter leicht warm, sanfte Vignette
EPISCH = ("eq=contrast=1.12:brightness=-0.05:saturation=0.82:gamma=0.9,"
          "colorbalance=rs=-0.04:bs=0.04:rh=0.03:bh=-0.02,vignette=angle=PI/4.5")


def fertig(tmp, name, teile, texte, ton=None, look=None):
    """teile: [(pfad, dauer)], texte: [(PIL-Bild, von, bis)] -> MP4 (stumm) + Cover.
    ton = Vorlagen-Datei: zusätzlich '_mit_originalton.mp4' nur zum Prüfen, ob der Schnitt zum Sound passt."""
    liste = os.path.join(tmp, f"{name}.txt")
    open(liste, "w").write("".join(f"file '{p}'\n" for p, _ in teile))
    roh = os.path.join(tmp, f"{name}_roh.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste,
                    "-c", "copy", roh], check=True)
    ein, fc, vor = ["-i", roh], [], "[0:v]"
    if look:
        fc.append(f"[0:v]{look}[g]"); vor = "[g]"
    for k, (bild, t0, t1) in enumerate(texte):
        p = os.path.join(tmp, f"{name}_t{k}.png"); bild.save(p)
        ein += ["-loop", "1", "-i", p]
        fc.append(f"{vor}[{k + 1}:v]overlay=0:0:shortest=1:enable='between(t,{t0},{t1 - 0.001})'[v{k}]")
        vor = f"[v{k}]"
    total = sum(d for _, d in teile)
    ziel = os.path.join(ZIEL, f"{name}.mp4")
    if not fc:
        fc, vor = ["[0:v]null[v0]"], "[v0]"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *ein, "-f", "lavfi",
                    "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex", ";".join(fc), "-map", vor,
                    "-map", f"{len(texte) + 1}:a", "-t", f"{total:.3f}", *ENC, "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", ziel], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", "0.5", "-i", ziel, "-frames:v", "1",
                    ziel.replace(".mp4", ".cover.jpg")], check=True)
    if ton:
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", ziel, "-i", os.path.join(VORLAGE, ton),
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"afade=t=out:st={total - 0.15:.3f}:d=0.15",
                        "-c:a", "aac", "-b:a", "160k", "-t",
                        f"{total:.3f}", "-movflags", "+faststart", ziel.replace(".mp4", "_mit_originalton.mp4")],
                       check=True)
    print(f"-> {name} ({total:.1f}s)")


# ---------- 1: Goat ----------
def goat(tmp):
    teile = [vorlage(tmp, 10, "goat.mov", 0.0, 5.8, LOGO_GOAT),                              # Kind (Original)
             seg(tmp, 11, "09 01 28", 0.0, 4.3, (1.15, 1.15), ((0.55, 0.55), (0.62, 0.55))),  # André läuft vorbei
             seg(tmp, 12, "09 18 39", 0.6, 4.7, (1.2, 1.1), ((0.6, 0.5), (0.7, 0.55)))]
    fertig(tmp, "1_goat", teile, [], ton="goat.mov")


# ---------- 2: Rest Day ----------
def rest_day(tmp):
    teile = [seg(tmp, 20, "09 18 39", 0.0, 4.0, (1.0, 1.08), ((0.5, 0.5), (0.5, 0.52)), 0.6),  # leicht verlangsamt
             seg(tmp, 21, "09 18 39", 2.4, 2.27, (1.25, 1.15), ((0.74, 0.50), (0.70, 0.55))),
             seg(tmp, 22, "09 01 28", 2.2, 1.6, (1.1, 1.15), ((0.55, 0.55), (0.6, 0.55)))]
    txt = block(T(["Ausdauertraining hat", "mir gezeigt, dass ins", "Gym gehen eigentlich", "wie ein Rest Day ist."],
                  ["Endurance training", "showed me that going", "to the gym is basically", "a rest day."]),
                SERIF, 50, 960, abstand=1.12)
    fertig(tmp, NAME("2_rest_day"), teile, [(txt, 0.0, 7.87)], ton="rest_day.mov")


# ---------- 3: Wall Balls ----------
def wall_balls(tmp):
    teile = [seg(tmp, 30, "10 05 02", 0.0, 6.57, (1.0, 1.06), ((0.5, 0.45), (0.5, 0.45))),
             vorlage(tmp, 31, "backflip.mov", 6.57, 4.38, LOGO_BACKFLIP)]               # „There's a man …“ (Original)
    txt = block(["Then I realized why I can't do", "100 wall balls unbroken"], INTER_M, 46, 690, abstand=1.2)
    fertig(tmp, "3_wall_balls", teile, [(txt, 0.0, 6.57)], ton="backflip.mov")


# ---------- 4: Kukla-Rewind ----------
# Schnittpunkte aus der Vorlage (Szenenwechsel), Richtungswechsel bei 15,68 s, Ende 28,87 s (danach Outro)
SCHNITTE = [0, 0.6, 1.2, 1.56, 2.12, 2.68, 3.2, 3.8, 4.28, 4.88, 5.4, 5.96, 6.48, 7.04, 7.8, 8.2, 8.76, 9.28, 9.76,
            10.32, 10.88, 11.4, 12.32, 12.76, 13.2, 13.6, 14.0, 14.4, 14.8, 15.12, 15.68, 16.16, 16.76, 17.2,
            17.48, 17.76, 18.6, 18.88, 19.2, 19.48, 19.8, 20.32, 20.8, 21.4, 21.96, 22.44, 23.52, 24.24, 24.68,
            25.08, 25.72, 26.28, 26.88, 27.44, 27.96, 28.52, 28.87]
WECHSEL = 15.68
# Rückwärts-Teil: Rennen von hinten nach vorne (Ziel → Start), jeder Clip rückwärts
RUECK = [("10 10 07", 1.0), ("10 09 26", 3.0), ("10 09 26", 1.0), ("10 05 02", 6.0), ("10 05 02", 3.5),
         ("10 05 02", 1.0), ("09 57 52", 3.0), ("09 56 02", 8.0), ("09 56 02", 3.0), ("09 50 28", 4.0),
         ("09 47 53", 19.0), ("09 47 53", 17.0), ("09 47 53", 2.0), ("09 41 40", 2.0), ("09 41 31", 1.0),
         ("09 39 30", 4.0), ("09 32 11", 11.5), ("09 32 11", 6.0), ("09 32 11", 1.0), ("09 20 45", 3.0),
         ("09 20 45", 1.0), ("09 20 17", 0.5), ("09 18 39", 3.0), ("09 15 00", 5.0), ("09 12 44", 9.6),
         ("09 12 44", 5.0), ("09 03 38", 8.0), ("09 03 38", 1.0), ("09 01 28", 2.5), ("09 01 28", 0.2)]
# Vorwärts-Teil: Start → Ziel
VOR = [("09 01 28", 0.5), ("09 03 38", 3.0), ("09 03 38", 10.0), ("09 12 44", 2.0), ("09 12 44", 7.5),
       ("09 15 00", 10.0), ("09 18 39", 2.4), ("09 20 45", 2.0), ("09 20 45", 4.5), ("09 20 17", 3.0),
       ("09 32 11", 3.0), ("09 32 11", 10.9), ("09 39 30", 0.5), ("09 41 31", 4.0), ("09 41 40", 4.0),
       ("09 47 53", 5.0), ("09 47 53", 17.2), ("09 50 28", 2.0), ("09 50 28", 8.0), ("09 56 02", 5.0), ("09 57 52", 1.0),
       ("10 05 02", 2.0), ("10 05 02", 5.0), ("10 05 02", 7.5), ("10 09 26", 2.6), ("10 10 07", 0.6)]
KAMERA = [((1.15, 1.25), ((0.5, 0.5), (0.5, 0.52))), ((1.25, 1.15), ((0.5, 0.55), (0.52, 0.5))),
          ((1.05, 1.15), ((0.5, 0.5), (0.5, 0.5)))]


def kukla(tmp):
    dauern = [round(b - a, 3) for a, b in zip(SCHNITTE, SCHNITTE[1:])]
    k = SCHNITTE.index(WECHSEL)
    assert len(RUECK) == k and len(VOR) == len(dauern) - k, (k, len(dauern) - k)
    teile = []
    for j, ((uhr, a), d) in enumerate(zip(RUECK, dauern[:k])):
        z, m = KAMERA[j % 3]
        teile.append(seg_rueck(tmp, 40 + j, uhr, a, d, z, m))
    for j, ((uhr, a), d) in enumerate(zip(VOR, dauern[k:])):
        z, m = KAMERA[j % 3]
        teile.append(seg(tmp, 80 + j, uhr, a, d, z, m))
    fertig(tmp, "4_kukla_rewind", teile, [], ton="kukla.mov", look=EPISCH)


# ---------- 5: Tipps-Montage (schnelle Schnitte, darüber Andrés Hyrox-Tipps) ----------
TIPPS = [  # (Tipp, Clips [(uhr, start)])
    (T(["Tipp 1:", "Erster Kilometer:", "nicht schneller als dein Plan.", "Auch wenn Adrenalin", "und Motivation pushen."],
       ["Tip 1:", "First kilometer:", "no faster than your plan.", "Even when adrenaline", "and motivation push you."]),
     [("09 01 28", 0.3), ("09 18 39", 2.4), ("09 01 28", 2.4), ("09 20 17", 0.2), ("09 18 39", 4.0),
      ("09 50 28", 3.8), ("09 47 53", 1.0), ("09 01 28", 1.2), ("09 01 28", 3.5)]),
    (T(["Tipp 2:", "Trainier die Stationen müde,", "nicht frisch"], ["Tip 2:", "Train the stations tired,", "not fresh"]),
     [("09 03 38", 0.5), ("09 12 44", 9.6), ("09 20 45", 1.0), ("09 32 11", 10.9), ("09 39 30", 0.0),
      ("09 03 38", 6.0), ("09 12 44", 5.0), ("09 41 31", 1.0), ("09 32 11", 12.5)]),
    (T(["Tipp 3:", "Teil die 100 Wall Balls vorher", "in feste Sätze ein"],
       ["Tip 3:", "Split the 100 wall balls", "into fixed sets beforehand"]),
     [("10 05 02", 1.0), ("10 05 02", 2.2), ("10 05 02", 3.4), ("10 05 02", 4.6), ("10 05 02", 5.8),
      ("10 05 02", 7.0), ("10 05 02", 0.3), ("10 05 02", 3.9), ("10 05 02", 8.0)]),
    (T(["Tipp 4:", "In der Roxzone nicht gehen.", "Die Zeit läuft mit."],
       ["Tip 4:", "Don't walk in the Roxzone.", "The clock keeps running."]),
     [("09 50 28", 0.5), ("09 47 53", 17.2), ("09 20 17", 4.5), ("09 50 28", 8.0), ("09 47 53", 20.0),
      ("09 18 39", 1.0), ("09 50 28", 11.0), ("09 47 53", 5.0), ("09 20 17", 5.8)]),
    (T(["Tipp 5:", "Sled: tief bleiben,", "kurze, schnelle Schritte"], ["Tip 5:", "Sled: stay low,", "short, quick steps"]),
     [("09 12 44", 2.0), ("09 20 45", 2.5), ("09 12 44", 7.0), ("09 20 45", 4.0), ("09 12 44", 10.6),
      ("09 15 00", 3.0), ("09 12 44", 4.5), ("09 15 00", 9.0), ("09 20 45", 5.2)]),
]
TAKT = 0.56          # Schnitt-Takt der Vorlage (~0,5–0,6 s)
ZOOMS = [((1.15, 1.25), ((0.5, 0.5), (0.5, 0.52))), ((1.25, 1.15), ((0.5, 0.55), (0.52, 0.5))),
         ((1.0, 1.1), ((0.5, 0.5), (0.5, 0.5)))]


def tipps(tmp):
    teile, texte, t, n = [], [], 0.0, 40
    for k, (zeilen, clips) in enumerate(TIPPS):
        t_start = t
        for j, (uhr, a) in enumerate(clips):
            z, m = ZOOMS[(j + k) % len(ZOOMS)]
            teile.append(seg(tmp, n, uhr, a, TAKT, z, m)); n += 1; t += TAKT
        bild = _leer()
        bild = Image.alpha_composite(bild, block(zeilen[:1], INTER_SB, 44, 640, farbe=(248, 184, 0, 255)))
        bild = Image.alpha_composite(bild, block(zeilen[1:], INTER_SB, 58, 690 + len(zeilen[1:]) * 58 * 1.2 / 2, abstand=1.2))
        texte.append((bild, round(t_start, 3), round(t, 3)))
    # Schluss: Zieleinlauf langsam, letzte Zeile
    teile.append(seg(tmp, n, "10 10 07", 0.6, 3.0, (1.35, 1.5), ((0.42, 0.52), (0.36, 0.7)), 0.33))
    texte.append((block(T(["Speicher dir das", "fürs nächste Rennen"], ["Save this for", "your next race"]), INTER_SB, 58, 700, abstand=1.2),
                  round(t, 3), round(t + 3.0, 3)))
    fertig(tmp, NAME("5_hyrox_tipps"), teile, texte)


# ---------- 6: POV Doubles (Vorlage „Trying to convince bro“ mit Hase Patrick) ----------
# Vorlage: 0–3,0 s Gym-Clip, 3,0–3,75 s Weißblende, danach Patrick. Patrick kommt sauber aus Andrés
# Bildschirmaufnahme (Ausschnitt ohne Instagram-Buttons), synchron zum Vorlagen-Ton: Vorlage t ↔ Aufnahme t + 2,4 s.
# Ton = Ton der Vorlage (übersteuertes „Patrick“), auf Andrés Wunsch mit drin.
PATRICK_VERSATZ = 2.4
PATRICK_CROP = "crop=906:1610:60:262"          # Videobereich ohne Statusleiste, Icons rechts und Text unten
POV_LAENGE = 8.55                                # ab 8,75 s kommt im Vorlagen-Ton ein Outro-Sound, der soll weg


def pov_doubles(tmp):
    a1 = seg(tmp, 60, "09 12 44", 8.0, 3.4, (1.25, 1.4), ((0.48, 0.58), (0.47, 0.62)))[0]   # Sled Push
    blende1 = os.path.join(tmp, "pov_a.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", a1, "-vf",
                    "fade=out:st=3.0:d=0.4:color=white", "-an", *ENC, blende1], check=True)
    d2 = round(POV_LAENGE - 3.4, 3)
    hase = os.path.join(tmp, "pov_b.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(3.4 + PATRICK_VERSATZ),
                    "-t", str(d2 + 0.1), "-i", os.path.join(VORLAGE, "patrick_screenrec.mp4"), "-vf",
                    f"{PATRICK_CROP},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.4,fps={FPS},setsar=1,"
                    f"trim=duration={d2},setpts=PTS-STARTPTS,fade=in:st=0:d=0.6:color=white",
                    "-an", *ENC, hase], check=True)
    txt = block(T(["POV: Ich versuche, meinen Kollegen", "zu überreden, mit mir einen", "Hyrox Doubles zu machen"],
                  ["POV: Trying to convince", "my mate to do a", "Hyrox Doubles with me"]),
                INTER_M, 46, 400, abstand=1.2)
    fertig(tmp, NAME("6_pov_doubles"), [(blende1, 3.4), (hase, d2)], [(txt, 0.0, POV_LAENGE)],
           ton="patrick_vorlage.mp4")
    ziel = os.path.join(ZIEL, NAME("6_pov_doubles") + ".mp4")
    os.replace(ziel.replace(".mp4", "_mit_originalton.mp4"), ziel)   # hier soll der Ton drin sein


# ---------- 7: Entspannte Simulation (Vorlage „me when bro says … – Benjamin Netanyahu“) ----------
# Vorlage: 0–2,65 s Influencerin („He could only have gotten that idea from …“) → ersetzt durch André am Boden,
# 2,65 s Reportage-Clip („Benjamin Netanyahu“) übernommen. Eingebrannter Vorlagen-Text wird weggeschnitten
# (Bildausschnitt nur oberhalb), Handle retuschiert. Ton der Vorlage drin, Ende vor dem Outro.
REP_SCHNITT, REP_ENDE = 2.65, 6.75
INTRO = 2.5          # davor: André beim Burpee Broad Jump mit Hallen-Ton, damit das Reel länger ist und man den Text lesen kann


def entspannt(tmp):
    a0 = seg(tmp, 69, "09 32 11", 10.9, INTRO, (1.35, 1.45), ((0.32, 0.56), (0.50, 0.58)))
    a1 = seg(tmp, 70, "09 32 11", 0.6, REP_SCHNITT, (1.35, 1.45), ((0.52, 0.58), (0.50, 0.60)))
    d2 = round(REP_ENDE - REP_SCHNITT, 3)
    rep = os.path.join(tmp, "rep.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(REP_SCHNITT), "-t", str(d2 + 0.1),
                    "-i", os.path.join(VORLAGE, "reportage.mp4"), "-vf",
                    "delogo=x=480:y=322:w=195:h=95,crop=720:347:0:343,"
                    f"scale={W}:-2:flags=lanczos,unsharp=5:5:0.4,pad={W}:{H}:0:(oh-ih)/2:black,fps={FPS},setsar=1,"
                    f"trim=duration={d2},setpts=PTS-STARTPTS", "-an", *ENC, rep], check=True)
    txt = block(T(["Wenn Bro sagt, wir machen heute", "eine ganz entspannte", "Hyrox-Simulation"],
                  ["When bro says we're doing", "a super chill Hyrox", "simulation today"]),
                INTER_SB, 52, 570, abstand=1.2)
    total = INTRO + REP_ENDE
    fertig(tmp, NAME("7_entspannte_simulation"), [a0, a1, (rep, d2)], [(txt, 0.0, total)])
    # Ton: Hallen-Ton vom Intro-Clip, dann der Vorlagen-Ton ab 0 s (synchron zu Schnitt und Reportage)
    ziel = os.path.join(ZIEL, NAME("7_entspannte_simulation") + ".mp4")
    stumm = os.path.join(tmp, NAME("7_stumm") + ".mp4"); os.replace(ziel, stumm)
    fc = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.6,afade=t=out:st={INTRO - 0.25}:d=0.25[h];"
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{REP_ENDE},"
          f"afade=t=out:st={REP_ENDE - 0.2}:d=0.2[v];[h][v]concat=n=2:v=0:a=1[a]")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", stumm,
                    "-ss", "10.9", "-t", str(INTRO), "-i", bb.clip("09 32 11"),
                    "-i", os.path.join(VORLAGE, "reportage.mp4"), "-filter_complex", fc,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-t", f"{total:.3f}", "-movflags", "+faststart", ziel], check=True)


# ---------- 8: Genie / VO2max (Vorlage: Radfahrer + Mourinho) ----------
# Vorlage: 0–6,0 s Radfahrer mit Text → ersetzt durch Andrés Lauf-POV (eigenes iPhone-Video, SDR),
# 6,0–9,75 s Mourinho-Clips mit „Genie: You still have 3 wishes left“ übernommen, Handles retuschiert.
LOGO_GENIE = [(503, 325, 172, 92, 0, 9.05), (48, 692, 170, 100, 9.05, 99)]
GENIE_SCHNITT, GENIE_ENDE = 6.0, 9.75


def genie(tmp):
    lauf = os.path.join(tmp, "genie_lauf.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-t", str(GENIE_SCHNITT + 0.1),
                    "-i", os.path.join(VORLAGE, "andre_lauf_pov.mov"), "-vf",
                    f"scale={W}:{H}:flags=lanczos,fps={FPS},{bb.GRADE},setsar=1,trim=duration={GENIE_SCHNITT},"
                    "setpts=PTS-STARTPTS", "-an", *ENC, lauf], check=True)
    mou = vorlage(tmp, 80, "genie.mp4", GENIE_SCHNITT, round(GENIE_ENDE - GENIE_SCHNITT, 3), LOGO_GENIE)
    bild = Image.alpha_composite(
        block(T(["Flaschengeist: Du", "hast 3 Wünsche frei"], ["Genie: you have 3", "wishes"]), INTER_SB, 64, 400,
              abstand=1.15),
        block(T(["Ich: Ich will eine", "höhere VO2 max", "als Bro"], ["Me: I want to have a", "higher VO2 max than", "bro"]),
              INTER_SB, 64, 720, abstand=1.15))
    texte = [(bild, 0.0, GENIE_SCHNITT)]
    if not EN:  # eingebrannten englischen Satz verwischen, deutschen drüberlegen
        weg = os.path.join(tmp, "vl80_de.mp4")
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", mou[0], "-filter_complex",
                        "[0]split[a][b];[b]crop=1000:96:40:422,gblur=sigma=18,eq=brightness=-0.06[c];"
                        "[a][c]overlay=40:422", "-an", *ENC, weg], check=True)
        mou = (weg, mou[1])
        texte.append((block(["Flaschengeist: Du hast noch 3 Wünsche frei"], INTER_SB, 42, 468),
                      GENIE_SCHNITT, GENIE_ENDE))
    fertig(tmp, NAME("8_genie_vo2max"), [(lauf, GENIE_SCHNITT), mou], texte, ton="genie.mp4")


# ---------- 9: In a world of athletes (Vorlage @laurenvoros) ----------
# Vorlage: 0–3,17 s Influencerin im Auto mit Text → ersetzt durch André beim Laufen (IMG_4472 ab 1,6 s, Blick nach vorn,
# nicht in die Kamera), ganzes Video schwarz-weiß, Schrift bleibt gelb, 3,17–7,13 s „Me fr:“ + Grafiken (einer gegen die Masse) übernommen, Handle retuschiert.
ATHLETEN_SCHNITT, ATHLETEN_ENDE = 3.167, 7.133
LOGO_ATHLETEN = [(528, 322, 142, 95, 0, 99)]
GELB_HELL = (252, 237, 152, 255)
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_XBI = "/usr/share/fonts/opentype/inter/Inter-ExtraBoldItalic.otf"


def athleten(tmp):
    lauf = os.path.join(tmp, "athleten_lauf.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", "1.6", "-t", str(ATHLETEN_SCHNITT + 0.1),
                    "-i", os.path.join(HIER, "story_roh", "IMG_4472.mov"), "-vf",
                    f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},"
                    f"{bb.GRADE},setsar=1,trim=duration={ATHLETEN_SCHNITT},setpts=PTS-STARTPTS", "-an", *ENC, lauf],
                   check=True)
    d2 = round(ATHLETEN_ENDE - ATHLETEN_SCHNITT, 3)
    grafik = vorlage(tmp, 90, "athleten.mp4", ATHLETEN_SCHNITT, d2, LOGO_ATHLETEN)
    zeilen = T(["in einer Welt", "voller Athleten,", "die Verletzungen", "ignorieren, bis", "sie nicht mehr",
                "laufen können..."],
               ["in a world", "of athletes", "who ignore", "an injury", "until they", "can't walk..."])
    texte = [(block(zeilen, INTER_B, 92, 915, abstand=2.84, farbe=GELB_HELL), 0.0, ATHLETEN_SCHNITT)]
    if not EN:  # „Me fr:“ der Vorlage verwischen, „Ich:“ drüber
        weg = os.path.join(tmp, "vl90_de.mp4")
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", grafik[0], "-filter_complex",
                        "[0]split[a][b];[b]crop=360:140:360:399,gblur=sigma=30,eq=brightness=-0.42,format=yuva444p,"
                        "geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*min(1,min(min(X,W-X),min(Y,H-Y))/30)'[c];"
                        "[a][c]overlay=360:399,format=yuv420p",
                        "-an", *ENC, weg], check=True)
        grafik = (weg, d2)
        texte.append((block(["Ich:"], INTER_XBI, 112, 464), ATHLETEN_SCHNITT, ATHLETEN_ENDE))
    fertig(tmp, NAME("9_world_of_athletes"), [(lauf, ATHLETEN_SCHNITT), grafik], texte, ton="athleten.mp4", look="hue=s=0,eq=contrast=1.08")


# ---------- 10: „Bad news for my injury“ (Vorlage @corentincornille) ----------
# Vorlage ist ein einziger Clip des Influencers (0–8,2 s, danach IG-Outro) → komplett durch Andrés Lauf ersetzt:
# Gesicht seitlich (IMG_4472, ohne Kamerablick) + Füße (IMG_4474). Text: gelbe Serifenschrift wie Vorlage.
PLAYFAIR = os.path.join(FONTS, "PlayfairDisplay-Bold-latin.ttf")   # OFL, kommt der IG-Serifenschrift der Vorlage am nächsten


def schmal(zeilen, font, gr, y, zeilenabstand, stauchen=0.86, sperren=-2.0, farbe=(255, 255, 255, 255)):
    """Zentrierter Textblock, horizontal gestaucht + enger gesetzt (wie die schmale IG-Serifenschrift)."""
    f = ImageFont.truetype(font, gr)
    breit = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0)); d = ImageDraw.Draw(breit)
    y0 = y - zeilenabstand * (len(zeilen) - 1) / 2
    for k, z in enumerate(zeilen):
        w = sum(f.getlength(c) + sperren for c in z) - sperren
        x = W - w / 2
        for c in z:
            d.text((x, y0 + k * zeilenabstand), c, font=f, fill=farbe, anchor="lm")
            x += f.getlength(c) + sperren
    eng = breit.resize((int(W * 2 * stauchen), H), Image.LANCZOS)
    img = _leer(); img.paste(eng, (W // 2 - eng.width // 2, 0), eng)
    return _mit_schatten(img, blur=5, alpha=120)
GELB_SERIF = (250, 196, 4, 255)
VERLETZT_LAENGE = 8.2


def handy(tmp, n, datei, a, d, z=1.0):
    out = os.path.join(tmp, f"handy{n}.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(a), "-t", str(d + 0.1),
                    "-i", os.path.join(HIER, "story_roh", datei), "-vf",
                    f"scale={int(W * z)}:{int(H * z)}:force_original_aspect_ratio=increase:flags=lanczos,"
                    f"crop={W}:{H},fps={FPS},{bb.GRADE},setsar=1,trim=duration={d},setpts=PTS-STARTPTS",
                    "-an", *ENC, out], check=True)
    return out, d


def nicht_verletzt(tmp):
    a = handy(tmp, 100, "IMG_4472.mov", 1.6, 5.5)
    b = handy(tmp, 101, "IMG_4474.mov", 0.5, round(VERLETZT_LAENGE - 5.5, 2))
    zeilen = T(["Schlechte Nachricht für", "meine Verletzung: Ich hab", "beschlossen, ich bin", "nicht verletzt"],
               ["Bad news for my", "injury I’ve decided", "I’m not injured"])
    txt = schmal(zeilen, PLAYFAIR, 93, H // 2, 86, farbe=GELB_SERIF)
    fertig(tmp, NAME("10_nicht_verletzt"), [a, b], [(txt, 0.0, VERLETZT_LAENGE)], ton="nicht_verletzt.mp4")


# ---------- 11: „Guess who's … in 2027?“ (Vorlage @joshualewthwaiteinger) ----------
# 0–4,73 s Läufer mit Text → André (Lauf-Handyclips bzw. Hyrox), danach Original-Memes übernommen:
# Katze „Is it you?“ (4,73–6,03), Katze „Is it me? ???“ (6,03–7,53), „Say it's usss?“ (7,53–10,0), dann IG-Outro.
# 8 Ziele x 2 Varianten (normal / Bestform). DE: nur der eigene Teil deutsch, Memes bleiben im Original.
GUESS_SCHNITT, GUESS_ENDE = 4.733, 10.0
LOGO_GUESS = [(612, 320, 62, 52, 0, 8.95), (474, 386, 198, 26, 0, 8.95), (450, 412, 222, 30, 0, 8.95),
              (18, 668, 240, 112, 8.75, 99)]  # Handle/Songzeile; „?“ der Memes bleibt frei
GUESS_ZIELE = {  # key: (Clip, DE normal, DE Bestform, EN normal, EN Bestform)
    "halbmarathon": (("handy", "IMG_4472.mov", 1.6),
                     "Rate mal, wer 2027 einen Halbmarathon läuft?",
                     "Rate mal, wer 2027 für einen Halbmarathon seine Bestform erreicht?",
                     "Guess who’s running a half marathon in 2027?",
                     "Guess who’s reaching peak form for a half marathon in 2027?"),
    "5k_pb": (("handy", "IMG_4474.mov", 0.5),
              "Rate mal, wer 2027 eine neue 5K-Bestzeit läuft?",
              "Rate mal, wer 2027 für eine neue 5K-Bestzeit seine Bestform erreicht?",
              "Guess who’s setting a new 5K PB in 2027?",
              "Guess who’s reaching peak form for a new 5K PB in 2027?"),
    "10k_pb": (("handy", "IMG_4472.mov", 2.4),
               "Rate mal, wer 2027 eine neue 10K-Bestzeit läuft?",
               "Rate mal, wer 2027 für eine neue 10K-Bestzeit seine Bestform erreicht?",
               "Guess who’s setting a new 10K PB in 2027?",
               "Guess who’s reaching peak form for a new 10K PB in 2027?"),
    "marathon": (("handy", "IMG_4472.mov", 3.0),
                 "Rate mal, wer 2027 einen Marathon läuft?",
                 "Rate mal, wer 2027 für einen Marathon seine Bestform erreicht?",
                 "Guess who’s running a marathon in 2027?",
                 "Guess who’s reaching peak form for a marathon in 2027?"),
    "hyrox_pro": (("hdr", "09 12 44", 6.9, (1.15, 1.3), ((0.5, 0.58), (0.47, 0.60))),
                  "Rate mal, wer 2027 Hyrox Pro läuft?",
                  "Rate mal, wer 2027 für Hyrox Pro seine Bestform erreicht?",
                  "Guess who’s racing Hyrox Pro in 2027?",
                  "Guess who’s reaching peak form for Hyrox Pro in 2027?"),
    "hyrox_solo": (("hdr", "09 18 39", 0.6, (1.0, 1.08), ((0.5, 0.5), (0.55, 0.5))),
                   "Rate mal, wer 2027 Hyrox Solo läuft?",
                   "Rate mal, wer 2027 für Hyrox Solo seine Bestform erreicht?",
                   "Guess who’s racing Hyrox Solo in 2027?",
                   "Guess who’s reaching peak form for Hyrox Solo in 2027?"),
    "hyrox_doubles": (("hdr", "10 05 02", 0.0, (1.0, 1.08), ((0.5, 0.5), (0.5, 0.5))),
                      "Rate mal, wer 2027 Hyrox Doubles läuft?",
                      "Rate mal, wer 2027 für Hyrox Doubles seine Bestform erreicht?",
                      "Guess who’s racing Hyrox Doubles in 2027?",
                      "Guess who’s reaching peak form for Hyrox Doubles in 2027?"),
    "hyrox_mixed_doubles": (("hdr", "09 47 53", 17.2, (1.3, 1.45), ((0.58, 0.62), (0.52, 0.70))),
                            "Rate mal, wer 2027 Hyrox Mixed Doubles läuft?",
                            "Rate mal, wer 2027 für Hyrox Mixed Doubles seine Bestform erreicht?",
                            "Guess who’s racing Hyrox Mixed Doubles in 2027?",
                            "Guess who’s reaching peak form for Hyrox Mixed Doubles in 2027?"),
}


def umbrechen(text, font, gr, max_breite, stauchen=0.86, sperren=-2.0):
    f = ImageFont.truetype(font, gr)
    breite = lambda z: (sum(f.getlength(c) + sperren for c in z) - sperren) * stauchen
    zeilen, akt = [], ""
    for w in text.split():
        probe = (akt + " " + w).strip()
        if breite(probe) <= max_breite or not akt:
            akt = probe
        else:
            zeilen.append(akt); akt = w
    return zeilen + [akt]


def _weich_ueberdecken(tmp, quelle, name, boxen):
    """boxen: [(x, y, w, h, t0, t1)] in 1080er-Koordinaten → weich verwischt + abgedunkelt."""
    fc, vor = ["[0]split=" + str(len(boxen) + 1) + "".join(f"[s{i}]" for i in range(len(boxen) + 1))], "[s0]"
    for i, (x, y, w, h, t0, t1) in enumerate(boxen, 1):
        fc.append(f"[s{i}]crop={w}:{h}:{x}:{y},gblur=sigma=30,eq=brightness=-0.12,format=yuva444p,"
                  f"geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*min(1,min(min(X,W-X),min(Y,H-Y))/24)'[b{i}]")
        fc.append(f"{vor}[b{i}]overlay={x}:{y}:enable='between(t,{t0},{t1})'[o{i}]"); vor = f"[o{i}]"
    out = os.path.join(tmp, name)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", quelle, "-filter_complex",
                    ";".join(fc) + f";{vor}format=yuv420p[v]", "-map", "[v]", "-an", *ENC, out], check=True)
    return out


def guess(tmp):
    nur_ziel = next((a.split("=")[1].split(",") for a in sys.argv if a.startswith("ziel=")), list(GUESS_ZIELE))
    d2 = round(GUESS_ENDE - GUESS_SCHNITT, 3)
    memes, mlen = vorlage(tmp, 110, "guess_2027.mp4", GUESS_SCHNITT, d2, LOGO_GUESS)
    meme_texte = []
    if False:  # André 26.12.: Memes auch in DE englisch lassen (Code bleibt für später)
        memes = _weich_ueberdecken(tmp, memes, "vl110_de.mp4",
                                   [(335, 495, 410, 115, 0, 2.8), (165, 1165, 740, 140, 2.8, 99)])
        weiss = (255, 255, 255, 255)
        meme_texte = [(schmal(["Bist du’s?"], PLAYFAIR, 94, 555, 80, farbe=weiss), GUESS_SCHNITT, GUESS_SCHNITT + 1.3),
                      (schmal(["Bin ich’s?"], PLAYFAIR, 94, 555, 80, farbe=weiss), GUESS_SCHNITT + 1.3, GUESS_SCHNITT + 2.8),
                      (schmal(["Sag, dass wir’s sind?"], PLAYFAIR, 112, 1232, 100, farbe=GELB_SERIF),
                       GUESS_SCHNITT + 2.8, GUESS_ENDE + 1)]
    for n, (key, (clip, de1, de2, en1, en2)) in enumerate(GUESS_ZIELE.items()):
        if key not in nur_ziel:
            continue
        if clip[0] == "handy":
            teil1 = handy(tmp, 111, clip[1], clip[2], GUESS_SCHNITT)
        else:
            teil1 = seg(tmp, 111, clip[1], clip[2], GUESS_SCHNITT, clip[3], clip[4])
        for variante, text in (("", T(de1, en1)), ("_bestform", T(de2, en2))):
            zeilen = umbrechen(text, PLAYFAIR, 93, 900)
            titel = schmal(zeilen, PLAYFAIR, 93, 1236, 86, farbe=GELB_SERIF)
            fertig(tmp, NAME(f"11_guess_{key}{variante}"), [teil1, (memes, mlen)],
                   [(titel, 0.0, GUESS_SCHNITT)] + meme_texte, ton="guess_2027.mp4")


REELS = {"1": goat, "2": rest_day, "3": wall_balls, "4": kukla, "5": tipps, "6": pov_doubles, "7": entspannt, "8": genie, "9": athleten, "10": nicht_verletzt, "11": guess}

if __name__ == "__main__":
    os.makedirs(ZIEL, exist_ok=True)
    nur = next((a.split("=")[1].split(",") for a in sys.argv if a.startswith("nur=")), list(REELS))
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp"))
    for k in nur:
        REELS[k](tmp)
