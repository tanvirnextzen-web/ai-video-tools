#!/usr/bin/env python3
"""One-command InstaBox animeStudio pipeline.

Sync engine (no node_modules) + named demo dirs, clean stale frame/b64
artifacts, render scenes in parallel lanes (total workers = 4 vCPU),
download outputs with md5 verification.

Usage:
  python3 instabox_render.py demo-arif-puchu/vector-cast-v3/test.scene.json \
      demo-arif-puchu/tv-proof-15s-newcode/scene.json
Paths are relative to ~/workspace/video-tools/cartoon. Outputs land beside scenes
as <name>-ib.mp4. VM does QA/mix while InstaBox renders.
"""
import base64, hashlib, io, json, os, subprocess, sys, tarfile, time

MID = "m_agrg5zlhshwe7gyhiagztvb7oq"
HELPER = os.path.expanduser("~/workspace/custom-connectors/custom.instabox/bin/instabox.py")
ROOT = os.path.expanduser("~/workspace/video-tools/cartoon")
REMOTE = "/data/animeStudio"

def ib(cmd):
    r = subprocess.run(["python3", HELPER, "exec", MID, cmd],
                       capture_output=True, text=True, timeout=180)
    d = json.loads(r.stdout)
    if d.get("exitCode") not in (0, None):
        raise RuntimeError(f"remote fail: {cmd[:120]}\n{d.get('stdout','')[-500:]}\n{d.get('stderr','')[-500:]}")
    return d.get("stdout", "")

def sync(scene_dirs):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for p in ["packages", "package.json", "pnpm-lock.yaml", "pnpm-workspace.yaml",
                  "tsconfig.json", "tsconfig.base.json"]:
            t.add(os.path.join(ROOT, p), arcname=p,
                  filter=lambda ti: None if "node_modules" in ti.name else ti)
        for d in scene_dirs:
            for f in os.listdir(os.path.join(ROOT, d)):
                if f.endswith(".json"):
                    t.add(os.path.join(ROOT, d, f), arcname=f"{d}/{f}")
        # character refs one level up (e.g. ../hari/*.toon.json)
        hari = os.path.join(ROOT, "demo-arif-puchu/hari")
        for f in os.listdir(hari):
            if f.endswith(".toon.json"):
                t.add(os.path.join(hari, f), arcname=f"demo-arif-puchu/hari/{f}")
    data = base64.b64encode(buf.getvalue()).decode()
    print(f"sync tar {len(buf.getvalue())//1024}KB b64 {len(data)//1024}KB", flush=True)
    ib("rm -f /data/sync.tgz.b64")
    for i in range(0, len(data), 60000):
        ib(f"printf %s '{data[i:i+60000]}' >> /data/sync.tgz.b64")
    ib(f"mkdir -p {REMOTE} && base64 -d /data/sync.tgz.b64 | tar xz -C {REMOTE} && rm /data/sync.tgz.b64 && echo SYNC_OK")

def main():
    scenes = sys.argv[1:]
    assert scenes, __doc__
    t0 = time.time()
    print(ib("df -h /data | tail -1; du -sh /data/*.b64 /data/tmp 2>/dev/null; "
             "rm -f /data/*.b64; find /data/animeStudio/demo-arif-puchu -maxdepth 3 -type d -name 'frames*' -exec rm -rf {} + 2>/dev/null; "
             "df -h /data | tail -1; echo CLEAN_OK"))
    if not os.environ.get("IB_DOWNLOAD_ONLY"): sync(sorted({os.path.dirname(s) for s in scenes}))
    print(ib(f"cd {REMOTE} && (test -d node_modules && echo NODE_MODULES_PRESENT || "
             "DO_NOT_TRACK=1 pnpm install --ignore-scripts --frozen-lockfile 2>&1 | tail -3)"))
    workers = max(1, 4 // len(scenes))
    jobs = []
    for s in scenes:
        name = os.path.basename(os.path.dirname(s)) + "-" + os.path.splitext(os.path.basename(s))[0]
        out = f"{os.path.dirname(s)}/{name}-ib.mp4"
        jobs.append((s, out, name))
        if os.environ.get("IB_DOWNLOAD_ONLY"): continue
        ib(f"cd {REMOTE} && rm -f {out} /data/{name}.log && nohup bash -c "
           f"'date +%s > /data/{name}.start; DO_NOT_TRACK=1 npx tsx packages/cli/src/bin.ts video {s} "
           f"-o {out} --workers {workers} --mute > /data/{name}.log 2>&1; echo $? > /data/{name}.exit; "
           f"date +%s > /data/{name}.end' >/dev/null 2>&1 & echo started {name} workers={workers}")
    # VM QA lane while rendering: verify local scenes parse + checker exists
    for s, _, _ in jobs:
        json.load(open(os.path.join(ROOT, s)))
    print("VM QA: scenes parse OK; checker:", os.path.exists(
        os.path.expanduser("~/workspace/ikri-video-tools/cartoon/tv_checker.py")), flush=True)
    results = {}
    while len(results) < len(jobs):
        time.sleep(10)
        for s, out, name in jobs:
            if name in results: continue
            st = ib(f"cat /data/{name}.exit 2>/dev/null; tail -2 /data/{name}.log 2>/dev/null").strip()
            print(f"[{int(time.time()-t0)}s] {name}: {st[-160:]}", flush=True)
            if st and st.splitlines()[0].strip().isdigit():
                results[name] = int(st.splitlines()[0])
    for s, out, name in jobs:
        meta = ib(f"cd {REMOTE} && md5sum {out} && stat -c%s {out} && "
                   f"echo $(( $(cat /data/{name}.end) - $(cat /data/{name}.start) ))").split()
        md5, size, secs = meta[0], int(meta[2]), int(meta[3])
        data = b""
        for i in range(0, size, 8000):
            data += base64.b64decode(ib(
                f"dd if={REMOTE}/{out} bs=1 skip={i} count=8000 2>/dev/null | base64 -w0").strip())
        local = os.path.join(ROOT, out)
        open(local, "wb").write(data)
        ok = hashlib.md5(data).hexdigest() == md5
        print(f"RESULT {name}: render {secs}s size {size} md5_match={ok} -> {local}", flush=True)
        assert ok and results[name] == 0
    print(f"TOTAL wall {time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
