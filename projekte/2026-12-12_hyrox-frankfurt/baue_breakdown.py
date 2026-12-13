#!/usr/bin/env python3
"""Hyrox Frankfurt 12.12.26 – Race Breakdown im Stil der Vorlage (André, 13.12.):
Schnitt im 2-s-Takt wie die Vorlage (gleiche Länge 27,8 s, damit der Original-Sound in Instagram passt),
enger Bildausschnitt mit Zoom + Mitschwenken, Werte unten mittig, HDR (HLG) sauber nach SDR umgerechnet."""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, "..", ".."))
ROH = os.path.join(HIER, "roh")
FONT = os.path.join(REPO, "fonts", "Inter-SemiBold.otf")
W, H, FPS = 1080, 1920, 30
VORSCHAU = "--vorschau" in sys.argv
LAENGE = 27.8                       # Länge der Vorlage
TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
GRADE = "eq=contrast=1.06:saturation=1.10"


def clip(uhr):
    return os.path.join(ROH, f"Video 12.12.26, {uhr}.mov")


# Texte: (Text, Größe, y-Mitte, Laufweite)
def wert(label, zeit, extra=None):
    t = [(label, 34, 1318, 4), (zeit, 96, 1392, 0)]
    if extra:
        t.append((extra, 22, 1460, 5))
    return t


# (Clip, Start, Dauer, Zoom von→bis, Mitte von→bis (x,y als Anteil), Texte, Tempo)
SEG = [
    ("10 09 26", 2.6, 2.43, (1.25, 1.4), ((0.64, 0.50), (0.76, 0.55)),
     [("HYROX FRANKFURT", 48, 690, 4), ("RACE BREAKDOWN", 30, 750, 6), ("1:09:44", 130, 1380, 0)], 1.0),
    ("09 18 39", 2.4, 2.0, (1.25, 1.35), ((0.74, 0.50), (0.74, 0.56)), wert("RUNS", "33:06", "Ø 4:08 /KM"), 1.0),
    ("09 03 38", 0.5, 2.0, (1.6, 1.8), ((0.47, 0.45), (0.44, 0.50)), wert("SKIERG", "4:23"), 1.0),
    ("09 12 44", 9.6, 2.0, (1.5, 1.7), ((0.47, 0.58), (0.44, 0.60)), wert("SLED PUSH", "3:02"), 1.0),
    ("09 20 45", 1.0, 2.0, (1.5, 1.7), ((0.52, 0.66), (0.62, 0.70)), wert("SLED PULL", "3:30"), 1.0),
    ("09 32 11", 0.6, 2.0, (2.0, 2.2), ((0.51, 0.58), (0.43, 0.62)), wert("BURPEE BROAD JUMPS", "4:47"), 1.0),
    ("09 39 30", 0.0, 2.0, (1.35, 1.55), ((0.64, 0.58), (0.58, 0.58)), wert("ROW", "4:30"), 1.0),
    ("09 47 53", 15.1, 2.0, (1.8, 2.0), ((0.54, 0.53), (0.59, 0.56)), wert("FARMERS CARRY", "2:03"), 1.0),
    ("09 56 02", 8.0, 2.0, (1.45, 1.6), ((0.64, 0.56), (0.64, 0.58)), wert("SANDBAG LUNGES", "3:45"), 1.0),
    ("10 05 02", 1.0, 2.0, (1.55, 1.75), ((0.37, 0.47), (0.41, 0.50)), wert("WALL BALLS", "5:21"), 1.0),
    ("10 10 07", 0.6, 3.97, (1.35, 1.6), ((0.42, 0.52), (0.33, 0.74)),
     [("1:09:44", 130, 560, 0), ("HYROX FRANKFURT", 30, 650, 5)], 0.33),
]


def text_png(texte, pfad):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    schatten = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for txt, gr, y, lw in texte:
        f = ImageFont.truetype(FONT, gr)
        breiten = [f.getlength(c) for c in txt]
        gesamt = sum(breiten) + lw * (len(txt) - 1)
        x = (W - gesamt) / 2
        asc, desc = f.getmetrics()
        y0 = y - (asc + desc) / 2
        for c, b in zip(txt, breiten):
            ImageDraw.Draw(schatten).text((x + 2, y0 + 3), c, font=f, fill=(0, 0, 0, 150))
            ImageDraw.Draw(img).text((x, y0), c, font=f, fill=(255, 255, 255, 255))
            x += b + lw
    schatten = schatten.filter(ImageFilter.GaussianBlur(6))
    Image.alpha_composite(schatten, img).save(pfad)


def segment(i, s, tmp):
    uhr, a, dauer, (z0, z1), ((x0, y0), (x1, y1)), texte, tempo = s
    quelle = dauer * tempo
    D = dauer
    z = f"({z0}+({z1}-{z0})*min(t/{D},1))"
    cx = f"({x0}+({x1}-{x0})*min(t/{D},1))"
    cy = f"({y0}+({y1}-{y0})*min(t/{D},1))"
    vf = []
    if tempo != 1.0:
        vf.append(f"setpts=PTS/{tempo}")
    vf += [f"fps={FPS}",
           f"scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame:flags=bicubic",
           f"crop={W}:{H}:x='max(0,min(iw-{W},{cx}*iw-{W}/2))':y='max(0,min(ih-{H},{cy}*ih-{H}/2))'",
           TONEMAP, GRADE]
    png = os.path.join(tmp, f"t{i}.png")
    text_png(texte, png)
    out = os.path.join(tmp, f"s{i:02d}.mp4")
    fc = f"[0:v]{','.join(vf)}[v];[v][1:v]overlay=0:0,trim=duration={D},setpts=PTS-STARTPTS[o]"
    cmd = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(a), "-t", str(quelle + 0.1), "-i", clip(uhr),
           "-loop", "1", "-i", png, "-filter_complex", fc, "-map", "[o]", "-an",
           "-c:v", "libx264", "-preset", "veryfast" if VORSCHAU else "slow", "-crf", "22" if VORSCHAU else "17",
           "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out]
    subprocess.run(cmd, check=True)
    return out, D


def abspann(tmp, dauer):
    png = os.path.join(tmp, "ende.png")
    text_png([("1:09:44", 130, 900, 0), ("HYROX FRANKFURT", 30, 990, 5)], png)
    out = os.path.join(tmp, "s99.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                    f"color=c=black:s={W}x{H}:r={FPS}:d={dauer}", "-loop", "1", "-i", png, "-filter_complex",
                    f"[0:v][1:v]overlay=0:0,trim=duration={dauer}[o]", "-map", "[o]", "-c:v", "libx264", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    out], check=True)
    return out


def main():
    os.makedirs(os.path.join(HIER, "reels"), exist_ok=True)
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp"))
    teile, total = [], 0.0
    for i, s in enumerate(SEG):
        p, d = segment(i, s, tmp)
        teile.append(p); total += d
        print(f"  {i:02d} {s[0]} {d:.2f}s  (bis {total:.2f}s)")
    rest = round(LAENGE - total, 2)
    teile.append(abspann(tmp, rest)); total += rest
    liste = os.path.join(tmp, "liste.txt")
    open(liste, "w").write("".join(f"file '{p}'\n" for p in teile))
    ziel = os.path.join(HIER, "reels", "hyrox_frankfurt_breakdown.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste,
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", ziel], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", "1.0", "-i", ziel, "-frames:v", "1",
                    ziel.replace(".mp4", ".cover.jpg")], check=True)
    print(f"-> {ziel} ({total:.2f}s)")


if __name__ == "__main__":
    main()
