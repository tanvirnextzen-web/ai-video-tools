import {writeFileSync} from "node:fs";
import {animalCharacter} from "@anime-studio/kit";
// v5 Puchu ONLY. Tanvir 2026-12-22: one character at a time, v4 sizes "bhutka" (too bulky).
// Target = locked illustrated Puchu natural kitten ratios (side panel, model-sheet.webp):
//   head width ~0.79x torso length, torso depth ~0.71x torso length,
//   belly clearance ~0.65x torso depth, tail thickness ~0.19x torso length,
//   tail length ~1.25x torso length, ear height ~0.44x head height (incl. ears).
// Between v2 (head1.45 legs0.62 legW1.45 tailW1.7 chunky = skinny tube) and
// v4 (head2.15 bodyLen0.78 legs0.42 legW2.7 tailW3.8 chunky = bhutka):
// build normal (not chunky), body back to near-full length, legs longer+medium,
// head medium-big, tail medium-thick. Other 6 characters untouched.
const puchu = animalCharacter({
  name: "Puchu", species: "cat",
  color: "#f28c28", color2: "#fff8ee", color3: "#c96a1e",
  markings: ["chest", "belly", "tailTip", "socks", "stripes", "muzzle"],
  nose: "#ff8fab", earInner: "#ffb3c1",
  size: 1.35, build: "normal", bodyLen: 0.90,
  legs: 0.64, legW: 1.8,
  head: 1.72, earSize: 1.15, eyes: 1.15, eyeColor: "#1f9d55", muzzle: 0.62,
  tailW: 2.6, tailLen: 0.95, whiskers: true,
});
writeFileSync(new URL("./puchu.toon.json", import.meta.url), JSON.stringify(puchu));
console.log("puchu v5 written");
