"""Cartes « Service · France » (PCR obésité) : grand chiffre, équipe, forfait, étapes."""
from reel import *

NBS = '\u00a0'


def fit(text, maxw, start, path=BOLD, lo=30):
    s = start
    while s > lo and tw(text, font(path, s)) > maxw:
        s -= 2
    return font(path, s)


def el_big(big, tag, label=None, W_=1000):
    fb = fit(big, W_ - 80, 230)
    h = 96 + int(fb.size * 1.05) + (84 if label is not None else 20)
    im = navy_card(W_, h)
    d = ImageDraw.Draw(im)
    d.text((44, 30), tag, font=font(BOLD, 40), fill=TQ)
    d.text(((W_ - tw(big, fb)) / 2, 70), big, font=fb, fill=TQ)
    if label:
        fl = fit(label, W_ - 80, 56)
        d.text(((W_ - tw(label, fl)) / 2, h - 92), label, font=fl, fill=WHITE)
    return El(im)


def el_tq_lines(lines, size=88):
    sz = min(fit(l, 1000 - 90, size).size for l in lines)
    return El(solid_card([(l, sz, BOLD, NAVY) for l in lines], 1000, TQ, center=True, pad=40))


def el_team(tag, items, k, dur=None, show_dur=False, W_=1000, fs=50):
    """Puces qui apparaissent une à une ; ligne de durée en bas."""
    fc = font(BOLD, fs)
    padx, ch, gap = 28, int(fs * 1.68), int(fs * 0.32)
    # placement en lignes
    rows, cur, cw = [], [], 0
    for it in items:
        w = int(tw(it, fc) + 2 * padx)
        if cur and cw + gap + w > W_ - 88:
            rows.append(cur); cur, cw = [], 0
        cur.append((it, w)); cw += (gap if cw else 0) + w
    rows.append(cur)
    h = 100 + len(rows) * (ch + gap) + (96 if dur else 10)
    im = navy_card(W_, h)
    d = ImageDraw.Draw(im)
    d.text((44, 30), tag, font=font(BOLD, 40), fill=TQ)
    n = 0
    for r, row in enumerate(rows):
        tot = sum(w for _, w in row) + gap * (len(row) - 1)
        x = (W_ - tot) / 2
        y = 100 + r * (ch + gap)
        for it, w in row:
            if n < k:
                d.rounded_rectangle((x, y, x + w, y + ch), ch // 2, fill=(255, 255, 255, 240))
                d.text((x + padx, y + (ch - fs * 1.3) / 2), it, font=fc, fill=NAVY)
            n += 1
            x += w + gap
    if dur and show_dur:
        fd = font(BOLD, 62)
        d.text(((W_ - tw(dur, fd)) / 2, h - 100), dur, font=fd, fill=TQ)
    return El(im)


def el_forfait(k, a='1' + NBS + '126' + NBS + '€', b='1' + NBS + '769' + NBS + '€', tag='Forfait par patient',
               label='selon le profil', W_=1000):
    mid = ' à '
    fb = fit(a + mid + b, W_ - 80, 140)
    h = 96 + int(fb.size * 1.1) + 84
    im = navy_card(W_, h)
    d = ImageDraw.Draw(im)
    d.text((44, 30), tag, font=font(BOLD, 40), fill=TQ)
    x = (W_ - tw(a + mid + b, fb)) / 2
    y = 76
    if k >= 1:
        d.text((x, y), a, font=fb, fill=WHITE)
    if k >= 2:
        d.text((x + tw(a, fb), y), mid, font=fb, fill=WHITE)
        d.text((x + tw(a + mid, fb), y), b, font=fb, fill=TQ)
    if k >= 1:
        fl = fit(label, W_ - 80, 54)
        d.text(((W_ - tw(label, fl)) / 2, h - 92), label, font=fl, fill=WHITE)
    return El(im)


def el_mag_lines(lines):
    """lines : [(texte, taille max)] ; cartes magenta centrées, chaque ligne ajustée à la largeur."""
    W_, pad = 1000, 40
    fs = [fit(t, W_ - 2 * pad, s) for t, s in lines]
    h = 2 * pad - 6 + sum(int(f.size * 1.22) for f in fs)
    im = Image.new('RGBA', (W_, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W_ - 1, h - 1), 26, fill=MAG + (245,), outline=(255, 255, 255, 220), width=3)
    y = pad - 4
    for (t, _), f in zip(lines, fs):
        d.text(((W_ - tw(t, f)) / 2, y), t, font=f, fill=WHITE)
        y += int(f.size * 1.22)
    return El(im)


def el_white(lines, top_bar=True):
    """lines : [(texte, taille, couleur)] centrées sur carte blanche."""
    return El(card([(t, s, BOLD, c) for t, s, c in lines], 1000, top_bar=top_bar, center=True))


def el_steps(head, steps, k, W_=1000):
    """Carte blanche : titre (étape 1) + étapes suivantes qui apparaissent."""
    fh = fit(head, W_ - 80, 60)
    fs = font(BOLD, 50)
    rh = 84
    h = 40 + int(fh.size * 1.25) + 20 + rh * len(steps) + 24
    im = Image.new('RGBA', (W_, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W_ - 1, h - 1), 26, fill=(255, 255, 255, 240), outline=(255, 255, 255, 255), width=3)
    d.rounded_rectangle((40, 22, 110, 29), 3, fill=MAG)
    d.text((40, 40), head, font=fh, fill=NAVY)
    y = 40 + int(fh.size * 1.25) + 20
    for i, (num, txt) in enumerate(steps):
        if i < k:
            d.ellipse((40, y + 8, 40 + 62, y + 70), fill=TQ)
            d.text((40 + 31 - tw(num, fs) / 2, y + 6), num, font=fs, fill=NAVY)
            d.text((124, y + 6), txt, font=fit(txt, W_ - 170, 50), fill=NAVY)
        y += rh
    return El(im)
