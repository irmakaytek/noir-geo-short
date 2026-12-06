"""mix.py [voice.mp3|-] music.wav sfx.wav out.wav [sfx_trim_db=0]
Voice untouched. Music gated RMS = voice -6 dB; SFX RMS = voice -10 dB, peaks capped at voice peak -6 dB.
Without voice ('-'), a -20 dBFS reference voice level is assumed (preview mix)."""
import sys, subprocess, numpy as np
from scipy.io import wavfile
SR = 48000

def load(p):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)

def grms(x, gate_db=-45):
    b = 4800; m = x.mean(1)[: len(x) // b * b].reshape(-1, b)
    r = np.sqrt((m ** 2).mean(1) + 1e-12); keep = r > 10 ** (gate_db / 20)
    return np.sqrt((r[keep] ** 2).mean()) if keep.any() else 1e-6

vp, mp, sp, op = sys.argv[1:5]
TRIM = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0  # optional post-normalisation SFX trim (dB)
music, sfx = load(mp), load(sp)
if vp != '-':
    voice = load(vp); vr, vpk = grms(voice), np.abs(voice).max()
else:
    voice = np.zeros((1, 2)); vr, vpk = 10 ** (-20 / 20), 10 ** (-6 / 20)
n = max(len(voice), len(music), len(sfx))
pad = lambda x: np.pad(x, ((0, n - len(x)), (0, 0)))
voice, music, sfx = pad(voice), pad(music), pad(sfx)
music *= (vr * 10 ** (-6 / 20)) / grms(music)
sfx *= (vr * 10 ** ((-10 + TRIM) / 20)) / grms(sfx)
cap = vpk * 10 ** (-6 / 20)
if np.abs(sfx).max() > cap: sfx = np.clip(sfx, -cap, cap)
out = voice + music + sfx
wavfile.write(op, SR, out.astype(np.float32))
print(f'mix ok  voice_rms={20*np.log10(vr):.1f}dB  dur={n/SR:.2f}s')
