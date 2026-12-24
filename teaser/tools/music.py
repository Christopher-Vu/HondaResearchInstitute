"""Lay background music under the finished film, cut to the film's own moments and ducked under the voice.

Usage: python3 tools/music.py <score> <film.mp4> <out.mp4>     score: two-part | pulse
Tracks (Mixkit Stock Music Free License) live in ~/sfx-library/music. Each piece names one musical moment in the track
and the film moment it must land on, so a new narration moves the music with it.
"""
import json
import os
import subprocess
import sys

import numpy as np

SR = 48000
LIBRARY = os.path.expanduser(os.environ.get("MUSIC_LIBRARY", "~/sfx-library/music"))
SPEECH_GAP_LU = 17.0  # how far the music sits under the finished film before ducking
DUCK_DB = 5.0

PULSE, PIANO = "552-masking-the-masters.mp3", "566-daniel-and-me.mp3"
PULSE_DROP, PULSE_LIFT, PIANO_LIFT = 38.78, 68.48, 58.53  # section changes, seconds into each track


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def lufs(path):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(log.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])


def smooth(x, attack, release, rate):
    up, down, y, out = np.exp(-1 / (attack * rate)), np.exp(-1 / (release * rate)), 0.0, np.empty_like(x)
    for i, v in enumerate(x):
        k = up if v > y else down
        y = k * y + (1 - k) * v
        out[i] = y
    return out


def even_out(clip, strength=0.5, step=SR // 10):
    """Bring quiet passages closer to the loud ones, slowly, so the sparse piano opening is still heard."""
    blocks = np.sqrt((clip[: len(clip) // step * step].reshape(-1, step, 2) ** 2).mean((1, 2))) + 1e-6
    level = np.convolve(np.pad(blocks, 20, mode="edge"), np.ones(41) / 41, "valid")
    gain = np.clip((np.median(level) / level) ** strength, 0.5, 2.5)
    return clip * np.interp(np.arange(len(clip)), np.arange(len(gain)) * step, gain)[:, None]


def place(bed, track, start, begin, end, fade_in, fade_out):
    """Track second 0 plays at film second `start`; only film seconds begin..end are heard."""
    music = even_out(decode(f"{LIBRARY}/{track}"))
    a, b = int(max(begin, start) * SR), int(end * SR)
    clip = music[a - int(start * SR) :][: b - a]
    t = np.arange(len(clip)) / SR
    env = np.minimum(1, t / fade_in) * np.minimum(1, (len(clip) / SR - t) / fade_out)
    bed[a : a + len(clip)] += clip * (np.sin(env * np.pi / 2) ** 2)[:, None]


def main(score, film, out):
    m = json.loads(subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "tools/anchors.ts"], capture_output=True, text=True, check=True).stdout)
    base = decode(film)
    bed = np.zeros_like(base)
    if score == "two-part":
        place(bed, PULSE, m["edge"] - PULSE_DROP, 0, m["edge"] + 0.5, 0.4, 0.5)
        place(bed, PIANO, m["reveal"] - PIANO_LIFT, m["edge"], m["total"], 1.5, 4.0)
    else:
        place(bed, PULSE, m["reveal"] - PULSE_LIFT, 0, m["total"], 1.0, 4.0)

    voice = np.zeros(len(base))
    for line in m["voice"]:
        clip, i = decode(f"public/voice/{line['id']}.mp3").mean(1), int(line["at"] * SR)
        voice[i : i + len(clip)] += clip[: len(voice) - i]
    hop = SR // 100
    rms = np.sqrt((voice[: len(voice) // hop * hop].reshape(-1, hop) ** 2).mean(1))
    speaking = smooth((rms > 0.012).astype(float), 0.08, 0.5, 100)
    duck = np.interp(np.arange(len(bed)), np.arange(len(speaking)) * hop, 10 ** (-DUCK_DB * speaking / 20))

    raw = out + ".bed.wav"
    write(raw, bed)
    bed *= 10 ** ((lufs(film) - SPEECH_GAP_LU + DUCK_DB - lufs(raw)) / 20)
    write(raw, bed * duck[:, None])
    mixed = out + ".mix.wav"
    write(mixed, base + bed * duck[:, None])
    trim = -16.0 - lufs(mixed)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", film, "-i", mixed, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={trim:.2f}dB,alimiter=limit=0.82:level=false", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    os.remove(mixed)
    print(f"{score}: film {lufs(film):.1f}, music under it {lufs(raw):.1f}, final {lufs(out):.1f} LUFS")


def write(path, x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", path], input=x.astype(np.float32).tobytes(), check=True)


main(*sys.argv[1:4])
