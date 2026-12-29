"""Draw the picture of a sound for a figure: time to the right, pitch up, loud is light.

    python scripts/build_sound_picture.py assets/audio/x/clip.mp3 assets/sound/clip.webp            # 1300x190
    python scripts/build_sound_picture.py clip.mp3 out.webp --size 900x170 --from 2.4 --to 4.1

Every bit of energy is put where it really is in time and pitch (a reassigned spectrogram), so harmonics stay sharp
at full width. The figure's data-t0 and data-d must name the same part of the file as --from and --to.
Needs numpy, Pillow and ffmpeg; nothing else on the site does.
"""

from __future__ import annotations

import argparse
import subprocess
import sys

import numpy as np
from PIL import Image

RATE = 22050
LOWEST = 60  # Hz
GROUND = 13  # the page's background, #0d0d0d


def decode(path: str) -> np.ndarray:
    command = ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(command, check=True, capture_output=True).stdout, np.float32)


def smooth(image: np.ndarray, axis: int, sigma: float) -> np.ndarray:
    reach = int(4 * sigma + 1)
    kernel = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma) ** 2)
    kernel /= kernel.sum()
    return np.apply_along_axis(lambda v: np.convolve(v, kernel, "same"), axis, image)


def spectrogram(x: np.ndarray, width: int, height: int, highest: float, window: float, depth: float) -> np.ndarray:
    """Brightness 0 to 1 for every pixel. `window` is in seconds, `depth` is how many dB below the loudest show."""
    x = np.append(x[0], x[1:] - 0.94 * x[:-1])
    n = int(window * RATE) // 2 * 2 + 1
    hop = int(0.0011 * RATE)
    size = 4096
    t = np.arange(n) - n // 2
    s = n / 6
    gauss = np.exp(-0.5 * (t / s) ** 2)
    starts = np.arange(0, len(x), hop)
    frames = np.pad(x, n // 2)[starts[:, None] + np.arange(n)[None]]
    plain, by_time, by_slope = (np.fft.rfft(frames * w, size, axis=1) for w in (gauss, t * gauss, -t / s**2 * gauss))
    power = np.abs(plain) ** 2 + 1e-20
    off_time = np.real(by_time * np.conj(plain)) / power  # samples
    off_pitch = -np.imag(by_slope * np.conj(plain)) / power * RATE / (2 * np.pi)  # Hz
    when = (starts[:, None] + off_time) / len(x)
    pitch = np.fft.rfftfreq(size, 1 / RATE)[None] + off_pitch
    ok = (pitch > LOWEST) & (pitch < highest) & (when >= 0) & (when < 1)
    ok &= (np.abs(off_pitch) < 4.5 * RATE / n) & (np.abs(off_time) < n)

    # Share every point among the four pixels around it.
    px = when[ok] * width - 0.5
    py = (1 - (pitch[ok] - LOWEST) / (highest - LOWEST)) * height - 0.5
    x0, y0 = np.floor(px).astype(int), np.floor(py).astype(int)
    fx, fy = px - x0, py - y0
    image = np.zeros((height + 2, width + 2))
    for ax, ay, share in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        spot = np.clip(y0 + ay + 1, 0, height + 1), np.clip(x0 + ax + 1, 0, width + 1)
        np.add.at(image, spot, power[ok] * share)
    image = smooth(smooth(image[1:-1, 1:-1], 1, 0.9), 0, 0.8)

    db = 10 * np.log10(image + 1e-20)
    return np.clip((db - np.percentile(db, 99.7) + depth) / depth, 0, 1) ** 0.9


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sound")
    ap.add_argument("picture")
    ap.add_argument("--size", default="1300x190")
    ap.add_argument("--from", dest="start", type=float, default=0)
    ap.add_argument("--to", dest="end", type=float)
    ap.add_argument("--highest", type=float, default=3600, help="Hz at the top edge; about 5200 for clear wideband speech")
    ap.add_argument("--window", type=float, default=0.012, help="seconds; about 0.024 for speech, less for clicks")
    ap.add_argument("--depth", type=float, default=42, help="dB")
    args = ap.parse_args(argv)
    width, height = map(int, args.size.split("x"))
    x = decode(args.sound)
    x = x[int(args.start * RATE) : int(args.end * RATE) if args.end else None]
    light = spectrogram(x, width, height, args.highest, args.window, args.depth)
    gray = (GROUND + light * (255 - GROUND)).round().astype(np.uint8)
    Image.fromarray(gray).convert("RGB").save(args.picture, quality=60, method=6)
    print(f"{args.picture}: {width}x{height}, {len(x) / RATE:.2f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
