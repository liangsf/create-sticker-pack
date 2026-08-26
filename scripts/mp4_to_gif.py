#!/usr/bin/env python3
"""Convert an MP4 to a WeChat sticker GIF (240x240, 8fps, <1MB).

Usage: mp4_to_gif.py <input.mp4> <output.gif> [size] [fps] [max_bytes]
Defaults: size=240 fps=8 max_bytes=1000000
Requires: ffmpeg, gifsicle
"""
import subprocess, sys, os, tempfile

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"FAILED: {' '.join(cmd)}\n{r.stderr[-500:]}")

def gif_size(path):
    return os.path.getsize(path)

def convert(src, dst, size, fps):
    with tempfile.TemporaryDirectory() as td:
        pal = os.path.join(td, "palette.png")
        # Two-pass: generate palette, then apply (avoids palettegen -update pitfall)
        run(["ffmpeg", "-y", "-i", src, "-vf",
             f"fps={fps},scale={size}:{size}:flags=lanczos,palettegen", pal])
        run(["ffmpeg", "-y", "-i", src, "-i", pal, "-filter_complex",
             f"fps={fps},scale={size}:{size}:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5",
             "-loop", "0", dst])

def main():
    src, dst = sys.argv[1], sys.argv[2]
    size = int(sys.argv[3]) if len(sys.argv) > 3 else 240
    fps = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    max_bytes = int(sys.argv[5]) if len(sys.argv) > 5 else 1_000_000

    convert(src, dst, size, fps)
    if gif_size(dst) > max_bytes:
        run(["gifsicle", "--batch", "--optimize=3", "--lossy=200", dst])
    if gif_size(dst) > max_bytes:  # last resort: drop to 6fps
        convert(src, dst, size, 6)
        run(["gifsicle", "--batch", "--optimize=3", "--lossy=200", dst])
    print(f"OK {dst} {gif_size(dst)} bytes")

if __name__ == "__main__":
    main()
