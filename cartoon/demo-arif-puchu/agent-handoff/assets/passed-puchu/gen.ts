import {writeFileSync} from "node:fs";
import {animalCharacter} from "@anime-studio/kit";
// Puchu alone, slim-natural. Old sheet side panel measured (orange bbox 413x495px):
// head height ~0.38H, body chest-rump ~0.46H, leg ~0.34H, tail curve ~0.60H,
// tail thickness ~0.09H. v4 was chunky head2.15 legs0.42 legW2.7 tailW3.8 bodyLen0.78.
const puchu = animalCharacter({
  name:"Puchu", species:"cat",
  color:"#f29a3e", color2:"#fff8ee", color3:"#d97732",
  markings:["chest","belly","tailTip","socks","stripes","muzzle"],
  nose:"#e87a8a", earInner:"#f4a7b9",
  size:1.5, build:"normal", bodyLen:1.0, legs:0.76, muzzle:0.74,
  eyes:1.08, eyeColor:"#3f9e4d", head:1.58, earSize:1.02,
  tailW:2.35, tailLen:0.82, legW:1.55, whiskers:true,
});
writeFileSync(new URL("./puchu.toon.json", import.meta.url), JSON.stringify(puchu));
console.log("puchu slim-natural generated");
