#!/usr/bin/env python3
"""Contact sheet with frame names. Needs pillow.   contact_sheet.py 'renders/shot/*.png' sheet.jpg [every=6] [columns=6] [width=320]"""
import sys, glob, os
from PIL import Image, ImageDraw
if len(sys.argv) < 3: sys.exit(__doc__)
ev, co, w = [int(x) for x in sys.argv[3:6]] + [6, 6, 320][len(sys.argv[3:6]):]
al = sorted(f for f in glob.glob(sys.argv[1]) if '_part' not in f); fs = al[::ev]
if not fs: sys.exit('no frames')
if fs[-1] != al[-1]: fs.append(al[-1])
im = [Image.open(f).convert('RGB') for f in fs]; h = round(w * im[0].height / im[0].width); S = Image.new('RGB', (co * w, -(-len(fs) // co) * h)); d = ImageDraw.Draw(S)
for i, (f, m) in enumerate(zip(fs, im)):
    x, y = i % co * w, i // co * h; S.paste(m.resize((w, h), Image.LANCZOS), (x, y)); t = os.path.splitext(os.path.basename(f))[0]
    b = d.textbbox((x + 6, y + 4), t); d.rectangle((b[0] - 3, b[1] - 2, b[2] + 3, b[3] + 2), fill='black'); d.text((x + 6, y + 4), t, fill='white')
S.save(sys.argv[2], quality=88); print(sys.argv[2], S.size, len(fs), 'of', len(al), 'frames')
