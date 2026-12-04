#!/usr/bin/env python3
"""Export the Download Station demo's video (docs/formats.md "Demo: embedded video").

usage: tools/demo_export.py build/demo/extract/arm9.bin <out_dir> [--frames]

Writes, with tools/vxdecode.py (bit-exact with the demo's player):
  top.mp4, bottom.mp4    each screen's stream with the soundtrack
  both_screens.mp4       the two screens stacked as on the console
  soundtrack.wav         stream 1's audio (the one the player plays)
  unused_second_soundtrack.wav  stream 2's audio copy, which the player
                         never decodes (identical to soundtrack.wav)
  frames/<screen>/NNN.png  every frame (with --frames)
Needs numpy, Pillow and ffmpeg (for the .mp4 files).
"""
import os
import shutil
import struct
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import vxdecode as V  # noqa: E402

STREAMS = {"top": (0x8DE4, 0x16F770), "bottom": (0x16F770, None)}
DTCM = (0x2470A0, 0x2480E0)


def rgb_frames(Y, UV, dt):
    """Vectorised VxVideo_YuvToRgb555 (same arithmetic as V.yuv_to_rgb555) -> HxWx3 uint8."""
    T = 0xB40
    tab = np.frombuffer(dt, dtype=np.uint8).astype(np.int32)
    y = np.frombuffer(Y, dtype=np.uint8).reshape(192, 256).astype(np.int32)
    uv = np.frombuffer(UV, dtype=np.uint8).reshape(96, 256).astype(np.int32)
    u = np.repeat(uv[:, 0::2], 2, axis=1).repeat(2, axis=0) - 128
    v = np.repeat(uv[:, 1::2], 2, axis=1).repeat(2, axis=0) - 128
    yy, xx = np.mgrid[0:192, 0:256]
    y = y - np.where((xx + yy) & 1, 4, 0)
    r = tab[T + y + 2 * v]
    g = tab[T + y - (v + (u >> 1))]
    b = tab[T + 0x300 + y + 2 * u] & 31
    rgb = np.stack([r, g, b], axis=-1) & 31
    return (rgb * 255 // 31).astype(np.uint8)


def write_wav(path, L, R, rate):
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.stack([np.array(L, np.int16), np.array(R, np.int16)], axis=1).tobytes())


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    arm9, out = open(args[0], "rb").read(), args[1]
    os.makedirs(out, exist_ok=True)
    dt = arm9[DTCM[0]:DTCM[1]]
    frames, fps, rate = {}, None, None
    for name, (a, b) in STREAMS.items():
        s = arm9[a:b]
        h = V.header(s)
        fps, rate = h["fps_16_16"] / 65536, h["sample_rate"]
        frames[name] = [rgb_frames(Y, UV, dt) for Y, UV in V.decode_yuv(s, dt, h["frames"])]
        L, R = V.decode_audio(s, dt)
        write_wav(os.path.join(out, "soundtrack.wav" if name == "top" else "unused_second_soundtrack.wav"),
                  L, R, rate)
        if "--frames" in sys.argv:
            from PIL import Image
            d = os.path.join(out, "frames", name)
            os.makedirs(d, exist_ok=True)
            for i, f in enumerate(frames[name]):
                Image.fromarray(f).save(os.path.join(d, f"{i:03d}.png"))
    frames["both_screens"] = [np.concatenate([t, b], axis=0) for t, b in zip(frames["top"], frames["bottom"])]
    if not shutil.which("ffmpeg"):
        print("ffmpeg not found: no .mp4 files")
        return
    for name, fr in frames.items():
        hgt = fr[0].shape[0]
        cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"256x{hgt}", "-r", f"{fps:.6f}", "-i", "-", "-i", os.path.join(out, "soundtrack.wav"),
               "-vf", "scale=iw*2:ih*2:flags=neighbor", "-c:v", "libx264", "-crf", "12",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
               os.path.join(out, f"{name}.mp4")]
        subprocess.run(cmd, input=b"".join(f.tobytes() for f in fr), check=True)
    print(f"{len(frames['top'])} frames per screen at {fps:.3f} fps, audio {rate} Hz -> {out}")


if __name__ == "__main__":
    main()
