"""Precompute the eight voice bands the home page particle field follows while the clip plays.

The page used to read them live from a Web Audio AnalyserNode. Phones do not always give one data:
iOS Safari can return silence from a media element source, and routing the clip through Web Audio puts it
under the ring/silent switch. A table indexed by audio.currentTime works on every browser.

This mirrors the old analyser: 48 kHz, fftSize 512 with a Blackman window, smoothing 0.55 at 60 frames a
second, bytes from -100 dB to -30 dB, the same bin edges, then the same power curve.

Usage: python scripts/build_voice_bands.py assets/audio/ece-tv.mp3 assets/audio/ece-tv.bands
Output: one byte per band, eight bands per frame, FPS frames per second.
"""
import subprocess
import sys

import numpy as np

RATE = 48000
FFT = 512
SMOOTH = 0.55
TICK = 60  # analyser reads per second, as requestAnimationFrame did
FPS = 30   # frames stored
EDGES = [1, 2, 4, 6, 9, 14, 22, 34, 50]


def decode(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float64)


def bands(x):
    win = np.blackman(FFT)
    prev = np.zeros(FFT // 2)
    hop = RATE // TICK
    out = []
    for end in range(hop, len(x) + hop, hop):
        seg = x[max(0, end - FFT):end]
        seg = np.pad(seg, (FFT - len(seg), 0))
        mag = np.abs(np.fft.rfft(seg * win))[: FFT // 2] / FFT
        prev = SMOOTH * prev + (1 - SMOOTH) * mag
        db = 20 * np.log10(np.maximum(prev, 1e-12))
        byte = np.clip(np.floor(255 * (db + 100) / 70), 0, 255)
        row = []
        for b in range(8):
            v = byte[EDGES[b]:EDGES[b + 1]].sum() / ((EDGES[b + 1] - EDGES[b]) * 255)
            row.append(v ** 1.4)
        out.append(row)
    a = np.array(out)
    step = TICK // FPS
    a = a[: len(a) // step * step].reshape(-1, step, 8).max(axis=1)
    return np.round(a * 255).astype(np.uint8)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    table = bands(decode(src))
    with open(dst, "wb") as f:
        f.write(table.tobytes())
    print(f"{dst}: {len(table)} frames at {FPS} fps, {table.nbytes} bytes, mean {table.mean() / 255:.3f}")


if __name__ == "__main__":
    main()
