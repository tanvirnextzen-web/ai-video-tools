/**
 * Shimulpara plates: the 3D para rendered (CPU: software WebGL in headless Chrome) into staging sets.
 *
 *   tsx apps/para/src/cli.ts plates [--spot cha-dokan] [--view front] [--lights day,night] [--res 1] [--force]
 *   tsx apps/para/src/cli.ts auto --spot uthan --seed 17 [--need center,left] [--span px] [--also haystack]  # a fresh camera around a spot
 *                                                           # (every scene new) that holds the marks it needs
 *   tsx apps/para/src/cli.ts view --spot uthan --from 2,-40 --look 0,-56 [--eye 1.3 --fov 38 --horizon 0.42]
 *   tsx apps/para/src/cli.ts list                               # spots, their views and marks
 *
 * Writes assets-library/para/plates/<key>/<light>-<pass>.png (not in git: re-render any time),
 * assets-library/sets/para-<spot>-<view>.set.json for named views (generated, committed), and
 * assets-library/para/cache/ for auto / custom views. Look at one: python -m staging para-look <set>.
 * A set is re-rendered only when the map, this code or the view changed (or with --force).
 * PARA_CHROME=<path> picks the browser; --gpu uses the machine's GPU instead of swiftshader.
 */
import { createHash } from "node:crypto";
import { crc32 } from "node:zlib";
import { existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "esbuild";
import { chromium, type Browser, type Page } from "playwright-core";
import { rng } from "./kit";
import type { ParaMap, Spot, View } from "./world";

const HERE = dirname(fileURLToPath(import.meta.url));
const CARTOON = resolve(HERE, "../../..");
const ASSETS = join(CARTOON, "assets-library");
const PARA = join(ASSETS, "para");
const SETS = join(ASSETS, "sets");
const SCRATCH = resolve(CARTOON, "../.scratch/para");
const M_PER_UNIT = 1.7 / 300; // cast.json heights: Karim (300) stands 1.7 m
const LIGHTS = ["day", "evening", "grey", "night"] as const;
const GREY = ["cloudy", "drizzle", "rain", "storm", "fog"];
const SKY: Record<string, [string, string]> = {
  day: ["#3f93dc", "#b3ddf4"], evening: ["#6f73b4", "#ffb98a"], grey: ["#97a3b0", "#cfd6dd"], night: ["#121838", "#2f3d72"],
};
// which sky a layer belongs to, in the staging weather system's hide / only terms (weather.Sky)
const SHOW: Record<string, { hide?: string[]; only?: string[] }> = {
  day: {},
  evening: { only: ["evening"], hide: GREY },
  grey: { only: GREY, hide: ["night"] },
  night: { only: ["night"] },
};

function args() {
  const a = process.argv.slice(2);
  const o: Record<string, string> = { cmd: a[0] ?? "list" };
  for (let i = 1; i < a.length; i++) if (a[i].startsWith("--")) o[a[i].slice(2)] = a[i + 1] && !a[i + 1].startsWith("--") ? a[++i] : "1";
  return o;
}

function findChrome() {
  if (process.env.PARA_CHROME) return process.env.PARA_CHROME;
  for (const app of ["stage", "video", "playground"]) {
    const root = join(CARTOON, "apps", app, "node_modules/.remotion/chrome-headless-shell");
    if (!existsSync(root)) continue;
    for (const ver of readdirSync(root)) for (const plat of ["win64", "linux64", "mac-arm64", "mac-x64"]) {
      const exe = join(root, ver, plat, `chrome-headless-shell-${plat}`, plat === "win64" ? "chrome-headless-shell.exe" : "chrome-headless-shell");
      if (existsSync(exe)) return exe;
    }
  }
  return undefined; // playwright's own, if installed
}

const T0 = Date.now();
let browser: Browser | undefined;
let page: Page | undefined;
async function open(map: ParaMap, gpu: boolean) {
  const js = await build({ entryPoints: [join(HERE, "page.ts")], bundle: true, format: "iife", write: false, platform: "browser", target: "es2020", logLevel: "silent" });
  const gl = gpu ? ["--use-angle=default", "--ignore-gpu-blocklist"] : ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--use-gl=angle"];
  // software GL compiles shaders slowly: no GPU watchdog (it would kill the context mid-compile), 2D canvases on the CPU
  const keep = ["--disable-gpu-watchdog", "--disable-gpu-process-crash-limit", "--disable-accelerated-2d-canvas", "--force-gpu-mem-available-mb=2048"];
  browser = await chromium.launch({ executablePath: findChrome(), headless: true, args: [...gl, ...keep, "--no-sandbox"] });
  page = await browser.newPage();
  page.setDefaultTimeout(0);
  page.on("pageerror", (e) => console.error("page error:", e.message));
  page.on("console", (m) => { if (m.type() === "error" || m.type() === "warning" || process.env.PARA_DEBUG) console.error(`page ${m.type()}:`, m.text().slice(0, 400)); });
  const dbg = (m: string) => process.env.PARA_DEBUG && console.error(`[${((Date.now() - T0) / 1000).toFixed(1)}s] ${m}`);
  dbg("browser up");
  await page.setContent(`<!doctype html><html><body style="margin:0;background:#000"><script>${js.outputFiles[0].text}</script></body></html>`);
  dbg("page loaded");
  await page.evaluate((m) => (window as any).PARA.setup(m), map as any);
  dbg("world built");
  if (process.env.PARA_VERBOSE) await page.evaluate(() => ((window as any).VERBOSE = true));
}

/** The map plus the para code: a set whose source.code differs was drawn by an older look (para.py re-renders it). */
export const codeHash = (map: string) =>
  createHash("sha1").update(map).update(["kit.ts", "places.ts", "world.ts", "page.ts", "cli.ts"].map((f) => readFileSync(join(HERE, f), "utf8")).join()).digest("hex").slice(0, 12);

const sourceHash = (map: string, view: View, lights: readonly string[], res: number) =>
  createHash("sha1").update(map).update(["kit.ts", "places.ts", "world.ts", "page.ts", "cli.ts"].map((f) => readFileSync(join(HERE, f), "utf8")).join()).update(JSON.stringify({ view, lights, res })).digest("hex").slice(0, 12);

const svgBands = (W: number, H: number, top: string, low: string, horizon: number) => {
  // a sky in six flat bands (cheap for the CPU renderer, reads as a cartoon gradient)
  const c = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const [a, b] = [c(top), c(low)];
  let s = `<rect x='-200' y='-200' width='${W + 400}' height='${H + 400}' fill='${low}'/>`;
  for (let i = 0; i < 6; i++) {
    const t = i / 5;
    const col = "#" + a.map((v, k) => Math.round(v + (b[k] - v) * t).toString(16).padStart(2, "0")).join("");
    const y0 = i === 0 ? -200 : (horizon * i) / 6.5;
    s += `<rect x='-200' y='${y0.toFixed(1)}' width='${W + 400}' height='${(horizon * (i + 1)) / 6.5 - y0 + 2}' fill='${col}'/>`;
  }
  return s;
};

/** Painted cumulus (as the reference channels' skies): each cloud a row of puffs on a flat base, a
 * bluish shade under it and a lit top; a pale bank of low clouds along the horizon. Plain shapes, no
 * filters, so a frame stays cheap to draw on a CPU. */
function clouds(W: number, horizon: number, seed: number, fill: string, shade: string, n: number, big = 1) {
  const r = rng(seed);
  const puffs = (x: number, y: number, w: number, k0: number, dy: number, col: string, kr = 1) => {
    let s = "";
    for (let k = 0; k < 7; k++) {
      const t = k / 6, arch = Math.sin(Math.PI * t);
      const cx = x + (t - 0.5) * w * 1.7 + (((k * 37 + k0) % 9) - 4) * w * 0.012;
      const cy = y - arch * w * 0.3 + dy;
      s += `<circle cx='${cx.toFixed(0)}' cy='${cy.toFixed(0)}' r='${(w * (0.17 + 0.15 * arch) * kr).toFixed(0)}' fill='${col}'/>`;
    }
    return s;
  };
  let s = "";
  // the low bank: long, pale, half hidden by the treeline
  for (let x = -200; x < W + 200; x += 160 + r() * 140) {
    const w = (120 + r() * 120) * big;
    s += `<g opacity='0.75'>${puffs(x, horizon * (0.9 + r() * 0.06), w * 0.8, Math.round(r() * 50), 0, shade, 0.9)}</g>`;
  }
  for (let i = 0; i < n; i++) {
    const x = -150 + r() * (W + 300), y = horizon * (0.18 + r() * 0.5), w = (90 + r() * 130) * big, k0 = Math.round(r() * 50);
    s += `<g>${puffs(x + w * 0.05, y, w, k0, w * 0.09, shade)}`;
    s += `<ellipse cx='${x.toFixed(0)}' cy='${(y + w * 0.16).toFixed(0)}' rx='${(w * 0.95).toFixed(0)}' ry='${(w * 0.13).toFixed(0)}' fill='${shade}'/>`;
    s += puffs(x, y, w, k0, 0, fill);
    s += `<g opacity='0.55'>${puffs(x - w * 0.06, y, w * 0.8, k0 + 3, -w * 0.07, "#ffffff", 0.6)}</g></g>`;
  }
  return s;
}

function nightSky(W: number, horizon: number, seed: number) {
  const r = rng(seed);
  let s = `<circle cx='${(W * 0.7).toFixed(0)}' cy='${(horizon * 0.32).toFixed(0)}' r='40' fill='#f4f1d8'/><circle cx='${(W * 0.7 + 16).toFixed(0)}' cy='${(horizon * 0.32 - 9).toFixed(0)}' r='35' fill='#1a2148'/><g fill='#fff8d8'>`;
  for (let i = 0; i < 90; i++) s += `<circle cx='${(r() * W).toFixed(0)}' cy='${(r() * horizon * 0.85).toFixed(0)}' r='${(1.2 + r() * 1.6).toFixed(1)}'/>`;
  return s + "</g>";
}

type Plate = { world: string; horizon: number; f: number; eye: number; marks: Record<string, any>; layers: Record<string, Record<string, string>>; sun: Record<string, [number, number] | null>; fg: string[]; front: string[]; ms: number; live: Record<string, any>; mask: string | null };

/** Mist lying on the horizon, behind the plate (it shows only where the plate is sky): soft flat bands. */
function mist(W: number, horizon: number, color: string) {
  let s = "";
  for (const [dy, h, o] of [[-70, 120, 0.18], [-34, 70, 0.28], [-12, 34, 0.4]] as const)
    s += `<rect x='-200' y='${(horizon + dy).toFixed(0)}' width='${W + 400}' height='${h}' fill='${color}' opacity='${o}'/>`;
  return s;
}

async function renderSet(map: ParaMap, mapText: string, spotId: string, viewId: string, view: View, o: { lights: string[]; res: number; force: boolean; cache: boolean; gpu: boolean }) {
  const spot = map.spots[spotId];
  const key = `${spotId}-${viewId}`;
  const setPath = o.cache ? join(PARA, "cache", `para-${key}.set.json`) : join(SETS, `para-${key}.set.json`);
  const hash = sourceHash(mapText, { ...view, floor: spot.floor ?? 0 } as View, o.lights, o.res);
  const plateDir = join(PARA, "plates", key);
  if (!o.force && existsSync(setPath)) {
    const old = JSON.parse(readFileSync(setPath, "utf8"));
    if (old.source?.hash === hash && o.lights.every((l) => existsSync(join(plateDir, `${l}-world.png`)))) {
      console.log(`${key}: up to date (${relative(CARTOON, setPath)})`);
      return setPath;
    }
  }
  if (!page) await open(map, o.gpu);
  const p: Plate = await page!.evaluate((a) => (window as any).PARA.render(a), { view, marks: spot.marks, lights: o.lights, res: o.res, floor: spot.floor ?? 0, frame: !spot.indoor } as any);
  mkdirSync(plateDir, { recursive: true });
  const [W, H] = p.world.split("x").map(Number);
  const layers: any[] = [];
  const show = (l: string) => SHOW[l];
  for (const l of o.lights) {
    const z = { day: 0, evening: 0.1, grey: 0.2, night: 0.3 }[l]!;
    layers.push({ id: `sky-${l}`, z: -100 + z, parallax: 1.0, art: svgBands(W, H, SKY[l][0], SKY[l][1], p.horizon) + (l === "night" ? nightSky(W, p.horizon, 11) : ""), ...show(l) });
  }
  for (const l of ["day", "evening"] as const) {
    const s = p.sun[l];
    if (!s || !o.lights.includes(l)) continue;
    layers.push({ id: `sun-${l}`, z: -99.5, parallax: 1.0, art: `<circle cx='${s[0]}' cy='${s[1]}' r='${l === "day" ? 46 : 58}' fill='${l === "day" ? "#ffe066" : "#ff9a52"}'/>`, ...(l === "day" ? { hide: ["evening", "night", ...GREY] } : show(l)) });
  }
  layers.push({ id: "mist", z: -98.5, parallax: 1.0, art: mist(W, p.horizon, "#eef6f8"), hide: ["night"] });
  layers.push({ id: "clouds", z: -99, parallax: 1.0, art: clouds(W, p.horizon, 5, "#f8fbff", "#c9dcec", Math.round(W / 300)), hide: ["night", ...GREY] });
  if (o.lights.includes("grey"))
    layers.push({ id: "clouds-grey", z: -98.9, parallax: 1.0, art: clouds(W, p.horizon, 9, "#aab3bd", "#949ea9", Math.round(W / 260), 1.6), ...show("grey") });
  const passZ: Record<string, number> = { world: -50, front: 7, fg: 40 };
  for (const [pass, base] of Object.entries(passZ)) for (const [i, l] of o.lights.entries()) {
    const url = p.layers[l]?.[pass];
    if (!url) continue;
    const file = join(plateDir, `${l}-${pass}.png`);
    writeFileSync(file, Buffer.from(url.split(",")[1], "base64"));
    layers.push({ id: `${pass}-${l}`, z: base + i * 0.1, parallax: 1.0, image: relative(ASSETS, file).replaceAll("\\", "/"), x: 0, y: 0, width: W, height: H, ...show(l) });
  }
  let liveOut: Record<string, any> = { ...p.live, sun: p.sun, horizon: p.horizon };
  if (p.mask) {
    const file = join(plateDir, "mask.png");
    writeFileSync(file, Buffer.from(p.mask.split(",")[1], "base64"));
    liveOut.mask = relative(ASSETS, file).replaceAll("\\", "/");
  }
  const marks: Record<string, any> = {};
  for (const [n, m] of Object.entries(p.marks)) {
    marks[n] = { x: m.x, y: m.y };
    if (m.z !== undefined) marks[n].z = m.z;
    if (!m.stand) marks[n].shadow = false;
    if (m.about) marks[n].about = m.about;
  }
  const life: any[] = [{ drift: { layer: "clouds", dx: 40 }, about: "clouds drift (faster in wind)" }];
  if (o.lights.includes("grey")) life.push({ drift: { layer: "clouds-grey", dx: 60 } });
  for (const l of spot.life ?? []) if (marks[l.mark]) life.push({ particles: l.particles, mark: l.mark, ...(l.about ? { about: l.about } : {}) });
  const ref = H - 40;
  const set = {
    id: `para-${key}`,
    name: `${spot.name} (3D para: ${viewId})`,
    status: "draft",
    about: `Generated by apps/para from assets-library/para/${map.name}.para.json (${spot.about ?? spotId}; view ${viewId}: ${view.about ?? `from ${view.from} looking at ${view.look}`}). Do not edit: change the map and re-run. New art: Tanvir locks it before an episode.`,
    world: [W, H],
    bounds: [0, 0, W, H],
    background: SKY.day[1],
    floor: { y: ref, horizon: p.horizon, unit: +((M_PER_UNIT * (ref - p.horizon)) / p.eye).toFixed(4) },
    ...(spot.indoor ? { indoor: true } : {}),
    lighting: { vignette: { color: "#3a2410", opacity: 0.18 } },
    focus: { depth: 1, range: 0.6 },
    marks,
    layers,
    life,
    live: liveOut,
    source: { map: `${map.name}.para.json`, spot: spotId, view: viewId, camera: view, hash, code: codeHash(mapText), res: o.res, lights: o.lights, fg: p.fg, front: p.front, renderMs: p.ms },
  };
  mkdirSync(dirname(setPath), { recursive: true });
  writeFileSync(setPath, JSON.stringify(set, null, 1) + "\n");
  console.log(`${key}: rendered ${o.lights.length} light(s) in ${(p.ms / 1000).toFixed(1)} s, marks ${Object.keys(marks).join(",") || "-"}; fg ${p.fg.length}, front ${p.front.length} -> ${relative(CARTOON, setPath)}`);
  const missing = Object.keys(spot.marks).filter((n) => !marks[n]);
  if (missing.length) console.log(`  marks out of this view: ${missing.join(", ")}`);
  return setPath;
}

/** Bump when autoFit/autoView choose differently: cached auto sets have it in their name (para.py AUTO_V too). */
export const AUTO_V = 3;

/** A camera somewhere new around a spot: seeded, inside the spot's orbit, looking at its centre. */
export function autoView(spot: Spot, seed: number, back = 1, tall = false): View {
  const o = spot.orbit;
  if (!o) throw new Error(`spot ${spot.name} has no orbit: give it one for auto views`);
  const r = rng(seed * 7919 + 13);
  const az = (o.arc[0] + r() * (o.arc[1] - o.arc[0])) * (Math.PI / 180);
  const rad = (o.radius[0] + r() * (o.radius[1] - o.radius[0])) * back;
  const [cx, cz] = spot.center;
  let from: [number, number] = [+(cx + Math.sin(az) * rad).toFixed(2), +(cz - Math.cos(az) * rad).toFixed(2)];
  if (o.box) { // a room: the camera stays inside its walls
    const [x0, z0, x1, z1] = o.box;
    from = [Math.min(x1, Math.max(x0, from[0])), Math.min(z1, Math.max(z0, from[1]))];
  }
  const [f0, f1] = o.fov ?? [36, 42];
  const j = o.look ?? 1.5;
  return { from, look: [+(cx + (r() - 0.5) * 2 * j).toFixed(2), +(cz + (r() - 0.5) * 2 * j).toFixed(2)], eye: +(1.2 + r() * 0.35).toFixed(2), fov: +(f0 + r() * (f1 - f0)).toFixed(1), horizon: +((tall ? 0.5 : 0.38) + r() * 0.08).toFixed(3), about: `auto, seed ${seed}` }; // tall: a vertical frame, the cast lower in it
}

/** Where a ground mark lands on a plate from this view (cylindrical: the renderer's strips agree to < 1 px). */
function landing(v: View, at: [number, number], W = 3840, H = 1080) {
  const eye = v.eye ?? 1.35, fov = ((v.fov ?? 38) * Math.PI) / 180, cy = (v.horizon ?? 0.42) * H;
  const f = H / 2 / Math.tan(fov / 2);
  const a0 = Math.atan2(v.look[0] - v.from[0], -(v.look[1] - v.from[1]));
  const dx = at[0] - v.from[0], dz = at[1] - v.from[1];
  const rel = Math.atan2(Math.sin(Math.atan2(dx, -dz) - a0), Math.cos(Math.atan2(dx, -dz) - a0));
  const r = Math.hypot(dx, dz);
  return { u: W / 2 + f * rel, v: cy + (f * eye) / (r * Math.cos(0)), r };
}

/** What blocks a camera's view along the ground: fences as segments, houses and stalls as boxes, stacks,
 * bushes and trunks as circles (from the map's items; scatter is kept off the spots by its avoid rects). */
type Blocker = { seg?: [[number, number], [number, number]]; box?: { c: [number, number]; ux: [number, number]; uz: [number, number]; hw: number; hd: number }; circle?: { c: [number, number]; r: number } };
const ROUND: Record<string, number> = { haystack: 1.5, bush: 0.6, banana: 0.8, bamboo: 1.6, tree: 0.6, shimul: 0.7, palm: 0.3, tubewell: 0.35 };
const BOXES: Record<string, [number, number]> = { house: [6, 4], stall: [3.6, 2.6], coop: [1.2, 1.0], mosque: [10, 7], school: [14, 7.5], shop: [3.2, 2.6], almirah: [1.0, 0.5] };
const FACE_DEG: Record<string, number> = { south: 0, west: 90, north: 180, east: -90 };
export function blockers(map: ParaMap): Blocker[] {
  const out: Blocker[] = [];
  for (const it of map.items as any[]) {
    if (it.type === "fence" && it.from && it.to) { out.push({ seg: [it.from, it.to] }); continue; }
    if (!it.at) continue;
    const sc = it.s ?? 1;
    if (ROUND[it.type]) out.push({ circle: { c: it.at, r: ROUND[it.type] * sc } });
    else if (BOXES[it.type]) {
      const rot = ((it.rot ?? FACE_DEG[it.face] ?? 0) * Math.PI) / 180;
      const [w, d] = [it.w ?? BOXES[it.type][0], it.d ?? BOXES[it.type][1]];
      out.push({ box: { c: it.at, ux: [Math.cos(rot), Math.sin(rot)], uz: [-Math.sin(rot), Math.cos(rot)], hw: w / 2 + 0.3, hd: d / 2 + (it.veranda ?? 0) + 0.3 } });
    }
  }
  return out;
}
function segHits(a: [number, number], b: [number, number], c: [number, number], d: [number, number]) {
  const cr = (p: number[], q: number[], r: number[]) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]);
  return cr(a, b, c) * cr(a, b, d) < 0 && cr(c, d, a) * cr(c, d, b) < 0;
}
/** Does something stand between the camera and a mark (the last metre, where the actor stands, and anything the
 * camera stands right beside, framed past, do not count)? */
export function sightBlocked(bl: Blocker[], from: [number, number], to: [number, number], why?: (b: Blocker) => void) {
  const L = Math.hypot(to[0] - from[0], to[1] - from[1]);
  if (L < 1.2) return false;
  const k = (L - 1.0) / L;
  const end: [number, number] = [from[0] + (to[0] - from[0]) * k, from[1] + (to[1] - from[1]) * k];
  for (const b of bl) {
    if (b.seg && segHits(from, end, b.seg[0], b.seg[1])) { why?.(b); return true; }
    if (b.circle) {
      const { c, r } = b.circle, dx = end[0] - from[0], dz = end[1] - from[1];
      const near = Math.hypot(from[0] - c[0], from[1] - c[1]);
      if (near < r) { why?.(b); return true; } // the camera inside it (a haystack, a bush): it sees straw
      if (near < r + 0.5) continue;
      const t = Math.max(0, Math.min(1, ((c[0] - from[0]) * dx + (c[1] - from[1]) * dz) / (dx * dx + dz * dz)));
      if (Math.hypot(from[0] + dx * t - c[0], from[1] + dz * t - c[1]) < r) { why?.(b); return true; }
    }
    if (b.box) {
      const { c, ux, uz, hw, hd } = b.box;
      const inBox = (q: [number, number]) => { const px = q[0] - c[0], pz = q[1] - c[1]; return Math.abs(px * ux[0] + pz * ux[1]) < hw && Math.abs(px * uz[0] + pz * uz[1]) < hd; };
      if (inBox(from) && !inBox(to)) { why?.(b); return true; } // the camera inside a house the actor is not in: a wall
      if (inBox(from) || inBox(to)) continue; // both inside (a room), or the actor is (behind the stall's counter)
      for (let i = 0; i <= 24; i++) { // sample the ray in the box's frame
        const px = from[0] + (end[0] - from[0]) * (i / 24) - c[0], pz = from[1] + (end[1] - from[1]) * (i / 24) - c[1];
        if (Math.abs(px * ux[0] + pz * ux[1]) < hw && Math.abs(px * uz[0] + pz * uz[1]) < hd) { why?.(b); return true; }
      }
    }
  }
  return false;
}

/** An auto camera whose plate holds every needed mark: on the ground in the frame, not too near, and
 * all of them within one wide shot (span px), side by side (no one hidden behind another). Tries 60 seeded cameras (further back as it goes); of those
 * that fit, the one nearest the cast wins. */
export function autoFit(spot: Spot, seed: number, need: string[], span = 1350, also: string[] = [], bl: Blocker[] = []) {
  let best: { v: View; s: number; score: number } | undefined;
  const steps = span < 1000 ? 7 : 4; // a narrow (vertical) frame may need the camera further back
  const minGap = need.length > 1 ? (span < 1000 ? Math.min(span, 364) / 2.4 : span / 4.5) : 0; // room for a close-up of one (an indoor span is wider, the gap is not)
  for (let k = 0; k < 15 * steps; k++) { // 15 tries at each distance
    const v = autoView(spot, seed + k, 1 + 0.8 * Math.floor(k / 15) / 3, span < 1000); // later tries stand further back
    const pts = need.map((n) => {
      const m = spot.marks[n];
      if (!m) throw new Error(`spot ${spot.name} has no mark ${n}`);
      return landing(v, m.at);
    });
    const us = pts.map((p) => p.u);
    const seen = also.map((n) => { // marks the beats point or look at: in the plate, anywhere
      const m = spot.marks[n];
      if (!m) throw new Error(`spot ${spot.name} has no mark ${n}`);
      const p = landing(v, m.at);
      return p.u > 80 && p.u < 3760 && p.v < 1075 && p.r > 1.5;
    });
    const ok = pts.every((p) => p.u > 200 && p.u < 3640 && p.v < 1060 && p.r > (spot.orbit?.near ?? 3.6));
    // misfits lose; among cameras that fit, the nearest wins (bigger people: sharper close-ups)
    const su = [...us].sort((x, y) => x - y);
    const gap = su.slice(1).reduce((g, u, i) => Math.min(g, u - su[i]), Infinity); // side by side, not one behind another
    const miss = (ok ? 0 : 1e6) + Math.max(0, Math.max(...us) - Math.min(...us) - span) * 100
      + (gap < minGap ? 1e5 + (minGap - gap) * 100 : 0)
      + need.filter((n) => sightBlocked(bl, v.from, spot.marks[n].at)).length * 2e5 + seen.filter((x) => !x).length * 5e4;
    const score = miss + Math.max(...pts.map((p) => p.r));
    if (!best || score < best.score) best = { v, s: seed + k, score };
  }
  if (best!.score >= 1e6) console.error(`auto: no camera around ${spot.name} holds ${need.join(", ")} in view; using the nearest`);
  return { view: { ...best!.v, about: `auto, seed ${best!.s}${need.length ? ` (fits ${need.join(", ")})` : ""}` }, seed: best!.s };
}

async function main() {
  const a = args();
  const mapFile = join(PARA, `${a.map ?? "shimulpara"}.para.json`);
  const mapText = readFileSync(mapFile, "utf8");
  const map: ParaMap = JSON.parse(mapText);
  const lights = (a.lights ?? LIGHTS.join(",")).split(",");
  for (const l of lights) if (!(LIGHTS as readonly string[]).includes(l)) throw new Error(`light ${l}: use ${LIGHTS.join(", ")}`);
  const o = { lights, res: Number(a.res ?? 1.5), force: !!a.force, cache: false, gpu: !!a.gpu };
  try {
    if (a.cmd === "list") {
      for (const [id, s] of Object.entries(map.spots)) console.log(`${id.padEnd(14)} ${s.name}\n  views: ${Object.keys(s.views).join(", ")}${s.orbit ? " (+ auto)" : ""}\n  marks: ${Object.keys(s.marks).join(", ")}`);
    } else if (a.cmd === "plates") {
      for (const [sid, s] of Object.entries(map.spots)) {
        if (a.spot && a.spot !== sid) continue;
        for (const [vid, v] of Object.entries(s.views)) if (!a.view || a.view === vid) await renderSet(map, mapText, sid, vid, v, o);
      }
    } else if (a.cmd === "auto" || a.cmd === "view") {
      const s = map.spots[a.spot];
      if (!s) throw new Error(`no spot ${a.spot}; spots: ${Object.keys(map.spots).join(", ")}`);
      const xz = (t: string) => t.split(",").map(Number) as [number, number];
      const need = (a.need ?? "").split(",").filter(Boolean).sort();
      const span = Number(a.span ?? 1350);
      const also = (a.also ?? "").split(",").filter(Boolean).sort();
      const v: View = a.cmd === "auto" ? autoFit(s, Number(a.seed ?? 1), need, span, also, blockers(map)).view
        : { from: xz(a.from), look: xz(a.look), ...(a.eye ? { eye: +a.eye } : {}), ...(a.fov ? { fov: +a.fov } : {}), ...(a.horizon ? { horizon: +a.horizon } : {}) };
      // the cache name: the asked seed and the marks it must hold (para.py computes the same name)
      const id = a.cmd === "auto" ? `auto${AUTO_V}-${a.seed ?? 1}${need.length ? `-${(crc32(need.join(",")) >>> 0).toString(16).padStart(8, "0")}` : ""}${span !== 1350 ? `-s${span}` : ""}${also.length ? `-a${(crc32(also.join(",")) >>> 0).toString(16).padStart(8, "0")}` : ""}`
        : `cam-${createHash("sha1").update(JSON.stringify(v)).digest("hex").slice(0, 8)}`;
      const p = await renderSet(map, mapText, a.spot, id, v, { ...o, cache: true });
      console.log(`SET ${p}`);
    } else throw new Error(`unknown command ${a.cmd}`);
  } finally {
    await browser?.close();
  }
}

if ((process.argv[1] ?? "").replaceAll("\\", "/").endsWith("src/cli.ts")) main().catch((e) => {
  console.error(e instanceof Error ? e.message : e);
  process.exit(1);
});
