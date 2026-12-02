"""Pre-render every synthesized sound to assets/audio/*.ogg for the web build.

The browser version runs Python in WebAssembly, where synthesizing music on the fly is slow
enough to stall the game and make the audio crackle. This script runs the same synth code
ahead of time and saves the results, so the web build only has to play files.

Usage (needs ffmpeg with libvorbis on PATH; pygame is NOT needed):
    python tools/bake_audio.py
"""
import os
import subprocess
import sys
import tempfile
import types
import wave

SR = 44100
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "audio")


# --- a tiny stand-in for pygame.mixer that just hands back the sample buffer -------------
class _FakeSound:
    def __init__(self, buffer=None):
        self.buf = buffer


fake = types.ModuleType("pygame")
fake.mixer = types.SimpleNamespace(get_init=lambda: (SR, -16, 1), Sound=_FakeSound, init=lambda *a, **k: None)
sys.modules["pygame"] = fake
sys.path.insert(0, ROOT)

from src import audio  # noqa: E402


def write_ogg(name, snd):
    if snd is None or snd.buf is None:
        print("  skip", name)
        return
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        path = tmp.name
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(snd.buf.tobytes())
    dst = os.path.join(OUT, name + ".ogg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path, "-c:a", "libvorbis", "-q:a", "5", dst],
                   check=True)
    os.remove(path)
    print("  %-24s %6.1f KB" % (name, os.path.getsize(dst) / 1024))


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".ogg"):
            os.remove(os.path.join(OUT, f))
    sfx = audio.Sfx()
    for name, snd in sfx.sounds.items():
        write_ogg("sfx_" + name, snd)
    for cid, vs in sfx.voices.items():
        for k, snd in enumerate(vs):
            write_ogg("voice_%s_%d" % (cid, k), snd)
    for name in audio.TRACKS:
        write_ogg("music_" + name, audio.render_track(audio.TRACKS[name]))
    for name in audio.AMBIENCE:
        write_ogg("amb_" + name, audio.render_ambience(audio.AMBIENCE[name]))


if __name__ == "__main__":
    main()
