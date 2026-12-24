// Samples scene tracks frame by frame with the engine's own interpolation (spline, easings,
// cubic-bezier, springs), so Python scripts can drive switch parts from the angles really drawn.
//   npx tsx tools/layers/sample_tracks.ts <scene.json> <track> [<track> ...]
// Prints JSON: { "<track>": [value at frame 0, 1, ...] } over the scene's duration at its fps.
import { readFileSync } from "node:fs";
import { normalizeTrack, sampleTrack } from "../../packages/core/src/keyframes";

const [file, ...names] = process.argv.slice(2);
if (!file || names.length === 0) {
  console.error("usage: sample_tracks.ts <scene.json> <track> [<track> ...]");
  process.exit(2);
}
const scene = JSON.parse(readFileSync(file, "utf8"));
const fps: number = scene.fps ?? 24;
const frames = Math.round((scene.duration ?? 0) * fps);
const out: Record<string, unknown[]> = {};
for (const name of names) {
  const keys = scene.tracks?.[name];
  if (!keys) {
    console.error(`no track ${name}`);
    process.exit(1);
  }
  const track = normalizeTrack(keys);
  out[name] = Array.from({ length: frames + 1 }, (_, i) => sampleTrack(track, i / fps));
}
console.log(JSON.stringify(out));
