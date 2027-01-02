"""One command from a story to a checked video, on the CPU.

    python -m staging daily ep.story.json [--canvas 9:16|16:9|both] [--fast] [--workers n] [--twos]

Steps (it stops at the first failure; nothing is posted anywhere):
  1. story -> episodes/<id>/<id>.staging.json + .episode.json (story.py)
  2. episode -> <id>.scene.json (the set, cast, camera, beats; a 3D para camera is rendered on first use)
  3. toon check: 0 errors
  4. staging QA, every frame: nobody cut by the frame edge, no one over another (skipped with --fast)
  5. the video, muted (audio stays off until Tanvir says): <id>-<canvas>.mp4
     --twos (or "twos": true in the story) draws every other frame and shows each twice, as TV cut-out
     cartoons do: about half the render time; the video keeps its 24 fps and length
  6. video QA: size, fps, length, black/blown frames, pops, dwell; contact sheet <id>-<canvas>-qa.jpg
Writes episodes/<id>/report.json with every step's result and the render time.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from .sets import CARTOON
from .story import write_story

CLI = CARTOON / "packages/cli/src/bin.ts"
QA = CARTOON / "tools/qa"
SIZES = {"9:16": (720, 1280), "16:9": (1280, 720)}
NPX = "npx.cmd" if os.name == "nt" else "npx"


def _run(cmd, cwd, log):
    t = time.time()
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONUTF8="1"))
    out = (r.stdout + r.stderr).strip()
    log.write(f"$ {' '.join(map(str, cmd))}\n{out}\n\n")
    return r.returncode, out, round(time.time() - t, 1)


def daily(story, canvas=None, fast=False, workers=None, say=print, twos=None):
    from .episode import build_episode
    story = Path(story).resolve()
    s = json.loads(story.read_text(encoding="utf-8"))
    canvases = ["9:16", "16:9"] if canvas == "both" else [canvas or s.get("canvas", "9:16")]
    twos = bool(s.get("twos", False) if twos is None else twos)
    report = {"story": str(story), "id": s["id"], "videos": [], "ok": False}
    ep_dir = None
    for cv in canvases:
        tag = cv.replace(":", "x")
        sub = dict(s, canvas=cv)
        tmp = story.with_name(f".{story.stem}.{tag}.json")
        tmp.write_text(json.dumps(sub, ensure_ascii=False), encoding="utf-8")

        def prepare(attempt):
            """Writes this canvas's staging and episode (another group of marks on a retry); the episode path."""
            ep = write_story(tmp, attempt=attempt)
            if len(canvases) > 1:               # one staging per canvas (its own shots)
                for kind in ("staging", "episode"):
                    src = ep.parent / f"{sid}.{kind}.json"
                    d = json.loads(src.read_text(encoding="utf-8"))
                    if kind == "episode":
                        d["staging"] = f"{sid}-{tag}.staging.json"
                    (ep.parent / f"{sid}-{tag}.{kind}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
                    src.unlink()
                ep = ep.parent / f"{sid}-{tag}.episode.json"
            return ep

        sid = s["id"]
        try:
            ep = prepare(0)
        except Exception as e:
            tmp.unlink(missing_ok=True)
            report["videos"].append({"canvas": cv, "steps": {"story": {"ok": False, "error": str(e)}}})
            say(f"[{cv}] story: {e}")
            return _end(report, (CARTOON / "episodes" / sid), say)
        ep_dir = ep.parent
        name = ep.name[: -len(".episode.json")]
        scene_p = ep_dir / f"{name}.scene.json"
        mp4 = ep_dir / f"{name}-{tag}.mp4" if len(canvases) == 1 else ep_dir / f"{name}.mp4"
        sheet = mp4.with_name(mp4.stem + "-qa.jpg")
        v = {"canvas": cv, "steps": {}}
        report["videos"].append(v)
        log = open(ep_dir / f"{name}.log", "w", encoding="utf-8")
        try:
            t = time.time()
            for attempt in range(4):
                try:
                    if attempt:
                        prepare(attempt)
                    scene, info = build_episode(ep, scene_p)
                    break
                except KeyError as e:          # the place's camera could not hold this group: try another
                    if "has no mark" in str(e) and attempt < 3:
                        say(f"[{cv}] scene: no camera holds those marks ({e.args[0][:80]}...), trying other marks")
                        continue
                    v["steps"]["scene"] = {"ok": False, "error": f"KeyError: {e}"}
                    say(f"[{cv}] scene: {e}" + (" (4 groups of marks tried: give the cast fewer people or fixed marks)" if "has no mark" in str(e) else ""))
                    return _end(report, ep_dir, say)
                except Exception as e:
                    v["steps"]["scene"] = {"ok": False, "error": f"{type(e).__name__}: {e}"}
                    say(f"[{cv}] scene: {type(e).__name__}: {e}")
                    return _end(report, ep_dir, say)
            v["steps"]["scene"] = {"ok": True, "s": round(time.time() - t, 1), "duration": scene["duration"],
                                   "shots": [[x["at"], x["type"], x["on"], x.get("why", "")] for x in info["shots"]],
                                   "warnings": info["warnings"], "mood": scene.get("lighting", {}).get("mood")}
            say(f"[{cv}] scene: {scene['duration']} s, {len(info['shots'])} shots ({', '.join(x['type'] for x in info['shots'])})")
            for x in info["shots"]:
                say(f"[{cv}]   {x['at']:6.2f} s  {x['type']:<8} {'+'.join(x['on']):<18} {x.get('why', '')}")
            if info.get("live"):
                say(f"[{cv}] live ({info['live'].get('level')}): {', '.join(f'{k} {v}' for k, v in info['live'].items() if k != 'level')}")
            for w in info["warnings"]:
                say(f"[{cv}]   warn {w}")

            code, out, sec = _run([NPX, "tsx", str(CLI), "check", scene_p.name], ep_dir, log)
            v["steps"]["check"] = {"ok": code == 0, "s": sec, "out": out.splitlines()[-1:] if out else []}
            say(f"[{cv}] toon check: {out.splitlines()[-1] if out else code}")
            if code:
                return _end(report, ep_dir, say)

            if not fast:
                work = CARTOON.parent / ".scratch" / "daily" / name
                code, out, sec = _run([sys.executable, str(QA / "staging_qa.py"), str(scene_p), "--work", str(work)], ep_dir, log)
                v["steps"]["staging_qa"] = {"ok": code == 0, "s": sec, "out": out.splitlines()[-6:]}
                say(f"[{cv}] staging QA ({sec} s): {'PASS' if code == 0 else 'FAIL'}")
                if code:
                    for ln in out.splitlines()[-6:]:
                        say(f"[{cv}]   {ln}")
                    return _end(report, ep_dir, say)

            cmd = [NPX, "tsx", str(CLI), "video", scene_p.name, "-o", mp4.name, "--mute"]
            if workers:
                cmd += ["--workers", str(workers)]
            if twos:
                cmd += ["--hold", "2"]
            whips = [str(x["at"]) for x in info["shots"] if x.get("whip")]
            if whips:
                cmd += ["--smear", ",".join(whips)]
            code, out, sec = _run(cmd, ep_dir, log)
            frames = round(scene["duration"] * scene.get("fps", 24))
            v["steps"]["video"] = {"ok": code == 0 and mp4.exists(), "s": sec, "twos": twos,
                                  "ms_per_frame": round(1000 * sec / max(frames, 1))}
            say(f"[{cv}] video: {mp4.name}, {frames} frames in {sec} s ({v['steps']['video']['ms_per_frame']} ms/frame)")
            if not v["steps"]["video"]["ok"]:
                say(out[-1500:])
                return _end(report, ep_dir, say)

            w, h = SIZES[cv]
            cuts = [x["at"] for x in info["shots"][1:]]
            # the closing iris / fade: its dark last frames are the sign-off, not a fault
            fade = max((scene["duration"] - x["at"] for x in scene.get("script", [])
                        if x.get("action") == "transition" and x.get("mode", "out") == "out"
                        and x["at"] + x.get("duration", 0.5) >= scene["duration"] - 0.25), default=0.0)
            code, out, sec = _run([sys.executable, str(QA / "video_qa.py"), str(mp4), "--size", f"{w}x{h}",
                                   "--fps", str(scene.get("fps", 24)), "--duration", str(scene["duration"]),
                                   "--cuts", *map(str, cuts), "--end-fade", f"{fade:.3f}", "--sheet", str(sheet)], ep_dir, log)
            v["steps"]["video_qa"] = {"ok": code == 0, "s": sec, "out": out.splitlines()[-8:]}
            say(f"[{cv}] video QA: {'PASS' if code == 0 else 'FAIL'}; sheet {sheet.name}")
            if code:
                for ln in out.splitlines()[-8:]:
                    say(f"[{cv}]   {ln}")
                return _end(report, ep_dir, say)
            v["mp4"], v["sheet"] = str(mp4), str(sheet)
        finally:
            log.close()
            tmp.unlink(missing_ok=True)
    report["ok"] = True
    return _end(report, ep_dir, say)


def _end(report, ep_dir, say):
    ep_dir.mkdir(parents=True, exist_ok=True)
    (ep_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    say(("DONE " if report["ok"] else "STOPPED ") + str(ep_dir / "report.json"))
    return report
