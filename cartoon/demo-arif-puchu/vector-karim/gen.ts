import {writeFileSync} from "node:fs";
import {cartoonCharacter, cartoonAnatomy, styledAnatomy} from "@anime-studio/kit";
// Karim Chacha alone, slim-natural (stocky middle-aged, NOT bhutka).
// Old locked sheet measured (karim-chacha-front.png, 745px): ~3.3 heads,
// head ~0.30H, shirt hem ~0.69H, lungi hem ~0.92H (mid-shin), sandals.
// Shoulders ~1.5 head widths, soft belly, not barrel. Green checked shirt with
// button placket + collar, red-white gamchha hanging vertically over the
// near shoulder, blue plaid lungi, thick black moustache, side-part hair.
// v4 was bhutka: heavy 0.62, limbs thick, chibi x1.24.
const look:any={name:"Karim",build:"man",heavy:0.36,limbs:"thick",jaw:"round",skin:"#c98a5a",hair:"sidePartShort",hairColor:"#1d1a18",eyeColor:"#3a2415",moustache:true,top:"shirt",pattern:"gingham",noPocket:true,topColor:"#7cc47a",top2:"#6db36a",stripe:"#2f8a3c",checkLight:"#eef7ea",gamchha:"#d03a35",bottom:"longSkirt",bottomColor:"#7fb2e5",lungi:"#3a6fb0",shoes:"sandals",shoeColor:"#6b4226",nose:"round",browThick:1.7,moustacheY:0.09};
const style={proportions:"cartoon",eyes:"oval",blush:true,ink:"#2E1A10",line:2.6} as const;
const a=styledAnatomy(cartoonAnatomy(look), style as any, look);
const k=JSON.parse(process.env.KARIM_TUNE||"{}");
const m=(v:number,f=1)=>Math.round(v*f);
a.body.head=m(a.body.head,k.head??0.95);
a.body.torso=m(a.body.torso,k.torso??1.22);
a.body.shoulders=m(a.body.shoulders,k.shoulders??1.4);
a.body.waist=m(a.body.waist,k.waist??1.12);
a.body.hips=m(a.body.hips,k.hips??1.1);
a.limbs.arm=[m(a.limbs.arm[0],0.96),m(a.limbs.arm[1],0.96)];
a.limbs.leg=[m(a.limbs.leg[0],k.leg??0.86),m(a.limbs.leg[1],k.leg??0.86)];
a.limbs.hand=+(a.limbs.hand*1.3).toFixed(2); // grip fingers wrap kettle handle / glass
a.face.eye=[+(a.face.eye[0]*0.88).toFixed(3), +(a.face.eye[1]*0.9).toFixed(3)];
a.face.eyeX=+(a.face.eye[0]+0.27).toFixed(3);
a.face.pupil=+(a.face.eye[0]*0.6).toFixed(3); // iris, not dot
a.face.nose=[0.11,0.09,0.13]; a.face.noseOut=0.035;
a.face.mouthY=+(a.face.mouthY+0.09).toFixed(3); a.face.chinY=Math.max(a.face.chinY, a.face.mouthY+0.32); // smile shows under the moustache
const karim=cartoonCharacter(look,{style:style as any, anatomy:a});
writeFileSync(new URL("./karim.toon.json",import.meta.url),JSON.stringify(karim));
console.log("karim generated; anatomy", JSON.stringify(a.body), JSON.stringify(a.limbs));
