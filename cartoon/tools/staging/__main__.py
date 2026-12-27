"""python -m staging (from cartoon/tools, or with cartoon/tools on sys.path)

    python -m staging sets                               # the set library and each set's marks
    python -m staging build ep.staging.json -o ep.scene.json   # the base scene (set, cast, camera)
    python -m staging shots ep.staging.json              # the planned shots, without writing anything
    python -m staging episode ep.episode.json -o ep.scene.json # the whole scene: staging + lines + props + beats
"""
import argparse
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
    a = ap.parse_args(argv)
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
