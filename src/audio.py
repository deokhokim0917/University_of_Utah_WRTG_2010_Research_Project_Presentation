"""All audio is synthesized in code: retro sound effects, per-character talk blips, and chiptune loops.
No audio files are needed (works the same in pygbag)."""
import array
import math
import os
import sys
import pygame

# On the web (pygbag / WebAssembly) live synthesis is too slow and stalls the audio, so the web
# build plays pre-rendered copies of the same sounds from assets/audio (made by tools/bake_audio.py).
_AUDIO_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "audio")
WEB = sys.platform == "emscripten"
BAKED = WEB and os.path.isdir(_AUDIO_DIR)


def _baked(name):
    """Load a pre-rendered sound, or None if it isn't there."""
    path = os.path.join(_AUDIO_DIR, name + ".ogg")
    if not os.path.exists(path):
        return None
    try:
        return pygame.mixer.Sound(path)
    except Exception:
        return None


def init_mixer():
    try:
        if WEB:
            # a bigger buffer keeps the browser's audio from running dry (crackles) on slow frames
            try:
                pygame.mixer.quit()
            except Exception:
                pass
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
        else:
            pygame.mixer.init(frequency=22050, size=-16, channels=1)
    except Exception:
        pass


def _mixer_info():
    try:
        return pygame.mixer.get_init()
    except Exception:
        return None


def _to_sound(samples, channels):
    buf = array.array("h")
    if channels == 1:
        buf.extend(samples)
    else:
        for v in samples:
            for _ in range(channels):
                buf.append(v)
    return pygame.mixer.Sound(buffer=buf)


def make_tone(freq=440, duration_ms=110, volume=0.18, square=True, sweep=0.0):
    """Square (or sine) blip with a linear fade. `sweep` bends pitch by that many Hz over the note."""
    try:
        info = _mixer_info()
        if not info:
            return None
        sr, _, ch = info
        n = int(sr * duration_ms / 1000.0)
        amp = 32767 * volume
        out = []
        phase = 0.0
        for i in range(n):
            f = freq + sweep * (i / max(1, n))
            phase += 2.0 * math.pi * f / sr
            v = math.sin(phase)
            if square:
                v = 1.0 if v >= 0 else -1.0
            out.append(int(amp * v * (1.0 - i / n)))
        return _to_sound(out, ch)
    except Exception:
        return None


def make_seq(notes, volume=0.14, square=True):
    """Short melodic sequence: notes = [(freq_hz or 0, ms), ...]."""
    try:
        info = _mixer_info()
        if not info:
            return None
        sr, _, ch = info
        amp = 32767 * volume
        out = []
        for freq, ms in notes:
            n = int(sr * ms / 1000.0)
            for i in range(n):
                if freq <= 0:
                    out.append(0)
                    continue
                v = math.sin(2 * math.pi * freq * i / sr)
                if square:
                    v = 1.0 if v >= 0 else -1.0
                env = min(1.0, i / 60.0) * (1.0 - i / n) ** 0.6
                out.append(int(amp * v * env))
        return _to_sound(out, ch)
    except Exception:
        return None


def make_noise(duration_ms=180, volume=0.10, lowpass=0.35):
    """Filtered noise burst (paper rustle, static)."""
    try:
        info = _mixer_info()
        if not info:
            return None
        sr, _, ch = info
        n = int(sr * duration_ms / 1000.0)
        seed = 12345
        y = 0.0
        out = []
        for i in range(n):
            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
            x = (seed / 0x3FFFFFFF) - 1.0
            y += lowpass * (x - y)
            env = math.sin(math.pi * i / n)
            out.append(int(32767 * volume * y * env))
        return _to_sound(out, ch)
    except Exception:
        return None


def make_mew(pitch=1.0, duration_ms=340, volume=0.16):
    """A tiny, cute kitten 'mew': a soft sine that rises then falls, with a little vibrato and a breathy edge."""
    try:
        info = _mixer_info()
        if not info:
            return None
        sr, _, ch = info
        n = int(sr * duration_ms / 1000.0)
        out = []
        phase = 0.0
        seed = 99
        for i in range(n):
            t = i / n
            # pitch contour: quick rise to the peak at 30%, then a gentle fall ("mee-ew")
            if t < 0.3:
                f = 720 + (1080 - 720) * (t / 0.3) ** 0.7
            else:
                f = 1080 - (1080 - 640) * ((t - 0.3) / 0.7) ** 1.3
            f *= pitch * (1.0 + 0.025 * math.sin(2 * math.pi * 7 * i / sr))
            phase += 2 * math.pi * f / sr
            v = math.sin(phase) + 0.28 * math.sin(2 * phase) + 0.08 * math.sin(3 * phase)
            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
            v += 0.05 * ((seed / 0x3FFFFFFF) - 1.0)
            env = min(1.0, t / 0.08) * (1.0 - t) ** 1.4
            out.append(int(32767 * volume * 0.75 * v * env))
        return _to_sound(out, ch)
    except Exception:
        return None


def make_purr(duration_ms=800, volume=0.12):
    """Cat purr: low noise, amplitude-modulated at ~25 Hz."""
    try:
        info = _mixer_info()
        if not info:
            return None
        sr, _, ch = info
        n = int(sr * duration_ms / 1000.0)
        seed = 4242
        y = 0.0
        out = []
        for i in range(n):
            seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
            x = (seed / 0x3FFFFFFF) - 1.0
            y += 0.06 * (x - y)
            am = 0.5 + 0.5 * math.sin(2 * math.pi * 25 * i / sr)
            env = math.sin(math.pi * i / n)
            out.append(int(32767 * volume * 3 * y * am * env))
        return _to_sound(out, ch)
    except Exception:
        return None


# ===========================================================================
# v4.3 sound engine: layered effects, syllable voices, full chiptune themes, desk ambience.
# Everything is built from float buffers, then normalized and converted once.
# ===========================================================================
import random as _random

try:
    import threading as _threading
    import sys as _sys
    _THREADS = _sys.platform != "emscripten"
except Exception:  # pragma: no cover
    _threading = None
    _THREADS = False


def _sr():
    info = _mixer_info()
    return (info[0], info[2]) if info else (None, None)


def _finish(buf, peak, ch):
    """Normalize a float buffer to `peak` (0..1) and wrap it as a Sound."""
    m = max(1e-9, max(abs(v) for v in buf)) if buf else 1.0
    k = 32767 * peak / m
    return _to_sound([int(v * k) for v in buf], ch)


def _add(dst, src, offset=0, gain=1.0):
    n = len(dst)
    for i, v in enumerate(src):
        j = offset + i
        if j >= n:
            break
        if j >= 0:
            dst[j] += v * gain


def _noise(n, lp=0.3, seed=1):
    rnd = _random.Random(seed)
    y, out = 0.0, []
    for _ in range(n):
        y += lp * (rnd.uniform(-1, 1) - y)
        out.append(y)
    return out


def _sweep(sr, f0, f1, ms, kind="sine", decay=3.0, attack_ms=2):
    """Pitch sweep f0->f1 (exponential) with an exponential decay envelope."""
    n = int(sr * ms / 1000)
    out, ph = [], 0.0
    a = max(1, int(sr * attack_ms / 1000))
    for i in range(n):
        t = i / n
        f = f0 * (f1 / f0) ** t
        ph += f / sr
        p = ph % 1.0
        if kind == "sine":
            v = math.sin(2 * math.pi * p)
        elif kind == "square":
            v = 1.0 if p < 0.5 else -1.0
        elif kind == "pulse":
            v = 1.0 if p < 0.25 else -1.0
        elif kind == "saw":
            v = 2 * p - 1
        else:  # triangle
            v = 4 * abs(p - 0.5) - 1
        out.append(v * min(1.0, i / a) * math.exp(-decay * t))
    return out


def _bell(sr, f, ms, decay=5.0, partials=((1, 1.0), (2.76, 0.45), (5.4, 0.22), (8.93, 0.1))):
    n = int(sr * ms / 1000)
    out = [0.0] * n
    for mult, amp in partials:
        w = 2 * math.pi * f * mult / sr
        d = decay * (1 + mult * 0.35)
        for i in range(n):
            out[i] += amp * math.sin(w * i) * math.exp(-d * i / n)
    a = max(1, int(sr * 0.002))
    for i in range(min(a, n)):
        out[i] *= i / a
    return out


def _env(buf, attack=0.005, release=0.3, sr=22050):
    n = len(buf)
    a = max(1, int(attack * sr))
    r = max(1, int(release * n))
    for i in range(n):
        g = min(1.0, i / a)
        if i > n - r:
            g *= (n - i) / r
        buf[i] *= g
    return buf


def _crinkle(sr, ms=260, grains=7, seed=5):
    """Paper: a few bright, crackly noise grains."""
    n = int(sr * ms / 1000)
    out = [0.0] * n
    rnd = _random.Random(seed)
    for k in range(grains):
        gl = int(sr * rnd.uniform(0.012, 0.035))
        st = rnd.randrange(0, max(1, n - gl))
        hi = _noise(gl, 0.9, seed + k)
        lo = _noise(gl, 0.15, seed + 50 + k)
        g = rnd.uniform(0.5, 1.0)
        _add(out, [(h - l) * g * (1 - i / gl) for i, (h, l) in enumerate(zip(hi, lo))], st)
    return out


def _whoosh(sr, ms=240, lp0=0.02, lp1=0.45, seed=9):
    n = int(sr * ms / 1000)
    rnd = _random.Random(seed)
    y, out = 0.0, []
    for i in range(n):
        t = i / n
        lp = lp0 + (lp1 - lp0) * t
        y += lp * (rnd.uniform(-1, 1) - y)
        out.append(y * math.sin(math.pi * t) ** 1.5)
    return out


def _stamp(sr):
    n = int(sr * 0.24)
    out = [0.0] * n
    _add(out, _sweep(sr, 140, 48, 200, "sine", decay=4.5), 0, 1.0)          # body thump
    slap = _noise(int(sr * 0.045), 0.55, 3)
    _add(out, [v * (1 - i / len(slap)) ** 2 for i, v in enumerate(slap)], 0, 0.9)   # paper slap
    sq = _noise(int(sr * 0.11), 0.09, 4)
    _add(out, [v * math.sin(math.pi * i / len(sq)) * (0.6 + 0.4 * math.sin(i / 90)) for i, v in enumerate(sq)],
         int(sr * 0.03), 0.8)                                                  # ink squish
    return out


def _glitch(sr):
    """Stuttering digital glitch: chopped, bit-crushed grains at random pitches."""
    out = []
    rnd = _random.Random(13)
    for k in range(9):
        gl = int(sr * rnd.choice((0.018, 0.026, 0.034)))
        f = rnd.choice((180, 240, 360, 720, 1440))
        g = [((1.0 if (i * f / sr) % 1 < 0.5 else -1.0) * 0.6 + rnd.uniform(-0.5, 0.5)) for i in range(gl)]
        g = [round(v * 3) / 3 for v in g]                                      # crush
        out += g
        out += [0.0] * int(sr * rnd.choice((0.0, 0.008, 0.016)))
    return _env(out, 0.001, 0.1, sr)


def _chaching(sr):
    n = int(sr * 0.65)
    out = [0.0] * n
    ch = _noise(int(sr * 0.05), 0.85, 21)
    _add(out, [v * (1 - i / len(ch)) for i, v in enumerate(ch)], 0, 0.5)
    _add(out, _bell(sr, 2093, 220, 6), int(sr * 0.03), 0.6)
    _add(out, _bell(sr, 2637, 600, 4), int(sr * 0.11), 0.8)
    return out


def _buzzer(sr):
    out = []
    for i in range(int(sr * 0.26)):
        t = i / sr
        f = 110 * (1 + 0.03 * math.sin(2 * math.pi * 9 * t))
        p = (t * f) % 1
        out.append((2 * p - 1) * 0.7 + (1 if p < 0.5 else -1) * 0.3)
    return _env(out, 0.004, 0.4, sr)


def _ding(sr):
    out = [0.0] * int(sr * 0.5)
    _add(out, _bell(sr, 1319, 380, 5), 0, 0.8)
    _add(out, _bell(sr, 1976, 420, 5), int(sr * 0.075), 0.7)
    return out


def _tick(sr, f=1500, ms=26, vol=1.0):
    out = _sweep(sr, f, f * 0.7, ms, "sine", decay=6)
    nz = _noise(int(sr * 0.004), 0.8, 2)
    _add(out, nz, 0, 0.35)
    return [v * vol for v in out]


def _knock(sr):
    out = _sweep(sr, 170, 80, 170, "sine", decay=6)
    _add(out, _noise(int(sr * 0.008), 0.7, 8), 0, 0.6)
    return out


def _gadget(sr):
    out = _sweep(sr, 480, 1150, 95, "triangle", decay=1.5)
    _add(out, _tick(sr, 2200, 14), int(sr * 0.08), 0.5)
    return out


def _nope(sr):
    out = [0.0] * int(sr * 0.24)
    _add(out, _env(_sweep(sr, 233, 220, 90, "square", decay=0.5), 0.003, 0.3, sr), 0, 1)
    _add(out, _env(_sweep(sr, 196, 185, 110, "square", decay=0.5), 0.003, 0.4, sr), int(sr * 0.12), 1)
    return out


def _bubble(sr):
    return _sweep(sr, 500, 1400, 70, "sine", decay=2.5)


# ---------------------------------------------------------------------------
# Talk "voices": made-up syllables built from vowel formants, one timbre per character.
# ---------------------------------------------------------------------------
VOWELS = [(800, 1200), (500, 1900), (320, 2300), (500, 900), (360, 750)]   # a e i o u
VOICES = {
    # cid: (pitch Hz, brightness, style)
    "chip": (300, 1.0, "robot"), "chip_grounded": (260, 0.9, "robot"), "dana": (290, 1.0, "human"),
    "reyes": (210, 0.8, "human"), "vince": (170, 1.1, "human"), "jo": (250, 0.7, "muffled"),
    "sam": (150, 0.8, "human"), "legacy": (95, 1.2, "crusty"), "prof": (230, 0.85, "warm"),
}


def _syllable(sr, f0, vowel, bright, style, ms, seed):
    n = int(sr * ms / 1000)
    f1, f2 = vowel
    rnd = _random.Random(seed)
    harm = []
    k = 1
    while f0 * k < 3600 and k < 24:
        fk = f0 * k
        a = (math.exp(-((fk - f1) / 180.0) ** 2) + 0.6 * math.exp(-((fk - f2) / 260.0) ** 2)) * bright
        a += 0.25 / k
        if style == "muffled":
            a *= math.exp(-fk / 1100)
        harm.append((k, a))
        k += 1
    out = []
    ph = 0.0
    glide = rnd.uniform(-0.12, 0.08)
    for i in range(n):
        t = i / n
        f = f0 * (1 + glide * t)
        ph += f / sr
        v = sum(a * math.sin(2 * math.pi * k * ph) for k, a in harm)
        if style == "robot":
            v = math.copysign(abs(v) ** 0.6, v) * (0.75 + 0.25 * math.sin(2 * math.pi * 70 * i / sr))
        elif style == "crusty":
            v = round(v * 2.5) / 2.5 + rnd.uniform(-0.15, 0.15)
        elif style == "warm":
            v *= 0.9 + 0.1 * math.sin(2 * math.pi * 5.5 * i / sr)
        out.append(v * min(1.0, t / 0.12) * min(1.0, (1 - t) / 0.35))
    return out


class Sfx:
    enabled = True

    def __init__(self):
        sr, ch = _sr()
        self.sounds = {}
        self.voices = {}
        self._blip_i = 0
        if not sr:
            return
        if BAKED:
            for f in sorted(os.listdir(_AUDIO_DIR)):
                if f.startswith("sfx_") and f.endswith(".ogg"):
                    self.sounds[f[4:-4]] = _baked(f[:-4])
            for cid in VOICES:
                vs = [_baked("voice_%s_%d" % (cid, k)) for k in range(4)]
                self.voices[cid] = [v for v in vs if v]
            if self.sounds:
                return
        C5, E5, G5, C6 = 523, 659, 784, 1047
        built = {
            "ok": (_ding(sr), 0.17),
            "fail": (_buzzer(sr), 0.16),
            "click": (_tick(sr), 0.11),
            "hover": (_tick(sr, 2300, 10), 0.035),
            "stamp": (_stamp(sr), 0.34),
            "tool": (_gadget(sr), 0.12),
            "deny": (_nope(sr), 0.10),
            "whoosh": (_whoosh(sr), 0.16),
            "paper": (_crinkle(sr), 0.15),
            "static": (_glitch(sr), 0.10),
            "thunk": (_knock(sr), 0.26),
            "register": (_chaching(sr), 0.13),
            "coin": (_chaching(sr)[: int(sr * 0.35)], 0.10),
            "pop": (_bubble(sr), 0.10),
            "fwip": (_whoosh(sr, 150, 0.08, 0.7, 31), 0.17),
        }
        for name, (buf, peak) in built.items():
            try:
                self.sounds[name] = _finish(buf, peak, ch)
            except Exception:
                self.sounds[name] = None
        self.sounds.update({
            "alarm": make_tone(780, 160, 0.12, sweep=-300),
            "debit": make_seq([(330, 60), (262, 90)], 0.09, square=False),
            "jingle": make_seq([(C5, 80), (E5, 80), (G5, 80), (C6, 220)], 0.11),
            "link": make_seq([(880, 60), (0, 20), (1175, 140)], 0.12, square=False),
            "found": make_seq([(784, 60), (1047, 60), (1568, 160)], 0.11),
            "wah": make_seq([(392, 180), (370, 180), (349, 180), (330, 520)], 0.12, square=False),
            "fanfare": make_seq([(523, 110), (659, 110), (784, 110), (1047, 260), (0, 60), (784, 110),
                                 (1047, 520)], 0.11),
            "purr": make_purr(1100, 0.07),
            "mew1": make_mew(1.0),
            "mew2": make_mew(1.12, 300),
            "mew3": make_mew(0.92, 380),
            "chime": make_seq([(1047, 140), (0, 30), (1568, 420)], 0.07, square=False),
            "boot": make_seq([(392, 70), (523, 70), (659, 70), (784, 70), (1047, 300)], 0.08),
        })
        # talk sounds: soft typewriter ticks, a different pitch per character (no wobble)
        for cid, (f0, _bright, style) in VOICES.items():
            vs = []
            base = 900 + f0 * 2.4
            for k, mult in enumerate((1.0, 1.06, 0.95, 1.12)):
                buf = _tick(sr, base * mult, 16)
                if style in ("robot", "crusty"):
                    buf = [round(v * 3) / 3 for v in buf]
                try:
                    vs.append(_finish(buf, 0.045, ch))
                except Exception:
                    pass
            self.voices[cid] = vs

    def play(self, name):
        if not self.enabled:
            return
        snd = self.sounds.get(name)
        if snd:
            try:
                snd.play()
            except Exception:
                pass

    def blip(self, cid):
        if not self.enabled:
            return
        v = self.voices.get(cid)
        if not v:
            return
        self._blip_i = (self._blip_i + 1 + _random.randrange(2)) % len(v)
        snd = v[self._blip_i]
        if snd:
            try:
                snd.play()
            except Exception:
                pass


# ---------------------------------------------------------------------------
# Chiptune themes. One step = an eighth note; 32 steps = 4 bars. "." = rest, "-" = hold.
# Each theme: chords (one per bar), a lead melody, a drum pattern, and an arpeggio style.
# ---------------------------------------------------------------------------
def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12.0)


_NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def _n(tok):
    """'C#5' -> MIDI number."""
    base = _NOTE[tok[0]]
    i = 1
    if tok[i] in "#b":
        base += 1 if tok[i] == "#" else -1
        i += 1
    return base + 12 * (int(tok[i:]) + 1)


CHORD_Q = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "sus": (0, 5, 7),
           "maj7": (0, 4, 7, 11), "m9": (0, 3, 7, 10, 14)}


def _chord(tok):
    i = 2 if len(tok) > 1 and tok[1] in "#b" else 1
    root = _n(tok[:i] + "3")
    return [root + x for x in CHORD_Q[tok[i:]]]


TRACKS = {
    # chill lo-fi title theme: slow, jazzy 7th chords, soft round lead, vinyl crackle
    "menu": {"bpm": 76, "chords": "Fmaj7 Em7 Dm7 Cmaj7", "arp": "8slow", "drums": "soft", "style": "lofi",
             "lead": "A4 - - C5 E5 - - .  D5 - B4 - G4 - - .  F4 - A4 - C5 - D5 -  E5 - - - - - . ."},
    # the four desks: dark, slow, uneasy (drone + sparse notes + a quiet pulse)
    "day1": {"bpm": 76, "chords": "Em Em C B", "arp": "none", "drums": "clock", "style": "dark",
             "lead": "B4 - - - . . . .  C5 - - . B4 - - -  . . . . G4 - - -  F#4 - - - - - . ."},
    "day2": {"bpm": 68, "chords": "Dm Bb Gm A", "arp": "none", "drums": "none", "style": "dark",
             "lead": ". . A4 - - - . .  Bb4 - - - A4 - - -  . . D5 - - - C#5 -  - - - - . . . ."},
    "day3": {"bpm": 72, "chords": "C#m C#m A G#", "arp": "none", "drums": "heart", "style": "dark",
             "lead": "G#4 - - - . . . .  A4 - - - G#4 - - -  . . . . E5 - - -  D#5 - - - - - . ."},
    "day4": {"bpm": 84, "chords": "Am F Dm E", "arp": "none", "drums": "heartfast", "style": "dark",
             "lead": "E5 - - - . . C5 -  - - . . F5 - - -  E5 - - - D5 - - -  G#4 - - - - - . ."},
    "news": {"bpm": 108, "chords": "C Am F G", "arp": "8slow", "drums": "soft",
             "lead": "E5 G5 C6 . G5 . E5 .  C5 E5 A5 . E5 . C5 .  F5 A5 C6 . A5 . F5 .  G5 - B5 - D6 - . ."},
    "prologue": {"bpm": 72, "chords": "Am Fm Am E", "arp": "8slow", "drums": "none",
                 "lead": ". . E5 - - . C5 -  - . . . . . . .  . . E5 - - . Ab4 -  - . G#4 - - . . ."},
    "somber": {"bpm": 66, "chords": "Dm Bb Gm A", "arp": "8slow", "drums": "none",
               "lead": "A4 - - . F4 - - .  D5 - - . C5 - Bb4 -  - - . . G4 - - .  A4 - - - - - . ."},
    "epilogue": {"bpm": 84, "chords": "F C Dm Bb", "arp": "8", "drums": "soft",
                 "lead": "A4 . C5 . F5 - E5 .  E5 . D5 . C5 - . .  D5 . F5 . A5 - G5 .  F5 - D5 - C5 - . ."},
    "credits": {"bpm": 116, "chords": "C G Am F", "arp": "8", "drums": "bounce",
                "lead": "E5 . G5 . C6 - B5 .  B5 . D6 . G5 - . .  A5 . C6 . E6 - D6 .  C6 - A5 - F5 - . ."},
}

DRUMS = {
    # k = kick, s = snare, h = hat, per eighth (one bar = 8 steps)
    "none": "........",
    "soft": "k.h.h.h.",
    "four": "khkhkhkh",
    "swing": "k.h.s.hk",
    "tick": "h.h.h.hh",
    "drive": "khskkhsh",
    "bounce": "k.s.k.sh",
    "clock": "h...h...",
    "heart": "k.k.....",
    "heartfast": "k.k.k.k.",
}


def _render_theme(spec, sr):
    step = int(sr * 60.0 / spec["bpm"] / 2)
    lead = spec["lead"].split()
    steps = len(lead)
    total = step * steps
    mix = [0.0] * total
    chords = [_chord(c) for c in spec["chords"].split()]
    bar_steps = steps // len(chords)

    def note(midi_n, start, length, vol, kind, vib=0.0):
        f = midi(midi_n)
        n = min(total - start, length)
        ph = 0.0
        a = int(sr * 0.006)
        for i in range(n):
            ff = f * (1 + vib * math.sin(2 * math.pi * 5.5 * i / sr)) if vib and i > sr * 0.12 else f
            ph += ff / sr
            p = ph % 1.0
            if kind == "pulse":
                v = 1.0 if p < 0.25 else -1.0
            elif kind == "square":
                v = 1.0 if p < 0.5 else -1.0
            else:
                v = 4 * abs(p - 0.5) - 1
            env = min(1.0, i / a) * (1.0 - i / n) ** 0.35
            mix[start + i] += v * vol * env

    dark = spec.get("style") == "dark"
    lofi = spec.get("style") == "lofi"
    # lead (with holds)
    i = 0
    while i < steps:
        tok = lead[i]
        if tok in (".", "-"):
            i += 1
            continue
        ln = 1
        while i + ln < steps and lead[i + ln] == "-":
            ln += 1
        if dark:
            note(_n(tok), i * step, int(step * ln * 0.98), 0.040, "tri", vib=0.004)
        elif lofi:
            note(_n(tok), i * step, int(step * (ln + 1.5)), 0.042, "tri", vib=0.005)
        else:
            note(_n(tok), i * step, int(step * ln * 0.92), 0.040, "pulse", vib=0.006 if ln > 1 else 0.0)
        i += ln
    if dark:
        # low drone: root + fifth held for the whole bar, swelling in and out
        for b, ch in enumerate(chords):
            for m in (ch[0] - 12, ch[0] - 5):
                start, ln = b * bar_steps * step, bar_steps * step
                f = midi(m)
                ph = 0.0
                for i2 in range(min(ln, total - start)):
                    ph += f / sr
                    p = ph % 1.0
                    sw = math.sin(math.pi * i2 / ln) ** 0.7
                    mix[start + i2] += (4 * abs(p - 0.5) - 1) * 0.06 * sw
        # an eerie high ping every two bars
        for b in range(0, len(chords), 2):
            _add(mix, _bell(sr, midi(chords[b][0] + 36), 900, 4), b * bar_steps * step + step * 3, 0.012)
    # bass: root on 1 and 5, octave bounce on the off-beats
    for b, ch in enumerate(chords if not dark else []):
        root = ch[0] - 12
        for k in range(bar_steps):
            pos = b * bar_steps + k
            if k in (0, 4):
                note(root, pos * step, int(step * 1.6), 0.085, "tri")
            elif k in (3, 7) and spec["drums"] not in ("none",) and not lofi:
                note(root + 12, pos * step, int(step * 0.7), 0.05, "tri")
    # arpeggio
    style = spec.get("arp", "8")
    if style != "none":
        sub = 2 if style == "16" else 1
        for b, ch in enumerate(chords):
            tones = [t + 12 for t in ch] + [ch[0] + 24]
            for k in range(bar_steps * sub):
                if style == "8slow" and k % 2:
                    continue
                pos = int((b * bar_steps + k / sub) * step)
                note(tones[k % len(tones)], pos, int(step / sub * 0.8), 0.010 if sub == 2 else 0.013, "square")
    # drums
    pat = DRUMS[spec["drums"]]
    rnd = _random.Random(7)
    for k in range(steps):
        d = pat[k % len(pat)]
        start = k * step
        if d == "k":
            n = min(total - start, int(sr * (0.16 if dark else 0.12)))
            ph = 0.0
            kv = 0.07 if dark else 0.09
            for i in range(n):
                t = i / n
                ph += ((80 if dark else 110) * (40 / 110) ** t) / sr
                mix[start + i] += math.sin(2 * math.pi * ph) * kv * (1 - t) ** 2
        elif d == "s":
            n = min(total - start, int(sr * 0.09))
            y = 0.0
            for i in range(n):
                y += 0.5 * (rnd.uniform(-1, 1) - y)
                mix[start + i] += y * 0.06 * (1 - i / n) ** 2
        if (d == "k" and spec["drums"] not in ("soft", "heart", "heartfast")) or d == "h":
            n = min(total - start - step // 2, int(sr * 0.015)) if d == "k" else min(total - start, int(sr * 0.015))
            off = start + (step // 2 if d == "k" else 0)
            for i in range(max(0, n)):
                mix[off + i] += rnd.uniform(-1, 1) * (0.007 if dark else 0.010) * (1 - i / n)
    if lofi:
        # vinyl: faint warm hiss plus sparse little pops
        y = 0.0
        for i in range(total):
            y += 0.08 * (rnd.uniform(-1, 1) - y)
            mix[i] += y * 0.010
        for _ in range(int(total / sr * 9)):
            p = rnd.randrange(total - 40)
            amp = rnd.uniform(0.01, 0.035)
            for j in range(30):
                mix[p + j] += amp * (1 - j / 30) * (1 if j % 2 else -1)
    peak = max(1e-9, max(abs(v) for v in mix))
    k = min(1.0, 0.85 / peak)
    return [int(max(-32767, min(32767, v * k * 32767))) for v in mix]


# ---------------------------------------------------------------------------
# Desk ambience (6 s loops, faded at the seam)
# ---------------------------------------------------------------------------
AMBIENCE = {
    "cleanroom": {"air": (0.07, 0.05), "hums": [(120, 0.014), (240, 0.004)], "extra": "whoosh"},
    "bench": {"air": (0.035, 0.10), "hums": [(60, 0.030), (120, 0.010), (180, 0.006)], "extra": "relay"},
    "lab": {"air": (0.06, 0.25), "hums": [(98, 0.012), (101, 0.012), (196, 0.004)], "extra": "beeps"},
    "control": {"air": (0.03, 0.10), "hums": [(60, 0.012)], "extra": "storm"},
    "alarm": {"air": (0.0, 0.1), "hums": [], "extra": "siren"},
}


def _render_ambience(spec, sr, seconds=6.0):
    n = int(sr * seconds)
    out = [0.0] * n
    vol, lp = spec["air"]
    if vol:
        _add(out, _noise(n, lp, 99), 0, vol * 4)
    for f, v in spec["hums"]:
        w = 2 * math.pi * f / sr
        for i in range(n):
            out[i] += v * math.sin(w * i)
    rnd = _random.Random(5)
    extra = spec.get("extra")
    if extra == "whoosh":
        _add(out, _whoosh(sr, 1600, 0.005, 0.05, 3), int(sr * 2.0), 0.05)
    elif extra == "relay":
        for t in (1.3, 4.1, 5.2):
            _add(out, _tick(sr, 2600, 8), int(sr * t), 0.09)
    elif extra == "beeps":
        for t, f in ((1.0, 1320), (3.0, 1320), (4.6, 1760)):
            _add(out, _env(_sweep(sr, f, f, 60, "square", 0.3), 0.002, 0.5, sr), int(sr * t), 0.025)
    elif extra == "storm":
        y = 0.0
        for i in range(n):                                  # rain hiss
            y += 0.6 * (rnd.uniform(-1, 1) - y)
            out[i] += y * 0.03
        for _ in range(int(seconds * 55)):                  # droplets on the window
            _add(out, _tick(sr, rnd.uniform(2500, 4200), 5), rnd.randrange(n), rnd.uniform(0.012, 0.035))
        rum = _noise(int(sr * 2.2), 0.008, 77)              # distant thunder
        _add(out, [v * math.sin(math.pi * i / len(rum)) ** 0.5 for i, v in enumerate(rum)], int(sr * 2.6), 2.2)
        for t, f in ((0.6, 880), (0.75, 1175)):
            _add(out, _env(_sweep(sr, f, f, 60, "square", 0.3), 0.002, 0.5, sr), int(sr * t), 0.01)
    elif extra == "siren":
        for i in range(n):
            t = i / sr
            f = 660 if int(t * 2) % 2 == 0 else 880
            out[i] += 0.07 * (0.5 + 0.5 * math.sin(2 * math.pi * 2 * t)) * math.sin(2 * math.pi * f * t)
    fade = int(sr * 0.04)
    for i in range(fade):
        out[i] *= i / fade
        out[n - 1 - i] *= i / fade
    return [int(max(-32767, min(32767, v * 32767))) for v in out]


def render_track(spec):
    sr, ch = _sr()
    return _to_sound(_render_theme(spec, sr), ch) if sr else None


def render_ambience(spec):
    sr, ch = _sr()
    return _to_sound(_render_ambience(spec, sr), ch) if sr else None


class Music:
    """Looping music (or ambience). Loops are rendered in a background thread when possible,
    so the game never freezes while a new theme is being synthesized."""
    VOLUME = 0.42

    def __init__(self, tracks=None, renderer=None, volume=None):
        self.tracks = tracks if tracks is not None else TRACKS
        self.raw = _render_ambience if renderer is render_ambience else _render_theme
        self.prefix = "amb_" if renderer is render_ambience else "music_"
        if volume is not None:
            self.VOLUME = volume
        self.cache = {}
        self.samples = {}
        self.pending = set()
        self.current = None
        self.sound = None
        self.enabled = True
        self.duck = False
        self.lock = _threading.Lock() if _THREADS else None
        if _THREADS:
            t = _threading.Thread(target=self._prewarm, daemon=True)
            t.start()

    def _prewarm(self):
        sr, _ch = _sr()
        if not sr:
            return
        for name in list(self.tracks):
            self._render_raw(name, sr)

    def _render_raw(self, name, sr):
        with self.lock:
            if name in self.samples or name in self.pending:
                return
            self.pending.add(name)
        try:
            data = self.raw(self.tracks[name], sr)
        except Exception:
            data = None
        with self.lock:
            self.samples[name] = data
            self.pending.discard(name)

    def _sound_for(self, name):
        if name in self.cache:
            return self.cache[name]
        sr, ch = _sr()
        if not sr:
            self.cache[name] = None
            return None
        if BAKED:
            snd = _baked(self.prefix + name)
            if snd is not None:
                self.cache[name] = snd
                return snd
        if _THREADS:
            with self.lock:
                ready = name in self.samples
                busy = name in self.pending
            if not ready:
                if not busy:
                    _threading.Thread(target=self._render_raw, args=(name, sr), daemon=True).start()
                return "WAIT"
            data = self.samples[name]
        else:
            try:
                data = self.raw(self.tracks[name], sr)
            except Exception:
                data = None
        try:
            self.cache[name] = _to_sound(data, ch) if data else None
        except Exception:
            self.cache[name] = None
        return self.cache[name]

    def play(self, name):
        if not self.enabled:
            name = None
        if name == self.current and self.sound is not None:
            self._apply_volume()
            return
        if name != self.current and self.sound is not None:
            try:
                self.sound.fadeout(400)
            except Exception:
                pass
            self.sound = None
        self.current = name
        if name is None:
            return
        snd = self._sound_for(name)
        if snd == "WAIT" or snd is None:
            return          # try again next frame
        self.sound = snd
        try:
            self._apply_volume()
            self.sound.play(loops=-1, fade_ms=600)
        except Exception:
            pass

    def _apply_volume(self):
        if self.sound is not None:
            try:
                self.sound.set_volume(self.VOLUME * (0.35 if self.duck else 1.0))
            except Exception:
                pass
