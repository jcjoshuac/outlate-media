"""Original synthesized club loop for Out Late Reels (no samples, no licensed music).

music options (all optional):
  key_roots:  bass roots in Hz, one per bar (loops)       default A minor: Am F C G
  chords:     list of [Hz, Hz, Hz] stabs, one per bar      default matches key_roots
  style:      "house" (4-on-floor, offbeat hats) | "halftime" (hip-hop feel)
  melody:     [[midi note, start beat, length in beats], ...] played on a synth bell
  melody_gain: bell loudness (default 0.3)
  drop_at:    seconds; filter-style build before, full kit after (0 = full from start)
"""
import numpy as np
from scipy.io import wavfile

SR = 44100
AM = [55.0, 43.65, 65.41, 49.0]
AM_CH = [[220, 261.63, 329.63], [174.61, 220, 261.63], [261.63, 329.63, 392], [196, 246.94, 293.66]]


def make_track(path, dur, bpm, events, music):
    n = int(SR * dur); mix = np.zeros(n); beat = 60 / bpm
    rng = np.random.default_rng(7)
    roots = music.get("key_roots", AM); chords = music.get("chords", AM_CH)
    style = music.get("style", "house"); drop = float(music.get("drop_at", 0))

    def add(sig, start, gain=1.0):
        s = int(start * SR)
        if s >= n or s < 0: return
        e = min(n, s + len(sig)); mix[s:e] += gain * sig[: e - s]

    def env(length, decay):
        tt = np.arange(int(length * SR)) / SR; return np.exp(-tt / decay)

    kt = np.arange(int(0.35 * SR)) / SR
    kick = np.sin(2 * np.pi * np.cumsum(45 + 85 * np.exp(-kt / 0.03)) / SR) * np.exp(-kt / 0.12)
    hat = np.diff(np.concatenate([[0], rng.standard_normal(int(0.06 * SR))])) * env(0.06, 0.012)
    clap = np.convolve(rng.standard_normal(int(0.18 * SR)) * env(0.18, 0.05), np.ones(6) / 6, mode="same")
    beats = int(dur / beat) + 1
    for k in range(beats):
        st = k * beat; full = st >= drop
        if style == "halftime":
            if k % 4 in (0,) or (k % 8 == 6): add(kick, st, 0.95)
            if k % 4 == 2: add(clap, st, 0.45)
            add(hat, st, 0.18); add(hat, st + beat / 2, 0.12)
        else:
            if full: add(kick, st, 0.9)
            add(hat, st + beat / 2, 0.22 if full else 0.12)
            if k % 2 == 1 and full: add(clap, st, 0.35)
            if not full and drop - st <= 2 * beat:  # snare roll into the drop
                for r in range(4): add(clap, st + r * beat / 4, 0.12 + 0.05 * r)
    for k in range(beats):
        bar = (k // 4) % len(roots); st = k * beat + beat / 2
        bt = np.arange(int(0.22 * SR)) / SR
        note = sum(np.sin(2 * np.pi * roots[bar] * h * bt) / h for h in (1, 2, 3)) * np.exp(-bt / 0.09)
        if st >= drop or style == "halftime": add(note, st, 0.32)
        if k % 2 == 1:
            ct = np.arange(int(0.25 * SR)) / SR
            ch = chords[bar % len(chords)]
            stab = sum(np.sin(2 * np.pi * f * ct) + 0.3 * np.sin(4 * np.pi * f * ct) for f in ch) * np.exp(-ct / 0.08)
            add(stab, st, 0.07)

    for midi, b0, ln in music.get("melody", []):
        f = 440 * 2 ** ((midi - 69) / 12); mt = np.arange(int((ln * beat + 0.5) * SR)) / SR
        bell = (np.sin(2 * np.pi * f * mt) * np.exp(-mt / 0.35) + 0.45 * np.sin(4 * np.pi * f * mt) * np.exp(-mt / 0.2)
                + 0.2 * np.sin(2 * np.pi * 5.4 * f * mt) * np.exp(-mt / 0.05))
        add(bell, b0 * beat, music.get("melody_gain", 0.3))

    # sound effects synced to on-screen moments
    tk = np.arange(int(0.025 * SR)) / SR; tick = np.sin(2 * np.pi * 1800 * tk) * np.exp(-tk / 0.004)
    pt = np.arange(int(0.12 * SR)) / SR; pop = np.sin(2 * np.pi * (600 + 900 * np.exp(-pt / 0.02)) * pt) * np.exp(-pt / 0.03)
    wl = 0.35; wt = np.arange(int(wl * SR)) / SR
    whoosh = np.convolve(rng.standard_normal(len(wt)), np.ones(20) / 20, mode="same") * np.sin(np.pi * wt / wl) ** 2
    hit = kick * 1.0 + np.pad(clap, (0, len(kick) - len(clap))) * 0.5 if len(kick) > len(clap) else kick
    fx = {"tick": (tick, 0.16), "pop": (pop, 0.22), "whoosh": (whoosh, 0.35), "hit": (hit, 0.5)}
    for ev in events:
        sig, g = fx.get(ev.get("kind", "tick"), fx["tick"]); add(sig, ev["t"], g)

    fade = int(0.08 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
    mix = np.tanh(1.4 * mix); mix = mix / np.max(np.abs(mix)) * 0.89
    wavfile.write(path, SR, (mix * 32767).astype(np.int16))
