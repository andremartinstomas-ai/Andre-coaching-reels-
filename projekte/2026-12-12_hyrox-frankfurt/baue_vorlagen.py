#!/usr/bin/env python3
"""Vier virale Vorlagen mit Andrés Hyrox-Material nachgestellt (André, 15.12.):
1 goat        – Kind „It's a f*cking goat“ → Schnitt auf André beim Laufen (Ton: Original-Audio in Instagram)
2 rest_day    – „Ausdauertraining hat mir gezeigt, dass ins Gym gehen eigentlich wie ein Rest Day ist.“
3 wall_balls  – „Then I realized why I can't do unbroken wall balls“ → „There's a man in the back of this place“
4 tipps       – Schnelle Montage im Stil Alex Kukla, darüber Andrés Hyrox-Tipps
Länge und Schnittpunkte wie die Vorlagen, damit der Original-Sound in Instagram passt.
Aufruf: python3 baue_vorlagen.py [--vorschau] [nur=1,3]"""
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


def fertig(tmp, name, teile, texte):
    """teile: [(pfad, dauer)], texte: [(PIL-Bild, von, bis)] -> MP4 + Cover, stumm (Sound kommt in Instagram)."""
    liste = os.path.join(tmp, f"{name}.txt")
    open(liste, "w").write("".join(f"file '{p}'\n" for p, _ in teile))
    roh = os.path.join(tmp, f"{name}_roh.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste,
                    "-c", "copy", roh], check=True)
    ein, fc, vor = ["-i", roh], [], "[0:v]"
    for k, (bild, t0, t1) in enumerate(texte):
        p = os.path.join(tmp, f"{name}_t{k}.png"); bild.save(p)
        ein += ["-loop", "1", "-i", p]
        fc.append(f"{vor}[{k + 1}:v]overlay=0:0:shortest=1:enable='between(t,{t0},{t1 - 0.001})'[v{k}]")
        vor = f"[v{k}]"
    total = sum(d for _, d in teile)
    ziel = os.path.join(ZIEL, f"{name}.mp4")
    fc = ";".join(fc) if fc else "[0:v]null[v0]"
    if not texte:
        vor = "[v0]"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", *ein, "-f", "lavfi",
                    "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex", fc, "-map", vor,
                    "-map", f"{len(texte) + 1}:a", "-t", f"{total:.3f}", *ENC, "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", ziel], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", "0.5", "-i", ziel, "-frames:v", "1",
                    ziel.replace(".mp4", ".cover.jpg")], check=True)
    print(f"-> {name} ({total:.1f}s)")


# ---------- 1: Goat ----------
def goat(tmp):
    teile = [seg(tmp, 10, "09 10 01", 0.3, 5.8, (1.0, 1.08), ((0.5, 0.45), (0.5, 0.45))),   # Blick „nach draußen“
             seg(tmp, 11, "09 01 28", 0.0, 4.3, (1.15, 1.15), ((0.55, 0.55), (0.62, 0.55))),  # André läuft vorbei
             seg(tmp, 12, "09 18 39", 0.6, 4.7, (1.2, 1.1), ((0.6, 0.5), (0.7, 0.55)))]
    A = ["IT'S", "A", "F*CKING", "GOAT."]
    B = ["IT'S", "JUST", "A", "GOAT."]
    texte = [(karaoke(A, 2), 0.0, 0.15), (karaoke(A, 3), 0.15, 0.95),
             (karaoke(["OUTSIDE."], 0), 0.95, 1.75),
             (karaoke(B, 0), 1.75, 1.95), (karaoke(B, 1), 1.95, 2.3), (karaoke(B, 2), 2.3, 2.4),
             (karaoke(B, 3), 2.4, 3.0),
             (karaoke(["NO."], 0), 3.0, 4.55),
             (karaoke(A, 0), 4.55, 4.75), (karaoke(A, 1), 4.75, 4.9), (karaoke(A, 2), 4.9, 5.3),
             (karaoke(A, 3), 5.3, 6.1)]
    fertig(tmp, "1_goat", teile, texte)


# ---------- 2: Rest Day ----------
def rest_day(tmp):
    teile = [seg(tmp, 20, "09 18 39", 0.0, 4.0, (1.0, 1.08), ((0.5, 0.5), (0.5, 0.52)), 0.6),  # leicht verlangsamt
             seg(tmp, 21, "09 18 39", 2.4, 2.27, (1.25, 1.15), ((0.74, 0.50), (0.70, 0.55))),
             seg(tmp, 22, "09 01 28", 2.2, 1.6, (1.1, 1.15), ((0.55, 0.55), (0.6, 0.55)))]
    txt = block(["Ausdauertraining hat", "mir gezeigt, dass ins", "Gym gehen eigentlich", "wie ein Rest Day ist."],
                SERIF, 50, 960, abstand=1.12)
    fertig(tmp, "2_rest_day", teile, [(txt, 0.0, 7.87)])


# ---------- 3: Wall Balls ----------
def wall_balls(tmp):
    teile = [seg(tmp, 30, "10 05 02", 0.0, 6.57, (1.0, 1.06), ((0.5, 0.45), (0.5, 0.45))),
             letterbox(tmp, 31, "10 05 02", 6.4, 4.5, ((0.42, 0.62), (0.36, 0.62)), z=(1.0, 1.25), tempo=0.54)]
    txt = block(["Then I realized why I can't do", "unbroken wall balls"], INTER_M, 46, 690, abstand=1.2)
    fertig(tmp, "3_wall_balls", teile, [(txt, 0.0, 6.57)])


# ---------- 4: Tipps-Montage ----------
TIPPS = [  # (Tipp, Clips [(uhr, start)])
    (["Tipp 1:", "Lauf den ersten Kilometer", "langsamer, als du willst"],
     [("09 01 28", 0.3), ("09 18 39", 2.4), ("09 01 28", 2.4), ("09 20 17", 0.2), ("09 18 39", 4.0),
      ("09 50 28", 3.8), ("09 47 53", 1.0), ("09 01 28", 1.2), ("09 01 28", 3.5)]),
    (["Tipp 2:", "Trainier die Stationen müde,", "nicht frisch"],
     [("09 03 38", 0.5), ("09 12 44", 9.6), ("09 20 45", 1.0), ("09 32 11", 10.9), ("09 39 30", 0.0),
      ("09 03 38", 6.0), ("09 12 44", 5.0), ("09 41 31", 1.0), ("09 32 11", 12.5)]),
    (["Tipp 3:", "Teil die 100 Wall Balls vorher", "in feste Sätze ein"],
     [("10 05 02", 1.0), ("10 05 02", 2.2), ("10 05 02", 3.4), ("10 05 02", 4.6), ("10 05 02", 5.8),
      ("10 05 02", 7.0), ("10 05 02", 0.3), ("10 05 02", 3.9), ("10 05 02", 8.0)]),
    (["Tipp 4:", "In der Roxzone nicht gehen.", "Die Zeit läuft mit."],
     [("09 50 28", 0.5), ("09 47 53", 17.2), ("09 20 17", 4.5), ("09 50 28", 8.0), ("09 47 53", 20.0),
      ("09 18 39", 1.0), ("09 50 28", 11.0), ("09 47 53", 5.0), ("09 20 17", 5.8)]),
    (["Tipp 5:", "Sled: tief bleiben,", "kurze, schnelle Schritte"],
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
        bild = Image.alpha_composite(bild, block(zeilen[1:], INTER_SB, 58, 740, abstand=1.2))
        texte.append((bild, round(t_start, 3), round(t, 3)))
    # Schluss: Zieleinlauf langsam, letzte Zeile
    teile.append(seg(tmp, n, "10 10 07", 0.6, 3.0, (1.35, 1.5), ((0.42, 0.52), (0.36, 0.7)), 0.33))
    texte.append((block(["Speicher dir das", "fürs nächste Rennen"], INTER_SB, 58, 700, abstand=1.2),
                  round(t, 3), round(t + 3.0, 3)))
    fertig(tmp, "4_hyrox_tipps", teile, texte)


REELS = {"1": goat, "2": rest_day, "3": wall_balls, "4": tipps}

if __name__ == "__main__":
    os.makedirs(ZIEL, exist_ok=True)
    nur = next((a.split("=")[1].split(",") for a in sys.argv if a.startswith("nur=")), list(REELS))
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp"))
    for k in nur:
        REELS[k](tmp)
