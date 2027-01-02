/**
 * More of Shimulpara: the mosque, the school and its flag, the bazaar's shops and umbrella stalls, the
 * playing field's goals, the canal and its bamboo bridge (sanko), and the things inside a house and a
 * kitchen. Same rules as kit.ts: metres, standing on y = 0, front facing +z, toon materials and ink.
 */
import * as THREE from "three";
import { blob, blobs, box, cyl, gable, leanTo, mesh, PAL, rng, roofMat, stick, striped, toon } from "./kit";

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const WHITE = "#f4f1e6", GREEN = "#2f8f5b", GREEN_LIGHT = "#5cb07e";

/** An arched opening on a wall's face (a dark panel with a half disc on top), facing +z. */
function arch(g: THREE.Group, x: number, y: number, z: number, w: number, h: number, color: string = PAL.door) {
  g.add(box(w, h - w / 2, 0.05, color, [x, y, z], false));
  const top = new THREE.CircleGeometry(w / 2, 14, 0, Math.PI);
  const m = new THREE.Mesh(top, toon(color));
  m.position.set(x, y + h - w / 2, z + 0.026);
  g.add(m);
}

/** A half dome on a drum, with a finial. */
function dome(g: THREE.Group, r: number, at: [number, number, number], color: string) {
  const geo = new THREE.SphereGeometry(r, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2);
  geo.scale(1, 1.15, 1);
  const m = mesh(geo, toon(color));
  m.position.set(...at);
  g.add(m);
  g.add(cyl(0.05, 0.08, r * 0.55, PAL.cloth3, [at[0], at[1] + r * 1.12, at[2]], 6, false));
  g.add(blob(0.09, PAL.cloth3, [at[0], at[1] + r * 1.12 + r * 0.55, at[2]], 1, false, 0));
}

/** The village mosque: a white prayer hall on a plinth with a front platform, three arched doors, a
 * green band, one big dome and two small minarets at the front corners. */
export function mosque(p: { w?: number; d?: number } = {}) {
  const w = p.w ?? 10, d = p.d ?? 7, h = 3.4, pl = 0.5;
  const g = new THREE.Group();
  g.add(box(w + 0.6, pl, d + 0.6, PAL.concrete));
  g.add(box(w + 0.6, pl * 0.7, 2.6, PAL.concrete, [0, 0, d / 2 + 1.6])); // the platform in front
  g.add(box(w, h, d, WHITE, [0, pl, 0]));
  g.add(box(w + 0.04, 0.28, d + 0.04, GREEN, [0, pl + h - 0.32, 0], false));
  g.add(box(w + 0.3, 0.22, d + 0.3, PAL.concrete, [0, pl + h, 0]));
  for (const x of [-w / 3, 0, w / 3]) arch(g, x, pl, d / 2 + 0.01, x === 0 ? 1.3 : 1.05, x === 0 ? 2.5 : 2.2, GREEN);
  for (const x of [-w / 2 + 0.6, w / 2 - 0.6]) arch(g, x, pl + 0.9, d / 2 + 0.01, 0.55, 1.1, PAL.glass);
  g.add(cyl(2.3, 2.3, 0.55, WHITE, [0, pl + h + 0.2, 0], 18));
  dome(g, 2.2, [0, pl + h + 0.75, 0], GREEN_LIGHT);
  for (const s of [-1, 1]) {
    const x = s * (w / 2 + 0.05), z = d / 2 + 0.05;
    g.add(cyl(0.34, 0.4, 7.6, WHITE, [x, 0, z], 10));
    for (const y of [3.2, 5.6]) g.add(cyl(0.5, 0.5, 0.18, GREEN, [x, y, z], 10, false));
    g.add(cyl(0.42, 0.42, 0.7, WHITE, [x, 7.6, z], 10));
    dome(g, 0.45, [x, 8.3, z], GREEN_LIGHT);
  }
  return g;
}

/** The primary school: one long single-storey block of classrooms under a tin roof, a veranda along
 * the front on posts, a blank signboard, doors and barred windows; brick-red dado, cream walls. */
export function school(p: { w?: number; d?: number; rooms?: number } = {}) {
  const w = p.w ?? 14, d = p.d ?? 5.5, h = 3.0, pl = 0.45, rooms = p.rooms ?? 3, ver = 2.0;
  const g = new THREE.Group();
  const wall = toon("#f2d58a");
  g.add(box(w + 0.3, pl, d + ver + 0.3, PAL.concrete, [0, 0, ver / 2]));
  g.add(box(w, h - pl, d, wall, [0, pl, 0]));
  g.add(box(w + 0.02, 0.85, d + 0.02, PAL.brick, [0, pl, 0], false));
  const roof = gable(w, d + ver, h + 0.15, 1.0, 0.45, roofMat("tin"), wall);
  roof.position.z = ver / 2;
  g.add(roof);
  for (let i = 0; i <= Math.round(w / 2.6); i++) {
    const x = -w / 2 + 0.2 + (i * (w - 0.4)) / Math.round(w / 2.6);
    g.add(box(0.2, h - pl + 0.1, 0.2, WHITE, [x, pl, d / 2 + ver - 0.15]));
  }
  g.add(box(3.2, 0.6, 0.06, PAL.sign, [0, h - 0.8, d / 2 + 0.02]));
  g.add(box(3.3, 0.06, 0.08, GREEN, [0, h - 0.82, d / 2 + 0.03], false));
  const winMat = toon(PAL.glass, { glow: PAL.windowLit });
  const rw = w / rooms;
  for (let r = 0; r < rooms; r++) {
    const cx = -w / 2 + rw * (r + 0.5);
    g.add(box(1.0, 2.0, 0.06, "#3f6f8f", [cx - rw * 0.25, pl, d / 2 + 0.01], false));
    for (const wx of [cx + rw * 0.12, cx + rw * 0.34]) {
      g.add(box(0.8, 0.8, 0.05, winMat, [wx, pl + 0.95, d / 2 + 0.01], false));
      for (const bx of [-0.2, 0, 0.2]) g.add(box(0.04, 0.8, 0.04, PAL.woodDark, [wx + bx, pl + 0.95, d / 2 + 0.05], false));
    }
  }
  return g;
}

/** A flagpole with the national flag (green, the red disc a little towards the pole). */
export function flagpole() {
  const g = new THREE.Group();
  g.add(box(0.9, 0.25, 0.9, PAL.concrete));
  g.add(cyl(0.04, 0.05, 6.0, WHITE, [0, 0.25, 0], 8));
  g.add(box(1.5, 0.9, 0.02, "#006a4e", [0.8, 5.1, 0], false));
  const disc = new THREE.CircleGeometry(0.3, 18);
  for (const z of [0.012, -0.012]) {
    const m = new THREE.Mesh(disc, toon("#f42a41", { side: THREE.DoubleSide }));
    m.position.set(0.72, 5.55, z);
    g.add(m);
  }
  return g;
}

/** A bazaar shop: an open front on bamboo posts under a tin lean-to, mat walls behind and at the sides,
 * a low wooden platform (choki) with the goods: veg, grocery, cloth or fish. */
export function shop(p: { w?: number; d?: number; goods?: "veg" | "grocery" | "cloth" | "fish"; seed?: number } = {}) {
  const w = p.w ?? 3.2, d = p.d ?? 2.6, r = rng(p.seed ?? 5), goods = p.goods ?? "veg";
  const g = new THREE.Group();
  const mat = toon(PAL.bamboo, { map: striped("mat", "#ffffff", "#efe4c6", 8, 5), key: "mat" });
  g.add(box(w + 0.2, 0.16, d + 0.2, PAL.clayDark));
  g.add(box(w, 2.4, 0.08, mat, [0, 0.16, -d / 2]));
  for (const s of [-1, 1]) g.add(box(0.08, 2.0, d, mat, [(s * w) / 2, 0.16, 0]));
  for (const [x, z] of [[-w / 2, d / 2], [w / 2, d / 2]] as [number, number][]) g.add(cyl(0.07, 0.08, 2.55, PAL.bamboo, [x, 0.16, z], 8));
  const lt = leanTo(w + 0.4, d + 0.8, 2.75, 2.45, 0.2, roofMat(r() < 0.5 ? "rust" : "blue"));
  lt.position.z = 0.4;
  g.add(lt);
  g.add(box(w - 0.3, 0.55, 1.1, PAL.woodLight, [0, 0.16, d / 2 - 0.65]));
  const top = 0.71;
  if (goods === "veg") {
    const cols = [PAL.shimul, PAL.leafLight, PAL.cloth3, "#7a3e8f", PAL.banana, "#e07b2e"];
    for (let i = 0; i < 5; i++) {
      const x = -w / 2 + 0.5 + i * ((w - 1) / 4);
      const heap: [number, number, number, number][] = [];
      for (let k = 0; k < 7; k++) heap.push([x + (r() - 0.5) * 0.35, top + 0.08 + (k > 4 ? 0.1 : 0), d / 2 - 0.65 + (r() - 0.5) * 0.5, 0.09 + r() * 0.04]);
      g.add(blobs(heap, cols[i % cols.length], 0, false));
    }
    g.add(cyl(0.22, 0.18, 0.25, PAL.bambooDark, [w / 2 - 0.5, 0.16, d / 2 + 0.25], 10));
  } else if (goods === "grocery") {
    for (let i = 0; i < 4; i++) g.add(blob(0.24, PAL.hay, [-w / 2 + 0.55 + i * 0.6, top + 0.15, d / 2 - 0.65], 0.7, true, 1));
    for (const y of [1.2, 1.7]) {
      g.add(box(w - 0.4, 0.05, 0.3, PAL.woodDark, [0, y, -d / 2 + 0.22]));
      for (let i = 0; i < 7; i++) g.add(box(0.2, 0.28, 0.16, [PAL.cloth1, PAL.cloth2, PAL.cloth3, PAL.cloth4][i % 4], [-w / 2 + 0.45 + i * ((w - 0.9) / 6), y + 0.05, -d / 2 + 0.22], false));
    }
  } else if (goods === "cloth") {
    for (let i = 0; i < 5; i++) g.add(box(0.5, 0.12 + (i % 2) * 0.06, 0.6, [PAL.cloth1, PAL.cloth3, PAL.cloth2, PAL.wallPink, PAL.cloth4][i], [-w / 2 + 0.55 + i * ((w - 1.1) / 4), top, d / 2 - 0.65], false));
    g.add(stick(V(-w / 2 + 0.1, 2.1, d / 2 - 0.15), V(w / 2 - 0.1, 2.1, d / 2 - 0.15), 0.02, PAL.bambooDark, false, 4));
    for (let i = 0; i < 4; i++) g.add(box(0.55, 0.9, 0.02, [PAL.cloth2, PAL.shimul, PAL.cloth4, PAL.cloth3][i], [-w / 2 + 0.5 + i * ((w - 1) / 3), 1.18, d / 2 - 0.15], false));
  } else {
    for (let i = 0; i < 3; i++) {
      const x = -w / 2 + 0.7 + i * ((w - 1.4) / 2);
      g.add(cyl(0.38, 0.3, 0.12, PAL.steel, [x, top, d / 2 - 0.65], 14));
      for (let k = 0; k < 4; k++) {
        const f = new THREE.CapsuleGeometry(0.05, 0.28, 3, 6);
        f.rotateZ(Math.PI / 2);
        const m = mesh(f, toon("#9fb0b8"), false);
        m.position.set(x + (r() - 0.5) * 0.25, top + 0.15, d / 2 - 0.65 + (k - 1.5) * 0.12);
        g.add(m);
      }
    }
  }
  return g;
}

/** A haat stall in the open: a big cloth umbrella on a bamboo pole over a jute mat with baskets. */
export function umbrella(p: { seed?: number } = {}) {
  const r = rng(p.seed ?? 9);
  const g = new THREE.Group();
  const cloth = [PAL.cloth1, PAL.cloth2, PAL.cloth4, "#e07b2e"][Math.floor(r() * 4)];
  g.add(cyl(0.04, 0.05, 2.5, PAL.bambooDark, [0, 0, 0], 6));
  const cone = new THREE.ConeGeometry(1.7, 0.6, 10, 1, true);
  cone.translate(0, 2.5, 0);
  g.add(mesh(cone, toon(cloth, { side: THREE.DoubleSide })));
  const mat = new THREE.PlaneGeometry(2.2, 1.4);
  mat.rotateX(-Math.PI / 2);
  const mm = new THREE.Mesh(mat, toon(PAL.hay, { map: striped("mat", "#ffffff", "#d8c49a", 6, 4), key: "rope", offset: 2 }));
  mm.position.set(0, 0.025, 0.55);
  mm.receiveShadow = true;
  g.add(mm);
  const cols = [PAL.shimul, PAL.leafLight, "#e07b2e", PAL.cloth3];
  for (let i = 0; i < 3; i++) {
    const x = -0.65 + i * 0.65;
    g.add(cyl(0.26, 0.2, 0.2, PAL.bamboo, [x, 0, 0.75], 10));
    const heap: [number, number, number, number][] = [];
    for (let k = 0; k < 6; k++) heap.push([x + (r() - 0.5) * 0.25, 0.25 + (k > 3 ? 0.08 : 0), 0.75 + (r() - 0.5) * 0.25, 0.08]);
    g.add(blobs(heap, cols[Math.floor(r() * cols.length)], 0, false));
  }
  return g;
}

/** A football goal of bamboo: two posts and a crossbar, the net left out (a village field). */
export function goal(p: { w?: number } = {}) {
  const w = p.w ?? 5;
  const g = new THREE.Group();
  for (const x of [-w / 2, w / 2]) g.add(cyl(0.06, 0.07, 2.2, PAL.bamboo, [x, 0, 0], 7));
  g.add(stick(V(-w / 2, 2.15, 0), V(w / 2, 2.15, 0), 0.06, PAL.bamboo, true, 7));
  for (const x of [-w / 2, w / 2]) g.add(stick(V(x, 2.15, 0), V(x, 0, -1.2), 0.03, PAL.bambooDark, false, 5));
  return g;
}

/** A bamboo bridge (sanko) across a canal: a deck of two poles rising to the middle on crossed legs,
 * one handrail. Spans `len` along z, its deck `lift` above the banks at the middle. */
export function sanko(p: { len?: number; lift?: number; depth?: number } = {}) {
  const len = p.len ?? 9, lift = p.lift ?? 0.9, depth = p.depth ?? 1.2;
  const g = new THREE.Group();
  const n = Math.max(3, Math.round(len / 1.5));
  const y = (z: number) => 0.15 + lift * (1 - (2 * z / len) ** 2);
  for (const x of [-0.14, 0.14]) {
    for (let i = 0; i < n; i++) {
      const z0 = -len / 2 + (i * len) / n, z1 = -len / 2 + ((i + 1) * len) / n;
      g.add(stick(V(x, y(z0), z0), V(x, y(z1), z1), 0.06, PAL.bamboo, true, 6));
    }
  }
  for (let i = 0; i <= n; i++) {
    const z = -len / 2 + (i * len) / n, top = y(z), bot = Math.abs(z) < len / 2 - 1.2 ? -depth : -0.1;
    g.add(stick(V(-0.35, bot, z), V(0.3, top, z), 0.04, PAL.bambooDark, true, 5));
    g.add(stick(V(0.35, bot, z), V(-0.3, top, z), 0.04, PAL.bambooDark, true, 5));
    g.add(stick(V(0.32, top, z), V(0.32, top + 0.95, z), 0.03, PAL.bambooDark, false, 5));
    if (i < n) {
      const z1 = -len / 2 + ((i + 1) * len) / n;
      g.add(stick(V(0.32, top + 0.92, z), V(0.32, y(z1) + 0.92, z1), 0.025, PAL.bamboo, false, 5));
    }
  }
  return g;
}

/** A canal: a band of water sunk between mud banks along a polyline (the ground builder cuts the hole). */
export function canal(outer: [number, number][], inner: [number, number][], water: [number, number][], depth: number) {
  const g = new THREE.Group();
  const pos: number[] = [], idx: number[] = [];
  const n = outer.length;
  for (let i = 0; i < n; i++) {
    pos.push(outer[i][0], 0.005, outer[i][1]);
    pos.push(inner[i][0], -depth, inner[i][1]);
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
  const sh = new THREE.Shape(water.map(([x, z]) => new THREE.Vector2(x, -z)));
  const wg = new THREE.ShapeGeometry(sh, 4);
  wg.rotateX(-Math.PI / 2);
  const wm = new THREE.Mesh(wg, toon(PAL.water, { map: striped("ripples", "#ffffff", "#a8dbe4", 0.3, 0.3), key: "canal" }));
  wm.position.y = -depth * 0.55;
  wm.receiveShadow = true;
  wm.userData.water = true;
  g.add(wm);
  return g;
}

// ---------------------------------------------------------------- inside a house and a kitchen
/** A wooden bed (chouki) with a kantha quilt and a pillow. */
export function chouki(p: { w?: number; d?: number; seed?: number } = {}) {
  const w = p.w ?? 1.9, d = p.d ?? 1.25;
  const g = new THREE.Group();
  g.add(box(w, 0.1, d, PAL.woodLight, [0, 0.4, 0]));
  for (const x of [-w / 2 + 0.06, w / 2 - 0.06]) for (const z of [-d / 2 + 0.06, d / 2 - 0.06]) g.add(box(0.09, 0.4, 0.09, PAL.wood, [x, 0, z], false));
  g.add(box(w - 0.1, 0.06, d - 0.08, toon(PAL.wallPink, { map: striped("rows", "#ffffff", "#f6d6cb", 1, 6), key: "kantha" }), [0, 0.5, 0], false));
  g.add(blob(0.24, "#f6ead0", [-w / 2 + 0.3, 0.6, 0], 0.45, true, 1));
  return g;
}
/** A tall wooden almirah with two doors. */
export function almirah() {
  const g = new THREE.Group();
  g.add(box(1.0, 1.9, 0.5, PAL.wood));
  g.add(box(0.02, 1.7, 0.02, PAL.woodDark, [0, 0.1, 0.26], false));
  for (const x of [-0.08, 0.08]) g.add(box(0.03, 0.12, 0.03, PAL.steel, [x, 0.95, 0.27], false));
  g.add(box(1.06, 0.08, 0.56, PAL.woodDark, [0, 1.9, 0]));
  return g;
}
/** A table with a hurricane lamp (lit at night) and a chair. */
export function tableLamp() {
  const g = new THREE.Group();
  g.add(box(1.1, 0.05, 0.65, PAL.woodLight, [0, 0.72, 0]));
  for (const x of [-0.5, 0.5]) for (const z of [-0.27, 0.27]) g.add(box(0.05, 0.72, 0.05, PAL.wood, [x, 0, z], false));
  g.add(cyl(0.08, 0.09, 0.08, PAL.iron, [0.3, 0.77, -0.1], 10));
  const glass = blob(0.07, PAL.bulb, [0.3, 0.92, -0.1], 1.25, false, 1);
  (glass.material as THREE.MeshToonMaterial) = toon(PAL.bulb, { glow: "#ffd98a" });
  glass.userData.bulb = true;
  g.add(glass);
  g.add(box(0.3, 0.02, 0.22, PAL.cloth2, [-0.25, 0.77, 0.05], false)); // a schoolbook
  // the chair, pulled out in front
  g.add(box(0.45, 0.05, 0.42, PAL.wood, [0, 0.45, 0.6]));
  for (const x of [-0.19, 0.19]) for (const z of [0.42, 0.78]) g.add(box(0.04, 0.45, 0.04, PAL.woodDark, [x, 0, z], false));
  g.add(box(0.45, 0.5, 0.04, PAL.wood, [0, 0.5, 0.8], false));
  return g;
}
/** A tin trunk and a rolled mat (pati) by the wall. */
export function trunk() {
  const g = new THREE.Group();
  g.add(box(0.8, 0.4, 0.45, PAL.tinBlue));
  g.add(box(0.82, 0.04, 0.47, PAL.steel, [0, 0.4, 0], false));
  const roll = new THREE.CylinderGeometry(0.12, 0.12, 1.1, 10);
  roll.rotateZ(Math.PI / 2);
  roll.translate(0, 0.56, 0);
  g.add(mesh(roll, toon(PAL.hay, { map: striped("mat", "#ffffff", "#d8c49a", 6, 3), key: "rope" })));
  return g;
}
/** A wall shelf of plates and pots. */
export function shelf(p: { w?: number } = {}) {
  const w = p.w ?? 1.6;
  const g = new THREE.Group();
  for (const y of [1.1, 1.55]) {
    g.add(box(w, 0.04, 0.3, PAL.woodDark, [0, y, 0]));
    for (let i = 0; i < 4; i++) {
      const x = -w / 2 + 0.25 + i * ((w - 0.5) / 3);
      if (i % 2) g.add(cyl(0.12, 0.12, 0.02, PAL.steel, [x, y + 0.04, 0], 12, false));
      else g.add(blob(0.11, i ? PAL.brick : PAL.steel, [x, y + 0.13, 0], 0.9, true, 1));
    }
  }
  return g;
}
const potGeo = new THREE.LatheGeometry([[0, 0], [0.13, 0.02], [0.2, 0.15], [0.16, 0.3], [0.08, 0.36], [0.1, 0.42]].map(([a, b]) => new THREE.Vector2(a, b)), 12);
/** The mud stove (chula): a clay block with two fire mouths, a pot on one, embers that glow at night. */
export function chula() {
  const g = new THREE.Group();
  g.add(box(1.3, 0.38, 0.65, PAL.clayDark));
  for (const x of [-0.32, 0.32]) {
    g.add(cyl(0.2, 0.2, 0.02, PAL.ink, [x, 0.38, 0], 14, false));
    const ember = box(0.24, 0.12, 0.03, "#7a2a10", [x, 0.08, 0.33], false);
    (ember.material as THREE.MeshToonMaterial) = toon("#7a2a10", { glow: "#ff7a2a" });
    ember.userData.bulb = x < 0;
    g.add(ember);
  }
  const pot = mesh(potGeo, toon(PAL.mud));
  pot.position.set(-0.32, 0.39, 0);
  pot.scale.setScalar(0.9);
  g.add(pot);
  return g;
}
/** Clay pots and a water pitcher (kolshi) in a group on the floor. */
export function pots(p: { seed?: number } = {}) {
  const r = rng(p.seed ?? 3);
  const g = new THREE.Group();
  for (let i = 0; i < 4; i++) {
    const m = mesh(potGeo, toon(i % 2 ? PAL.brick : PAL.mud));
    m.position.set(i * 0.42 - 0.6, 0, (r() - 0.5) * 0.2);
    m.scale.setScalar(0.8 + r() * 0.5);
    g.add(m);
  }
  return g;
}
/** A stack of firewood against the wall. */
export function firewood() {
  const g = new THREE.Group();
  const r = rng(17);
  for (let i = 0; i < 14; i++) {
    const y = 0.06 + Math.floor(i / 5) * 0.11, x = -0.45 + (i % 5) * 0.22 + (r() - 0.5) * 0.05;
    const c = new THREE.CylinderGeometry(0.05, 0.055, 0.9 + r() * 0.3, 6);
    c.rotateX(Math.PI / 2);
    const m = mesh(c, toon(i % 3 ? PAL.wood : PAL.woodDark), i % 2 === 0);
    m.position.set(x, y, 0);
    g.add(m);
  }
  return g;
}
