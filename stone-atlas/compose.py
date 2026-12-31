"""Finish a rendered frame: split screen for shot 3, English title for shots 5-6. Usage: compose.py <assets> <in.png> <out.png> <t>"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
A, I, O, T = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
t = T if T < 4 else 0 if T < 6 else T - 2  # 4-6 s is the close-up: nothing to add
F = '/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
ease = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(max((x - a) / (b - a), 0), 1))
im = Image.open(I).convert('RGB'); W = im.width; k = W / 1080
if 4 <= t < 6.5:
    c = Image.new('RGB', (W, round(1920 * k)), (4, 6, 8)); h = round(960 * k); g = max(1, round(3 * k))
    s = Image.open(A + '/AUS_sat.png').convert('RGB'); z = 1 + .048 * (t - 4)
    s = s.resize((round(W * z), round(h * z)), Image.LANCZOS); x = (s.width - W) // 2; s = s.crop((x, 0, x + W, h))
    c.paste(im.resize((W, h)), (0, 0)); c.paste(ImageEnhance.Contrast(s).enhance(1.05), (0, h + g)); im = c
if t >= 9:
    a = ease(9.7, 10.2, t) * (1 - ease(11, 11.35, t))
    def spaced(d, y, txt, f, tr, col):
        w = sum(f.getlength(c) for c in txt) + tr * (len(txt) - 1); x = (W - w) / 2
        for c in txt: d.text((x, y), c, font=f, fill=col); x += f.getlength(c) + tr
    if a > 0:
        L = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        spaced(d, 262 * k, 'AUSTRALIA', ImageFont.truetype(F % 'Medium', round(74 * k)), 17 * k, (244, 241, 234, round(255 * a)))
        spaced(d, 362 * k, 'Opal', ImageFont.truetype(F % 'Regular', round(46 * k)), 2 * k, (236, 186, 110, round(255 * a)))
        im = Image.alpha_composite(im.convert('RGBA'), L).convert('RGB')
im.save(O)
