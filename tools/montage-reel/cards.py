"""Cartes de texte au style de la V1 (Poppins, navy, magenta, cartes blanches arrondies)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os
FD = '/usr/share/fonts/truetype/google-fonts/'
if not os.path.exists(FD + 'Poppins-Bold.ttf'):
    FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts') + '/'
BOLD, MED, ITAL = FD + 'Poppins-Bold.ttf', FD + 'Poppins-Medium.ttf', FD + 'Poppins-MediumItalic.ttf'
NAVY = (18, 28, 92)
MAG = (168, 14, 148)
G1, G2 = (154, 2, 139), (237, 0, 152)
NB = ' '  # espace fine insécable


def fix(s):
    s = s.replace('« ', '«' + NB).replace(' »', NB + '»')
    for p in ['?', '!', ':', ';']:
        s = s.replace(' ' + p, NB + p)
    return s


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, f, maxw):
    if not text:
        return ['']
    words, lines, cur = fix(text).split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def shadowed(img, rad=26, blur=18, alpha=70):
    """Ajoute une ombre douce autour d'une carte RGBA."""
    pad = blur * 2
    W, H = img.size
    out = Image.new('RGBA', (W + 2 * pad, H + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('L', out.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 6, pad + W, pad + H + 6), rad, fill=alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    black = Image.new('RGBA', out.size, (10, 10, 30, 255))
    out.paste(black, (0, 0), sh)
    out.alpha_composite(img, (pad, pad))
    return out, pad


def gradient(w, h):
    g = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(g)
    for x in range(w):
        k = x / max(1, w - 1)
        d.line([(x, 0), (x, h)], fill=tuple(int(G1[i] + (G2[i] - G1[i]) * k) for i in range(3)) + (255,))
    return g


def tag_img(text, size=34, grad=False, padx=26, pady=10):
    f = font(BOLD if not grad else MED, size)
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    tw = d.textlength(fix(text), font=f)
    asc, desc = f.getmetrics()
    w, h = int(tw + 2 * padx), int(asc + desc * 0.4 + 2 * pady)
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=255)
    bg = gradient(w, h) if grad else Image.new('RGBA', (w, h), MAG + (255,))
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    im.paste(bg, (0, 0), mask)
    ImageDraw.Draw(im).text((padx, pady - 2), fix(text), font=f, fill='white')
    return im


def card(lines, width, tag=None, tag_grad=False, center=False, bar=False, top_bar=False,
         alpha=225, pad=34, gap=14, rad=26, minh=0):
    """lines : liste de (texte, taille, police, couleur)."""
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    inner = width - 2 * pad - (30 if bar else 0)
    blocks = []
    if top_bar:
        blocks.append(('topbar', 14))
    if tag:
        t = tag_img(tag, grad=tag_grad)
        blocks.append(('tag', t))
    for text, size, fpath, col in lines:
        f = font(fpath, size)
        for ln in wrap(d, text, f, inner):
            blocks.append(('txt', (ln, f, col, int(size * 1.22))))
    h = pad
    for kind, b in blocks:
        h += (b.size[1] + gap) if kind == 'tag' else (b if kind == 'topbar' else b[3])
    h = max(h + pad - 4, minh)
    im = Image.new('RGBA', (width, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, width - 1, h - 1), rad, fill=(255, 255, 255, alpha),
                         outline=(255, 255, 255, 255), width=3)
    y = pad
    x0 = pad + (30 if bar else 0)
    tstart = None
    for kind, b in blocks:
        if kind == 'topbar':
            dr.rounded_rectangle((pad, y - 8, pad + 70, y - 2), 3, fill=MAG)
            y += b
        elif kind == 'tag':
            x = (width - b.size[0]) // 2 if center else pad
            im.alpha_composite(b, (x, y))
            y += b.size[1] + gap
        else:
            ln, f, col, lh = b
            if tstart is None:
                tstart = y
            tw = dr.textlength(ln, font=f)
            x = (width - tw) / 2 if center else x0
            dr.text((x, y), ln, font=f, fill=col)
            y += lh
    if bar and tstart is not None:
        dr.rounded_rectangle((pad, tstart + 6, pad + 9, y - 10), 4, fill=MAG)
    return im


def prog_card(items, k, width=1000, size=46, pad=36, row=74, alpha=225, rad=26):
    """Carte « Au programme » : barre magenta par ligne, k premières lignes visibles."""
    t = tag_img('Au programme')
    h = pad + t.size[1] + 22 + row * len(items) + pad - 16
    im = Image.new('RGBA', (width, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, width - 1, h - 1), rad, fill=(255, 255, 255, alpha),
                         outline=(255, 255, 255, 255), width=3)
    im.alpha_composite(t, (pad, pad))
    f = font(BOLD, size)
    y = pad + t.size[1] + 22
    for i, it in enumerate(items):
        if i <= k:
            dr.rounded_rectangle((pad, y + 6, pad + 8, y + size + 8), 4, fill=MAG)
            dr.text((pad + 30, y), fix(it), font=f, fill=NAVY)
        y += row
    return im


def prog_card_t(tag, items, k, width=1000, size=44, pad=36, row=72, alpha=225, rad=26):
    """Comme prog_card mais avec étiquette libre."""
    t = tag_img(tag)
    h = pad + t.size[1] + 22 + row * len(items) + pad - 16
    im = Image.new('RGBA', (width, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, width - 1, h - 1), rad, fill=(255, 255, 255, alpha),
                         outline=(255, 255, 255, 255), width=3)
    im.alpha_composite(t, (pad, pad))
    f = font(BOLD, size)
    y = pad + t.size[1] + 22
    for i, it in enumerate(items):
        if i <= k:
            dr.rounded_rectangle((pad, y + 6, pad + 8, y + size + 8), 4, fill=MAG)
            dr.text((pad + 30, y), fix(it), font=f, fill=NAVY)
        y += row
    return im


TQ = (16, 189, 215)
NAVYBG = (8, 26, 96)


def solid_card(lines, width, bg, alpha=235, pad=34, rad=26, top_bar=None, center=False):
    """Carte pleine (navy ou turquoise). lines : (texte, taille, police, couleur)."""
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    rows = []
    for text, size, fpath, col in lines:
        f = font(fpath, size)
        for ln in wrap(d, text, f, width - 2 * pad):
            rows.append((ln, f, col, int(size * 1.2)))
    h = pad * 2 - 6 + sum(r[3] for r in rows) + (20 if top_bar else 0)
    im = Image.new('RGBA', (width, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, width - 1, h - 1), rad, fill=bg + (alpha,),
                         outline=(255, 255, 255, 220), width=3)
    y = pad - 4
    if top_bar:
        dr.rounded_rectangle((pad, y, pad + 64, y + 7), 3, fill=top_bar)
        y += 20
    for ln, f, col, lh in rows:
        x = (width - dr.textlength(ln, font=f)) / 2 if center else pad
        dr.text((x, y), ln, font=f, fill=col)
        y += lh
    return im


def mag_card(text, width, size=52, pad=30, rad=24):
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    f = font(BOLD, size)
    lines = wrap(d, text, f, width - 2 * pad)
    lh = int(size * 1.2)
    h = 2 * pad + lh * len(lines)
    im = Image.new('RGBA', (width, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, width - 1, h - 1), rad, fill=MAG + (245,), outline=(255, 255, 255, 230), width=3)
    for i, ln in enumerate(lines):
        dr.text((pad, pad - 4 + i * lh), ln, font=f, fill='white')
    return im


def pill(text, size=30):
    f = font(BOLD, size)
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    tw = d.textlength(fix(text), font=f)
    w, h = int(tw + 60), int(size * 1.9)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=(255, 255, 255, 215))
    dr.text((30, (h - size * 1.25) / 2), fix(text), font=f, fill=(70, 72, 96))
    return im
