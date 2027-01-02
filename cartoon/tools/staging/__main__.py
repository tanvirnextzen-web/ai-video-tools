"""python -m staging (from cartoon/tools, or with cartoon/tools on sys.path)

    python -m staging sets                               # the set library and each set's marks
    python -m staging build ep.staging.json -o ep.scene.json   # the base scene (set, cast, camera)
    python -m staging shots ep.staging.json              # the planned shots, without writing anything
    python -m staging episode ep.episode.json -o ep.scene.json # the whole scene: staging + lines + props + beats
    python -m staging story ep.story.json                # a short story -> episodes/<id>/ staging, episode, scene
    python -m staging daily ep.story.json [--canvas both] [--fast]   # + check, staging QA, video, video QA
    python -m staging para                               # the 3D para: spots, views, marks
    python -m staging para look para:uthan/front --light night   # a quick JPG of a para set (renders it if needed)
"""
import argparse
import os
import json
import sys
import warnings
from pathlib import Path

from . import build, list_sets, load_set


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m staging")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sets")
    b = sub.add_parser("build")
    b.add_argument("staging")
    b.add_argument("-o", "--out", required=True)
    s = sub.add_parser("shots")
    s.add_argument("staging")
    e = sub.add_parser("episode")
    e.add_argument("episode")
    e.add_argument("-o", "--out", required=True)
    st_ = sub.add_parser("story")
    st_.add_argument("story")
    st_.add_argument("--out", help="folder (default episodes/<id>/)")
    dy = sub.add_parser("daily")
    dy.add_argument("story")
    dy.add_argument("--canvas", choices=["9:16", "16:9", "both"])
    dy.add_argument("--fast", action="store_true", help="skip the per-frame staging QA")
    dy.add_argument("--workers", type=int)
    dy.add_argument("--twos", action="store_true", default=None,
                    help="draw every other frame, each shown twice (about half the render time)")
    dy.add_argument("--live", choices=["rich", "lite", "off"],
                    help="how much of the para moves (grass, water, birds...): lite or off on a slow machine")
    pa = sub.add_parser("para")
    pa.add_argument("what", nargs="?", choices=["spots", "look"], default="spots")
    pa.add_argument("spec", nargs="?", help="para:<spot>[/view], or a set file")
    pa.add_argument("--light", default="day", choices=["day", "evening", "grey", "night"])
    pa.add_argument("-o", "--out")
    a = ap.parse_args(argv)
    if a.cmd == "story":
        from .episode import build_episode
        from .story import write_story
        ep = write_story(a.story, a.out)
        scene_p = ep.with_name(ep.name.replace(".episode.json", ".scene.json"))
        scene, info = build_episode(ep, scene_p)
        for w in info["warnings"]:
            print("warn", w, file=sys.stderr)
        for s_ in info["shots"]:
            print(f"{s_['at']:6.2f}-{s_['to']:6.2f}  {s_['type']:7} {','.join(s_['on'])}")
        print(f"wrote {scene_p}: {scene['duration']} s, {len(info['shots'])} shots")
        return 0
    if a.cmd == "daily":
        from .daily import daily
        if a.live:
            os.environ["STAGING_LIVE"] = a.live
        return 0 if daily(a.story, a.canvas, a.fast, a.workers, twos=a.twos)["ok"] else 1
    if a.cmd == "para":
        from . import para
        if a.what == "look":
            if not a.spec:
                ap.error("para look needs a spec, e.g. para:uthan/front")
            path = para.resolve(a.spec) if para.is_para(a.spec) else Path(a.spec)
            print("wrote", para.look(path, a.light, a.out))
            return 0
        for n, s_ in para.spots().items():
            print(f"{n:13} views: {', '.join(s_['views'])}, auto\n{'':13} marks: {', '.join(s_['marks'])}")
        return 0
    if a.cmd == "episode":
        from .episode import build_episode
        scene, info = build_episode(a.episode, a.out)
        for w in info["warnings"]:
            print("warn", w, file=sys.stderr)
        print(f"wrote {a.out}: {scene['duration']} s, {len(info['shots'])} shots, "
              f"{sum(1 for x in scene['script'] if x['action'] == 'say')} lines, {len(scene['tracks'])} tracks")
        return 0
    if a.cmd == "sets":
        for n in list_sets():
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                st = load_set(n)
            print(f"{n:18} {st.d.get('status', 'ready'):6} {st.world[0]}x{st.world[1]}  marks: {', '.join(st.marks)}")
        return 0
    staging = json.loads(Path(a.staging).read_text(encoding="utf-8"))
    out = a.out if a.cmd == "build" else a.staging
    scene, info = build(staging, out)
    for s_ in info["shots"]:
        print(f"{s_['at']:6.2f}-{s_['to']:6.2f}  {s_['type']:9} {','.join(s_['on']):24} "
              f"a={s_['a']} b={s_['b']} blur={s_['blur']}")
    for w in info["warnings"]:
        print("warn", w, file=sys.stderr)
    if a.cmd == "build":
        Path(a.out).write_text(json.dumps(scene, ensure_ascii=False), encoding="utf-8")
        print("wrote", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
