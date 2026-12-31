"""Resserre les pauses d'une voix : python3 tighten.py in.mp4 out.wav [court] [long] [seuil]"""
import sys, subprocess, re, wave, tempfile, os, numpy as np
TMP = os.path.join(tempfile.gettempdir(), 'tighten-v.wav')
src, out = sys.argv[1], sys.argv[2]
SHORT = float(sys.argv[3]) if len(sys.argv) > 3 else 0.14
LONG = float(sys.argv[4]) if len(sys.argv) > 4 else 0.26
THR = float(sys.argv[5]) if len(sys.argv) > 5 else 0.45
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s16le', TMP], check=True)
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', TMP, '-af', 'silencedetect=noise=-35dB:d=0.12', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
ev = [(k, float(t)) for k, t in re.findall(r'silence_(start|end): ([\d.]+)', log)]
w = wave.open(TMP); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
dur = len(a) / sr
sil = []
for i in range(0, len(ev) - 1, 2):
    if ev[i][0] == 'start' and ev[i + 1][0] == 'end':
        sil.append((ev[i][1], ev[i + 1][1]))
if len(ev) % 2 == 1 and ev[-1][0] == 'start':
    sil.append((ev[-1][1], dur))
pieces, cur = [], 0.0
for s, e in sil:
    d = e - s
    if s < 0.01:            # silence de début : on démarre presque tout de suite
        keep = 0.04
    elif e > dur - 0.01:     # fin
        keep = 0.35
    else:
        keep = LONG if d >= THR else min(d, SHORT)
    pieces.append((cur, s + keep / 2))   # garde la moitié de la pause de chaque côté
    cur = e - keep / 2
pieces.append((cur, dur))
fade = int(0.008 * sr)
outa = []
for s, e in pieces:
    seg = a[int(s * sr):int(e * sr)].copy()
    if len(seg) > 2 * fade:
        seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    outa.append(seg)
res = np.concatenate(outa)
ww = wave.open(out, 'wb'); ww.setnchannels(1); ww.setsampwidth(2); ww.setframerate(sr)
ww.writeframes(np.clip(res, -32768, 32767).astype(np.int16).tobytes()); ww.close()
print(f'{dur:.2f} s -> {len(res) / sr:.2f} s ({len(sil)} pauses)')
