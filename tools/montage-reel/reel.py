"""Reel « Actu · France » vertical 1080x1920 : incrustations + sous-titres mot à mot, rendu image par image.
python3 reel.py base.mp4 words.json out.mp4 [--preview t1,t2,...]"""
import json, sys, os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cards import *

W, H, FPS = 1080, 1920, 25
WHITE = (255, 255, 255)
BADGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'media', 'brand', 'hirow', 'hirow-badge.png')
PILL_TEXT = os.environ.get('BANDEAU', 'Actu · Science')  # bandeau en haut à droite, ex. BANDEAU='Actu · France'


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def ease_back(x, s=1.5):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1


class El:
    def __init__(self, img, shadow=True):
        if shadow:
            img, pad = shadowed(img)
        else:
            pad = 0
        self.pad = pad
        self.img = img
        a = np.asarray(img).astype(np.float32)
        self.rgb, self.a = a[..., :3], a[..., 3:4] / 255.0
        self.w, self.h = img.size


def blend(fr, el, x, y, op=1.0, scale=1.0):
    """(x, y) = coin haut-gauche du contenu (hors ombre)."""
    if op <= 0.003:
        return
    rgb_, a_ = el.rgb, el.a
    w, h = el.w, el.h
    X0, Y0 = x - el.pad, y - el.pad
    if abs(scale - 1) > 1e-3:
        import cv2
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        rgb_ = cv2.resize(rgb_, (nw, nh), interpolation=cv2.INTER_LINEAR)
        a_ = cv2.resize(a_, (nw, nh), interpolation=cv2.INTER_LINEAR)[..., None]
        cx, cy = X0 + w / 2, Y0 + h / 2
        X0, Y0, w, h = cx - nw / 2, cy - nh / 2, nw, nh
    X0, Y0 = int(round(X0)), int(round(Y0))
    fx0, fy0, fx1, fy1 = max(0, X0), max(0, Y0), min(W, X0 + w), min(H, Y0 + h)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    sr = rgb_[fy0 - Y0:fy1 - Y0, fx0 - X0:fx1 - X0]
    sa = a_[fy0 - Y0:fy1 - Y0, fx0 - X0:fx1 - X0] * op
    reg = fr[fy0:fy1, fx0:fx1].astype(np.float32)
    fr[fy0:fy1, fx0:fx1] = (reg + (sr - reg) * sa).astype(np.uint8)


def tw(text, f):
    return ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength(text, font=f)


def navy_card(w, h, alpha=238, rad=30):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), rad, fill=NAVYBG + (alpha,),
                                         outline=(255, 255, 255, 220), width=3)
    return im


# ---------------- éléments ----------------
def top_badge():
    b = Image.open(BADGE).convert('RGBA').resize((760, 760), Image.LANCZOS)
    m = Image.new('L', b.size, 0)
    ImageDraw.Draw(m).ellipse((10, 10, 750, 750), fill=255)
    b.putalpha(m)
    return El(b.resize((190, 190), Image.LANCZOS))


def actu_pill(text="Actu · Science"):
    return El(card([(text, 42, BOLD, NAVY)], 430, top_bar=True))


def card_prices(show_new):
    """959 $ -> 274 $ en très gros."""
    w, h = 1000, 300
    im = navy_card(w, h)
    d = ImageDraw.Draw(im)
    ft = font(BOLD, 40)
    d.text((44, 30), "États-Unis · prix par mois", font=ft, fill=TQ)
    fb = font(BOLD, 130)
    old, arrow, new = "959 $", "→", "274 $"
    x = 44
    y = 92
    d.text((x, y), old, font=fb, fill=WHITE if not show_new else (200, 205, 230))
    ow = tw(old, fb)
    if show_new:
        d.line([(x - 6, y + 92), (x + ow + 6, y + 92)], fill=(237, 0, 152), width=12)
    return im, (x + ow + 34, y), fb


def el_prices_parts():
    base, (ax, ay), fb = card_prices(True)
    base_old, _, _ = card_prices(False)
    # couche "nouveau prix" séparée (flèche + 274 $)
    lay = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    yc = ay + 96
    d.line([(ax, yc), (ax + 74, yc)], fill=WHITE, width=14)
    d.polygon([(ax + 70, yc - 30), (ax + 108, yc), (ax + 70, yc + 30)], fill=WHITE)
    d.text((ax + 136, ay), "274 $", font=fb, fill=TQ)
    full = base.copy(); full.alpha_composite(lay)
    return El(base_old), El(full)


def el_tq(text, size=96, w=1000):
    return El(solid_card([(text, size, BOLD, NAVY)], w, TQ, center=True, pad=40))


def el_pct(big, label):
    w, h = 1000, 400
    im = navy_card(w, h)
    d = ImageDraw.Draw(im)
    fb = font(BOLD, 230)
    bw = tw(big, fb)
    d.text(((w - bw) / 2, 10), big, font=fb, fill=TQ)
    fl = font(BOLD, 52)
    d.text(((w - tw(label, fl)) / 2, 300), label, font=fl, fill=WHITE)
    return El(im)


def el_rows(tag, rows, k):
    w = 1000
    rh = 128
    h = 112 + rh * len(rows) + 10
    im = navy_card(w, h)
    d = ImageDraw.Draw(im)
    d.text((44, 30), tag, font=font(BOLD, 40), fill=TQ)
    fn, fp = font(BOLD, 84), font(BOLD, 104)
    for i, (name, pct) in enumerate(rows[:k]):
        y = 100 + i * rh
        d.text((44, y + 12), name, font=fn, fill=WHITE)
        d.text((w - 44 - tw(pct, fp), y), pct, font=fp, fill=TQ)
    return El(im)


def el_mag(text, size=74):
    lines = text.split("|")
    return El(solid_card([(l, size, BOLD, WHITE) for l in lines], 1000, MAG, alpha=245, center=True, pad=40))


def el_end():
    im = card([("Chaque semaine,", 58, BOLD, NAVY), ("l'actu GLP-1 en 30 secondes", 58, BOLD, MAG)], 1000,
              top_bar=True, center=True)
    return El(im)


def el_sub_pill(text, size=58):
    f = font(BOLD, size)
    w, h = int(tw(text, f) + 90), int(size * 2.0)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = gradient(w, h)
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=255)
    im.paste(g, (0, 0), m)
    d.text((45, (h - size * 1.3) / 2), text, font=f, fill=WHITE)
    return El(im)


# ---------------- sous-titres ----------------
SUBF = font(BOLD, 66)
SPACE = tw(" ", SUBF)


def sub_frame(fr, chunk, t):
    """chunk = [(mot, t0, t1)] ; mot courant en turquoise."""
    words = [w for w, _, _ in chunk]
    widths = [tw(w, SUBF) for w in words]
    total = sum(widths) + SPACE * (len(words) - 1)
    padx, pady = 30, 14
    bw, bh = int(total + 2 * padx), 66 + 2 * pady + 10
    x0, y0 = (W - bw) / 2, 1360
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw - 1, bh - 1), 14, fill=NAVYBG + (235,))
    x = padx
    cur = None
    for i, (w, a, b) in enumerate(chunk):
        if a - 0.02 <= t < b:
            cur = i
    if cur is None:
        cur = max([i for i, (_, a, _) in enumerate(chunk) if a <= t] or [0])
    for i, w in enumerate(words):
        d.text((x, pady - 4), w, font=SUBF, fill=TQ if i == cur else WHITE)
        x += widths[i] + SPACE
    blend(fr, El(im, shadow=False), int(x0), y0, 1.0)


def make_chunks(words, maxw=4, maxc=22):
    SMALL = {"de", "le", "la", "les", "un", "une", "des", "à", "et", "ou", "que", "en", "au", "du", "pour", "par",
             "ses", "son", "sa", "ne", "pas", "vous", "votre", "ça"}
    chunks, cur = [], []
    for w in words:
        txt = " ".join(x[0] for x in cur + [w])
        if cur and (len(cur) >= maxw or len(txt) > maxc):
            carry = []
            while len(cur) > 1 and cur[-1][0].lower().strip(",.:;?!\u00a0") in SMALL:
                carry.insert(0, cur.pop())
            chunks.append(cur); cur = carry
        cur.append(w)
        if w[0].rstrip().endswith(('.', '?', '!', ':')) and len(cur) >= 1:
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    out = []
    for k, c in enumerate(chunks):
        t0 = c[0][1]
        t1 = chunks[k + 1][0][1] if k + 1 < len(chunks) and chunks[k + 1][0][1] - c[-1][2] < 0.7 else c[-1][2] + 0.15
        out.append((c, t0, t1))
    return out


# ---------------- assemblage ----------------
def build(spec, words, end):
    """spec : liste de (t0, t1, El | callable(t)->El, kind). Retourne fonction overlay(fr, t)."""
    badge, pill_actu = top_badge(), actu_pill(PILL_TEXT)
    chunks = make_chunks(words)

    def overlay(fr, t):
        blend(fr, badge, 32, 40)
        blend(fr, pill_actu, W - 32 - pill_actu.w + 2 * pill_actu.pad, 70)
        for (a, b, el, y, pop) in spec:
            if not (a <= t < b):
                continue
            e = el(t) if callable(el) else el
            p = (t - a) / 0.28
            sc = 0.9 + 0.1 * ease_back(p) if pop and p < 1 else 1.0
            op = clamp((t - a) / 0.12) if pop else 1.0
            blend(fr, e, (W - (e.w - 2 * e.pad)) // 2, y, op, sc)
        for (c, a, b) in chunks:
            if a <= t < b:
                sub_frame(fr, c, t)
                break
    return overlay


def render(base, overlay, end, out, preview=None):
    n = int(round(end * FPS))
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                          stdout=subprocess.PIPE)
    wr = None
    if preview is None:
        tmp = out.replace('.mp4', '.tmp.mp4')
        wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                               '-r', str(FPS), '-i', '-', '-i', base, '-map', '0:v', '-map', '1:a', '-t', f'{end:.3f}',
                               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
                               '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    fs = W * H * 3
    last = None
    shots = []
    for i in range(n):
        raw = rd.stdout.read(fs)
        if len(raw) == fs:
            last = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        fr = last.copy()
        t = i / FPS
        if preview is not None:
            if any(abs(t - p) < 0.5 / FPS for p in preview):
                overlay(fr, t)
                shots.append(Image.fromarray(fr).resize((324, 576)))
            if t > max(preview):
                break
            continue
        overlay(fr, t)
        wr.stdin.write(fr.tobytes())
    rd.stdout.close(); rd.wait()
    if preview is not None:
        cols = min(6, len(shots)); rows = (len(shots) + cols - 1) // cols
        g = Image.new('RGB', (324 * cols, 576 * rows), 'white')
        for k, im in enumerate(shots):
            g.paste(im, ((k % cols) * 324, (k // cols) * 576))
        g.save(out, quality=85)
        return
    wr.stdin.close(); wr.wait()
    if wr.returncode == 0:
        os.replace(tmp, out)
