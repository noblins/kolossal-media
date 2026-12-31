"""Exemple réel : reel actu 11 (29/12/2026). Usage : python3 exemple_actu11.py aroll.mp4 sortie.mp4 [aperçu t1,t2,...]
Copier ce fichier pour chaque nouvelle vidéo et réécrire MERGE, les repères T(...) et la liste spec (cartes et minutage)."""
import json, sys, os, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from svc import *
from align2 import align

def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').replace('\u00a0', ' ').strip(' ,.:;?!…')

base, out = sys.argv[1], sys.argv[2]
prev = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
r = align(base, open(os.environ.get('SCRIPT', os.path.join(HERE, 'exemple_actu11_script.txt'))).read().strip())
words, end = r['words'], round(r['dur'] * FPS) / FPS
P = NBS + '%'
MERGE = [(['sept', 'cent', 'quarante-deux'], '742'),
         (['huit', 'cent', 'trente-quatre'], '834'),
         (['plus', 'douze', 'pour', 'cent'], '+12' + P),
         (['quatre-vingt-quatre'], '84'),
         (['trente-deux'], '32'),
         (['neuf', 'pour', 'cent'], '9' + P),
         (['trente', 'secondes'], '30 secondes')]
disp, i = [], 0
while i < len(words):
    done = False
    for seq, rep in MERGE:
        n = len(seq)
        if [norm(w[0]) for w in words[i:i + n]] == seq:
            last = words[i + n - 1][0]
            tail = last[len(last.rstrip(',.:;?!\u00a0')):]
            disp.append((rep + tail, words[i][1], words[i + n - 1][2])); i += n; done = True; break
    if not done:
        disp.append(words[i]); i += 1
json.dump({'words': words, 'disp': disp, 'end': end}, open(os.path.join(os.path.dirname(os.path.abspath(out)), 'words.json'), 'w'), ensure_ascii=False)

def T(w, after=0.0):
    for x, a, b in disp:
        if a >= after - 1e-6 and norm(x) == norm(w):
            return a
    raise KeyError(w)

def el_big2(tag, l1, l2, W_=1000):
    f1 = fit(l1, W_ - 80, 150); f2 = fit(l2, W_ - 80, 150)
    sz = min(f1.size, f2.size); f1 = f2 = font(BOLD, sz)
    h = 96 + int(sz * 1.12) * 2 + 30
    im = navy_card(W_, h)
    d = ImageDraw.Draw(im)
    d.text((44, 30), tag, font=font(BOLD, 40), fill=TQ)
    d.text(((W_ - tw(l1, f1)) / 2, 80), l1, font=f1, fill=TQ)
    d.text(((W_ - tw(l2, f2)) / 2, 80 + int(sz * 1.12)), l2, font=f2, fill=WHITE)
    return El(im)

vous = T('Vous'); chez = T('Chez'); chez2 = T('Chez', chez + 0.5); montre = T('montre')
enr = T('Enregistrez'); mais = T('Mais'); on = T('On', mais); rej = T('rejoignez-nous')
chaque = T('Chaque', rej); abo = T('abonnez-vous')

big = el_big('+12' + P, 'Ozempic · Wegovy', 'de vie ?')
tq = el_tq_lines(['Vous y croyez, vous ?'])
def el_mice(W_=1000):
    a, b, c = '742', '834', ' jours'
    sz = 150
    while True:
        f = font(BOLD, sz); aw = sz * 1.05
        tot = tw(a, f) + aw + tw(b, f) + tw(c, f)
        if tot <= W_ - 80 or sz < 60: break
        sz -= 2
    h = 96 + int(sz * 1.05) + 84
    im = navy_card(W_, h); d = ImageDraw.Draw(im)
    d.text((44, 30), 'Vieilles souris femelles', font=font(BOLD, 40), fill=TQ)
    x = (W_ - tot) / 2; y = 70
    d.text((x, y), a, font=f, fill=WHITE); x += tw(a, f)
    bb = d.textbbox((0, y), a, font=f); yc = (bb[1] + bb[3]) / 2; x0 = x + sz * 0.14; x1 = x + aw - sz * 0.14
    d.line([(x0, yc), (x1 - sz * 0.2, yc)], fill=WHITE, width=max(8, int(sz * 0.12)))
    d.polygon([(x1 - sz * 0.32, yc - sz * 0.26), (x1, yc), (x1 - sz * 0.32, yc + sz * 0.26)], fill=WHITE)
    x += aw
    d.text((x, y), b, font=f, fill=TQ); x += tw(b, f)
    d.text((x, y), c, font=f, fill=WHITE)
    lab = 'vie médiane : +12' + P; fl = fit(lab, W_ - 80, 56)
    d.text(((W_ - tw(lab, fl)) / 2, h - 92), lab, font=fl, fill=WHITE)
    return El(im)
mice = el_mice()
hum = el_big2("Chez l'humain · petit essai", '84 personnes', '32 semaines')
adn = el_big('−9' + P, "Chez l'humain", 'sur un marqueur ADN')
enr_c = el_tq_lines(['Enregistrez + partagez'], 84)
pas = el_mag_lines([("Pas prouvé chez l'humain", 84)])
fb = el_white([('Groupe Facebook', 70, NAVY), ('GLP-1 TUTO', 96, MAG)])
fin = el_end()
abop = el_sub_pill('Abonnez-vous')
avis = El(pill("Ne remplace pas l'avis de votre médecin", 32), shadow=False)
Y = 880
spec = [
    (0.0, vous + 0.1, big, Y, False),
    (vous - 0.02, chez + 0.1, tq, Y, True),
    (chez - 0.02, chez2 + 0.1, mice, Y, True),
    (chez2 - 0.02, montre + 0.1, hum, Y, True),
    (montre - 0.02, enr + 0.1, adn, Y, True),
    (enr - 0.02, mais + 0.1, enr_c, Y, True),
    (mais - 0.02, on + 0.1, pas, Y, True),
    (on - 0.02, chaque + 0.1, fb, 760, True),
    (chaque - 0.02, end + 1, fin, 760, True),
    (abo - 0.05, end + 1, abop, 1070, True),
    (abo - 0.05, end + 1, avis, 1230, True),
]
ov = build(spec, disp, end)
render(base, ov, end, out, prev)
print('end', end)
