#!/usr/bin/env python3
"""Hyrox Frankfurt 12.12.26: Race-Recap, Station für Station, Schreibmaschinen-Schrift (Courier Prime)."""
import json, os, subprocess, sys, tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, "..", ".."))
ROH = os.path.join(HIER, "roh")
FONT = os.path.join(REPO, "fonts", "CourierPrime-Bold.ttf")
LOOK = json.load(open(os.path.join(REPO, "config", "brand.json")))["look"]["filter"]
W, H, FPS = 1080, 1920, 30
VORSCHAU = "--vorschau" in sys.argv


def clip(uhr):
    return os.path.join(ROH, f"Video 12.12.26, {uhr}.mov")


# (Clip, Start, Ende, Texte, Optionen)
# Texte: (Text, ab, bis, Größe, y)   Zeiten relativ zum Segment
KL, GR = 70, 150          # klein / groß
Y1, Y2 = 300, 385          # zwei Zeilen im oberen Drittel


def label(name, zeit, pb=False, dauer=9):
    return [(name, 0.15, dauer, KL, Y1), (zeit + ("  pb" if pb else ""), 0.15, dauer, KL, Y2)]


SEG = [
    ("09 01 28", 0.0, 4.2, [("race day", 0.0, 1.9, 120, 330), ("hyrox frankfurt", 0.0, 1.9, 50, 470),
                            ("run 1", 2.0, 9, KL, Y1), ("3:02", 2.0, 9, KL, Y2)], {}),
    ("09 03 38", 0.5, 3.5, label("ski", "4:23"), {}),
    ("09 10 01", 3.0, 5.6, label("run 2", "4:06"), {}),
    ("09 12 44", 8.8, 11.6, label("sled push", "3:02", True), {}),
    ("09 18 39", 2.0, 4.6, label("run 3", "4:12"), {}),
    ("09 20 45", 1.0, 4.0, label("sled pull", "3:30", True), {}),
    ("09 20 17", 0.0, 2.6, label("run 4", "4:10"), {}),
    ("09 32 11", 0.5, 3.5, label("burpee broad jump", "4:47"), {"zoom": 1.6, "fy": 0.62}),
    ("09 50 28", 0.5, 3.0, label("run 5", "4:19"), {}),
    ("09 39 30", 0.0, 2.8, label("row", "4:30", True), {}),
    ("09 10 01", 6.5, 9.0, label("run 6", "4:22"), {}),
    ("09 47 53", 15.0, 18.0, label("farmers carry", "2:03"), {"zoom": 1.3, "fy": 0.6}),
    ("09 50 28", 3.5, 6.3, label("run 7", "4:18"), {}),
    ("09 56 02", 8.0, 11.0, label("sandbag lunges", "3:45", True), {}),
    ("09 50 28", 9.0, 11.5, label("run 8", "4:37", True), {}),
    ("10 05 02", 1.0, 4.0, label("wall balls", "5:21", True), {}),
    ("10 09 26", 2.0, 6.0, [("finish", 0.3, 9, KL, Y1)], {}),
    ("10 10 07", 0.0, 2.0, [("1:09:44", 0.3, 99, GR, 300),
                            ("running 33:06", 1.0, 99, KL - 12, 500), ("ø run 4:08", 1.0, 99, KL - 12, 570),
                            ("roxzone 5:24  pb", 1.0, 99, KL - 12, 640), ("top 6,7 %", 1.0, 99, KL - 12, 710)],
     {"tempo": 0.5, "halten": 2.0, "dunkel": True}),
]


def esc(p):
    return p.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def segment(i, s, tmp):
    uhr, a, b, texte, o = s
    tempo, halten, zoom, fy = o.get("tempo", 1.0), o.get("halten", 0.0), o.get("zoom", 1.0), o.get("fy", 0.5)
    dauer = (b - a) / tempo + halten
    vf = [f"scale={W}:{H}:flags=lanczos"]
    if zoom > 1:
        vf.append(f"scale={int(W*zoom)}:{int(H*zoom)},crop={W}:{H}:(iw-{W})/2:(ih-{H})*{fy}")
    if tempo != 1.0:
        vf.append(f"setpts=PTS/{tempo}")
    vf.append(f"fps={FPS}")
    if halten:
        vf.append(f"tpad=stop_mode=clone:stop_duration={halten}")
    vf.append(LOOK)
    if o.get("dunkel"):
        vf.append("eq=brightness=-0.06")
        vf += [f"drawbox=x=0:y=0:w=iw:h={950-k*80}:color=black@0.07:t=fill" for k in range(10)]
    for k, (t, t0, t1, gr, y) in enumerate(texte):
        tf = os.path.join(tmp, f"t{i}_{k}.txt")
        open(tf, "w").write(t)
        t1 = min(t1, dauer)
        alpha = f"if(lt(t\\,{t0})\\,0\\,if(lt(t\\,{t0}+0.12)\\,(t-{t0})/0.12\\,if(gt(t\\,{t1}-0.1)\\,max(0\\,({t1}-t)/0.1)\\,1)))"
        vf.append(f"drawtext=fontfile='{esc(FONT)}':textfile='{esc(tf)}':expansion=none:fontsize={gr}:fontcolor=white:"
                  f"borderw=2:bordercolor=black@0.35:shadowcolor=black@0.55:shadowx=3:shadowy=3:x=(w-text_w)/2:y={y}:alpha='{alpha}'")
    out = os.path.join(tmp, f"s{i:02d}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(a), "-t", str(b - a), "-i", clip(uhr),
           "-an", "-vf", ",".join(vf), "-c:v", "libx264", "-preset", "veryfast" if VORSCHAU else "slow",
           "-crf", "23" if VORSCHAU else "20", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p", out]
    subprocess.run(cmd, check=True)
    return out, dauer


def main():
    os.makedirs(os.path.join(HIER, "reels"), exist_ok=True)
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "/tmp"))
    teile, total = [], 0.0
    for i, s in enumerate(SEG):
        p, d = segment(i, s, tmp)
        teile.append(p); total += d
        print(f"  {i:02d} {s[0]} {d:.1f}s")
    liste = os.path.join(tmp, "liste.txt")
    open(liste, "w").write("".join(f"file '{p}'\n" for p in teile))
    ziel = os.path.join(HIER, "reels", "hyrox_frankfurt_recap.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste,
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", ziel], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.0", "-i", ziel, "-frames:v", "1",
                    ziel.replace(".mp4", ".cover.jpg")], check=True)
    print(f"-> {ziel} ({total:.1f}s)")


if __name__ == "__main__":
    main()
