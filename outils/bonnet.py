#!/usr/bin/env python3
"""Bonnet de Noël posé sur le chapeau du Sergent dans les images d'accueil (version Noël du site).
Dessine le bonnet en SVG (rendu par Chrome), puis le colle sur chaque image d'accueil.
Usage : python3 outils/bonnet.py        → site/img/sergent/accueil-*-noel.webp"""
import math, os, random
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright

ICI = os.path.dirname(os.path.abspath(__file__))
SERGENT = os.path.join(ICI, "..", "site", "img", "sergent")

def fourrure(cx, cy, w, h, n, seed, rmin, rmax):
    """bords duveteux : des petits cercles le long d'un rectangle arrondi"""
    r = random.Random(seed); out = []
    for i in range(n):
        t = i / (n - 1)
        for y in (cy - h / 2, cy + h / 2):
            x = cx - w / 2 + t * w + r.uniform(-4, 4)
            out.append((x, y + r.uniform(-5, 5), r.uniform(rmin, rmax)))
    for k in range(10):
        for x in (cx - w / 2, cx + w / 2):
            y = cy - h / 2 + k / 9 * h
            out.append((x + r.uniform(-5, 5), y, r.uniform(rmin, rmax)))
    return out

POMPON = (401, 180)


def svg():
    # repère : bord de fourrure centré en (200, 234), largeur 290
    r = random.Random(3)
    bord = []
    for i in range(34):
        t = i / 33
        for y in (216, 252):
            bord.append((55 + t * 290 + r.uniform(-3, 3), y + r.uniform(-3, 3), r.uniform(8, 12)))
    for k in range(6):
        for x in (55, 345):
            bord.append((x + r.uniform(-3, 3), 216 + k / 5 * 36, r.uniform(9, 12)))
    pompon = []
    for k in range(30):
        a = k / 30 * 2 * math.pi; d = r.uniform(20, 27)
        pompon.append((POMPON[0] + d * math.cos(a), POMPON[1] + d * math.sin(a), r.uniform(8, 12)))
    c_bord = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.1f}"/>' for x, y, rr in bord)
    c_pom = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.1f}"/>' for x, y, rr in pompon)
    # la pointe retombe sur le côté (le pompon pend à hauteur du bord, sous la barre du site)
    cone = "M62 236 C 62 150, 110 70, 200 52 C 290 34, 372 80, 398 172 C 384 160, 366 150, 350 152 C 340 180, 340 210, 342 236 Z"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="460" height="300" viewBox="0 0 460 300">
<defs>
  <linearGradient id="rouge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#ef3a3f"/><stop offset=".5" stop-color="#c3121d"/><stop offset="1" stop-color="#6a0910"/>
  </linearGradient>
  <radialGradient id="reflet" cx=".32" cy=".3" r=".45">
    <stop offset="0" stop-color="#ff9a8c" stop-opacity=".5"/><stop offset="1" stop-color="#ff9a8c" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="blanc" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#ece8e1"/><stop offset="1" stop-color="#a99f94"/>
  </linearGradient>
  <radialGradient id="pomg" cx=".36" cy=".32" r=".75">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".65" stop-color="#e6e0d7"/><stop offset="1" stop-color="#a49b90"/>
  </radialGradient>
  <filter id="poil" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency="1.6" numOctaves="2" seed="4" result="b"/>
    <feColorMatrix in="b" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -.55 .45" result="n"/>
    <feComposite in="n" in2="SourceAlpha" operator="in" result="nc"/>
    <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="nc"/></feMerge>
  </filter>
  <filter id="flou" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.4"/></filter>
  <filter id="ombre" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="6"/></filter>
</defs>
<ellipse cx="202" cy="252" rx="150" ry="11" fill="#000" opacity=".5" filter="url(#ombre)"/>
<path d="{cone}" fill="url(#rouge)"/>
<path d="{cone}" fill="url(#reflet)"/>
<path d="M352 150 C 338 172, 332 204, 334 232" stroke="#4a050a" stroke-width="10" fill="none" opacity=".35" filter="url(#flou)"/>
<path d="M62 236 C 62 150, 110 70, 200 52" stroke="#ff6a3d" stroke-width="4" fill="none" opacity=".5" filter="url(#flou)"/>
<g fill="url(#blanc)" filter="url(#poil)">{c_bord}<rect x="55" y="216" width="290" height="36" rx="18"/></g>
<g fill="url(#pomg)" filter="url(#poil)">{c_pom}<circle cx="{POMPON[0]}" cy="{POMPON[1]}" r="22"/></g>
</svg>"""

def rendre(scale):
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 460, "height": 300}, device_scale_factor=scale)
        pg.set_content(f'<html><body style="margin:0;background:transparent">{svg()}</body></html>')
        png = pg.screenshot(omit_background=True, clip={"x": 0, "y": 0, "width": 460, "height": 300})
        b.close()
    import io
    return Image.open(io.BytesIO(png)).convert("RGBA")

# placement : centre du bord de fourrure (x, y), largeur visée du bord, angle (degrés, + = sens horaire)
PLACEMENTS = {
    "accueil-mobile-v2.webp": (461, 196, 300, -7.5),
    "accueil-1400-v2.webp": (1002, 158, 240, -8.0),
    "accueil-2330-v2.webp": (1667, 263, 400, -8.0),
}

def poser(nom, cx, cy, largeur, angle, bonnet_hd):
    fond = Image.open(os.path.join(SERGENT, nom)).convert("RGBA")
    s = largeur / 290.0
    w, h = int(460 * s), int(300 * s)
    b = bonnet_hd.resize((w, h), Image.LANCZOS)
    # le point (200, 234) du dessin doit tomber sur (cx, cy) après rotation autour de lui
    ax, ay = 200 * s, 234 * s
    grand = Image.new("RGBA", (w * 3, h * 3), (0, 0, 0, 0))
    grand.alpha_composite(b, (w, h))
    pivot = (w + ax, h + ay)
    grand = grand.rotate(-angle, resample=Image.BICUBIC, center=pivot)
    fond.alpha_composite(grand, (int(round(cx - pivot[0])), int(round(cy - pivot[1]))))
    sortie = nom.replace("-v2.webp", "-noel.webp")
    fond.convert("RGB").save(os.path.join(SERGENT, sortie), "WEBP", quality=82, method=6)
    return sortie

if __name__ == "__main__":
    hd = rendre(4)
    for nom, (cx, cy, l, a) in PLACEMENTS.items():
        print(poser(nom, cx, cy, l, a, hd))
