import {writeFileSync} from "node:fs";
import {cartoonCharacter, cartoonAnatomy, styledAnatomy} from "@anime-studio/kit";
// Arif alone, slim-natural. Old sheet measured (front panel): total ~3.1 heads,
// head ~0.32H, tee torso ~0.27H, shorts+legs+shoes ~0.36H, head width ~ shoulder
// width, arms slim-medium. v4 was bhutka: head x1.38, shoulders x1.3, waist x1.34,
// hips x1.32, thick limbs, heavy 0.22. Here: gentle head, natural widths.
const look:any={name:"Arif",build:"kid",heavy:0.08,limbs:"normal",jaw:"round",skin:"#e8b48c",hair:"curly",hairColor:"#3a2415",eyeColor:"#4a2c17",top:"stripes",topColor:"#ff6b5b",top2:"#ffc93c",stripeWidth:0.36,bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#2b6cb0",socks:"#ffffff",nose:"button"};
const style={proportions:"cartoon",eyes:"oval",blush:true,ink:"#2E1A10",line:2.6} as const;
const a=styledAnatomy(cartoonAnatomy(look), style as any, look);
a.body.head=Math.round(a.body.head*1.02);
a.body.torso=Math.round(a.body.torso*1.18);
a.body.hip=Math.round(a.body.hip*1.0);
a.body.shoulders=Math.round(a.body.shoulders*1.14);
a.body.waist=Math.round(a.body.waist*1.10);
a.body.hips=Math.round(a.body.hips*1.12);
a.limbs.shoe=+(a.limbs.shoe*0.88).toFixed(2); // v3: sole/socks visible, no blob
a.face.eye=[+(a.face.eye[0]*0.92).toFixed(3), +(a.face.eye[1]*0.95).toFixed(3)]; // v3 bigger eyes
a.face.eyeX=+(a.face.eye[0]+0.28).toFixed(3);
a.face.pupil=+(a.face.eye[0]*0.52).toFixed(3); // v3 iris not dot
a.limbs.arm=[Math.round(a.limbs.arm[0]*0.92),Math.round(a.limbs.arm[1]*0.92)];
a.limbs.leg=[Math.round(a.limbs.leg[0]*0.94),Math.round(a.limbs.leg[1]*0.94)];
a.limbs.hand=+(a.limbs.hand*1.35).toFixed(2);
a.face.nose=[0.1,0.08,0.12]; a.face.noseOut=0.03;
const arif=cartoonCharacter(look,{style:style as any, anatomy:a});
writeFileSync(new URL("./arif.toon.json",import.meta.url),JSON.stringify(arif));
console.log("arif slim-natural generated");

