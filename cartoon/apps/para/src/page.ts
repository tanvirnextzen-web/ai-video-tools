/**
 * Runs in headless Chrome (software WebGL is enough): builds the para once, then renders plates.
 *
 * A plate is a cylindrical panorama from a level camera at eye height: N narrow perspective strips
 * side by side, each turned to its own angle, so a wide plate has no stretched edges and a 2D pan
 * across it is the camera turning. Because the camera is level, the horizon is one row and a
 * figure's height in px is (feet y - horizon) * height / eye: exactly the staging floor model.
 *
 * Passes per light: "world" (everything, sky left transparent), "front" (occluders such as the
 * stall counter, drawn over people who stand behind them) and "fg" (things nearer the camera than
 * anyone stands: drawn over everyone).
 */
import * as THREE from "three";
import { foliage, ink, nightGlow, PAL, rng } from "./kit";
import { buildWorld, type Mark, type ParaMap, type View } from "./world";

export const LIGHTS = {
  // day: a warm sun and a cool teal sky light, so a side in shade turns cool, not grey (as painted
  // backgrounds do; anime-meadow's sunTint and uShade, MIT)
  // bloom: [threshold, strength] of the soft glow round the brightest parts (anime-meadow's bloom, MIT)
  day: { az: 140, el: 52, sun: "#fff0d2", sunI: 2.75, sky: "#b4dde2", ground: "#c4a274", hemiI: 1.75, fog: "#c9e4f2", shadow: true, glow: false, bloom: [0.8, 0.32] },
  evening: { az: 255, el: 13, sun: "#ffb36b", sunI: 2.6, sky: "#ffd2a8", ground: "#7a5040", hemiI: 1.15, fog: "#f2c49a", shadow: true, glow: false, bloom: [0.7, 0.45] },
  grey: { az: 150, el: 60, sun: "#eef2f4", sunI: 0.55, sky: "#d3dbe2", ground: "#958b78", hemiI: 2.2, fog: "#c3ccd4", shadow: false, glow: false, bloom: null },
  night: { az: 205, el: 42, sun: "#9fb2ff", sunI: 0.5, sky: "#3a4a86", ground: "#1d1a24", hemiI: 0.7, fog: "#1c2445", shadow: true, glow: true, bloom: [0.5, 0.75] },
} as const;
export type LightName = keyof typeof LIGHTS;
/** Aerial perspective, as in painted backgrounds: the far trees go pale and blue (metres; it was 55-330,
 * which left the treeline as dark as a near tree). Ink fades sooner, so distance reads without lines. */
const HAZE = [24, 420] as const;

type Plate = {
  world: string; height: number; horizon: number; f: number; eye: number; a0: number;
  marks: Record<string, { x: number; y: number; r: number; h: number; z?: number; stand: boolean; about?: string }>;
  layers: Record<string, Record<string, string>>; sun: Record<string, [number, number] | null>;
  fg: string[]; front: string[]; ms: number;
  live: Live; mask: string | null;
};
/** What tools/staging animates over the plate (plate px): grass tufts taken out of the plate (drawn live),
 * flowers and bushes (butterflies), tree crowns (petals and leaves), the weir's falling sheet; the mask
 * (red: visible water, green: the fall) is a PNG of the plate's size. */
type Anchor = { x: number; y: number; s: number; r: number; kind?: string };
type Live = { tufts: Anchor[]; flowers: Anchor[]; crowns: Anchor[]; fall: [number, number][] | null; water: boolean };

const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
const D2R = Math.PI / 180;

let built: ReturnType<typeof buildWorld> | null = null;
let renderer: THREE.WebGLRenderer;
const sun = new THREE.DirectionalLight();
const hemi = new THREE.HemisphereLight();
const bulbs: THREE.PointLight[] = [];
const out = document.createElement("canvas"); // the stitched plate (one, reused)
const depthOnly = new THREE.MeshBasicMaterial({ colorWrite: false });

function setup(map: ParaMap) {
  const t0 = performance.now();
  built = buildWorld(map);
  let meshes = 0, verts = 0;
  built.scene.traverse((m: any) => { if (m.isMesh) { meshes++; verts += m.geometry.getAttribute("position").count * (m.count ?? 1); } });
  console.log(`world: ${built.objects.length} objects, ${meshes} meshes, ${verts} vertices, built in ${Math.round(performance.now() - t0)} ms`);
  const { scene, objects } = built;
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.03;
  sun.shadow.camera.layers.enableAll();
  sun.layers.enableAll();
  hemi.layers.enableAll();
  scene.add(sun, sun.target, hemi);
  // a warm point light by every bulb (on at night only)
  for (const o of objects) o.traverse((m) => {
    if (m.userData.bulb) {
      const p = new THREE.PointLight("#ffcf85", 0, 10, 2);
      p.layers.enableAll();
      m.add(p);
      bulbs.push(p);
    }
  });
  renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, premultipliedAlpha: false, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.setClearColor(0x000000, 0);
  renderer.debug.onShaderError = (gl, program, vs, fs) => {
    const src = (sh: WebGLShader) => (gl.getShaderSource(sh) ?? "").split("\n").filter((l) => l.startsWith("#define")).join(" ");
    console.error("shader link failed: lost=" + gl.isContextLost(), gl.getProgramInfoLog(program), "| vs:", gl.getShaderInfoLog(vs), "| fs:", gl.getShaderInfoLog(fs), "| defines:", src(vs).slice(0, 600));
  };
  renderer.domElement.addEventListener("webglcontextlost", () => console.error("WEBGL CONTEXT LOST"));
  document.body.appendChild(renderer.domElement);
}

function light(name: LightName, focus: THREE.Vector3) {
  const L = LIGHTS[name];
  const dir = new THREE.Vector3(Math.sin(L.az * D2R) * Math.cos(L.el * D2R), Math.sin(L.el * D2R), -Math.cos(L.az * D2R) * Math.cos(L.el * D2R));
  sun.color.set(L.sun);
  sun.intensity = L.sunI;
  sun.castShadow = L.shadow;
  sun.target.position.copy(focus);
  sun.position.copy(focus).addScaledVector(dir, 90);
  const c = sun.shadow.camera;
  c.left = -32; c.right = 32; c.top = 32; c.bottom = -32; c.near = 1; c.far = 200;
  c.updateProjectionMatrix();
  sun.target.updateMatrixWorld();
  hemi.color.set(L.sky);
  hemi.groundColor.set(L.ground);
  hemi.intensity = L.hemiI;
  built!.scene.fog = new THREE.Fog(L.fog, HAZE[0], HAZE[1]);
  ink.uniforms.fogColor.value.set(L.fog);
  ink.uniforms.fogNear.value = HAZE[0] * 0.6;
  ink.uniforms.fogFar.value = HAZE[1] * 0.6;
  ink.uniforms.color.value.set(L.glow ? "#120c08" : PAL.ink);
  for (const m of nightGlow) {
    m.emissive.set(L.glow ? m.userData.glow : "#000000");
    m.emissiveIntensity = L.glow ? 1 : 0;
  }
  for (const b of bulbs) b.intensity = L.glow ? 9 : 0;
  renderer.shadowMap.needsUpdate = true;
}

export type RenderOpts = { view: View; marks: Record<string, Mark>; lights: LightName[]; floor?: number; frame?: boolean; width?: number; height?: number; res?: number; strip?: number };

function render(o: RenderOpts): Plate {
  const t0 = performance.now();
  const v = o.view;
  const W = v.width ?? o.width ?? 3840, H = o.height ?? 1080, k = o.res ?? 1;
  const eye = v.eye ?? 1.35, fov = (v.fov ?? 38) * D2R, cy = (v.horizon ?? 0.42) * H;
  const f = H / 2 / Math.tan(fov / 2);
  const E = new THREE.Vector3(v.from[0], eye + (o.floor ?? 0), v.from[1]); // on a raised floor the camera and the marks both stand on it
  const a0 = Math.atan2(v.look[0] - v.from[0], -(v.look[1] - v.from[1]));
  const Wc = Math.round(W * k), Hc = Math.round(H * k), fc = f * k, cyc = cy * k;
  const N = Math.max(1, Math.round(Wc / (o.strip ?? 160)));
  const xs = Array.from({ length: N + 1 }, (_, i) => Math.round((i * Wc) / N));
  const ang = (i: number) => a0 + ((xs[i] + xs[i + 1]) / 2 / k - W / 2) / f;
  const stripOf = (u: number) => Math.min(N - 1, Math.max(0, xs.findIndex((x, i) => i < N && u * k >= x && u * k < xs[i + 1])));

  // --- marks: where each lands on the plate, through the strip that draws it
  const proj = (x: number, y: number, z: number) => {
    const dx = x - E.x, dz = z - E.z;
    const a = Math.atan2(dx, -dz);
    const i = stripOf(W / 2 + f * wrap(a - a0));
    const d = wrap(a - ang(i));
    const depth = Math.hypot(dx, dz) * Math.cos(d);
    return { u: (xs[i] + xs[i + 1]) / 2 / k + f * Math.tan(d), v: cy + (f * (eye - y)) / depth, r: Math.hypot(dx, dz), ok: Math.abs(wrap(a - a0)) < W / 2 / f && depth > 0.3 };
  };
  const marks: Plate["marks"] = {};
  for (const [n, m] of Object.entries(o.marks)) {
    const p = proj(m.at[0], m.h ?? 0, m.at[1]);
    if (!p.ok || p.u < 0 || p.u > W || p.v > H + 2 || p.v <= cy) continue;
    marks[n] = { x: Math.round(p.u), y: Math.round(Math.min(p.v, H)), r: +p.r.toFixed(2), h: m.h ?? 0, stand: m.stand !== false && !m.h, about: m.about };
  }

  // --- which objects go in front of people: nearer than the nearest place anyone stands
  const standing = Object.values(marks).filter((m) => m.stand).map((m) => m.r);
  const dmin = standing.length ? Math.min(...standing) : 4;
  const fg: string[] = [], front: string[] = [];
  const bb = new THREE.Box3();
  const halfFov = W / 2 / f;
  for (const g of built!.objects) {
    let layer = 0;
    g.visible = true;                             // the world is reused across views
    if (!g.userData.ground) {
      bb.setFromObject(g);
      const cx = Math.max(bb.min.x, Math.min(E.x, bb.max.x)), cz = Math.max(bb.min.z, Math.min(E.z, bb.max.z));
      const near = Math.hypot(cx - E.x, cz - E.z);
      const around = E.x > bb.min.x && E.x < bb.max.x && E.z > bb.min.z && E.z < bb.max.z; // the camera is inside it (a room, a veranda)
      const ctr = bb.getCenter(new THREE.Vector3());
      const inView = Math.abs(wrap(Math.atan2(ctr.x - E.x, -(ctr.z - E.z)) - a0)) < halfFov + 0.35;
      // ground clutter nearer than the cast would fill a close-up (a crop of this plate) with giant blades
      if (g.userData.small && near < dmin + 0.5) { g.visible = false; continue; }
      if (inView && near < dmin - 0.4 && !around) layer = 1;
      else if (g.userData.front) layer = 2;
    }
    if (layer === 1) fg.push(g.userData.id);
    if (layer === 2) front.push(g.userData.id);
    g.traverse((m) => m.layers.set(layer));
  }
  for (const [n, m] of Object.entries(o.marks)) {
    if (!marks[n] || !m.behind) continue;
    const g = built!.objects.find((x) => x.userData.id === m.behind);
    if (!g) throw new Error(`mark ${n}: behind ${m.behind}, no such object`);
    bb.setFromObject(g);
    const cx = Math.max(bb.min.x, Math.min(E.x, bb.max.x)), cz = Math.max(bb.min.z, Math.min(E.z, bb.max.z));
    if (Math.hypot(cx - E.x, cz - E.z) < marks[n].r && front.includes(m.behind)) marks[n].z = 6;
  }

  // --- live anchors: the things tools/staging moves over the plate
  const live: Live = { tufts: [], flowers: [], crowns: [], fall: null, water: false };
  const ray = new THREE.Raycaster();
  const solid = built!.objects.filter((g) => g.visible && !g.userData.small && g.userData.id !== "hills" && g.userData.id !== "treeline");
  /** Whether the camera sees the point (nothing solid in between). */
  const seen = (p: THREE.Vector3, self?: THREE.Object3D) => {
    const d = p.clone().sub(E), len = d.length();
    ray.set(E, d.normalize());
    ray.far = len - 0.15;
    return !ray.intersectObjects(solid.filter((g) => g !== self), true).some((h) => !h.object.userData.ink && (h.object as THREE.Mesh).isMesh);
  };
  const anchor = (g: THREE.Object3D, y: number, kind?: string): Anchor | null => {
    const w = new THREE.Vector3();
    g.getWorldPosition(w);
    const p = proj(w.x, y, w.z);
    if (!p.ok || p.u < 0 || p.u > W || p.v < 0 || p.v > H) return null;
    const depth = (f * (eye - y)) / Math.max(1e-3, p.v - cy) || p.r;
    return { x: Math.round(p.u), y: Math.round(p.v), s: +(f / Math.max(0.3, depth)).toFixed(1), r: +p.r.toFixed(2), ...(kind ? { kind } : {}) };
  };
  const tufts: [THREE.Group, Anchor][] = [];
  for (const g of built!.objects) {
    if (!g.visible) continue;
    const kind = g.userData.kind as string | undefined;
    if (kind === "tuft") {
      const a = anchor(g, 0);
      if (a && a.r > dmin + 0.5 && a.r < 22 && a.y > cy + 4 && seen(g.getWorldPosition(new THREE.Vector3()).setY(0.12), g)) tufts.push([g, a]);
    } else if (kind === "flowers" || kind === "bush") {
      const a = anchor(g, 0, kind);
      if (a && a.r < 30 && seen(g.getWorldPosition(new THREE.Vector3()).setY(0.4), g)) live.flowers.push(a);
    } else if (kind === "tree" || kind === "shimul") {
      bb.setFromObject(g);
      const c = bb.getCenter(new THREE.Vector3());
      const p = proj(c.x, bb.max.y * 0.85, c.z);
      if (p.ok && p.u > -200 && p.u < W + 200 && p.r < 70)
        live.crowns.push({ x: Math.round(p.u), y: Math.round(Math.max(0, p.v)), s: +(f / Math.max(0.3, p.r)).toFixed(1), r: +p.r.toFixed(2), kind });
    }
    const wat = g.userData.water as { pts: [number, number][]; y: number } | undefined;
    if (wat && !live.water) live.water = wat.pts.some(([x, z]) => { const q = proj(x, wat.y, z); return q.ok && q.u > 0 && q.u < W && q.v > cy && q.v < H * 1.5; });
    g.traverse((m) => {
      if (m.userData.fall && g.userData.fall) {
        const pts = (g.userData.fall.corners as [number, number, number][]).map(([x, y, z]) => m.parent!.localToWorld(new THREE.Vector3(x, y, z)));
        const pr = pts.map((q) => proj(q.x, q.y, q.z));
        if (pr.every((q) => q.ok) && pr.some((q) => q.u > 0 && q.u < W)) live.fall = pr.map((q) => [Math.round(q.u), Math.round(q.v)] as [number, number]);
      }
    });
  }
  // LOD: the nearest tufts live, at most 48; each drawn live is taken out of the plate (no double grass)
  tufts.sort((a, b) => a[1].r - b[1].r);
  for (const [g, a] of tufts.slice(0, 48)) { live.tufts.push(a); g.visible = false; }
  live.flowers = live.flowers.sort((a, b) => a.r - b.r).slice(0, 12);
  live.crowns = live.crowns.sort((a, b) => a.r - b.r).slice(0, 10);

  // --- a painted background's foreground: dark leaves near the camera just outside the cast, so a wide
  // shot is framed by them at its edges (closer shots never reach them); outdoor spots only
  const frame = new THREE.Group();
  if (o.frame) {
    const r = rng(Math.round(Math.abs(v.from[0] * 131 + v.from[1] * 17 + v.look[0] * 7)) + 1);
    const angs = Object.values(o.marks).filter((m) => m.stand !== false && !m.h)
      .map((m) => wrap(Math.atan2(m.at[0] - E.x, -(m.at[1] - E.z)) - a0)).filter((a) => Math.abs(a) < halfFov);
    if (angs.length) {
      for (const [side, edge] of [[-1, Math.min(...angs)], [1, Math.max(...angs)]] as [number, number][]) {
        if (r() < 0.2) continue;                                   // not always both sides
        const a = a0 + edge + side * (0.36 + r() * 0.1), d = Math.max(1.8, Math.min(dmin - 0.8, 2.7 + r() * 0.8));
        const s = 0.55 + r() * 0.25, list: [number, number, number, number, number][] = [];
        for (let i = 0; i < 4; i++) list.push([(r() - 0.5) * 1.2 * s, (0.25 + r() * 0.5) * s, (r() - 0.5) * 0.8 * s, (0.4 + r() * 0.25) * s, 0.85]);
        const bush = foliage(list, "#2f6b2a", 40 + Math.round(r() * 9), 0.18);
        bush.position.set(E.x + Math.sin(a) * d, o.floor ?? 0, E.z - Math.cos(a) * d);
        frame.add(bush);
      }
      frame.userData.id = "frame";
      frame.traverse((m) => m.layers.set(1));
      built!.scene.add(frame);
      if (frame.children.length) fg.push("frame");
    }
  }

  // --- render: each strip on a small WebGL canvas (software GL has little memory), stitched on a 2D canvas
  const maxW = Math.max(...xs.slice(1).map((x, i) => x - xs[i]));
  renderer.setSize(maxW, Hc, false);
  renderer.setScissorTest(true);
  out.width = Wc;
  out.height = Hc;
  const ctx = out.getContext("2d", { willReadFrequently: true })!;
  const plate = ctx.createImageData(Wc, Hc);
  const px = new Uint8Array(maxW * Hc * 4);
  const gl = renderer.getContext();
  /** Copy the strip just drawn into the plate: readPixels (rows bottom-up), alpha un-premultiplied. */
  const grab = (x0: number, ws: number) => {
    gl.readPixels(0, 0, ws, Hc, gl.RGBA, gl.UNSIGNED_BYTE, px);
    const d = plate.data;
    for (let y = 0; y < Hc; y++) {
      const src = (Hc - 1 - y) * ws * 4;
      let dst = (y * Wc + x0) * 4;
      for (let x = 0; x < ws; x++, dst += 4) {
        const k = src + x * 4, a = px[k + 3];
        if (a === 0) { d[dst + 3] = 0; continue; }
        const m = a === 255 ? 1 : 255 / a;
        d[dst] = Math.min(255, px[k] * m); d[dst + 1] = Math.min(255, px[k + 1] * m); d[dst + 2] = Math.min(255, px[k + 2] * m); d[dst + 3] = a;
      }
    }
  };
  const cam = new THREE.PerspectiveCamera(50, 1, 0.15, 900);
  cam.rotation.order = "YXZ";
  cam.position.copy(E);
  const focus = new THREE.Vector3(v.look[0], 0, v.look[1]).lerp(new THREE.Vector3(E.x, 0, E.z), 0.35);
  const layers: Plate["layers"] = {};
  const sunAt: Plate["sun"] = {};
  const passes: [string, number][] = [["world", 0]];
  if (front.length) passes.push(["front", 2]);
  if (fg.length) passes.push(["fg", 1]);
  for (const ln of o.lights) {
    light(ln, focus);
    layers[ln] = {};
    for (const [pass, layer] of passes) {
      cam.layers.set(layer);
      plate.data.fill(0);
      for (let i = 0; i < N; i++) {
        const ws = xs[i + 1] - xs[i];
        const Hv = 2 * Math.max(cyc, Hc - cyc);
        cam.fov = (2 * Math.atan(Hv / 2 / fc)) / D2R;
        cam.aspect = ws / Hv;
        cam.setViewOffset(ws, Hv, 0, Hv / 2 - cyc, ws, Hc);
        cam.rotation.set(0, -ang(i), 0);
        cam.updateMatrixWorld();
        ink.uniforms.res.value.set(ws, Hc);
        renderer.setViewport(0, 0, ws, Hc);
        renderer.setScissor(0, 0, ws, Hc);
        renderer.clear();
        const ts = performance.now();
        if ((window as any).VERBOSE) console.log(`start strip ${i} ${ln}/${pass}`);
        if (layer === 1) {
          // the near things are drawn over everyone, but not through a wall: the rest of the world goes into the depth buffer first
          cam.layers.set(0);
          cam.layers.enable(2);
          built!.scene.overrideMaterial = depthOnly;
          renderer.render(built!.scene, cam);
          built!.scene.overrideMaterial = null;
          cam.layers.set(1);
          renderer.autoClear = false;
          renderer.render(built!.scene, cam);
          renderer.autoClear = true;
        } else renderer.render(built!.scene, cam);
        if ((window as any).VERBOSE) console.log(`strip ${i}/${N} ${ln}/${pass}: ${Math.round(performance.now() - ts)} ms, calls ${renderer.info.render.calls}, tris ${renderer.info.render.triangles}`);
        grab(xs[i], ws);
      }
      ctx.putImageData(plate, 0, 0);
      const bl = LIGHTS[ln].bloom;
      if (pass === "world" && bl) bloom(ctx, Wc, Hc, bl[0], bl[1]);
      layers[ln][pass] = out.toDataURL("image/png");
    }
    const L = LIGHTS[ln];
    const su = W / 2 + f * wrap(L.az * D2R - a0), sv = cy - f * Math.tan(L.el * D2R);
    sunAt[ln] = su > 40 && su < W - 40 && sv > 40 ? [Math.round(su), Math.round(sv)] : null;
  }
  // --- the mask: visible water red, the weir's fall green, all else black (what hides them, hides them)
  let mask: string | null = null;
  if (live.water || live.fall) {
    const black = new THREE.MeshBasicMaterial({ color: 0x000000, fog: false, side: THREE.DoubleSide });
    const cut = new Map<THREE.Texture, THREE.MeshBasicMaterial>();
    const red = new THREE.MeshBasicMaterial({ color: 0xff0000, fog: false, side: THREE.DoubleSide });
    const green = new THREE.MeshBasicMaterial({ color: 0x00ff00, fog: false, side: THREE.DoubleSide });
    const saved: [THREE.Mesh, THREE.Material | THREE.Material[]][] = [];
    built!.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      saved.push([m, m.material]);
      const mat = m.material as THREE.MeshToonMaterial;
      if (m.userData.water) m.material = red;
      else if (m.userData.fall) m.material = green;
      else if (mat.alphaMap && mat.alphaTest) {
        if (!cut.has(mat.alphaMap)) cut.set(mat.alphaMap, new THREE.MeshBasicMaterial({ color: 0x000000, fog: false, side: THREE.DoubleSide, alphaMap: mat.alphaMap, alphaTest: mat.alphaTest }));
        m.material = cut.get(mat.alphaMap)!;
      } else m.material = black;
    });
    renderer.setClearColor(0x000000, 1);
    renderer.shadowMap.enabled = false;
    cam.layers.set(0); cam.layers.enable(1); cam.layers.enable(2);
    plate.data.fill(0);
    for (let i = 0; i < N; i++) {
      const ws = xs[i + 1] - xs[i];
      const Hv = 2 * Math.max(cyc, Hc - cyc);
      cam.fov = (2 * Math.atan(Hv / 2 / fc)) / D2R;
      cam.aspect = ws / Hv;
      cam.setViewOffset(ws, Hv, 0, Hv / 2 - cyc, ws, Hc);
      cam.rotation.set(0, -ang(i), 0);
      cam.updateMatrixWorld();
      renderer.setViewport(0, 0, ws, Hc);
      renderer.setScissor(0, 0, ws, Hc);
      renderer.clear();
      renderer.render(built!.scene, cam);
      grab(xs[i], ws);
    }
    ctx.putImageData(plate, 0, 0);
    mask = out.toDataURL("image/png");
    for (const [m, mat] of saved) m.material = mat;
    renderer.setClearColor(0x000000, 0);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.needsUpdate = true;
  }
  built!.scene.remove(frame);
  return { world: `${W}x${H}`, height: H, horizon: +cy.toFixed(2), f: +f.toFixed(3), eye, a0, marks, layers, sun: sunAt, fg, front, ms: Math.round(performance.now() - t0), live, mask };
}

/** A soft glow round the brightest parts of the plate (only where it is opaque: no halo on the sky):
 * a bright pass at 1/8 size, blurred, scaled back and screened on. Cheap on a CPU. */
function bloom(ctx: CanvasRenderingContext2D, W: number, H: number, thr: number, strength: number) {
  const sw = Math.max(8, Math.round(W / 8)), sh = Math.max(8, Math.round(H / 8));
  const a = document.createElement("canvas"); a.width = sw; a.height = sh;
  const ac = a.getContext("2d", { willReadFrequently: true })!;
  ac.drawImage(ctx.canvas, 0, 0, sw, sh);
  const im = ac.getImageData(0, 0, sw, sh), d = im.data;
  for (let i = 0; i < d.length; i += 4) {
    const l = (0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]) / 255;
    const k = Math.max(0, (l - thr) / (1 - thr));
    d[i] *= k; d[i + 1] *= k; d[i + 2] *= k;
  }
  ac.putImageData(im, 0, 0);
  const b = document.createElement("canvas"); b.width = W; b.height = H;
  const bc = b.getContext("2d")!;
  bc.filter = `blur(${Math.max(2, Math.round(W / 900))}px)`;
  bc.drawImage(a, 0, 0, W, H);
  bc.filter = "none";
  bc.globalCompositeOperation = "destination-in";
  bc.drawImage(ctx.canvas, 0, 0);
  ctx.save();
  ctx.globalCompositeOperation = "screen";
  ctx.globalAlpha = strength;
  ctx.drawImage(b, 0, 0);
  ctx.restore();
}

(window as any).PARA = { setup, render, ready: true };
