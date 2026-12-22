# InstaBox animeStudio pipeline (full potential)

One command from `~/workspace/video-tools/cartoon`:

```bash
python3 demo-arif-puchu/instabox-pipeline/instabox_render.py \
  demo-arif-puchu/<episode>/scene.json [more scenes...]
```

- Syncs engine `packages/` + configs + scene-dir JSON + hari kits (no node_modules; already installed on ikri-worker, Node 22, pnpm, ffmpeg).
- Cleans stale `/data/*.b64` + old `frames*` dirs before render.
- Parallel lanes: total workers = 4 vCPU split across scenes (1 scene = workers 4, 2 scenes = 2+2).
- VM lane in parallel: scene parse/QA, checker, mix, subtitle, contact sheet.
- Download chunked base64 (helper stdout cap) with md5 verify; `IB_DOWNLOAD_ONLY=1` re-downloads without re-render.

## Benchmark 2026-12-22 (parallel 2+2 workers)
- vector-cast-v3 test 120f 1280x720: InstaBox 153.7s vs VM 241.6s (workers 4) — faster even sharing CPU.
- tv-proof-15s 360f: InstaBox 233.4s (648ms/frame) while test rendered beside it.
- Sync 4.9MB tar chunk upload is the slow part (~5min); episode renders should sync once, render many scenes in one call.
- Disk: /data 8.7G/20G (45%), cleaned ~39MB stale b64.
