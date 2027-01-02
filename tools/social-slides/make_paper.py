#!/usr/bin/env python3
"""Draw the paper background of the TikTok slides (our own texture, no photograph).

Only needed to change the paper itself: make_slides.py uses the saved paper.jpg.
Run from the repository root: python3 tools/social-slides/make_paper.py
Needs numpy and Pillow.
"""
import numpy as np
from PIL import Image

W, H = 1080, 1920
rng = np.random.default_rng(7)  # fixed, so that the paper is the same each time

def blur(a, s):
    """Soften the noise a by s pixels (the edges wrap round)."""
    fy, fx = np.fft.fftfreq(H)[:, None], np.fft.rfftfreq(W)[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (fx**2 + fy**2)), (H, W))

def unit(a):
    return (a - a.mean()) / a.std()

# Short fibres: drag fine noise along a direction that wanders slowly across the sheet
angle = -0.95 + 0.35 * unit(blur(rng.normal(size=(H, W)), 60)) + 0.75 * unit(blur(rng.normal(size=(H, W)), 7))
dx, dy = np.cos(angle), np.sin(angle)
grain = unit(blur(rng.normal(size=(H, W)), 1.3))
yy, xx = np.mgrid[0:H, 0:W].astype(float)
fibres = grain.copy()
for way in (1, -1):
    y, x = yy.copy(), xx.copy()
    for _ in range(4):
        iy, ix = np.rint(y).astype(int) % H, np.rint(x).astype(int) % W
        y, x = y + way * dy[iy, ix], x + way * dx[iy, ix]
        fibres += grain[np.rint(y).astype(int) % H, np.rint(x).astype(int) % W]

# Height of the sheet, lit from the top left
height = unit(blur(fibres, 0.8)) + 0.45 * unit(blur(rng.normal(size=(H, W)), 1.1)) + 1.6 * unit(blur(rng.normal(size=(H, W)), 6))
light = unit(blur((np.roll(height, -1, 1) - np.roll(height, 1, 1)) + (np.roll(height, -1, 0) - np.roll(height, 1, 0)), 0.5))
light = np.clip(light, -3.2, 2.6)

# Warm cream, brighter at the top left and darker towards the right and the bottom edge
u, v = xx / W, yy / H
shade = 1.02 - 0.07 * u**2 - 0.07 * v**2 - 0.05 * np.clip((u - 0.8) / 0.2, 0, 1) ** 2 + 0.008 * unit(blur(rng.normal(size=(H, W)), 120))
strength = 0.020 + 0.016 * u**1.5 + 0.008 * v
tone = (shade * (1 + strength * light))[..., None] ** np.array([0.85, 1.0, 1.3])  # shadows stay warm, not grey
paper = np.array([234, 226, 208]) * tone
Image.fromarray(np.clip(paper, 0, 255).astype("uint8")).save("tools/social-slides/paper.jpg", quality=88)
