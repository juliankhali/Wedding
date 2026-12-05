# Re-tints the lace & pearls invitation to a pistachio theme (CSS/JS/HTML colours + baked images); gold accents are kept.
import re, sys, colorsys, os
import numpy as np
from PIL import Image
D = sys.argv[1]
H = 80 / 360  # pistachio hue
GOLD = {c.lower() for c in ['C9AE85','a8875a','B5975F','A98A58','D8C198','E9CB7C','E0CBA0','E9D7B0','F1E4C6']}
KEEP = {'fff','ffffff','f3dde4','ddefe3','d9e8ee','dce3cd'}
def tint(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if s < .02 and l > .97: return r, g, b
    s2 = min(1, s * 1.05 + .05) if l > .5 else min(1, s * 1.0 + .08)
    l2 = l if l > .5 else l * .95
    rr, gg, bb = colorsys.hls_to_rgb(H, l2, s2)
    return round(rr * 255), round(gg * 255), round(bb * 255)
def hexrep(m):
    t = m.group(1)
    if t.lower() in KEEP or t.lower() in GOLD: return m.group(0)
    full = ''.join(c * 2 for c in t) if len(t) == 3 else t
    r, g, b = (int(full[i:i + 2], 16) for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if not (10 / 360 <= h <= 50 / 360): return m.group(0)
    return '#%02X%02X%02X' % tint(r, g, b)
def rgbarep(m):
    r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if (r, g, b) in [(255, 255, 255), (0, 0, 0), (201, 174, 133), (176, 141, 92)]: return m.group(0)
    return 'rgba(%d,%d,%d,%s)' % (*tint(r, g, b), m.group(4))
for f in ['style.css', 'index.html', 'app.js']:
    p = os.path.join(D, f); s = open(p).read()
    s = re.sub(r'#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})\b', hexrep, s)
    s = re.sub(r'rgba\((\d+),\s*(\d+),\s*(\d+),\s*([.\d]+)\)', rgbarep, s)
    open(p, 'w').write(s)
# baked pictures: move hue to pistachio, keep light/shadow
for f in ['door-l.webp', 'door-r.webp', 'corner-tl.webp', 'corner-br.webp', 'orn.webp']:
    p = os.path.join(D, 'img', f); im = Image.open(p); alpha = im.getchannel('A') if im.mode == 'RGBA' else None
    hsv = np.asarray(im.convert('RGB').convert('HSV')).astype(float)
    hsv[..., 0] = H * 255
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.25 + 12, 0, 255)
    out = Image.fromarray(hsv.astype('uint8'), 'HSV').convert('RGB')
    if alpha: out.putalpha(alpha)
    out.save(p, quality=90)
print('ok')
