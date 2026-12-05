"""Original synthesized soundtrack (no samples, no copyright): dark cinematic trap in A minor.

Usage: python3 music.py OUT.wav DURATION HIT1 [HIT2 ...]
HITs are times (s) where an impact lands (scene changes); the beat drops at the first one.
"""
import sys
import wave

import numpy as np

SR = 44100
BPM = 96
BEAT = 60 / BPM
rng = np.random.default_rng(7)


def t_arr(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.3, d=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
    return e


def lowpass(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))


def highpass(x, fc):
    return x - lowpass(x, fc)


def reverb(x, secs=2.2, mix=0.3):
    n = int(secs * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (secs / 5))
    ir = lowpass(ir, 5000)
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[: len(x)]
    y /= np.max(np.abs(y)) + 1e-9
    return x * (1 - mix) + y * mix * np.max(np.abs(x))


def note(m):
    return 440 * 2 ** ((m - 69) / 12)


def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


# ---------------- instruments ----------------
def kick():
    t = t_arr(0.5)
    f = 45 + 110 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7) + 0.3 * rng.standard_normal(len(t)) * np.exp(-t * 200)


def snare():
    t = t_arr(0.35)
    n = highpass(rng.standard_normal(len(t)), 1500) * np.exp(-t * 14)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25)
    return 0.7 * n + 0.5 * tone


def hat(open_=False):
    t = t_arr(0.25 if open_ else 0.06)
    return highpass(rng.standard_normal(len(t)), 7000) * np.exp(-t * (12 if open_ else 70))


def bass808(m, d):
    t = t_arr(d)
    f = note(m) * (1 + 0.6 * np.exp(-t * 40))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.tanh(2.2 * np.sin(ph)) * np.minimum(1, t / 0.005) * np.exp(-t * 0.9)
    s *= np.minimum(1, (d - t) / 0.05).clip(0, 1)
    return s


def pad(ms, d):
    t = t_arr(d)
    s = np.zeros(len(t))
    for m in ms:
        for det in (-0.12, 0, 0.12):
            ph = 2 * np.pi * note(m + det) * t
            s += 2 * (ph / (2 * np.pi) % 1) - 1  # saw
    s = lowpass(s, 900)
    e = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6).clip(0, 1)
    return s * e / (len(ms) * 3)


def pluck(m):
    t = t_arr(0.6)
    s = np.sign(np.sin(2 * np.pi * note(m) * t)) * 0.5 + np.sin(2 * np.pi * note(m + 12) * t) * 0.5
    return lowpass(s * np.exp(-t * 6), 2500)


def impact():
    t = t_arr(2.5)
    boom = np.sin(2 * np.pi * (38 + 40 * np.exp(-t * 6)) * t) * np.exp(-t * 1.6)
    crash = highpass(rng.standard_normal(len(t)), 3000) * np.exp(-t * 2.5) * 0.35
    return boom + crash


def riser(d):
    t = t_arr(d)
    n = rng.standard_normal(len(t))
    out = np.zeros(len(t))
    seg = int(0.05 * SR)
    for i in range(0, len(t), seg):
        fc = 300 + 9000 * (i / len(t)) ** 2
        out[i:i + seg] = lowpass(n[i:i + seg + 0], fc)[: len(out[i:i + seg])]
    tone = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (2 * t / d)) / SR) * 0.3
    return (out * 0.6 + tone) * (t / d) ** 2


# ---------------- arrangement ----------------
def bell(m, d=1.6):
    """Tubular/church-ish bell: inharmonic partials with long decay."""
    t = t_arr(d)
    f = note(m)
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k)
            for r, a, k in [(1, 1, 2.2), (2.0, 0.5, 3), (2.76, 0.35, 4), (5.4, 0.2, 6), (8.9, 0.1, 9)])
    return s * np.minimum(1, t / 0.002)


def sleigh():
    t = t_arr(0.18)
    n = highpass(rng.standard_normal(len(t)), 6000) * np.exp(-t * 25)
    jingle = sum(np.sin(2 * np.pi * f * t) for f in (5200, 6300, 7400)) * np.exp(-t * 30) * 0.15
    return n * 0.6 + jingle


def build(dur, hits, xmas=False):
    n = int((dur + 2.5) * SR)
    drums, bass, music, fx = (np.zeros(n) for _ in range(4))
    drop = hits[0] if hits else BEAT * 8
    end_beat = hits[-1] if len(hits) > 1 else dur
    prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]  # Am F C G
    bar = BEAT * 4
    # pads across whole track
    k = 0
    tt = 0.0
    while tt < dur:
        root, ch = prog[k % 4]
        place(music, pad([m - 12 for m in ch] + [ch[0]], bar + 0.6), tt, 0.55)
        tt += bar
        k += 1
    # intro: taiko-ish kicks on bar starts, soft hats
    tt = 0.0
    while tt < drop - 0.01:
        place(drums, kick(), tt, 0.6)
        for b in range(8):
            place(drums, hat(), tt + b * BEAT / 2, 0.12)
        tt += bar / 2
    place(fx, riser(min(1.8, drop)), drop - min(1.8, drop), 0.5)
    for h in hits:
        place(fx, impact(), h, 0.9)
    # main beat from drop until last hit
    tt = drop
    k = 0
    arp = [0, 3, 7, 12, 7, 3, 0, 7]
    while tt < end_beat - 0.01:
        root, ch = prog[k % 4]
        for b in [0, 1.5, 2.75]:
            place(drums, kick(), tt + b * BEAT, 0.9)
        for b in [1, 3]:
            place(drums, snare(), tt + b * BEAT, 0.55)
        for i in range(8):
            place(drums, hat(i == 7), tt + i * BEAT / 2, 0.18)
        if k % 2 == 1:  # hat roll
            for i in range(6):
                place(drums, hat(), tt + 3 * BEAT + i * BEAT / 6, 0.12)
        place(bass, bass808(root - 24, bar * 0.95), tt, 0.7)
        for i, a in enumerate(arp):
            place(music, pluck(ch[0] + a), tt + i * BEAT / 2, 0.16)
        tt += bar
        k += 1
    if xmas:
        # sleigh bells on 8ths across the whole track, louder after the drop
        tt = 0.0
        while tt < end_beat:
            place(drums, sleigh(), tt, 0.10 if tt < drop else 0.2)
            tt += BEAT / 2
        # "Carol of the Bells" (Leontovych, 1916, public domain) ostinato in A minor: C B C A
        tt = 0.0
        while tt < end_beat - 0.01:
            for off, mm in [(0, 72), (1, 71), (1.5, 72), (2, 69)]:
                place(music, bell(mm), tt + off * BEAT, 0.22)
            tt += 4 * BEAT
        place(music, bell(81, 3.5), end_beat, 0.3)
        place(music, bell(76, 3.5), end_beat + 0.02, 0.25)
    # outro: last chord sustain
    place(music, pad([45, 57, 60, 64], 3.5), end_beat, 0.6)
    mix = drums + bass + reverb(music, 2.5, 0.35) + reverb(fx, 1.5, 0.25)
    mix = mix[: int(dur * SR)]
    # fade out last 1.2 s
    fade = np.ones(len(mix))
    m = int(1.2 * SR)
    fade[-m:] = np.linspace(1, 0, m)
    mix *= fade
    mix = np.tanh(mix / (np.max(np.abs(mix)) + 1e-9) * 1.4)
    mix /= np.max(np.abs(mix))
    mix *= 0.89
    # simple stereo: tiny delay on music for width
    left = mix
    right = np.concatenate([np.zeros(int(0.012 * SR)), mix])[: len(mix)] * 0.5 + mix * 0.5
    return np.stack([left, right], axis=1)


def write(path, data):
    pcm = (data * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    args = sys.argv[1:]
    xmas = "--xmas" in args
    args = [a for a in args if a != "--xmas"]
    out, dur, *hits = args
    write(out, build(float(dur), [float(h) for h in hits], xmas=xmas))
    print(out)
