"""Assemble frames + voice + ambience into a finished video with ffmpeg.

Usage:
  python pipeline/assemble.py <frames_dir> <voice.wav> <out.mp4> [--fps 24]

Ambience (wind) is generated procedurally with ffmpeg noise filters.
"""

import subprocess
import sys
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = os.path.join(ROOT, "tools", "ffmpeg-9.1-essentials_build", "bin", "ffmpeg.exe")


def assemble(frames_dir, voice, out, fps=24):
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)

    # video from frames
    frame_pattern = os.path.join(frames_dir, "frame_%04d.png")

    cmd = [
        FFMPEG, "-y",
        "-framerate", str(fps),
        "-i", frame_pattern,
        "-i", voice,
        # procedural wind: filtered brown noise
        "-f", "lavfi", "-i", "anoisesrc=color=brown:amplitude=0.35:seed=42",
        "-filter_complex",
        # wind: lowpass it, make it swell gently; mix with voice (voice louder)
        "[2:a]lowpass=f=320,volume=0.5,afade=t=in:st=0:d=1.5,afade=t=out:st=2.5:d=1.5[wind];"
        "[1:a]volume=1.6[voice];"
        "[voice][wind]amix=inputs=2:duration=first:dropout_transition=0[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        "-c:a", "aac", "-b:a", "160k",
        "-shortest",
        out,
    ]
    print(" ".join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:])
        sys.exit(1)
    print("ASSEMBLED", out)


if __name__ == "__main__":
    args = sys.argv[1:]
    fps = 24
    if "--fps" in args:
        i = args.index("--fps")
        fps = int(args[i + 1])
        del args[i:i + 2]
    assemble(args[0], args[1], args[2], fps)
