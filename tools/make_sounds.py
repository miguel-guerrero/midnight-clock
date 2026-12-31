"""Generates the sounds in media/, except clap.mp3 (see the README). Needs: pip install kokoro-onnx soundfile scipy, ffmpeg, and the two
Kokoro v1.0 model files (Apache-2.0). Usage: python make_sounds.py kokoro.onnx voices.bin ../media"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, fftconvolve, resample, sosfilt
from kokoro_onnx import Kokoro

SR = 24000
rng = np.random.default_rng(12)
model, voices, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
tts = Kokoro(model, voices)

def band(x, lo, hi, n=2):
    return sosfilt(butter(n, [lo, min(hi, SR / 2 - 100)], "band", fs=SR, output="sos"), x)
def norm(x, peak=.9): return x * peak / np.abs(x).max()
def put(dst, x, at, g=1.):
    i = int(at * SR); n = min(len(x), len(dst) - i)
    if n > 0: dst[i:i + n] += x[:n] * g
def space(x, secs, wet, lo=150, hi=5000):
    """Echo of a big open square: a dense decaying tail that starts after the direct sound."""
    n = int(secs * SR); ir = band(rng.standard_normal(n), lo, hi) * np.exp(-6.9 * np.arange(n) / n)
    ir[:int(.018 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
    return x + wet * fftconvolve(x, ir)[:len(x)]
def fade(x, a, b):
    x = x.copy(); a, b = int(a * SR), int(b * SR)
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b) ** 2
    return x

# ---- crowd voices: many different speakers, each shifted a little in pitch and time ----
EN = "af_heart af_bella af_nicole af_sarah af_sky am_adam am_michael am_fenrir am_puck am_eric am_liam bf_emma bm_george bm_fable".split()
ES = "ef_dora em_alex em_santa af_bella am_michael am_fenrir af_heart am_puck".split()
def say(voice, text, lang):
    x, sr = tts.create(text, voice=voice, speed=1.0, lang=lang)
    x = np.asarray(x, float); loud = np.abs(x) > .06 * np.abs(x).max(); i = np.argmax(loud); j = len(x) - np.argmax(loud[::-1])
    return norm(x[max(0, i - 60):j + 600])
def crowd(text, lang, speakers, people, secs, spread=.045, pitch=(1.0, 1.22), stretch=1.):
    base = [say(v, text, lang) for v in speakers]
    y = np.zeros(int(secs * SR))
    for k in range(people):
        x = base[k % len(base)]; f = rng.uniform(*pitch) / stretch
        x = resample(x, int(len(x) / f))
        x = np.tanh(2.2 * band(x, 220, 6500))                       # shouted: brighter and driven
        put(y, x, 0 if k < 3 else abs(rng.normal(0, spread)), 1 if k < 6 else rng.uniform(.25, .8))
    return y

WORDS = "one two three four five six seven eight nine ten eleven twelve".split()
SLOT = 1.25
sheet = np.zeros(int(SLOT * 12 * SR))
for i, w in enumerate(WORDS):
    x = space(crowd(w.capitalize() + "!", "en-us", EN, 44, SLOT), .7, .5)
    put(sheet, fade(norm(x, .85), 0, .12), i * SLOT)
sf.write(out / "count-en.wav", sheet, SR, subtype="PCM_16")

def cheers(secs):
    y = np.zeros(int(secs * SR))
    calls = [say(v, t, "en-us") for v in EN for t in ("Wooo!", "Yeaaah!", "Hooray!")]
    for _ in range(170):
        x = calls[rng.integers(len(calls))]; f = rng.uniform(.55, 1.15)
        x = np.tanh(2.6 * band(resample(x, int(len(x) / f)), 280, 6000))
        put(y, x, min(rng.exponential(2.2) if rng.random() < .6 else rng.uniform(0, secs - 1), secs - .3), rng.uniform(.15, .8))
    n = len(y); roar = band(rng.standard_normal(n), 350, 1500) + .5 * band(rng.standard_normal(n), 1500, 3500)
    slow = np.interp(np.arange(n), np.linspace(0, n, 40), rng.uniform(.7, 1.1, 40))
    return norm(y) + .22 * norm(roar) * slow

def fireworks(secs):
    y = np.zeros(int(secs * SR)); t = .15
    while t < secs - 1.4:
        d = rng.uniform(.9, 1.6); n = int(d * SR); a = np.arange(n) / SR
        boom = band(rng.standard_normal(n), 35, 260) * np.exp(-a * rng.uniform(4, 7)) * 3 + rng.standard_normal(n) * np.exp(-a * 60) * .5
        g = rng.uniform(.3, 1); put(y, boom, t, g)
        if rng.random() < .55:
            for _ in range(rng.integers(40, 110)):
                m = int(.006 * SR); put(y, band(rng.standard_normal(m), 1800, 8000, 1) * np.exp(-np.arange(m) / 40), t + .35 + rng.uniform(0, .9), g * rng.uniform(.1, .5))
        if rng.random() < .35:
            m = int(.6 * SR); b = np.arange(m) / m; put(y, np.sin(2 * np.pi * np.cumsum(900 + 1500 * b) / SR) * np.sin(np.pi * b) ** 2, max(0, t - .6), .1)
        t += rng.exponential(.42) + .08
    return space(y, 1.8, .6, 60, 3000)

def horns(secs):
    y = np.zeros(int(secs * SR))
    for _ in range(26):
        d = rng.uniform(.4, 1.3); n = int(d * SR); a = np.arange(n) / SR; f = rng.choice([233, 262, 294, 311, 349, 392]) * rng.uniform(.97, 1.03)
        ph = 2 * np.pi * np.cumsum(f * (1 - .12 * np.exp(-a * 18)) * (1 + .012 * np.sin(2 * np.pi * 27 * a))) / SR
        reed = sum(np.sin(k * ph) / k ** .55 for k in range(1, 15))
        put(y, fade(band(np.tanh(reed), 300, 5200), .015, .06), rng.uniform(0, secs - 1.4) ** 1.0, rng.uniform(.2, .8))
    return space(y, .8, .4)

# ---- large bronze tower bell: partials of a real bell, each split into a slowly beating pair ----
def bell(f, secs, clap=1.):
    n = int(secs * SR); a = np.arange(n) / SR; y = np.zeros(n)   # f is the strike note
    for m, g, t60 in [(.5, .55, 9), (1, .8, 5.5), (1.19, .75, 5), (1.5, .3, 3.2), (2, 1, 3.4), (2.51, .35, 1.9), (2.66, .35, 1.8), (3.01, .5, 1.6), (4.1, .4, 1.1), (5.33, .28, .75), (6.7, .2, .5), (8.1, .14, .35), (9.7, .1, .25)]:
        split = .5 * rng.uniform(.4, 1.6)
        for s in (-1, 1): y += g * .5 * np.sin(2 * np.pi * (f * m + s * split) * a + rng.uniform(-.4, .4)) * np.exp(-6.9 * a / t60)
    n2 = int(.05 * SR); hit = band(rng.standard_normal(n2), 900, 6000) * np.exp(-np.arange(n2) / SR / .006)
    y[:n2] += clap * .9 * hit; y[:24] *= np.linspace(0, 1, 24)
    return norm(fade(space(y, 2.2, .3, 120, 4000), 0, 1.2))

def mp3(name, x, rate="80k"):
    sf.write("/tmp/x.wav", x, SR); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/x.wav", "-b:a", rate, str(out / name)], check=True)
sf.write(out / "bell-hour.wav", bell(330, 5), SR, subtype="PCM_16")
q = np.zeros(int(3.2 * SR)); put(q, bell(523, 3.2), 0); put(q, bell(415, 2.7), .5)
sf.write(out / "bell-quarter.wav", norm(fade(q, 0, .8)), SR, subtype="PCM_16")
L = 16
mp3("cheer.mp3", fade(norm(np.tanh(1.5 * space(cheers(L), .9, .5))), .04, 6))
mp3("fireworks.mp3", fade(norm(np.tanh(1.3 * norm(fireworks(L)))), 0, 4))
mp3("horns.mp3", fade(norm(horns(9)), .02, 2.5))
mp3("wish-en.mp3", fade(norm(space(crowd("Happy New Year!", "en-us", EN, 50, 3.2, .09, stretch=1.15), .9, .5)), 0, .5))
mp3("wish-es.mp3", fade(norm(space(crowd("¡Feliz Año Nuevo!", "es", ES, 50, 3.4, .09, stretch=1.15), .9, .5)), 0, .5))
