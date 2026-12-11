"""Draws the GitHub images. From brand/: python source/make.py source/Archivo-studio.ttf ."""
import sys
from PIL import Image, ImageDraw, ImageFont
FONT = sys.argv[1]; OUT = sys.argv[2]
SS = 4
INK = (0x2b,0x2b,0x2b); PER = (0xe2,0x60,0x1f); PAPER = (0xf6,0xf4,0xef)
D_BG = (0x0f,0x11,0x15); D_INK = (0xec,0xee,0xf2); D_PER = (0xff,0x8a,0x4c)
INK_P = [(0,0),(21.4,0),(21.4,12),(12,12),(12,20),(21.4,20),(21.4,32),(0,32)]
PER_P = [(22.6,0),(44,0),(44,32),(22.6,32),(22.6,20),(32,20),(32,12),(22.6,12)]

def mark(d, x, y, w, ink, per):
    k = w/44
    for poly, c in ((INK_P, ink), (PER_P, per)):
        d.polygon([(x+px*k, y+py*k) for px, py in poly], fill=c)

def text(d, cx, top, s, px, color):
    f = ImageFont.truetype(FONT, int(px))
    adv = []
    for i, ch in enumerate(s):
        if i+1 < len(s):
            a = f.getlength(ch+s[i+1]) - f.getlength(s[i+1])
        else:
            a = f.getlength(ch)
        adv.append(a - 0.01*px)
    total = sum(adv[:-1]) + f.getlength(s[-1])
    x = cx - total/2
    for ch, a in zip(s, adv):
        d.text((x, top), ch, font=f, fill=color, anchor='ls')
        x += a

def lockup(d, cx, cy, mw, ink, per, txt):
    name = mw*34/132; gap = mw*30/132; pitch = 0.98*name
    mh = mw*32/44
    cap = name*0.72
    h = mh + gap + cap + pitch
    top = cy - h/2
    mark(d, cx-mw/2, top, mw, ink, per)
    base = top + mh + gap + cap
    text(d, cx, base, "STUDIO", name, txt)
    text(d, cx, base+pitch, "DANDAN", name, txt)

def save(name, size, draw_fn, bg):
    W, H = size
    im = Image.new('RGB', (W*SS, H*SS), bg)
    draw_fn(ImageDraw.Draw(im), W*SS, H*SS)
    im.resize((W, H), Image.LANCZOS).save(f"{OUT}/{name}")

# Avatars: the mark alone, kept inside the circle GitHub crops user avatars to.
for tag, bg, ink, per in (("light", PAPER, INK, PER), ("dark", D_BG, D_INK, D_PER)):
    save(f"avatar-{tag}.png", (1024,1024), lambda d,W,H: mark(d, W/2-W*0.31, H/2-W*0.31*32/44, W*0.62, ink, per), bg)
    save(f"avatar-lockup-{tag}.png", (1024,1024), lambda d,W,H: lockup(d, W/2, H/2, W*0.42, ink, per, ink), bg)
    save(f"social-preview-{tag}.png", (1280,640), lambda d,W,H: lockup(d, W/2, H/2, H*0.36, ink, per, ink), bg)
print("ok")
