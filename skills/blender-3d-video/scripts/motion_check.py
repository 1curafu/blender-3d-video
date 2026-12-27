#!/usr/bin/env python3
"""Checks a frame sequence for what single stills never show: jerks, dead stops, flicker, holes. Needs opencv-python and numpy.

  motion_check.py 'renders/shot/*.png' [--jerk 2.5] [--min 2] [--flicker 0.8]

Steps are in pixels of a 1080 px wide frame, 95th percentile of the optical flow, so a small fast object counts too.
--jerk K     report a step K times larger or smaller than the median of its neighbours
--min PX     ignore differences below this many pixels
--flicker B  report a frame whose brightness leaves the line between its neighbours by more than B (of 255)
The last number, shimmer, is what is left between neighbours after the motion is removed (0 of 255 is perfectly calm).
Compare it between two sample settings of the same frames. It sees blotches and boiling light, not fine grain.
Exit code 1 if anything is reported. Look at the reported frames: a cut is reported too, and that is fine."""
import argparse, glob, re, sys, cv2, numpy as np

p = argparse.ArgumentParser(usage=__doc__); p.add_argument('frames')
p.add_argument('--jerk', type=float, default=2.5); p.add_argument('--min', type=float, default=2.); p.add_argument('--flicker', type=float, default=.8)
a = p.parse_args()
def num(f):
    d = re.findall(r'\d+(?:\.\d+)?', f.replace('\\', '/').rsplit('/', 1)[-1].rsplit('.', 1)[0])
    if not d: sys.exit('frame names need a frame number, for example 0042.png: ' + f)
    return float(d[-1])
fs = sorted((f for f in glob.glob(a.frames) if '_part' not in f), key=num)
if len(fs) < 4: sys.exit('need at least 4 frames, found %d' % len(fs))
bad = []; N, G, M, sizes = [], [], [], set()
for f in fs:
    im = cv2.imread(f)
    if im is None: bad.append('unreadable: ' + f); continue
    h, w = im.shape[:2]; sizes.add((w, h)); s = cv2.resize(im, (270, round(270 * h / w)), interpolation=cv2.INTER_AREA)
    N.append(num(f)); G.append(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)); M.append(float(s.mean()))
if len(sizes) > 1: print('different sizes:', sorted(sizes)); sys.exit(1)
step = np.diff(N); usual = float(np.median(step))
for i in np.flatnonzero(step > usual * 1.5): bad.append('hole between %g and %g' % (N[i], N[i + 1]))
mv = []; shim = []; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0)
def flow(x, y):
    # start from the best whole-frame shift, otherwise a jump larger than the search window reads as a small step
    y = np.clip(y * (x.mean() / max(y.mean(), 1e-3)), 0, 255).astype(np.uint8)  # a change of light is not motion
    h, w = x.shape; r, c = h // 4, w // 4; t = x[r:h - r, c:w - c]; m = cv2.matchTemplate(y, t, cv2.TM_CCOEFF_NORMED); _, _, _, (px, py) = cv2.minMaxLoc(m)
    out = []
    for sx, sy in {(0, 0), (px - c, py - r)}:
        i = np.zeros((h, w, 2), np.float32); i[..., 0] = sx; i[..., 1] = sy; q = dis.calc(x, y, i)
        gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); mx, my = gx + q[..., 0], gy + q[..., 1]
        ok = (mx >= 0) & (mx < w) & (my >= 0) & (my < h); e = np.abs(cv2.remap(y, mx, my, cv2.INTER_LINEAR).astype(float) - x)[ok]
        out.append((e.mean() if ok.sum() > .3 * h * w else 1e9, float(np.percentile(np.hypot(q[..., 0], q[..., 1])[ok], 95)) if ok.any() else 0.))
    best = min(out); shim.append(best[0]); return best[1] * 4
for x, y in zip(G, G[1:]): mv.append(flow(x, y))
mv = np.array(mv) / (step / usual)
for i, v in enumerate(mv):
    nb = np.median(np.r_[mv[max(0, i - 3):i], mv[i + 1:i + 4]])
    if abs(v - nb) > a.min and (v > nb * a.jerk or v * a.jerk < nb): bad.append('jerk %g>%g: %.1f px, neighbours %.1f px' % (N[i], N[i + 1], v, nb))
for i in range(1, len(mv)):  # full speed to standstill in one frame, or the reverse
    lo, hi = sorted((float(np.median(mv[max(0, i - 3):i])), float(np.median(mv[i:i + 3]))))
    if hi > 6 and lo < .15 * hi and min(mv[i - 1], mv[i]) < .15 * hi < .7 * hi < max(mv[i - 1], mv[i]): bad.append('dead %s at %g: %.1f px to %.1f px' % ('stop' if mv[i] < mv[i - 1] else 'start', N[i], mv[i - 1], mv[i]))
for i in range(1, len(M) - 1):
    t = (N[i] - N[i - 1]) / (N[i + 1] - N[i - 1]); d = M[i] - (M[i - 1] * (1 - t) + M[i + 1] * t)
    if abs(d) > a.flicker: bad.append('flicker at %g: brightness %+.1f' % (N[i], d))
print('%d frames %g..%g, step median %.1f px, largest %.1f px at %g, shimmer %.2f' % (len(N), N[0], N[-1], np.median(mv), mv.max(), N[int(mv.argmax())], np.median(shim)))
print('\n'.join(bad) if bad else 'no jerks, holes or flicker found'); sys.exit(bool(bad))
