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
// ---------------------------------------------------------------- painted textures
// The reference channels paint their backgrounds: leaves in clusters, a ground with patches, pebbles and
// tufts, no flat colour anywhere. These canvas textures give the low-poly para that painted surface
// (drawn once per colour, a few ms each on the CPU).
const shade = (hex: string, dl: number, ds = 0) => {
  const c = new THREE.Color(hex), hsl = { h: 0, s: 0, l: 0 };
  c.getHSL(hsl);
  return "#" + new THREE.Color().setHSL(hsl.h, Math.min(1, Math.max(0, hsl.s + ds)), Math.min(1, Math.max(0, hsl.l + dl))).getHexString();
};
/** Draws `fn` at (x, y) and at its wrapped copies, so a tile repeats without seams. */
function wrapDraw(size: number, x: number, y: number, r: number, fn: (x: number, y: number) => void) {
  for (const dx of [-size, 0, size]) for (const dy of [-size, 0, size]) {
    const X = x + dx, Y = y + dy;
    if (X + r > 0 && X - r < size && Y + r > 0 && Y - r < size) fn(X, Y);
  }
}
function canvasTex(c: HTMLCanvasElement) {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
const paintCache = new Map<string, THREE.Texture>();
/** Foliage: hundreds of small leaves in four tones of `base`, darker gaps between the clusters. */
export function leafTex(base: string, seed = 7) {
  const key = `leaf|${base}|${seed}`;
  let t = paintCache.get(key);
  if (t) return t;
  const S = 256, c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!, r = rng(seed);
  g.fillStyle = shade(base, -0.16, 0.02);
  g.fillRect(0, 0, S, S);
  const tones = [shade(base, -0.09), base, shade(base, 0.07, -0.03), shade(base, 0.15, -0.06)];
  for (let i = 0; i < 1500; i++) {
    const x = r() * S, y = r() * S, w = 5 + r() * 7, h = 2.5 + r() * 3.5, a = r() * Math.PI;
    // lighter leaves gather in clusters (the sunlit tops of clumps)
    const clump = (Math.sin(x * 0.045 + seed) + Math.cos(y * 0.05 - seed)) * 0.5 + 0.5;
    g.fillStyle = tones[Math.min(3, Math.floor(r() * 2 + clump * 2.2))];
    wrapDraw(S, x, y, w, (X, Y) => { g.beginPath(); g.ellipse(X, Y, w, h, a, 0, Math.PI * 2); g.fill(); });
  }
  t = canvasTex(c);
  paintCache.set(key, t);
  return t;
}
/** Ground: soft patches lighter and darker than `base`, speckle, and (dirt) pebbles or (grass) blades. */
export function groundTex(base: string, seed = 11) {
  const key = `ground|${base}|${seed}`;
  let t = paintCache.get(key);
  if (t) return t;
  const S = 512, c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!, r = rng(seed);
  const col = new THREE.Color(base), grass = col.g > col.r * 1.08;
  g.fillStyle = base;
  g.fillRect(0, 0, S, S);
  for (let i = 0; i < 110; i++) {
    const x = r() * S, y = r() * S, rad = 30 + r() * 90, dl = (r() - 0.5) * (grass ? 0.2 : 0.16);
    wrapDraw(S, x, y, rad, (X, Y) => {
      const gr = g.createRadialGradient(X, Y, 0, X, Y, rad);
      gr.addColorStop(0, shade(base, dl) + "aa");
      gr.addColorStop(1, shade(base, dl) + "00");
      g.fillStyle = gr;
      g.fillRect(X - rad, Y - rad, rad * 2, rad * 2);
    });
  }
  for (let i = 0; i < 2600; i++) {
    g.fillStyle = shade(base, (r() - 0.5) * 0.22) + "cc";
    g.fillRect(r() * S, r() * S, 1 + r() * 2, 1 + r() * 2);
  }
  if (grass) {
    g.lineWidth = 1.4;
    for (let i = 0; i < 1300; i++) {
      const x = r() * S, y = r() * S, h = 4 + r() * 7, lean = (r() - 0.5) * 4;
      g.strokeStyle = shade(base, r() < 0.55 ? -0.1 - r() * 0.06 : 0.07 + r() * 0.05);
      wrapDraw(S, x, y, 12, (X, Y) => { g.beginPath(); g.moveTo(X, Y); g.lineTo(X + lean, Y - h); g.stroke(); });
    }
  } else {
    for (let i = 0; i < 360; i++) {         // three scales: grit, pebbles, a few stones
      const k = r(), x = r() * S, y = r() * S, w = k < 0.6 ? 1 + r() * 1.5 : k < 0.94 ? 2.5 + r() * 3.5 : 6 + r() * 5, h = w * (0.55 + r() * 0.3);
      wrapDraw(S, x, y, w + 2, (X, Y) => {
        g.fillStyle = shade(base, -0.17) + "aa";
        g.beginPath(); g.ellipse(X + 0.8, Y + 1, w, h, 0, 0, Math.PI * 2); g.fill();
        g.fillStyle = shade(base, 0.06 - r() * 0.12, -0.15);
        g.beginPath(); g.ellipse(X, Y, w, h, 0, 0, Math.PI * 2); g.fill();
      });
    }
    g.strokeStyle = shade(base, -0.1) + "88";
    g.lineWidth = 1;
    for (let i = 0; i < 26; i++) {           // fine cracks and scuffs
      let x = r() * S, y = r() * S;
      g.beginPath(); g.moveTo(x, y);
      for (let k = 0; k < 4; k++) { x += (r() - 0.5) * 22; y += (r() - 0.5) * 22; g.lineTo(x, y); }
      g.stroke();
    }
  }
  t = canvasTex(c);
  paintCache.set(key, t);
  return t;
}
/** A toon material painted with the ground texture of `base` (one tile every `tile` metres). */
export function groundMat(base: string, tile = 7, offset = 0) {
  const key = `ground|${base}|${tile}|${offset}`;
  const had = cache.get(key);
  if (had) return had;
  const t = groundTex(base).clone();
  t.needsUpdate = true;
  t.repeat.set(1 / tile, 1 / tile);
  const m = toon("#ffffff", { map: t, key: `ground|${base}|${tile}`, offset }) as THREE.MeshToonMaterial;
  mixGround(m, base);
  cache.set(key, m);
  return m;
}

/** The ground mixed by noise over the whole map (after anime-meadow's ground, MIT: green, sand and path
 * mixed by noise): a tile repeats every 7 m, the noise never does, so no two yards look alike. Grass gets
 * lusher patches and bare sandy ones; dirt gets damp darker patches and grass creeping in. */
function mixGround(m: THREE.MeshToonMaterial, base: string) {
  const c = new THREE.Color(base), grass = c.g > c.r * 1.08;
  const A = new THREE.Color(grass ? "#5d9a33" : "#a9b563"), B = new THREE.Color(grass ? "#cdb47c" : "#b7844f");
  const amtA = grass ? 0.75 : 0.32, amtB = grass ? 0.55 : 0.5;
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uA = { value: A };
    sh.uniforms.uB = { value: B };
    sh.uniforms.uAmt = { value: new THREE.Vector2(amtA, amtB) };
    sh.vertexShader = "varying vec3 vGw;\n" + sh.vertexShader.replace("#include <project_vertex>", "#include <project_vertex>\n  vGw = (modelMatrix * vec4(transformed, 1.0)).xyz;");
    sh.fragmentShader = `varying vec3 vGw;
uniform vec3 uA; uniform vec3 uB; uniform vec2 uAmt;
float gh(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float gn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(gh(i), gh(i + vec2(1, 0)), f.x), mix(gh(i + vec2(0, 1)), gh(i + vec2(1, 1)), f.x), f.y); }
` + sh.fragmentShader.replace("#include <map_fragment>", `#include <map_fragment>
  {
    vec2 q = vGw.xz;
    float n1 = gn(q * 0.09) * 0.62 + gn(q * 0.31 + 5.0) * 0.38;
    float n2 = gn(q * 0.045 + 17.0) * 0.7 + gn(q * 0.23 - 9.0) * 0.3;
    vec3 col = diffuseColor.rgb;
    col = mix(col, uA * (0.88 + 0.24 * gn(q * 0.9)), smoothstep(0.56, 0.8, n1) * uAmt.x);
    col = mix(col, uB * (0.9 + 0.2 * gn(q * 1.7)), smoothstep(0.64, 0.86, n2) * uAmt.y);
    col *= 0.95 + 0.1 * gn(q * 1.3 + 3.0);
    diffuseColor.rgb = col;
  }`);
  };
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
    px: { value: 2.2 },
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
  // a painted ground (patches, pebbles, blades) in metres: ShapeGeometry's uv is the shape's own x, y
  const mat = typeof color === "string" ? groundMat(color, 7, Math.round(lift * 100)) : color;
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

/** Leaf crowns: lumpy blobs (each vertex pushed in or out by a noise of its position, so shared
 * vertices move alike and nothing cracks) painted with leafTex, the leaves the same size on every
 * blob; no ink, the way painted backgrounds draw trees. [x, y, z, r, squash] each. */
export function foliage(list: [number, number, number, number, number?][], color: string, seed = 7, lump = 0.2) {
  const geos = list.map(([x, y, z, r, sq], i) => {
    // smooth (shared vertices), a little smaller than the leaves on it: the dark inside between sprays
    let g: THREE.BufferGeometry = new THREE.IcosahedronGeometry(r * 0.86, 3);
    g.deleteAttribute("uv");
    g.deleteAttribute("normal");
    g = mergeVertices(g, 1e-4);
    const pos = g.getAttribute("position") as THREE.BufferAttribute;
    const ph = seed * 1.7 + i * 2.3;
    for (let k = 0; k < pos.count; k++) {
      const px = pos.getX(k) / r, py = pos.getY(k) / r, pz = pos.getZ(k) / r;
      const n = Math.sin(px * 4.1 + ph) * Math.sin(py * 3.7 - ph) * Math.sin(pz * 4.3 + ph * 0.5)
        + 0.5 * Math.sin(px * 9.3 - py * 7.1 + pz * 8.7 + ph);
      const f = 1 + lump * n;
      pos.setXYZ(k, pos.getX(k) * f, pos.getY(k) * f, pos.getZ(k) * f);
    }
    g.scale(1, sq ?? 1, 1);
    g.translate(x, y, z);
    g.computeVertexNormals();
    return g;
  });
  const core = mesh(mergeGeometries(geos)!, toon(shade(color, -0.04)), false);   // the shade inside the crown (near the leaves' own tone: no dark holes)
  const g = new THREE.Group().add(core);
  g.add(sprays(list, color, seed));
  return g;
}

/** One spray of leaves on a transparent card: 7-9 leaves fanned from a stem (white, tinted per card). */
function sprayTex() {
  const key = "spray";
  let t = paintCache.get(key);
  if (t) return t;
  const S = 128, c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!, r = rng(5);
  g.fillStyle = "#000";
  g.fillRect(0, 0, S, S);
  for (let i = 0; i < 9; i++) {
    const a = -Math.PI / 2 + (i - 4) * 0.36 + (r() - 0.5) * 0.2, len = 30 + r() * 22;
    const x = S / 2 + Math.cos(a) * len * 0.55, y = S * 0.62 + Math.sin(a) * len * 0.55;
    g.fillStyle = "#fff";
    g.beginPath(); g.ellipse(x, y, len * 0.5, len * 0.2, a, 0, Math.PI * 2); g.fill();
  }
  t = canvasTex(c);
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  paintCache.set(key, t);
  return t;
}
const sprayMat = new THREE.MeshToonMaterial({ color: "#ffffff", gradientMap: ramp, vertexColors: true, alphaTest: 0.5, side: THREE.DoubleSide });
// a leaf that passes the alpha test is solid: the plate must not come out see-through where a card's edge is
sprayMat.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace("#include <dithering_fragment>", "#include <dithering_fragment>\n  gl_FragColor.a = 1.0;"); };
/** The crown's surface as leaf sprays (after anime-meadow's trees, MIT): cards scattered on each blob by
 * the golden angle, lit with the blob's own normal so the crown shades as one soft mass, darker inside
 * and toward the bottom, brighter on top; their ragged edges give a painted crown its outline. */
function sprays(list: [number, number, number, number, number?][], color: string, seed: number) {
  const r = rng(seed * 31 + 7), pos: number[] = [], nor: number[] = [], uv: number[] = [], col: number[] = [], idx: number[] = [];
  const base = new THREE.Color(color), tmp = new THREE.Color();
  const up = new THREE.Vector3(0, 1, 0), n = new THREE.Vector3(), t1 = new THREE.Vector3(), t2 = new THREE.Vector3();
  for (const [x, y, z, rad, sq] of list) {
    const many = Math.round(150 * rad * rad + 24);
    const turn = r() * 6.283;
    for (let i = 0; i < many; i++) {
      const v = 1 - (2 * (i + 0.5)) / many, a = turn + i * 2.39996 + (r() - 0.5) * 0.5, h = Math.sqrt(1 - v * v);
      n.set(Math.cos(a) * h, v, Math.sin(a) * h);
      const R = rad * (0.9 + r() * 0.2), size = (0.34 + r() * 0.24) * Math.max(0.6, rad * 0.45);
      const c = new THREE.Vector3(x + n.x * R, y + n.y * R * (sq ?? 1), z + n.z * R);
      t1.crossVectors(Math.abs(n.y) > 0.95 ? new THREE.Vector3(1, 0, 0) : up, n).normalize();
      t2.crossVectors(n, t1).normalize();
      const roll = r() * 6.283, cr = Math.cos(roll), sr = Math.sin(roll);
      const ax = t1.clone().multiplyScalar(cr).addScaledVector(t2, sr).multiplyScalar(size);
      const ay = t2.clone().multiplyScalar(cr).addScaledVector(t1, -sr).multiplyScalar(size);
      // a lighter top, a darker underside and a few lighter or darker leaves, as painted crowns are
      const tone = 0.86 + 0.24 * (v * 0.5 + 0.5) + (r() - 0.5) * 0.08;   // lit top to shaded underside, little noise (more reads as camouflage)
      tmp.copy(base).multiplyScalar(tone);
      const k = pos.length / 3;
      for (const [sx, sy, u, w] of [[-1, -1, 0, 0], [1, -1, 1, 0], [1, 1, 1, 1], [-1, 1, 0, 1]]) {
        pos.push(c.x + ax.x * sx + ay.x * sy, c.y + ax.y * sx + ay.y * sy, c.z + ax.z * sx + ay.z * sy);
        nor.push(n.x, n.y, n.z);
        uv.push(u, w);
        col.push(tmp.r, tmp.g, tmp.b);
      }
      idx.push(k, k + 1, k + 2, k, k + 2, k + 3);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  geo.setIndex(idx);
  if (!sprayMat.alphaMap) sprayMat.alphaMap = sprayTex();
  const m = new THREE.Mesh(geo, sprayMat);
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

// ---------------------------------------------------------------- vegetation
/** Six crown shapes (after anime-meadow's tree shapes, MIT: a crown made of spheres, leaf cards scattered
 * on them): round (a village mango), tall (a columnar debdaru), wide (a spreading banyan or rain tree),
 * tiered (a kadam in layers), droop (a weeping crown hanging at its rim), lean (a crown pushed to one side). */
export const TREE_SHAPES = ["round", "tall", "wide", "tiered", "droop", "lean"] as const;
/** A leaf tint per tree (hue, saturation and lightness a little off PAL.leaf), so a row of trees is not one green. */
export function leafTint(seed: number, base: string = PAL.leaf) {
  const c = new THREE.Color(base), h = { h: 0, s: 0, l: 0 };
  c.getHSL(h);
  const f = (k: number) => ((seed * k) % 1 + 1) % 1;
  c.setHSL(h.h + (f(0.6180339) - 0.5) * 0.075, Math.min(1, h.s * (0.86 + f(0.3719) * 0.3)), h.l * (0.9 + f(0.5333) * 0.2));
  return "#" + c.getHexString();
}
type Crown = [number, number, number, number, number][];
export function tree(p: { s?: number; seed?: number; dark?: boolean; shape?: string; tint?: string } = {}) {
  const s = p.s ?? 1, seed = p.seed ?? 1, r = rng(seed);
  const shape = p.shape ?? TREE_SHAPES[Math.abs(Math.round(seed)) % TREE_SHAPES.length];
  if (!(TREE_SHAPES as readonly string[]).includes(shape)) throw new Error(`tree shape ${shape}: use one of ${TREE_SHAPES.join(", ")}`);
  const leaf = p.tint ?? leafTint(seed), dark = shade(leaf, -0.075);
  const g = new THREE.Group();
  const lit: Crown = [], shd: Crown = [];
  const put = (i: number, c: [number, number, number, number, number]) => (i % 2 || p.dark ? shd : lit).push(c);
  let th = 2.2 * s, top = V(0, th, 0);
  if (shape === "round") {
    const n = 5 + Math.floor(r() * 3);
    for (let i = 0; i < n; i++) {
      const a = r() * Math.PI * 2, rr = (0.6 + r() * 0.9) * s;
      put(i, [Math.cos(a) * rr, th + (0.5 + r() * 1.3) * s, Math.sin(a) * rr, (1.1 + r() * 0.6) * s, 0.85]);
    }
    lit.push([0, th + 1.9 * s, 0, 1.4 * s, 0.85]);
  } else if (shape === "tall") {
    th = 2.8 * s; top = V(0, th, 0);
    for (let i = 0; i < 6; i++) {
      const t = i / 5, a = r() * Math.PI * 2;
      put(i, [Math.cos(a) * 0.3 * s, th + (0.3 + t * 4.2) * s, Math.sin(a) * 0.3 * s, (1.05 - t * 0.45) * s, 1.15]);
    }
  } else if (shape === "wide") {
    th = 2.0 * s; top = V(0, th, 0);
    const n = 7;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + r() * 0.4, rr = (1.9 + r() * 1.2) * s;
      const c = V(Math.cos(a) * rr, th + (0.9 + r() * 0.6) * s, Math.sin(a) * rr);
      g.add(stick(V(0, th - 0.3 * s, 0), c.clone().setY(c.y - 0.4 * s), 0.09 * s, PAL.wood, true, 5));
      put(i, [c.x, c.y, c.z, (1.2 + r() * 0.45) * s, 0.62]);
    }
    lit.push([0, th + 1.7 * s, 0, 1.6 * s, 0.6]);
  } else if (shape === "tiered") {
    th = 2.3 * s; top = V(0, th + 2.9 * s, 0);
    g.add(cyl(0.1 * s, 0.14 * s, 3 * s, PAL.wood, [0, th, 0], 7));
    for (const [k, [y, rad, br]] of ([[0.4, 2.0, 0.95], [1.5, 1.45, 0.8], [2.5, 0.8, 0.65]] as const).entries()) {
      const n = 5 - k;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2 + k * 0.6 + r() * 0.3;
        put(i + k, [Math.cos(a) * rad * s, th + y * s, Math.sin(a) * rad * s, br * s, 0.5]);
      }
      lit.push([0, th + (y + 0.15) * s, 0, (br + 0.2) * s, 0.5]);
    }
  } else if (shape === "droop") {
    lit.push([0, th + 1.7 * s, 0, 1.5 * s, 0.9]);
    const n = 7;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2 + r() * 0.3, rr = (1.5 + r() * 0.4) * s;
      put(i, [Math.cos(a) * rr, th + (0.45 + r() * 0.4) * s, Math.sin(a) * rr, (0.75 + r() * 0.25) * s, 1.45]);   // the rim hangs
    }
  } else {   // lean
    const a = r() * Math.PI * 2, L = (1.3 + r() * 0.6) * s;
    top = V(Math.cos(a) * L, th + 0.4 * s, Math.sin(a) * L);
    for (let i = 0; i < 6; i++) {
      const b = a + (r() - 0.5) * 2.2, rr = (0.3 + r() * 1.1) * s;
      put(i, [top.x + Math.cos(b) * rr, top.y + (0.4 + r() * 1.2) * s, top.z + Math.sin(b) * rr, (0.95 + r() * 0.55) * s, 0.8]);
    }
    lit.push([top.x * 1.1, top.y + 1.5 * s, top.z * 1.1, 1.2 * s, 0.8]);
  }
  if (shape === "lean") g.add(stick(V(0, 0, 0), top, 0.2 * s, PAL.wood, true, 8));
  else g.add(cyl(0.16 * s, 0.24 * s, th, PAL.wood, [0, 0, 0], 8));
  g.add(foliage(lit, leaf, seed));
  if (shd.length) g.add(foliage(shd, dark, seed + 1));
  g.userData.crown = { at: [0, Math.max(...[...lit, ...shd].map((c) => c[1] + c[3] * c[4])), 0] };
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
  if (green.length) g.add(foliage(green, PAL.leafLight, (p.seed ?? 4) + 6, 0.12));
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
  g.add(foliage(leaf, PAL.leafLight, (p.seed ?? 5) + 2, 0.14));
  g.add(foliage(leaf2, PAL.leaf, (p.seed ?? 5) + 3, 0.14));
  return g;
}

export function bush(p: { s?: number; seed?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 6);
  const g = new THREE.Group();
  const a: [number, number, number, number, number][] = [], b: typeof a = [];
  for (let i = 0; i < 3; i++) (i % 2 ? b : a).push([(r() - 0.5) * 0.9 * s, 0.35 * s, (r() - 0.5) * 0.6 * s, (0.45 + r() * 0.3) * s, 0.8]);
  g.add(foliage(a, PAL.leaf, (p.seed ?? 6) + 4, 0.16));
  g.add(foliage(b, PAL.leafDark, (p.seed ?? 6) + 5, 0.16));
  return g;
}

/** A grass tuft: thin blades, dark at the root and bright at the tip (as anime-meadow's grass, MIT). */
const bladeMat = new THREE.MeshToonMaterial({ color: "#ffffff", gradientMap: ramp, vertexColors: true, side: THREE.DoubleSide });
export function tuft(p: { s?: number; seed?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 9);
  const pos: number[] = [], col: number[] = [];
  const root = new THREE.Color(r() < 0.5 ? "#4a8a2a" : "#3c7a2c"), tip = new THREE.Color(r() < 0.5 ? "#95ce4d" : "#c5ef65");
  for (let i = 0; i < 11; i++) {
    // yard grass: 13-30 cm (a kid is about 1.1 m); taller read as giant blades in a close-up
    const h = (0.13 + r() * 0.17) * s, w = (0.022 + r() * 0.014) * s, a = r() * Math.PI;
    const x = (r() - 0.5) * 0.24 * s, z = (r() - 0.5) * 0.24 * s;
    const ca = Math.cos(a) * w, sa = Math.sin(a) * w, bend = (r() - 0.5) * 0.5 * h, side = (r() - 0.5) * 0.3 * h;
    const tx = x - Math.sin(a) * bend + Math.cos(a) * side, tz = z + Math.cos(a) * bend + Math.sin(a) * side;
    pos.push(x - ca, 0, z - sa, x + ca, 0, z + sa, tx, h, tz);
    const t = tip.clone().lerp(root, r() * 0.35);
    col.push(root.r, root.g, root.b, root.r, root.g, root.b, t.r, t.g, t.b);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  geo.computeVertexNormals();
  const g = new THREE.Group();
  const m = mesh(geo, bladeMat, false);
  m.castShadow = false;
  g.add(m);
  return g;
}
/** A rock from a formula (after anime-meadow's rocks, MIT): an icosphere pushed in and out by a few
 * sines of its direction (smooth lumps plus flatter facets), squashed, its bottom flattened into the ground;
 * moss on the faces that look up (where rain and shade keep it green), none on the sides. */
const rockMat = new THREE.MeshToonMaterial({ color: "#ffffff", gradientMap: ramp, vertexColors: true });
export function rock(p: { s?: number; seed?: number; moss?: number } = {}) {
  const s = p.s ?? 1, seed = p.seed ?? 12, r = rng(seed), moss = p.moss ?? 0.7;
  let g: THREE.BufferGeometry = new THREE.IcosahedronGeometry(1, 2);
  g.deleteAttribute("uv");
  g.deleteAttribute("normal");
  g = mergeVertices(g, 1e-4);
  const pos = g.getAttribute("position") as THREE.BufferAttribute;
  const ph = r() * 10, sx = 0.85 + r() * 0.55, sy = 0.5 + r() * 0.3, sz = 0.7 + r() * 0.45;
  for (let k = 0; k < pos.count; k++) {
    const x = pos.getX(k), y = pos.getY(k), z = pos.getZ(k);
    const lump = 0.16 * Math.sin(x * 3.1 + ph) * Math.sin(y * 2.7 - ph) * Math.sin(z * 3.3 + ph * 0.7)
      + 0.07 * Math.sin(x * 7.3 + z * 6.1 - y * 5.2 + ph);
    const facet = 0.06 * Math.sign(Math.sin(x * 2.2 + z * 1.7 + ph * 1.3));   // a broken face here and there
    const f = 1 + lump + facet;
    let Y = y * f;
    if (Y < -0.15) Y = -0.15 + (Y + 0.15) * 0.2;                               // the bottom sits in the ground
    pos.setXYZ(k, x * f * sx * 0.35 * s, (Y + 0.15) * sy * 0.35 * s, z * f * sz * 0.35 * s);
  }
  g.computeVertexNormals();
  const nor = g.getAttribute("normal") as THREE.BufferAttribute;
  const stoneC = new THREE.Color("#a39a8a"), dark = new THREE.Color("#7f776b"), mossC = new THREE.Color("#6f9a3a"), mossD = new THREE.Color("#4f7d2c");
  const col: number[] = [], c = new THREE.Color();
  for (let k = 0; k < pos.count; k++) {
    const ny = nor.getY(k), x = pos.getX(k) / s, z = pos.getZ(k) / s;
    const n = 0.5 + 0.5 * Math.sin(x * 23 + ph) * Math.sin(z * 19 - ph);
    c.copy(stoneC).lerp(dark, 0.25 + 0.35 * n * (1 - Math.max(0, ny)));
    const m = moss * THREE.MathUtils.smoothstep(ny, 0.35 + 0.25 * n, 0.75);
    if (m > 0) c.lerp(n > 0.5 ? mossC : mossD, m);
    col.push(c.r, c.g, c.b);
  }
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  const grp = new THREE.Group().add(mesh(g, rockMat, true));
  return grp;
}
/** A yard stone: a small rock, a little moss. */
export function stone(p: { s?: number; seed?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 10);
  return rock({ s: (0.26 + r() * 0.24) * s, seed: (p.seed ?? 10) * 7 + 3, moss: 0.35 });
}

/** A low weir across the canal: a brick sill with the water poured over it (a raised pool upstream,
 * +x; the drop and its foam downstream, -x). userData.fall: the falling sheet's corners (local), for
 * the live layer that makes it run. */
export function weir(p: { w?: number; drop?: number; level?: number } = {}) {
  const w = p.w ?? 5.4, drop = p.drop ?? 0.4, level = p.level ?? -0.66;
  const g = new THREE.Group();
  const top = level + drop;
  g.add(box(0.5, drop + 0.5, w, toon(PAL.concrete, { map: striped("brick", "#ffffff", "#d8d0c2", 2, 1), key: "weir" }), [0, level - 0.5, 0]));
  const pool = new THREE.PlaneGeometry(3.4, w - 0.3);
  pool.rotateX(-Math.PI / 2);
  const pm = new THREE.Mesh(pool, toon(PAL.water, { map: striped("ripples", "#ffffff", "#a8dbe4", 1, 1.5), key: "weir-pool" }));
  pm.position.set(1.95, top - 0.02, 0);
  pm.receiveShadow = true;
  pm.userData.water = true;
  g.add(pm);
  const sheet = new THREE.PlaneGeometry(w - 0.6, drop + 0.04);
  sheet.rotateY(-Math.PI / 2);
  const sm = new THREE.Mesh(sheet, toon("#cfeef4", { map: striped("tin", "#ffffff", "#a9dbe6", 6, 1), key: "weir-sheet", side: THREE.DoubleSide }));
  sm.position.set(-0.27, level + drop / 2, 0);
  sm.userData.fall = true;
  g.add(sm);
  const foam = new THREE.PlaneGeometry(0.7, w - 0.6);
  foam.rotateX(-Math.PI / 2);
  const fm = new THREE.Mesh(foam, toon("#e6f4f6"));
  fm.position.set(-0.62, level + 0.012, 0);
  g.add(fm);
  const hw = (w - 0.6) / 2;
  g.userData.fall = { corners: [[-0.28, top, -hw], [-0.28, top, hw], [-0.28, level, hw], [-0.28, level, -hw]] };
  return g;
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

/** Village cloth on a canvas: a gamchha's checks, a lungi's stripes, a saree's border, a kantha's dots. */
export function clothTex(kind: "check" | "stripe" | "border" | "dots", base: string, line: string, edge = "#f4e6c4") {
  const key = `cloth|${kind}|${base}|${line}|${edge}`;
  let t = paintCache.get(key);
  if (t) return t;
  const S = 64, c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!;
  g.fillStyle = base;
  g.fillRect(0, 0, S, S);
  g.fillStyle = line;
  if (kind === "check") {
    for (let k = 0; k < S; k += 16) { g.globalAlpha = 0.75; g.fillRect(k, 0, 5, S); g.fillRect(0, k, S, 5); }
    g.globalAlpha = 1;
    for (let k = 0; k < S; k += 16) for (let j = 0; j < S; j += 16) g.fillRect(k, j, 5, 5);
  } else if (kind === "stripe") {
    for (let y = 0; y < S; y += 12) { g.fillRect(0, y, S, 4); g.globalAlpha = 0.5; g.fillRect(0, y + 6, S, 1.5); g.globalAlpha = 1; }
  } else if (kind === "border") {
    g.fillRect(0, S - 14, S, 14);
    g.fillStyle = edge;
    for (let x = 2; x < S; x += 8) g.fillRect(x, S - 10, 4, 4);
    g.fillStyle = line;
    g.globalAlpha = 0.45;
    for (let y = 6; y < S - 18; y += 14) for (let x = (y / 14) % 2 ? 4 : 11; x < S; x += 14) g.fillRect(x, y, 3, 3);
    g.globalAlpha = 1;
  } else {
    for (let y = 4; y < S; y += 9) for (let x = (y / 9) % 2 ? 2 : 6; x < S; x += 8) g.fillRect(x, y, 2, 2);
  }
  t = canvasTex(c);
  t.magFilter = THREE.NearestFilter;
  paintCache.set(key, t);
  return t;
}

/** A line of washing between two bamboo poles: a gamchha, a lungi, a saree end, a kantha, each with its
 * own pattern, hung at its own height and a little turned (washing never hangs flat in a row). */
export function clothesline(p: { len?: number } = {}) {
  const len = p.len ?? 5;
  const g = new THREE.Group();
  for (const x of [-len / 2, len / 2]) g.add(cyl(0.04, 0.05, 1.9, PAL.bambooDark, [x, 0, 0], 6));
  g.add(stick(V(-len / 2, 1.82, 0), V(len / 2, 1.82, 0), 0.012, PAL.ink, false, 4));
  const cloths: [number, number, THREE.Texture, number, number][] = [   // width, length, pattern, repeat x, y
    [0.62, 1.05, clothTex("check", PAL.cloth1, "#f6efe0"), 2, 3],                 // a red gamchha
    [0.95, 0.72, clothTex("stripe", PAL.cloth2, "#1f3f73"), 1.5, 1.2],            // a blue lungi
    [0.85, 1.1, clothTex("border", PAL.cloth4, "#c8452f"), 1.2, 1],               // a green saree end, red border
    [0.7, 0.6, clothTex("dots", PAL.cloth3, "#b8462e"), 2, 1.6],                  // a yellow kantha
  ];
  let x = -len / 2 + 0.55;
  cloths.forEach(([w, h, tex, rx, ry], i) => {
    const map = tex.clone();
    map.needsUpdate = true;
    map.repeat.set(rx, ry);
    const m = box(w, h, 0.02, toon("#ffffff", { map, key: `line${i}` }), [x + w / 2, 1.82 - h, 0], false);
    m.rotation.y = (i % 2 ? 0.12 : -0.08);
    m.rotation.z = (i % 2 ? 0.02 : -0.015);
    g.add(m);
    x += w + 0.22;
  });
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

/** A flowering plant (marigold, hibiscus): a small leafy clump dotted with flowers. */
export function flowers(p: { s?: number; seed?: number; color?: string } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 12);
  const g = new THREE.Group();
  const leaf: [number, number, number, number, number][] = [];
  for (let i = 0; i < 3; i++) leaf.push([(r() - 0.5) * 0.4 * s, (0.22 + r() * 0.12) * s, (r() - 0.5) * 0.3 * s, (0.2 + r() * 0.1) * s, 0.8]);
  g.add(foliage(leaf, PAL.leaf, (p.seed ?? 12) + 9, 0.12));
  const cols = [p.color ?? (r() < 0.5 ? "#f2a024" : "#e2432f"), "#f7c531"];
  const dots: [number, number, number, number, number][][] = [[], []];
  for (let i = 0; i < 9; i++) {
    const a = r() * 6.28, h = r();
    dots[i % 3 ? 0 : 1].push([Math.cos(a) * 0.28 * s * (0.5 + h * 0.5), (0.3 + h * 0.18) * s, Math.sin(a) * 0.22 * s, 0.055 * s, 1]);
  }
  for (const [k, d] of dots.entries()) if (d.length) g.add(blobs(d, cols[k], 0, false));
  return g;
}
/** Dry leaves dropped on the ground under the trees: a few flat flakes in browns and yellows. */
export function litter(p: { s?: number; seed?: number } = {}) {
  const s = p.s ?? 1, r = rng(p.seed ?? 13);
  const g = new THREE.Group();
  for (let i = 0; i < 7; i++) {
    const e = new THREE.CircleGeometry(0.06 * s, 6);
    e.scale(1, 0.5, 1);
    e.rotateX(-Math.PI / 2);
    e.rotateY(r() * 6.28);
    const m = new THREE.Mesh(e, toon(["#b98a3e", "#d2a545", "#9c6b33", "#c9b25a"][i % 4]));
    m.position.set((r() - 0.5) * 0.9 * s, 0.035, (r() - 0.5) * 0.9 * s);
    m.receiveShadow = true;
    g.add(m);
  }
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
  wm.userData.water = true;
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
