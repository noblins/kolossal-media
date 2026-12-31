"""Exemple de couverture (image 1080x1920 tirée d'une image de la vidéo + carte). Usage : python3 exemple_couverture_actu11.py video.mp4 1.0 couverture.jpg"""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svc import *
base, t, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', t, '-i', base, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
W_ = 1000
l1a, l1b = 'Ozempic ralentit', 'le vieillissement ?'
big, l3 = '+12' + NBS + '%' + ' de vie…', 'chez la souris'
f1 = fit(l1b, W_ - 80, 84); f1 = font(BOLD, min(f1.size, fit(l1a, W_ - 80, 84).size))
fb = fit(big, W_ - 80, 170)
h = 40 + int(f1.size * 1.18) * 2 + int(fb.size * 1.1) + 40
im = navy_card(W_, h); d = ImageDraw.Draw(im)
y = 34
for l in (l1a, l1b):
    d.text(((W_ - tw(l, f1)) / 2, y), l, font=f1, fill=WHITE); y += int(f1.size * 1.18)
d.text(((W_ - tw(big, fb)) / 2, y), big, font=fb, fill=TQ)
card_el = El(im)
mag = el_mag_lines([(l3, 90)])
ov = build([(0, 9, card_el, 760, False), (0, 9, mag, 760 + card_el.h - 2 * card_el.pad + 24, False)], [], 9)
ov(fr, 1.0)
Image.fromarray(fr).save(out, quality=92)
