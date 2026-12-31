"""Alignement script -> temps, mot par mot, à partir des pauses (silencedetect).
align(video, script) -> dict(words=[(mot, t0, t1)], dur=..., segs=[...])"""
import re, subprocess, json, sys

SPECIAL = {"glp-1": 4, "pdf": 3, "hiro": 2, "mi": 1, "j": 1}


def syl(w):
    lw = w.lower().strip("’'")
    if lw in SPECIAL:
        return SPECIAL[lw]
    if re.fullmatch(r"\d+", lw):
        return 2
    g = re.findall(r"[aeiouyàâäéèêëîïôöùûüœæ]+", lw)
    n = len(g)
    if n > 1 and re.search(r"[^aeiouyé]es?$", lw) and not lw.endswith(("ée", "ées")):
        n -= 1
    if n > 1 and lw.endswith("ent") and len(lw) > 5 and not lw.endswith(("ment",)):
        n -= 1
    return max(1, n)


def segments(video, noise="-35dB", d="0.10"):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-vn", "-af",
                          f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", video], capture_output=True, text=True).stdout)
    ev = re.findall(r"silence_(start|end): ([\d.]+)", out)
    segs, cur = [], 0.0
    for kind, t in ev:
        t = float(t)
        if kind == "start":
            if t - cur > 0.05:
                segs.append((cur, t))
        else:
            cur = t
    if dur - cur > 0.15:
        segs.append((cur, dur))
    return segs, dur


def tokens(script):
    toks = []
    for m in re.finditer(r"([^\s]+)", script):
        raw = m.group(1)
        word = raw.strip(",.:;?!")
        if not word:
            if toks:
                toks[-1]["punct"] += raw
                toks[-1]["w"] += "\u00a0" + raw
            continue
        punct = raw[len(raw.rstrip(",.:;?!")):]
        toks.append({"w": raw, "core": word, "s": syl(word), "punct": punct})
    return toks


def align(video, script):
    segs, dur = segments(video)
    toks = tokens(script)
    total = sum(b - a for a, b in segs)
    S = sum(t["s"] for t in toks)

    def at(frac):
        x = frac * total
        for a, b in segs:
            if x <= b - a + 1e-9:
                return a + x
            x -= b - a
        return segs[-1][1]

    # frontières aux ponctuations, calées sur les pauses
    pauses = [(segs[i][1], segs[i + 1][0]) for i in range(len(segs) - 1)]
    bounds = []  # (index du dernier mot du groupe, fin_parole, debut_suivant)
    cs = 0
    last_t = segs[0][0]
    for i, t in enumerate(toks[:-1]):
        cs += t["s"]
        if t["punct"]:
            exp = at(cs / S)
            cand = [p for p in pauses if p[0] > last_t + 0.2]
            if cand:
                p = min(cand, key=lambda p: abs(p[0] - exp))
                if abs(p[0] - exp) < 0.9:
                    bounds.append((i, p[0], p[1]))
                    last_t = p[1]
    # groupes
    groups, start_i, start_t = [], 0, segs[0][0]
    for (i, e, nxt) in bounds:
        groups.append((start_i, i, start_t, e))
        start_i, start_t = i + 1, nxt
    groups.append((start_i, len(toks) - 1, start_t, segs[-1][1]))
    words = []
    for (i0, i1, t0, t1) in groups:
        # parole à l'intérieur de [t0,t1]
        inner = [(max(a, t0), min(b, t1)) for a, b in segs if b > t0 and a < t1]
        tot = sum(b - a for a, b in inner) or (t1 - t0)
        ss = sum(toks[k]["s"] for k in range(i0, i1 + 1))

        def at2(frac):
            x = frac * tot
            for a, b in inner:
                if x <= b - a + 1e-9:
                    return a + x
                x -= b - a
            return inner[-1][1] if inner else t1
        c = 0
        for k in range(i0, i1 + 1):
            w0 = at2(c / ss)
            c += toks[k]["s"]
            w1 = at2(c / ss)
            words.append((toks[k]["w"], round(w0, 3), round(w1, 3)))
    return {"words": words, "dur": dur, "segs": segs}


if __name__ == "__main__":
    video, scriptfile, out = sys.argv[1:4]
    r = align(video, open(scriptfile).read().strip())
    json.dump(r, open(out, "w"), ensure_ascii=False, indent=0)
    for w in r["words"]:
        print(f"{w[1]:6.2f} {w[2]:6.2f} {w[0]}")
