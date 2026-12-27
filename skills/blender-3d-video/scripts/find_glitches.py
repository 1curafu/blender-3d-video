#!/usr/bin/env python3
"""Finds frames that a GPU reset damaged silently: Cycles sometimes saves a frame with a rectangle of a different brightness. Needs numpy, pillow.

  find_glitches.py 'renders/shot/*.png' [threshold=2.6] [--reach 20] [--move FOLDER]

A suspect has a long, perfectly straight vertical AND horizontal edge that no neighbour frame has within --reach pixels.
--reach  must be larger than the motion per frame (pixels of the image, scaled down to 1280 at most); motion_check.py prints the step
--move   moves suspects away so that the render script makes them again
Suspects only. It also reports clean frames: on a clean 60-frame turntable decoded from H.264, 9 of 60 (15%).
Expect fewer on lossless PNG, more in fast shots with straight-edged objects. Raise --reach to the motion step first.
Look at every suspect before you move it; a real reset shows a rectangle of other brightness or a black frame."""
import sys, glob, os, shutil, numpy as np; from PIL import Image
a = sys.argv[1:]; mv = None; R = 20
if not a: sys.exit(__doc__)
if '--reach' in a: i = a.index('--reach'); R = int(a[i + 1]); del a[i:i + 2]
if '--move' in a: i = a.index('--move'); mv = a[i + 1]; del a[i:i + 2]
fs = sorted(f for f in glob.glob(a[0]) if '_part' not in f); th = float(a[1]) if len(a) > 1 else 2.6
def edges(I):                                                                            # strength of a straight edge: median step along a run of 1/9 of the frame
    out = []
    for J in (I, I.T):
        h = J.shape[0]; run = h // 9; d = J[:, 3:] - J[:, :-3]; n = h // run; d = d[:n * run].reshape(n, run, -1); out.append(np.abs(np.median(d, axis=1)))
    return out
def dil(e, k=None):
    k = k or R
    p = np.pad(e, ((1, 1), (k, k))); v = np.lib.stride_tricks.sliding_window_view(p, 2 * k + 1, axis=1).max(-1); return np.maximum(np.maximum(v[:-2], v[1:-1]), v[2:])
E = []
for f in fs:
    im = Image.open(f).convert('L'); s = 1280 / max(im.size)
    if s < 1: im = im.resize((round(im.width * s), round(im.height * s)), Image.BOX)
    E.append(edges(np.asarray(im, np.float32)))
bad = []
for i in range(len(fs)):
    nb = [j for j in (i - 1, i + 1) if 0 <= j < len(fs)]; m = [max((float((E[i][k] - np.maximum.reduce([dil(E[j][k]) for j in nb])).max()) if nb else 0), 0) for k in (0, 1)]
    if min(m) > th * .5 and max(m) > th: bad.append(i); print('GLITCH? %s vertical edge %.1f, horizontal %.1f' % (os.path.basename(fs[i]), *m))
print('GLITCH checked %d, suspicious %d' % (len(fs), len(bad)))
if mv and bad:
    os.makedirs(mv, exist_ok=True)
    for i in bad: shutil.move(fs[i], os.path.join(mv, os.path.basename(fs[i])))
    print('GLITCH moved to', mv)
