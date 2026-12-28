/**
 * The toon kit: flat cartoon materials (a three-step toon ramp), screen-space ink outlines, and the
 * builders for everything in Shimulpara (houses, the tea stall, trees, fences, poles, the ghat...).
 * Units are metres; every builder returns a Group standing on y = 0 with its front facing +z.
 */
import * as THREE from "three";
import { mergeGeometries, mergeVertices } from "three/addons/utils/BufferGeometryUtils.js";

export const PAL = {
  ink: "#3a2410",
  grass: "#86c050", grassDark: "#69a83e", verge: "#9ccc5c",
  dirt: "#dcae70", dirtEdge: "#c8955a", clay: "#e6c088", clayDark: "#cfa36c", mud: "#8a6a3a",
  wall: "#d6955c", wallLime: "#f3ddb2", wallBlue: "#a9cfd8", wallPink: "#efb3a0", plinth: "#8f5a34",
  tin: "#a7b6bd", tinRust: "#b9673c", tinBlue: "#6f9fb6", thatch: "#d8b25a",
  wood: "#8a5a2b", woodDark: "#5e3b20", woodLight: "#b07a45", bamboo: "#cdae62", bambooDark: "#a98a45",
  water: "#4ea7b9", waterDeep: "#3b8ea3", brick: "#b5523b", brickDark: "#8f3e2c", concrete: "#bdb6a8",
  leaf: "#4f9a3a", leafDark: "#3c7f2e", leafLight: "#6fb544", banana: "#7dbb40", palm: "#5ea23b",
  shimul: "#e2432f", shimulDark: "#b8301f", hay: "#e2bd5e", hayDark: "#c49a3e",
  steel: "#c3c8cc", iron: "#3f7f5a", cloth1: "#d9443a", cloth2: "#3b78c4", cloth3: "#f2c335", cloth4: "#3fa36b",
  door: "#4a2e1a", glass: "#26303a", windowLit: "#ffd27a", bulb: "#fff1b8", sign: "#f6ead0",
};

// ---------------------------------------------------------------- rng
export function rng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------------------------------------------------------------- materials
const ramp = (() => {
  const t = new THREE.DataTexture(new Uint8Array([120, 196, 255]), 3, 1, THREE.RedFormat);
  t.minFilter = THREE.NearestFilter;
  t.magFilter = THREE.NearestFilter;
  t.generateMipmaps = false;
  t.needsUpdate = true;
  return t;
})();

const cache = new Map<string, THREE.Material>();
/** Materials whose emissive turns on at night (lit windows, the stall bulb). */
export const nightGlow: THREE.MeshToonMaterial[] = [];

export function toon(color: string, opts: { map?: THREE.Texture; key?: string; glow?: string; side?: THREE.Side; offset?: number } = {}) {
  const key = `${color}|${opts.key ?? ""}|${opts.glow ?? ""}|${opts.side ?? 0}|${opts.offset ?? 0}`;
  let m = cache.get(key) as THREE.MeshToonMaterial | undefined;
  if (!m) {
    m = new THREE.MeshToonMaterial({ color, gradientMap: ramp, map: opts.map ?? null, side: opts.side ?? THREE.FrontSide });
    if (opts.offset) {
      m.polygonOffset = true;
      m.polygonOffsetFactor = -opts.offset;
      m.polygonOffsetUnits = -opts.offset;
    }
    if (opts.glow) {
      m.userData.glow = opts.glow;
      nightGlow.push(m);
    }
    cache.set(key, m);
  }
  return m;
}

/** Stripes on a canvas: corrugated tin, thatch, a woven bamboo mat, brick courses, paddy rows. */
export function stripes(kind: "tin" | "thatch" | "mat" | "brick" | "rows" | "ripples", base: string, line: string) {
  const c = document.createElement("canvas");
  c.width = 64;
  c.height = 64;
  const g = c.getContext("2d")!;
  g.fillStyle = base;
  g.fillRect(0, 0, 64, 64);
  g.fillStyle = line;
  if (kind === "tin") for (let x = 0; x < 64; x += 8) g.fillRect(x, 0, 3, 64);
  if (kind === "thatch") for (let y = 0; y < 64; y += 6) g.fillRect(0, y, 64, 2);
  if (kind === "rows") for (let y = 0; y < 64; y += 16) g.fillRect(0, y, 64, 5);
  if (kind === "ripples") { g.fillRect(6, 10, 18, 2); g.fillRect(36, 30, 22, 2); g.fillRect(14, 50, 16, 2); }
  if (kind === "mat") for (let y = 0; y < 64; y += 8) for (let x = (y / 8) % 2 ? 0 : 8; x < 64; x += 16) g.fillRect(x, y, 8, 8);
  if (kind === "brick") {
    for (let y = 0; y < 64; y += 16) {
      g.fillRect(0, y, 64, 2);
      for (let x = (y / 16) % 2 ? 0 : 16; x < 64; x += 32) g.fillRect(x, y, 2, 16);
    }
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.magFilter = THREE.NearestFilter;
  t.anisotropy = 4;
  return t;
}
const texCache = new Map<string, THREE.Texture>();
export function striped(kind: Parameters<typeof stripes>[0], base: string, line: string, rx = 1, ry = 1) {
  const key = `${kind}|${base}|${line}|${rx}|${ry}`;
  let t = texCache.get(key);
  if (!t) {
    t = stripes(kind, base, line);
    t.repeat.set(rx, ry);
    texCache.set(key, t);
  }
  return t;
}

// ---------------------------------------------------------------- ink outlines
/** One shared outline material: the hull pushed out along its smoothed normals in screen space, so a
 * line is ~`px` pixels wide whatever the distance (thinner far away, never thicker up close). */
export const ink = new THREE.ShaderMaterial({
  uniforms: {
    px: { value: 3.0 },
    res: { value: new THREE.Vector2(160, 1080) },
    color: { value: new THREE.Color(PAL.ink) },
    fogColor: { value: new THREE.Color("#ffffff") },
    fogNear: { value: 1e6 },
    fogFar: { value: 2e6 },
  },
  vertexShader: /* glsl */ `
    uniform float px; uniform vec2 res;
    varying float vDepth;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      vec4 clip = projectionMatrix * mv;
      vec3 n = normalize(normalMatrix * normal);
      vec2 n2 = (projectionMatrix * vec4(n, 0.0)).xy;
      float l = length(n2);
      if (l > 1e-5) n2 /= l;
      float k = clamp(16.0 / max(clip.w, 0.1), 0.45, 1.0);
      clip.xy += n2 * clip.w * px * k * 2.0 / res;
      vDepth = -mv.z;
      gl_Position = clip;
    }`,
  fragmentShader: /* glsl */ `
    uniform vec3 color; uniform vec3 fogColor; uniform float fogNear; uniform float fogFar;
    varying float vDepth;
    void main() {
      float f = smoothstep(fogNear, fogFar, vDepth);
      gl_FragColor = vec4(mix(color, fogColor, f), 1.0);
      #include <colorspace_fragment>
    }`,
  side: THREE.BackSide,
});

const hullCache = new WeakMap<THREE.BufferGeometry, THREE.BufferGeometry>();
function hullOf(g: THREE.BufferGeometry) {
  let h = hullCache.get(g);
  if (!h) {
    const c = new THREE.BufferGeometry();
    c.setAttribute("position", g.getAttribute("position").clone());
    if (g.index) c.setIndex(g.index.clone());
    h = mergeVertices(c, 1e-4);
    h.computeVertexNormals();
    hullCache.set(g, h);
  }
  return h;
}

/** A mesh with toon shading, shadows and (unless `line` is false) an ink outline. */
export function mesh(geo: THREE.BufferGeometry, mat: THREE.Material, line = true) {
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = true;
  m.receiveShadow = true;
  if (line) {
    const o = new THREE.Mesh(hullOf(geo), ink);
    o.castShadow = false;
    o.receiveShadow = false;
    o.userData.ink = true;
    m.add(o);
  }
  return m;
}

// ---------------------------------------------------------------- primitives (base on y = 0)
export function box(w: number, h: number, d: number, color: string | THREE.Material, at: [number, number, number] = [0, 0, 0], line = true) {
  const g = new THREE.BoxGeometry(w, h, d);
  g.translate(0, h / 2, 0);
  const m = mesh(g, typeof color === "string" ? toon(color) : color, line);
  m.position.set(...at);
  return m;
}
export function cyl(rTop: number, rBot: number, h: number, color: string | THREE.Material, at: [number, number, number] = [0, 0, 0], seg = 10, line = true) {
  const g = new THREE.CylinderGeometry(rTop, rBot, h, seg);
  g.translate(0, h / 2, 0);
  const m = mesh(g, typeof color === "string" ? toon(color) : color, line);
  m.position.set(...at);
  return m;
}
export function blob(r: number, color: string, at: [number, number, number], squash = 1, line = true, detail = 1) {
  const g = new THREE.IcosahedronGeometry(r, detail);
  g.scale(1, squash, 1);
  const m = mesh(g, toon(color), line);
  m.position.set(...at);
  return m;
}
/** A stick from a to b (a bamboo pole, a branch, a wire). */
export function stick(a: THREE.Vector3, b: THREE.Vector3, r: number, color: string, line = true, seg = 6) {
  const len = a.distanceTo(b);
  const g = new THREE.CylinderGeometry(r, r, len, seg);
  const m = mesh(g, toon(color), line);
  m.position.copy(a).add(b).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
  return m;
}
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** A flat shape on the ground (y = lift), from [x, z] points; `holes` cut out of it. */
export function flat(pts: [number, number][], color: string | THREE.Material, lift = 0.01, holes: [number, number][][] = []) {
  const s = new THREE.Shape(pts.map(([x, z]) => new THREE.Vector2(x, -z)));
  for (const h of holes) s.holes.push(new THREE.Path(h.map(([x, z]) => new THREE.Vector2(x, -z))));
  const g = new THREE.ShapeGeometry(s, 4);
  g.rotateX(-Math.PI / 2);
  const mat = typeof color === "string" ? toon(color, { offset: Math.round(lift * 100) }) : color;
  const m = new THREE.Mesh(g, mat);
  m.position.y = lift;
  m.receiveShadow = true;
  return m;
}
export function ellipse(cx: number, cz: number, a: number, b: number, n = 48): [number, number][] {
  return Array.from({ length: n }, (_, i) => {
    const t = (i / n) * Math.PI * 2;
    return [cx + a * Math.cos(t), cz + b * Math.sin(t)] as [number, number];
  });
}

// ---------------------------------------------------------------- roofs
/** A gable roof over a w x d footprint at height h: ridge along x, slopes front (+z) and back. */
export function gable(w: number, d: number, h: number, rise: number, oh: number, mat: THREE.Material, gableMat: THREE.Material) {
  const g = new THREE.Group();
  const half = d / 2 + oh;
  const ang = Math.atan2(rise, d / 2);
  for (const s of [1, -1]) {
    // from the ridge (z 0, y h + rise) down to the eave, overhanging the wall by oh
    const geo = new THREE.BoxGeometry(w + oh * 2, 0.07, half / Math.cos(ang));
    const m = mesh(geo, mat);
    m.position.set(0, h + rise - (half / 2) * Math.tan(ang) + 0.035, (s * half) / 2);
    m.rotation.x = s * ang;
    g.add(m);
  }
  // the gable ends: wall-coloured triangles
  const tri = new THREE.Shape([new THREE.Vector2(-d / 2, 0), new THREE.Vector2(d / 2, 0), new THREE.Vector2(0, rise)]);
  for (const s of [1, -1]) {
    const geo = new THREE.ExtrudeGeometry(tri, { depth: 0.08, bevelEnabled: false });
    geo.rotateY(Math.PI / 2);
    const m = mesh(geo, gableMat);
    m.position.set(s * (w / 2) - (s > 0 ? 0.08 : 0), h, 0);
    g.add(m);
  }
  return g;
}

/** A lean-to: one slab from height hb at the back (-z) to hf at the front, overhanging oh. */
export function leanTo(w: number, d: number, hb: number, hf: number, oh: number, mat: THREE.Material) {
  const len = Math.hypot(d + oh * 2, hb - hf);
  const geo = new THREE.BoxGeometry(w + oh * 2, 0.07, len);
  const m = mesh(geo, mat);
  m.position.set(0, (hb + hf) / 2, 0);
  m.rotation.x = Math.atan2(hb - hf, d + oh * 2);
  return m;
}

// ---------------------------------------------------------------- buildings
export type HouseP = {
  w?: number; d?: number; h?: number; wall?: string; roof?: "tin" | "rust" | "blue" | "thatch";
  door?: number; windows?: number[]; veranda?: number; plinth?: number; shop?: boolean;
  /** hollow, with an open doorway, so a camera can stand inside (its floor is the plinth top) */
  inside?: boolean;
};
export const roofMat = (k: HouseP["roof"]) => {
  if (k === "thatch") return toon(PAL.thatch, { map: striped("thatch", "#ffffff", "#d9c6a0", 2, 3), key: "thatch" });
  const c = k === "rust" ? PAL.tinRust : k === "blue" ? PAL.tinBlue : PAL.tin;
  return toon(c, { map: striped("tin", "#ffffff", "#c9d0d4", 6, 1), key: "tin" });
};

export function house(p: HouseP) {
  const w = p.w ?? 7, d = p.d ?? 4.5, h = p.h ?? 2.5, pl = p.plinth ?? 0.35;
  const g = new THREE.Group();
  const wall = toon(p.wall ?? PAL.wall);
  g.add(box(w + 0.3, pl, d + 0.3, PAL.plinth));
  const dx = p.door ?? 0;
  if (p.inside) {
    // four walls, the front one with a doorway; a lime-washed inside; the roof's underside is the ceiling
    const t = 0.12, wh = h - pl, inner = toon("#fff1d2"); // lime wash, a shade lighter: the room is lit by the sky alone
    const slab = (sw: number, sh: number, sd: number, at: [number, number, number], m: THREE.Material) => g.add(box(sw, sh, sd, m, at));
    slab(w, wh, t, [0, pl, -d / 2 + t / 2], wall);
    for (const s of [-1, 1]) slab(t, wh, d, [(s * (w - t)) / 2, pl, 0], wall);
    const dl = dx - 0.5, dr = dx + 0.5;
    slab(dl + w / 2, wh, t, [(-w / 2 + dl) / 2, pl, d / 2 - t / 2], wall);
    slab(w / 2 - dr, wh, t, [(dr + w / 2) / 2, pl, d / 2 - t / 2], wall);
    slab(1.0, wh - 1.9, t, [dx, pl + 1.9, d / 2 - t / 2], wall);
    // the lime wash: thin panels just inside each wall (back, sides, front either side of the door)
    // (6 cm thick, so the walls' ink, pushed out in screen space, cannot show through at a grazing angle)
    const k = 0.06;
    g.add(box(w - 2 * t - 2 * k, wh - 0.02, k, inner, [0, pl, -d / 2 + t + k / 2], false));
    for (const s of [-1, 1]) g.add(box(k, wh - 0.02, d - 2 * t - 2 * k, inner, [s * (w / 2 - t - k / 2), pl, 0], false));
    g.add(box(dl + w / 2 - t, wh - 0.02, k, inner, [(-w / 2 + t + dl) / 2, pl, d / 2 - t - k / 2], false));
    g.add(box(w / 2 - t - dr, wh - 0.02, k, inner, [(dr + w / 2 - t) / 2, pl, d / 2 - t - k / 2], false));
    g.add(box(w - 2 * t, 0.012, d - 2 * t, toon(PAL.clay), [0, pl, 0], false)); // a clay floor
    // the door leaf, swung right open, flat against the outside of the front wall (out of the room's way)
    g.add(box(0.92, 1.85, 0.05, PAL.door, [dl - 0.48, pl, d / 2 + 0.03], true));
    g.add(box(1.15, 0.12, 0.1, PAL.woodDark, [dx, pl + 1.85, d / 2 + 0.04]));
    // windows from the inside: a pale panel, bars and a frame (the outside keeps its own below)
    for (const wx of p.windows ?? [-w / 3.2, w / 3.2]) {
      g.add(box(0.8, 0.75, 0.02, "#b9dbe6", [wx, pl + 0.75, d / 2 - t - 0.02], false));
      for (const bx of [-0.2, 0, 0.2]) g.add(box(0.04, 0.75, 0.04, PAL.woodDark, [wx + bx, pl + 0.75, d / 2 - t - 0.05], false));
      g.add(box(1.0, 0.08, 0.08, PAL.woodDark, [wx, pl + 0.7, d / 2 - t - 0.05], false));
    }
  } else g.add(box(w, h - pl, d, wall, [0, pl, 0]));
  const rm = roofMat(p.roof);
  g.add(gable(w, d, h, p.roof === "thatch" ? 1.3 : 0.95, 0.45, rm, wall));
  // the door and windows on the front (+z)
  if (p.inside) {
    // the doorway is open: nothing to add outside
  } else if (p.shop) {
    g.add(box(w * 0.7, h - pl - 0.5, 0.06, PAL.door, [dx, pl + 0.05, d / 2 + 0.01], false));
    g.add(box(w * 0.75, 0.12, 0.12, PAL.woodDark, [dx, h - 0.45, d / 2 + 0.05]));
  } else {
    g.add(box(0.95, 1.85, 0.06, PAL.door, [dx, pl, d / 2 + 0.01], false));
    g.add(box(1.15, 0.12, 0.1, PAL.woodDark, [dx, pl + 1.85, d / 2 + 0.04]));
  }
  const winMat = toon(PAL.glass, { glow: PAL.windowLit });
  for (const wx of p.windows ?? [-w / 3.2, w / 3.2]) {
    g.add(box(0.8, 0.75, 0.05, winMat, [wx, pl + 0.75, d / 2 + 0.01], false));
    g.add(box(1.0, 0.1, 0.1, PAL.woodDark, [wx, pl + 0.68, d / 2 + 0.05]));
    g.add(box(1.0, 0.1, 0.1, PAL.woodDark, [wx, pl + 1.52, d / 2 + 0.05]));
    for (const bx of [-0.2, 0, 0.2]) g.add(box(0.04, 0.75, 0.04, PAL.woodDark, [wx + bx, pl + 0.75, d / 2 + 0.05], false));
  }
  if (p.veranda) {
    const v = p.veranda;
    g.add(box(w + 0.3, pl * 0.8, v, PAL.plinth, [0, 0, d / 2 + v / 2 + 0.15]));
    const lt = leanTo(w + 0.2, v, h - 0.05, h - 0.55, 0.3, rm);
    lt.position.z = d / 2 + v / 2;
    g.add(lt);
    for (const px of [-w / 2 + 0.2, 0, w / 2 - 0.2]) g.add(cyl(0.07, 0.08, h - 0.5, PAL.bamboo, [px, pl * 0.8, d / 2 + v - 0.05], 7));
  }
  return g;
}

/** Karim's tea stall: bamboo posts, a tin awning, the counter (its own object, so someone can stand
 * behind it), shelves of jars, a clay stove with the kettle, a hanging banana bunch, two benches. */
export function stall(p: { w?: number; d?: number } = {}) {
  const w = p.w ?? 4.2, d = p.d ?? 3;
  const g = new THREE.Group();
  const bamboo = toon(PAL.bamboo);
  g.add(box(w + 0.2, 0.18, d + 0.2, PAL.clayDark));
  // back wall: a woven bamboo mat; side half walls
  const mat = toon(PAL.bamboo, { map: striped("mat", "#ffffff", "#efe4c6", 10, 6), key: "mat" });
  g.add(box(w, 2.6, 0.08, mat, [0, 0.18, -d / 2]));
  for (const s of [-1, 1]) g.add(box(0.08, 1.1, d, mat, [(s * w) / 2, 0.18, 0]));
  for (const [x, z] of [[-w / 2, d / 2], [w / 2, d / 2], [-w / 2, -d / 2], [w / 2, -d / 2]] as [number, number][])
    g.add(cyl(0.075, 0.085, z > 0 ? 2.75 : 2.85, bamboo, [x, 0.18, z], 8));
  const rm = roofMat("rust");
  const lt = leanTo(w + 0.4, d + 0.9, 3.05, 2.75, 0.2, rm);
  lt.position.z = 0.45;
  g.add(lt);
  // a blank signboard (no lettering) under the awning
  g.add(box(2.4, 0.42, 0.06, PAL.sign, [0, 2.32, d / 2 + 0.08]));
  g.add(box(2.5, 0.05, 0.08, PAL.shimul, [0, 2.3, d / 2 + 0.09], false));
  g.add(box(2.5, 0.05, 0.08, PAL.shimul, [0, 2.72, d / 2 + 0.09], false));
  // shelves and jars at the back
  for (const y of [1.25, 1.75]) {
    g.add(box(w - 0.5, 0.05, 0.35, PAL.woodDark, [0, y, -d / 2 + 0.25]));
    for (let i = 0; i < 6; i++) {
      const x = -w / 2 + 0.6 + i * ((w - 1.2) / 5);
      g.add(cyl(0.09, 0.09, 0.26, i % 2 ? PAL.cloth3 : PAL.wallBlue, [x, y + 0.05, -d / 2 + 0.25], 10));
    }
  }
  // clay stove (unun) with the kettle, inside left
  g.add(cyl(0.28, 0.34, 0.5, PAL.brick, [-w / 2 + 0.6, 0.18, -0.2], 12));
  const kettle = new THREE.LatheGeometry([V(0, 0, 0), V(0.17, 0, 0), V(0.2, 0.12, 0), V(0.15, 0.26, 0), V(0.05, 0.3, 0), V(0, 0.32, 0)].map((v) => new THREE.Vector2(v.x, v.y)), 14);
  const k = mesh(kettle, toon(PAL.steel));
  k.position.set(-w / 2 + 0.6, 0.68, -0.2);
  g.add(k);
  // hanging banana bunch and snack packets at the front
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2;
    const c = new THREE.CapsuleGeometry(0.035, 0.16, 3, 6);
    const m = mesh(c, toon(PAL.cloth3), false);
    m.position.set(-w / 2 + 0.35 + Math.cos(a) * 0.08, 2.05 + (i % 3) * 0.06, d / 2 - 0.1 + Math.sin(a) * 0.08);
    m.rotation.z = 0.3 * Math.cos(a);
    g.add(m);
  }
  for (let i = 0; i < 6; i++) g.add(box(0.16, 0.22, 0.03, [PAL.cloth1, PAL.cloth2, PAL.cloth4][i % 3], [w / 2 - 0.4 - i * 0.2, 1.95, d / 2 - 0.05], false));
  // the night bulb
  const bulb = blob(0.07, PAL.bulb, [0.2, 2.45, d / 2 - 0.3], 1, false, 1);
  (bulb.material as THREE.MeshToonMaterial) = toon(PAL.bulb, { glow: "#fff4c0" });
  bulb.userData.bulb = true;
  g.add(bulb);
  return g;
}

export function counter(p: { w?: number } = {}) {
  const w = p.w ?? 3.6;
  const g = new THREE.Group();
  g.add(box(w, 0.95, 0.55, PAL.woodLight, [0, 0, 0]));
  g.add(box(w + 0.12, 0.08, 0.68, PAL.woodDark, [0, 0.95, 0]));
  for (const x of [-w / 3, 0, w / 3]) g.add(box(0.05, 0.85, 0.02, PAL.wood, [x, 0.05, 0.28], false));
  // jars and glasses on top
  for (let i = 0; i < 4; i++) g.add(cyl(0.1, 0.1, 0.3, PAL.wallBlue, [-w / 2 + 0.35 + i * 0.28, 1.03, -0.1], 12));
  for (let i = 0; i < 4; i++) g.add(cyl(0.04, 0.035, 0.09, PAL.windowLit, [0.4 + i * 0.14, 1.03, 0.12], 8, false));
  return g;
}

export function bench(p: { w?: number } = {}) {
  const w = p.w ?? 2.2;
  const g = new THREE.Group();
  g.add(box(w, 0.07, 0.38, PAL.woodLight, [0, 0.45, 0]));
  for (const x of [-w / 2 + 0.15, w / 2 - 0.15]) for (const z of [-0.13, 0.13]) g.add(box(0.07, 0.45, 0.07, PAL.wood, [x, 0, z], false));
  return g;
}

/** A rope cot (khatiya / charpoy). */
export function cot() {
  const g = new THREE.Group();
  g.add(box(1.9, 0.08, 0.95, toon(PAL.hay, { map: striped("mat", "#ffffff", "#d8c49a", 6, 3), key: "rope" }), [0, 0.42, 0]));
  for (const x of [-0.9, 0.9]) for (const z of [-0.43, 0.43]) g.add(cyl(0.045, 0.05, 0.5, PAL.wood, [x, 0, z], 6));
  return g;
}

/** Many blobs of one colour as one mesh: [x, y, z, r, squash] each. */
export function blobs(list: [number, number, number, number, number?][], color: string, detail = 1, line = true, stretch: [number, number, number] = [1, 1, 1]) {
  const geos = list.map(([x, y, z, r, sq]) => {
    const g = new THREE.IcosahedronGeometry(r, detail);
    g.scale(stretch[0], (sq ?? 1) * stretch[1], stretch[2]);
    g.translate(x, y, z);
    return g;
  });
  return mesh(mergeGeometries(geos)!, toon(color), line);
}

// ---------------------------------------------------------------- vegetation
export function tree(p: { s?: number; seed?: number; dark?: boolean } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 1);
  const g = new THREE.Group();
  const th = 2.2 * s;
  g.add(cyl(0.16 * s, 0.24 * s, th, PAL.wood, [0, 0, 0], 8));
  const a1: [number, number, number, number, number][] = [], a2: typeof a1 = [];
  const n = 5 + Math.floor(r() * 3);
  for (let i = 0; i < n; i++) {
    const a = r() * Math.PI * 2, rr = (0.6 + r() * 0.9) * s;
    (i % 2 || p.dark ? a2 : a1).push([Math.cos(a) * rr, th + (0.5 + r() * 1.3) * s, Math.sin(a) * rr, (1.1 + r() * 0.6) * s, 0.85]);
  }
  a1.push([0, th + 1.9 * s, 0, 1.4 * s, 0.85]);
  g.add(blobs(a1, PAL.leaf));
  if (a2.length) g.add(blobs(a2, PAL.leafDark));
  return g;
}

export function palm(p: { s?: number; seed?: number; lean?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 2);
  const g = new THREE.Group();
  const h = (6 + r() * 2.5) * s, lean = (p.lean ?? r() * 1.4) * s, la = r() * Math.PI * 2;
  const top = V(Math.cos(la) * lean, h, Math.sin(la) * lean);
  const curve = new THREE.QuadraticBezierCurve3(V(0, 0, 0), V(top.x * 0.2, h * 0.55, top.z * 0.2), top);
  const trunk = new THREE.TubeGeometry(curve, 10, 0.15 * s, 7, false);
  g.add(mesh(trunk, toon(PAL.woodLight, { map: striped("thatch", "#ffffff", "#c9a982", 1, 8), key: "palm" })));
  const fronds = 9;
  for (let i = 0; i < fronds; i++) {
    const a = (i / fronds) * Math.PI * 2 + r() * 0.3;
    const len = (2.4 + r() * 0.8) * s;
    const leaf = new THREE.PlaneGeometry(len, 0.55 * s, 8, 1);
    const pos = leaf.getAttribute("position") as THREE.BufferAttribute;
    for (let k = 0; k < pos.count; k++) {
      const x = pos.getX(k) + len / 2; // 0..len from the crown
      const y = pos.getY(k);
      pos.setXYZ(k, x, -0.25 * (x * x) / len + 0.25 * x, y * (1 - (x / len) * 0.8));
    }
    leaf.rotateX(Math.PI / 2);
    leaf.computeVertexNormals();
    const m = mesh(leaf, toon(i % 2 ? PAL.palm : PAL.leafDark, { side: THREE.DoubleSide }), false);
    m.position.copy(top);
    m.rotation.y = a;
    m.rotation.z = -0.25 - r() * 0.3;
    g.add(m);
  }
  for (let i = 0; i < 3; i++) g.add(blob(0.16 * s, PAL.woodDark, [top.x + Math.cos(i * 2.1) * 0.2, h - 0.25, top.z + Math.sin(i * 2.1) * 0.2], 1, false, 0));
  return g;
}

export function banana(p: { s?: number; seed?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 3);
  const g = new THREE.Group();
  const h = (1.6 + r() * 0.5) * s;
  g.add(cyl(0.11 * s, 0.15 * s, h, PAL.leafLight, [0, 0, 0], 8));
  const leafShape = new THREE.Shape();
  leafShape.moveTo(0, 0);
  leafShape.quadraticCurveTo(0.35, 0.8, 0, 1.6);
  leafShape.quadraticCurveTo(-0.35, 0.8, 0, 0);
  for (let i = 0; i < 6; i++) {
    const geo = new THREE.ShapeGeometry(leafShape, 6);
    geo.scale(s, s, s);
    const m = mesh(geo, toon(i % 2 ? PAL.banana : PAL.leafLight, { side: THREE.DoubleSide }), false);
    m.position.set(0, h - 0.05, 0);
    m.rotation.order = "YXZ";
    m.rotation.y = (i / 6) * Math.PI * 2 + r() * 0.4;
    m.rotation.x = -0.5 - r() * 0.5;
    g.add(m);
  }
  return g;
}

/** The para's namesake: a tall shimul (silk-cotton) tree in bloom, nearly leafless: a buttressed
 * trunk, horizontal tiers of branches, red flowers clustered along them. */
export function shimul(p: { s?: number; seed?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 4);
  const g = new THREE.Group();
  const h = 9 * s;
  g.add(cyl(0.2 * s, 0.36 * s, h, PAL.woodLight, [0, 0, 0], 10));
  for (let k = 0; k < 4; k++) {
    const a = (k / 4) * Math.PI * 2 + 0.4;
    g.add(stick(V(Math.cos(a) * 0.55 * s, 0, Math.sin(a) * 0.55 * s), V(0, 1.3 * s, 0), 0.12 * s, PAL.woodLight));
  }
  const red: [number, number, number, number, number][] = [], dark: typeof red = [], green: typeof red = [];
  const tiers: [number, number][] = [[4.6, 3.6], [6.3, 2.9], [7.8, 2.0], [8.9, 1.1]];
  for (const [ti, [y, len]] of tiers.entries()) {
    const n = 5;
    for (let k = 0; k < n; k++) {
      const a = (k / n) * Math.PI * 2 + ti * 0.7 + r() * 0.3;
      const L = len * (0.8 + r() * 0.35) * s;
      const end = V(Math.cos(a) * L, (y + 0.35) * s, Math.sin(a) * L);
      g.add(stick(V(0, y * s, 0), end, 0.06 * s, PAL.woodLight, true, 5));
      for (let f = 0; f < 9; f++) {
        const t = 0.35 + r() * 0.75;
        const pt = [end.x * t + (r() - 0.5) * 0.6 * s, (y + 0.35 * t) * s + 0.12 + r() * 0.4 * s, end.z * t + (r() - 0.5) * 0.6 * s, (0.2 + r() * 0.14) * s, 0.8] as [number, number, number, number, number];
        (r() < 0.62 ? red : r() < 0.75 ? dark : green).push(pt);
      }
    }
  }
  g.add(blobs(red, PAL.shimul, 1));
  g.add(blobs(dark, PAL.shimulDark, 1));
  if (green.length) g.add(blobs(green, PAL.leafLight, 1));
  return g;
}

export function bamboo(p: { s?: number; seed?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 5);
  const g = new THREE.Group();
  const leaf: [number, number, number, number, number][] = [], leaf2: typeof leaf = [];
  for (let i = 0; i < 12; i++) {
    const x = (r() - 0.5) * 1.4, z = (r() - 0.5) * 1.4, h = (6.5 + r() * 3) * s;
    const top = V(x * 2.6 + (r() - 0.5) * 1.2, h, z * 2.6 + (r() - 0.5) * 1.2);
    g.add(stick(V(x, 0, z), top, 0.055, i % 3 ? PAL.bamboo : PAL.bambooDark, false, 6));
    for (let k = 0; k < 3; k++) {
      const t = 0.62 + k * 0.17;
      (k % 2 ? leaf : leaf2).push([x + (top.x - x) * t + (r() - 0.5) * 0.9, h * t + (r() - 0.5) * 0.5, z + (top.z - z) * t + (r() - 0.5) * 0.9, (0.75 + r() * 0.35) * s, 1.25]);
    }
  }
  g.add(blobs(leaf, PAL.leafLight, 1));
  g.add(blobs(leaf2, PAL.leaf, 1));
  return g;
}

export function bush(p: { s?: number; seed?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 6);
  const g = new THREE.Group();
  for (let i = 0; i < 3; i++) g.add(blob((0.45 + r() * 0.3) * s, i % 2 ? PAL.leafDark : PAL.leaf, [(r() - 0.5) * 0.9 * s, 0.35 * s, (r() - 0.5) * 0.6 * s], 0.8));
  return g;
}

/** A grass tuft and a couple of stones: small detail along road edges and yards. */
export function tuft(p: { s?: number; seed?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 9);
  const g = new THREE.Group();
  const geos: THREE.BufferGeometry[] = [];
  for (let i = 0; i < 5; i++) {
    const c = new THREE.ConeGeometry(0.05 * s, (0.3 + r() * 0.25) * s, 4);
    c.rotateZ((r() - 0.5) * 0.7);
    c.rotateX((r() - 0.5) * 0.5);
    c.translate((r() - 0.5) * 0.25 * s, 0.15 * s, (r() - 0.5) * 0.25 * s);
    geos.push(c);
  }
  g.add(mesh(mergeGeometries(geos)!, toon(r() < 0.5 ? PAL.grassDark : PAL.leafDark), false));
  return g;
}
export function stone(p: { s?: number; seed?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 10);
  return blobs([[0, 0.04 * s, 0, (0.09 + r() * 0.08) * s, 0.55], [0.22 * s, 0.03 * s, 0.1 * s, 0.06 * s, 0.6]], "#a99d8a", 0, true);
}

// ---------------------------------------------------------------- things
export function haystack(p: { s?: number } = {}) {
  const s = p.s ?? 1;
  const g = new THREE.Group();
  const hm = toon(PAL.hay, { map: striped("thatch", "#ffffff", "#e8d49a", 3, 4), key: "hay" });
  g.add(cyl(1.0 * s, 1.1 * s, 1.3 * s, hm, [0, 0, 0], 16));
  const cone = new THREE.ConeGeometry(1.15 * s, 1.5 * s, 16);
  cone.translate(0, 0.75 * s + 1.3 * s, 0);
  g.add(mesh(cone, hm));
  g.add(cyl(0.04, 0.04, 3.6 * s, PAL.wood, [0, 0, 0], 6));
  return g;
}

export function tubewell() {
  const g = new THREE.Group();
  g.add(box(1.3, 0.15, 1.3, PAL.concrete));
  g.add(cyl(0.07, 0.08, 0.95, PAL.iron, [0, 0.15, 0], 10));
  g.add(cyl(0.11, 0.11, 0.32, PAL.iron, [0, 1.0, 0], 10));
  g.add(stick(V(0, 1.25, 0), V(0, 1.4, -0.55), 0.025, PAL.iron));
  const spout = stick(V(0, 1.05, 0), V(0, 1.02, 0.28), 0.04, PAL.iron);
  g.add(spout);
  // two clay pitchers (kolshi)
  for (const [x, z] of [[0.45, 0.35], [-0.5, 0.4]] as [number, number][]) {
    const k = new THREE.LatheGeometry([[0, 0], [0.13, 0.02], [0.2, 0.15], [0.16, 0.3], [0.08, 0.36], [0.1, 0.42]].map(([a, b]) => new THREE.Vector2(a, b)), 12);
    const m = mesh(k, toon(PAL.brick));
    m.position.set(x, 0.15, z);
    g.add(m);
  }
  return g;
}

export function clothesline(p: { len?: number } = {}) {
  const len = p.len ?? 5;
  const g = new THREE.Group();
  for (const x of [-len / 2, len / 2]) g.add(cyl(0.04, 0.05, 1.9, PAL.bambooDark, [x, 0, 0], 6));
  g.add(stick(V(-len / 2, 1.82, 0), V(len / 2, 1.82, 0), 0.012, PAL.ink, false, 4));
  const cols = [PAL.cloth1, PAL.cloth3, PAL.cloth2, PAL.cloth4];
  for (let i = 0; i < 4; i++) {
    const w = 0.7 + (i % 2) * 0.3;
    const m = box(w, 0.9 - (i % 2) * 0.25, 0.02, cols[i], [-len / 2 + 0.8 + i * (len - 1.4) / 3.2, 0.92 + (i % 2) * 0.25, 0], false);
    g.add(m);
  }
  return g;
}

export function boat() {
  const g = new THREE.Group();
  const sh = new THREE.Shape();
  sh.moveTo(-2, 0.2);
  sh.quadraticCurveTo(0, -0.45, 2, 0.2);
  sh.lineTo(2, 0.35);
  sh.lineTo(-2, 0.35);
  sh.closePath();
  const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.8, bevelEnabled: false });
  geo.translate(0, 0, -0.4);
  g.add(mesh(geo, toon(PAL.woodDark)));
  g.add(box(3.6, 0.04, 0.7, PAL.woodLight, [0, 0.28, 0], false));
  return g;
}

export function lily(p: { seed?: number } = {}) {
  const r = rng(p.seed ?? 7);
  const g = new THREE.Group();
  for (let i = 0; i < 6; i++) {
    const c = new THREE.CircleGeometry(0.22 + r() * 0.12, 10);
    c.rotateX(-Math.PI / 2);
    const m = new THREE.Mesh(c, toon(i % 3 ? PAL.leafLight : PAL.leaf, { offset: 3 }));
    m.position.set((r() - 0.5) * 2.2, 0.02, (r() - 0.5) * 2.2);
    g.add(m);
  }
  g.add(blob(0.08, PAL.wallPink, [0.2, 0.08, 0.1], 0.6, false, 0));
  return g;
}

export function drum() {
  return cyl(0.3, 0.3, 0.85, PAL.wallBlue, [0, 0, 0], 14);
}
export function sacks() {
  const g = new THREE.Group();
  for (const [x, z, y] of [[0, 0, 0], [0.55, 0.05, 0], [0.28, 0.02, 0.42]] as [number, number, number][]) g.add(blob(0.3, PAL.hay, [x, y + 0.25, z], 0.75, true, 1));
  return g;
}
export function coop() {
  const g = new THREE.Group();
  g.add(box(1.2, 0.8, 0.9, toon(PAL.bamboo, { map: striped("mat", "#ffffff", "#efe4c6", 4, 3), key: "matc" })));
  g.add(gable(1.2, 0.9, 0.8, 0.4, 0.12, roofMat("thatch"), toon(PAL.bamboo)));
  return g;
}
/** A rickshaw-van: a flat wooden bed on three wheels, parked. */
export function van() {
  const g = new THREE.Group();
  g.add(box(1.9, 0.08, 1.1, PAL.woodLight, [0, 0.62, -0.2]));
  for (const x of [-0.6, 0.6]) {
    const wgeo = new THREE.TorusGeometry(0.32, 0.035, 6, 18);
    const m = mesh(wgeo, toon(PAL.ink), false);
    m.position.set(x, 0.33, 0.37);
    g.add(m);
    const m2 = m.clone();
    m2.position.z = -0.77;
    g.add(m2);
  }
  g.add(stick(V(-0.95, 0.62, -0.2), V(-1.6, 1.05, -0.2), 0.025, PAL.cloth2));
  g.add(box(0.3, 0.05, 0.2, PAL.ink, [-1.6, 1.05, -0.2], false));
  return g;
}

/** A concrete electric pole; `wireTo` lists the next poles (world offsets) wires run to. */
export function pole() {
  const g = new THREE.Group();
  g.add(box(0.2, 7.2, 0.2, PAL.concrete));
  g.add(box(1.4, 0.1, 0.1, PAL.concrete, [0, 6.8, 0]));
  for (const x of [-0.6, 0, 0.6]) g.add(cyl(0.04, 0.04, 0.14, PAL.steel, [x, 6.9, 0], 6, false));
  return g;
}

export function fenceRun(len: number, kind: "bamboo" | "mat" = "bamboo") {
  const g = new THREE.Group();
  if (kind === "mat") {
    g.add(box(len, 1.25, 0.06, toon(PAL.bamboo, { map: striped("mat", "#ffffff", "#efe4c6", Math.max(1, len / 0.7), 3), key: `mat${Math.round(len)}` })));
    for (let x = -len / 2; x <= len / 2 + 1e-6; x += Math.max(len / Math.ceil(len / 1.8), 0.5)) g.add(cyl(0.045, 0.05, 1.4, PAL.bambooDark, [x, 0, 0.05], 6));
    return g;
  }
  const geos: THREE.BufferGeometry[] = [];
  const n = Math.max(2, Math.round(len / 0.32));
  for (let i = 0; i <= n; i++) {
    const c = new THREE.CylinderGeometry(0.035, 0.04, 1.15 + (i % 2) * 0.12, 5);
    c.translate(-len / 2 + (i * len) / n, (1.15 + (i % 2) * 0.12) / 2, 0);
    geos.push(c);
  }
  for (const y of [0.45, 0.9]) {
    const rail = new THREE.CylinderGeometry(0.03, 0.03, len, 5);
    rail.rotateZ(Math.PI / 2);
    rail.translate(0, y, 0.05);
    geos.push(rail);
  }
  g.add(mesh(mergeGeometries(geos)!, toon(PAL.bamboo)));
  return g;
}

/** Brick ghat steps down into a pond: `steps` steps from the ground (y 0) to `depth` below. */
export function ghat(p: { w?: number; steps?: number; depth?: number; run?: number } = {}) {
  const w = p.w ?? 3.4, n = p.steps ?? 6, depth = p.depth ?? 0.9, run = p.run ?? 0.45;
  const g = new THREE.Group();
  const brick = toon(PAL.brick, { map: striped("brick", "#ffffff", "#d9b3a8", 2, 1), key: "brick" });
  const rise = depth / n;
  for (let i = 0; i < n; i++) {
    const top = -i * rise;
    const geo = new THREE.BoxGeometry(w, 0.6, run);
    geo.translate(0, top - 0.3, i * run + run / 2);
    g.add(mesh(geo, brick));
  }
  // side walls and the two brick seats on the top
  for (const s of [-1, 1]) {
    const geo = new THREE.BoxGeometry(0.35, 0.95, n * run + 0.5);
    geo.translate(s * (w / 2 + 0.17), -0.35, (n * run) / 2 - 0.1);
    g.add(mesh(geo, toon(PAL.brickDark)));
    g.add(box(1.4, 0.45, 0.55, brick, [s * (w / 2 + 0.9), 0, -0.35]));
  }
  return g;
}

/** A pond: a hole in the ground with a sloped mud bank down to the water. Returns the bank and the
 * water; the ground builder cuts the hole (see world.ts). */
export function pond(a: number, b: number, depth = 1.0) {
  const g = new THREE.Group();
  const n = 64, inset = 1.4;
  const pos: number[] = [];
  const idx: number[] = [];
  for (let i = 0; i < n; i++) {
    const t = (i / n) * Math.PI * 2;
    pos.push(a * Math.cos(t), 0.005, b * Math.sin(t));
    pos.push((a - inset) * Math.cos(t), -depth, (b - inset) * Math.sin(t));
  }
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    idx.push(i * 2, j * 2, i * 2 + 1, j * 2, j * 2 + 1, i * 2 + 1);
  }
  const bank = new THREE.BufferGeometry();
  bank.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  bank.setIndex(idx);
  bank.computeVertexNormals();
  const bm = new THREE.Mesh(bank, toon(PAL.mud, { side: THREE.DoubleSide }));
  bm.receiveShadow = true;
  g.add(bm);
  const wg = new THREE.ShapeGeometry(new THREE.Shape(ellipse(0, 0, a - 0.7, b - 0.7).map(([x, z]) => new THREE.Vector2(x, -z))), 4);
  wg.rotateX(-Math.PI / 2);
  const wm = new THREE.Mesh(wg, toon(PAL.water, { map: striped("ripples", "#ffffff", "#a8dbe4", a / 3, b / 3), key: "water" }));
  wm.position.y = -depth * 0.55;
  wm.receiveShadow = true;
  g.add(wm);
  return g;
}

/** Paddy: a green field with lighter rows and raised earth ridges (ail) around it. */
export function paddy(w: number, d: number) {
  const g = new THREE.Group();
  const m = flat([[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]],
    toon(PAL.verge, { map: striped("rows", "#ffffff", "#d7efb0", 1, d / 1.2), key: `paddy${Math.round(d)}`, offset: 2 }), 0.02);
  g.add(m);
  for (const s of [-1, 1]) {
    g.add(box(w, 0.25, 0.5, PAL.grassDark, [0, 0, (s * d) / 2], false));
    g.add(box(0.5, 0.25, d, PAL.grassDark, [(s * w) / 2, 0, 0], false));
  }
  return g;
}
