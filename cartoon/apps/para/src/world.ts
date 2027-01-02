/**
 * The para from its map (assets-library/para/<name>.para.json): ground with ponds cut out, roads and
 * yards as flat shapes, and every object from the kit. Each top-level item is one Group with
 * userData {id, ground, front, small}: the plate renderer decides per view which go to the foreground layer
 * (small: ground clutter, left out between the camera and the cast).
 */
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import * as K from "./kit";
import * as P from "./places";

export type XZ = [number, number];
export type Item = { type: string; id?: string; at?: XZ; rot?: number; front?: boolean; [k: string]: unknown };
export type ParaMap = {
  name: string; size: [number, number];
  ground: { color: string };
  roads: { id?: string; points: XZ[]; width: number; color?: string; edge?: string }[];
  areas: { id?: string; points?: XZ[]; rect?: [number, number, number, number]; color: string; lift?: number }[];
  ponds: { id?: string; at: XZ; radii: [number, number]; depth?: number }[];
  canals?: { id?: string; points: XZ[]; width: number; depth?: number }[];
  items: Item[];
  scatter?: { kind: string; area: [number, number, number, number]; count: number; seed: number; s?: [number, number]; avoid?: [number, number, number, number][] }[];
  treeline?: { radius: [number, number]; count: number; seed: number };
  /** far low hills round the horizon, pale in the haze: radius m, height [min, max] m */
  hills?: { radius: number; count: number; height: [number, number]; seed: number; color?: string };
  spots: Record<string, Spot>;
};
export type Mark = { at: XZ; h?: number; stand?: boolean; behind?: string; about?: string };
export type View = { from: XZ; look: XZ; eye?: number; fov?: number; horizon?: number; width?: number; about?: string };
export type Spot = {
  name: string; about?: string; center: XZ;
  /** standing height of the spot's floor (a plinth, a veranda): the camera and the marks stand on it */
  floor?: number;
  /** under a roof: no rain, leaves or fog in its scenes */
  indoor?: boolean; marks: Record<string, Mark>; views: Record<string, View>;
  /** box [x0, z0, x1, z1]: auto cameras stay inside it (a room); near: the nearest a mark may be (m); fov: [min, max] */
  orbit?: { radius: [number, number]; arc: [number, number]; look?: number; box?: [number, number, number, number]; near?: number; fov?: [number, number] };
  life?: { particles: Record<string, unknown>; mark: string; about?: string }[];
};

const BUILD: Record<string, (p: any) => THREE.Object3D> = {
  house: K.house, stall: K.stall, counter: K.counter, bench: K.bench, cot: K.cot, tree: K.tree, palm: K.palm,
  banana: K.banana, shimul: K.shimul, bamboo: K.bamboo, bush: K.bush, haystack: K.haystack, tubewell: K.tubewell,
  clothesline: K.clothesline, boat: K.boat, lily: K.lily, drum: K.drum, sacks: K.sacks, coop: K.coop, van: K.van,
  pole: K.pole, ghat: K.ghat, tuft: K.tuft, stone: K.stone, flowers: K.flowers, litter: K.litter,
  rock: K.rock, weir: K.weir,
  fence: (p) => K.fenceRun(p.len ?? 4, p.kind ?? "bamboo"),
  paddy: (p) => K.paddy(p.w ?? 30, p.d ?? 20),
  mosque: P.mosque, school: P.school, flagpole: P.flagpole, shop: P.shop, umbrella: P.umbrella, goal: P.goal,
  sanko: P.sanko, chouki: P.chouki, almirah: P.almirah, table: P.tableLamp, trunk: P.trunk, shelf: P.shelf,
  chula: P.chula, pots: P.pots, firewood: P.firewood,
};

function strip(points: XZ[], width: number): XZ[] {
  // a polyline widened into a polygon (mitred joins)
  const L: XZ[] = [], R: XZ[] = [];
  for (let i = 0; i < points.length; i++) {
    const p = points[i], a = points[Math.max(0, i - 1)], b = points[Math.min(points.length - 1, i + 1)];
    let dx = b[0] - a[0], dz = b[1] - a[1];
    const l = Math.hypot(dx, dz) || 1;
    dx /= l; dz /= l;
    const nx = -dz * (width / 2), nz = dx * (width / 2);
    L.push([p[0] + nx, p[1] + nz]);
    R.push([p[0] - nx, p[1] - nz]);
  }
  return [...L, ...R.reverse()];
}

/** Ground clutter: a few cm to a hand high. */
const SMALL = new Set(["tuft", "stone", "flowers", "litter"]);

/** Which way an item's front faces (its default front is +z, south). */
const FACE: Record<string, number> = { south: 0, west: 90, north: 180, east: -90 };

function place(o: THREE.Object3D, at: XZ = [0, 0], rot = 0) {
  o.position.x += at[0];
  o.position.z += at[1];
  o.rotation.y = (-rot * Math.PI) / 180;
  return o;
}

export function buildWorld(map: ParaMap) {
  const scene = new THREE.Scene();
  const objects: THREE.Group[] = [];
  const add = (o: THREE.Object3D, ud: Record<string, unknown>) => {
    const g = o instanceof THREE.Group ? o : new THREE.Group().add(o);
    g.userData = { ...g.userData, ...ud };
    scene.add(g);
    objects.push(g as THREE.Group);
    return g;
  };
  const [W, D] = map.size;
  const holes = map.ponds.map((p) => K.ellipse(p.at[0], p.at[1], p.radii[0], p.radii[1]).reverse());
  for (const c of map.canals ?? []) holes.push(strip(c.points, c.width));
  add(K.flat([[-W / 2, -D / 2], [W / 2, -D / 2], [W / 2, D / 2], [-W / 2, D / 2]], map.ground.color, 0, holes), { id: "ground", ground: true });

  for (const [i, a] of map.areas.entries()) {
    const pts = a.points ?? [[a.rect![0], a.rect![1]], [a.rect![2], a.rect![1]], [a.rect![2], a.rect![3]], [a.rect![0], a.rect![3]]];
    add(K.flat(pts as XZ[], a.color, a.lift ?? 0.012), { id: a.id ?? `area${i}`, ground: true });
  }
  for (const [i, r] of map.roads.entries()) {
    add(K.flat(strip(r.points, r.width + 0.8), r.edge ?? K.PAL.dirtEdge, 0.02), { id: `${r.id ?? `road${i}`}-edge`, ground: true });
    add(K.flat(strip(r.points, r.width), r.color ?? K.PAL.dirt, 0.03), { id: r.id ?? `road${i}`, ground: true });
  }
  for (const [i, p] of map.ponds.entries()) {
    const g = K.pond(p.radii[0], p.radii[1], p.depth ?? 1.0);
    const water = { pts: K.ellipse(p.at[0], p.at[1], p.radii[0] - 0.7, p.radii[1] - 0.7, 40), y: -(p.depth ?? 1.0) * 0.55 };
    add(place(g, p.at), { id: p.id ?? `pond${i}`, ground: true, water });
  }
  for (const [i, c] of (map.canals ?? []).entries()) {
    const d = c.depth ?? 1.1;
    const water = { pts: strip(c.points, c.width - 1.4), y: -d * 0.55 };
    add(P.canal(strip(c.points, c.width), strip(c.points, c.width - 2.4), strip(c.points, c.width - 1.4), d), { id: c.id ?? `canal${i}`, ground: true, water });
  }
  for (const [i, it] of map.items.entries()) {
    const fn = BUILD[it.type];
    if (!fn) throw new Error(`para item ${it.id ?? i}: unknown type ${it.type} (known: ${Object.keys(BUILD).join(", ")})`);
    if (it.type === "fence" && Array.isArray(it.from) && Array.isArray(it.to)) {
      // a fence between two points, in runs of <= 2.5 m (so a near run can go to the foreground alone)
      const a = it.from as XZ, b = it.to as XZ;
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const n = Math.max(1, Math.ceil(len / 2.5));
      const rot = (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI;
      for (let k = 0; k < n; k++) {
        const t = (k + 0.5) / n;
        const run = BUILD.fence({ len: len / n + 0.02, kind: it.kind });
        add(place(run, [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], rot), { id: `${it.id ?? `fence${i}`}-${k}`, front: !!it.front });
      }
      continue;
    }
    const o = place(fn(it), it.at, it.rot ?? FACE[it.face as string] ?? 0);
    if (typeof it.y === "number") o.position.y += it.y;
    add(o, { id: it.id ?? `${it.type}${i}`, front: !!it.front, small: SMALL.has(it.type), kind: it.type });
  }
  // wires between consecutive poles
  const poles = map.items.filter((it) => it.type === "pole");
  for (let i = 0; i + 1 < poles.length; i++) {
    const a = poles[i].at!, b = poles[i + 1].at!;
    if (Math.hypot(b[0] - a[0], b[1] - a[1]) > 45) continue;
    const g = new THREE.Group();
    for (const dx of [-0.6, 0, 0.6]) {
      const p0 = new THREE.Vector3(a[0] + dx, 6.95, a[1]), p1 = new THREE.Vector3(b[0] + dx, 6.95, b[1]);
      const mid = p0.clone().add(p1).multiplyScalar(0.5);
      mid.y -= 0.6;
      const c = new THREE.QuadraticBezierCurve3(p0, mid, p1);
      g.add(new THREE.Mesh(new THREE.TubeGeometry(c, 16, 0.014, 4, false), K.toon(K.PAL.ink)));
    }
    add(g, { id: `wire${i}` });
  }
  for (const [si, s] of (map.scatter ?? []).entries()) {
    const r = K.rng(s.seed);
    let placed = 0;
    for (let tries = 0; placed < s.count && tries < s.count * 30; tries++) {
      const x = s.area[0] + r() * (s.area[2] - s.area[0]);
      const z = s.area[1] + r() * (s.area[3] - s.area[1]);
      if ((s.avoid ?? []).some(([x0, z0, x1, z1]) => x > x0 && x < x1 && z > z0 && z < z1)) continue;
      const sc = s.s ? s.s[0] + r() * (s.s[1] - s.s[0]) : 1;
      add(place(BUILD[s.kind]({ s: sc, seed: s.seed * 100 + placed }), [x, z], r() * 360), { id: `scatter${si}-${placed}`, small: SMALL.has(s.kind), kind: s.kind });
      placed++;
    }
  }
  if (map.treeline) {
    // the horizon: a ring of tree crowns, no ink, so it reads as distance
    const t = map.treeline, r = K.rng(t.seed);
    // one leafy crown (a dark core and its leaf sprays, as near trees), instanced round the ring: two
    // draw calls for the whole horizon; lighter tops and the haze make it read as distance
    const crown = K.foliage([[0, 0, 0, 1, 0.85]], K.PAL.leafDark, 70, 0.16);
    const parts = crown.children.filter((c): c is THREE.Mesh => (c as THREE.Mesh).isMesh);
    const insts = parts.map((p) => new THREE.InstancedMesh(p.geometry, p.material, t.count));
    const m = new THREE.Matrix4();
    for (let i = 0; i < t.count; i++) {
      const a = (i / t.count) * Math.PI * 2 + r() * 0.01;
      const rad = t.radius[0] + r() * (t.radius[1] - t.radius[0]);
      const s = 5 + r() * 6;
      m.compose(new THREE.Vector3(Math.cos(a) * rad, s * 0.7 + r() * 3, Math.sin(a) * rad),
        new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), r() * 6.28), new THREE.Vector3(s * (1 + r()), s * (0.8 + r() * 0.5), s));
      for (const inst of insts) inst.setMatrixAt(i, m);
    }
    const ring = new THREE.Group();
    for (const inst of insts) { inst.receiveShadow = false; inst.castShadow = false; ring.add(inst); }
    add(ring, { id: "treeline", ground: true });
  }
  if (map.hills) {
    // far low hills (the Garo and Khasi hills a Bangla village sees on a clear day): squashed lumps round
    // the horizon, no ink, no shadow; the haze makes them pale blue, nearer ones a little greener
    const h = map.hills, r = K.rng(h.seed);
    const geos: THREE.BufferGeometry[] = [];
    for (let i = 0; i < h.count; i++) {
      const a = (i / h.count) * Math.PI * 2 + r() * 0.4;
      const ht = h.height[0] + r() * (h.height[1] - h.height[0]), w = ht * (3 + r() * 2.5);
      const g = new THREE.IcosahedronGeometry(1, 2);
      g.scale(w, ht, w * 0.28);
      g.rotateY(-a);
      g.translate(Math.cos(a) * h.radius, -ht * 0.15, Math.sin(a) * h.radius);
      g.deleteAttribute("uv");
      geos.push(g);
    }
    const hills = new THREE.Mesh(mergeGeometries(geos)!, K.toon(h.color ?? "#6f9a8a"));
    hills.castShadow = false;
    hills.receiveShadow = false;
    add(hills, { id: "hills", ground: true });
  }
  return { scene, objects };
}
