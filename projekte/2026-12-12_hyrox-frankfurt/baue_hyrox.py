#!/usr/bin/env python3
"""Hyrox Frankfurt 12.12.26: Race Breakdown mit mitlaufender Race-Uhr, Station x/8, Inter SemiBold, ohne Farbfilter."""
import json, os, subprocess, sys, tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HIER, "..", ".."))
ROH = os.path.join(HIER, "roh")
FONT = os.path.join(REPO, "fonts", "Inter-SemiBold.otf")
W, H, FPS = 1080, 1920, 30
VORSCHAU = "--vorschau" in sys.argv


def clip(uhr):
    return os.path.join(ROH, f"Video 12.12.26, {uhr}.mov")


def sek(m):
    mm, ss = m.split(":"); return int(mm) * 60 + int(ss)


# Offizielle Splits (Roxzone 5:24 gleichmäßig auf die 15 Wechsel verteilt), Endzeit 1:09:44
SPLITS = ["3:02", "4:23", "4:06", "3:02", "4:12", "3:30", "4:10", "4:47",
          "4:19", "4:30", "4:22", "2:03", "4:18", "3:45", "4:37", "5:21"]
ENDZEIT = 1 * 3600 + 9 * 60 + 44
ROX = (ENDZEIT - sum(sek(x) for x in SPLITS)) / 15
assert abs(ROX * 15 - 324) < 10  # App rundet die Splits
UHR = [0.0]
for k, x in enumerate(SPLITS):
    UHR.append(UHR[-1] + sek(x) + (ROX if k < 15 else 0))
assert abs(UHR[-1] - ENDZEIT) < 0.01

KL = 64
RACE_UHR = False  # André 13.12.: mitlaufende Uhr weg
STATIONEN = ["skierg", "sled push", "sled pull", "burpee broad jump", "rowing", "farmers carry",
             "sandbag lunges", "wall balls"]


def station(nr, zeit):
    return [(f"{nr:02d}/08", 0.1, 99, 40, 300), (STATIONEN[nr - 1], 0.1, 99, KL, 352), (zeit, 0.1, 99, KL, 432)]


# (Clip, Start, Ende, Texte, Optionen) – Texte: (Text, ab, bis, Größe, y)
# Bein k (0-15) läuft die Race-Uhr von UHR[k] bis UHR[k+1]
SEG = [
    ("09 01 28", 0.0, 4.2, [("HYROX FRANKFURT", 0.0, 2.1, 84, 330), ("race breakdown", 0.0, 2.1, 54, 440),
                            ("running 33:06", 2.2, 99, KL, 352), ("ø 4:08 /km", 2.2, 99, KL, 432)], {"bein": 0}),
    ("09 03 38", 0.5, 3.3, station(1, "4:23"), {"bein": 1}),
    ("09 10 01", 3.0, 4.8, [], {"bein": 2}),
    ("09 12 44", 9.0, 11.6, station(2, "3:02"), {"bein": 3}),
    ("09 18 39", 2.4, 4.4, [], {"bein": 4}),
    ("09 20 45", 1.0, 3.8, station(3, "3:30"), {"bein": 5}),
    ("09 20 17", 0.2, 2.2, [], {"bein": 6}),
    ("09 32 11", 0.5, 3.3, station(4, "4:47"), {"bein": 7, "zoom": 1.6, "fy": 0.62}),
    ("09 50 28", 0.8, 2.8, [], {"bein": 8}),
    ("09 39 30", 0.0, 2.6, station(5, "4:30"), {"bein": 9}),
    ("09 10 01", 6.8, 8.8, [], {"bein": 10}),
    ("09 47 53", 15.0, 17.8, station(6, "2:03"), {"bein": 11, "zoom": 1.3, "fy": 0.6}),
    ("09 50 28", 3.8, 5.8, [], {"bein": 12}),
    ("09 56 02", 8.0, 10.8, station(7, "3:45"), {"bein": 13}),
    ("09 50 28", 9.2, 11.2, [], {"bein": 14}),
    ("10 05 02", 1.0, 3.8, station(8, "5:21"), {"bein": 15, "uhr_bis": ENDZEIT - 8}),
    ("10 09 26", 2.0, 6.0, [], {"uhr": (ENDZEIT - 8, ENDZEIT)}),
    ("10 10 07", 0.0, 2.0, [("1:09:44", 0.2, 99, 150, 330), ("finish time", 0.6, 99, 50, 510)],
     {"tempo": 0.5, "halten": 2.0}),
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
    if RACE_UHR and ("bein" in o or "uhr" in o):
        if "uhr" in o:
            c0, c1 = o["uhr"]
        else:
            c0, c1 = UHR[o["bein"]], o.get("uhr_bis", UHR[o["bein"] + 1])
        T = f"({c0}+({c1}-{c0})*min(t/{dauer},1))"
        tf = os.path.join(tmp, f"uhr{i}.txt")
        open(tf, "w").write(f"%{{eif:floor({T}/3600):d}}:%{{eif:mod(floor({T}/60),60):d:2}}:%{{eif:mod(floor({T}),60):d:2}}")
        vf.append(f"drawtext=fontfile='{esc(FONT)}':textfile='{esc(tf)}':fontsize=52:fontcolor=white:"
                  f"shadowcolor=black@0.6:shadowx=2:shadowy=3:x={(W-205)//2}:y=170")
    for k, (t, t0, t1, gr, y) in enumerate(texte):
        tf = os.path.join(tmp, f"t{i}_{k}.txt")
        open(tf, "w").write(t)
        t1 = min(t1, dauer)
        alpha = f"if(lt(t\\,{t0})\\,0\\,if(lt(t\\,{t0}+0.12)\\,(t-{t0})/0.12\\,if(gt(t\\,{t1}-0.1)\\,max(0\\,({t1}-t)/0.1)\\,1)))"
        vf.append(f"drawtext=fontfile='{esc(FONT)}':textfile='{esc(tf)}':expansion=none:fontsize={gr}:fontcolor=white:"
                  f"shadowcolor=black@0.6:shadowx=2:shadowy=3:x=(w-text_w)/2:y={y}:alpha='{alpha}'")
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
