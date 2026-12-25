#!/usr/bin/env python3
"""Story-Clip Lauf (André, Handy-Aufnahmen IMG_4472/4474/4475, SDR, Hochformat per Rotation).

Ablauf: Gesicht seitlich (schaut nach vorn, nicht in die Kamera) -> Füße beim Laufen -> Gehen + Schwenk auf die Uhr.
Ohne Text, Originalton leise drunter. Ausgabe: reels/story/lauf_story.mp4

Aufruf: python3 baue_story.py
"""
import os
import subprocess
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
ROH = os.path.join(HIER, "story_roh")
ZIEL = os.path.join(HIER, "reels", "story")
W, H, FPS = 1080, 1920, 30
LOOK = "eq=contrast=1.06:saturation=1.05,unsharp=5:5:0.5"
ENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS)]

# (Datei, Start, Dauer) in Quellzeit
CLIPS = [
    ("IMG_4472.mov", 3.8, 3.4),   # Gesicht seitlich, Straße mit Fahrbahnmarkierung, blickt nach vorn
    ("IMG_4474.mov", 0.5, 3.0),   # Füße beim Laufen (vor dem Verwackler am Ende)
    ("IMG_4475.mov", 1.4, 3.6),   # Gehen, Schwenk auf die Uhr, Uhr halten bis Ende
]
BLENDE = 0.15  # kurze Ton-Blende an jedem Schnitt


def main():
    os.makedirs(ZIEL, exist_ok=True)
    tmp = tempfile.mkdtemp()
    teile = []
    for i, (datei, a, d) in enumerate(CLIPS):
        out = os.path.join(tmp, f"s{i}.mp4")
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},"
              f"{LOOK},setsar=1,trim=duration={d},setpts=PTS-STARTPTS")
        af = (f"atrim=duration={d},asetpts=PTS-STARTPTS,volume=0.7,afade=t=in:d={BLENDE},"
              f"afade=t=out:st={d - BLENDE}:d={BLENDE},aresample=48000")
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(a), "-t", str(d + 0.2),
                        "-i", os.path.join(ROH, datei), "-map", "0:v:0", "-map", "0:a:0", "-vf", vf, "-af", af,
                        *ENC, "-c:a", "aac", "-b:a", "192k", out], check=True)
        teile.append(out)
    liste = os.path.join(tmp, "liste.txt")
    with open(liste, "w") as f:
        f.writelines(f"file '{p}'\n" for p in teile)
    ziel = os.path.join(ZIEL, "lauf_story.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste,
                    "-c", "copy", "-movflags", "+faststart", ziel], check=True)
    print("->", ziel)


if __name__ == "__main__":
    main()
