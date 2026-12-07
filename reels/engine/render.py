"""Out Late Reel renderer.

Usage:
  python3 reels/engine/render.py reels/configs/<name>.json            # full render -> reels/out/<name>.mp4
  python3 reels/engine/render.py reels/configs/<name>.json --preview  # 6 PNG stills -> reels/out/<name>-preview/

A config names a format page in reels/formats/ and carries everything the page draws.
The page must define: window.ready (Promise), draw(t) for t in seconds, and optionally
events() -> [{t: seconds, kind: 'tick'|'pop'|'whoosh'|'hit'}] for sound effects.
The config is injected as window.CFG before the page script runs.
"""
import json, pathlib, shutil, subprocess, sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from audio import make_track

ROOT = pathlib.Path(__file__).resolve().parents[1]          # reels/
FPS = 30


def main():
    cfg_path = pathlib.Path(sys.argv[1]).resolve()
    preview = "--preview" in sys.argv
    cfg = json.loads(cfg_path.read_text())
    name = cfg_path.stem
    dur, bpm = float(cfg["duration"]), int(cfg.get("bpm", 120))
    out = ROOT / "out"; out.mkdir(exist_ok=True)
    frames = out / (f"{name}-preview" if preview else f"{name}-frames")
    shutil.rmtree(frames, ignore_errors=True); frames.mkdir(parents=True)
    page = ROOT / "formats" / f"{cfg['format']}.html"

    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.add_init_script(f"window.CFG = {json.dumps(cfg)};")
        pg.goto(f"file://{page}")
        pg.evaluate("window.ready")
        times = cfg.get("preview_times", [0.1, 1.5, 3.5, 6.0, 9.0, dur - 0.5]) if preview else [i / FPS for i in range(int(FPS * dur))]
        for i, t in enumerate(times):
            pg.evaluate(f"draw({t})")
            if preview:
                pg.screenshot(path=str(frames / f"{i}-{t:.1f}s.png"))
            else:
                pg.screenshot(path=str(frames / f"f{i:04d}.jpg"), type="jpeg", quality=95)
        events = pg.evaluate("typeof events === 'function' ? events() : []")
        b.close()
    if preview:
        print("preview stills in", frames); return

    wav = out / f"{name}.wav"
    make_track(wav, dur, bpm, events, cfg.get("music", {}))
    mp4 = out / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames / "f%04d.jpg"), "-i", str(wav),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
    shutil.rmtree(frames, ignore_errors=True)
    print("wrote", mp4, "events", len(events))


if __name__ == "__main__":
    main()
