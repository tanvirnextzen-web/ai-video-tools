import {writeFileSync} from "node:fs";
import {cartoonCharacter, cartoonAnatomy, styledAnatomy} from "@anime-studio/kit";
// Ma alone, slim-natural. Old sheet measured (front panel): total ~3.6 heads,
// head ~0.27H, shoulders ~0.24H wide, waist narrower than hips, saree skirt to
// ankles, low bun at nape, centre part, gold earrings+bangles, teal saree gold
// border, wide pallu diagonal left shoulder -> right hip, pleats front.
// v4 was bhutka: head x1.3, widths x1.3, heavy 0.34. Here gentle, natural.
const look:any={name:"Ma",build:"woman",heavy:0.18,limbs:"normal",jaw:"round",female:true,skin:"#e8b48c",hair:"bun",hairColor:"#241610",eyeColor:"#7a3f1d",lipstick:"#b45a4a",bindi:true,accent:"#d9a441",top:"dress",topColor:"#084f4e",top2:"#d9a441",saree:{color:"#1aa7b4",border:"#d9a441"},bottom:"longSkirt",bottomColor:"#0e7c7b",shoes:"sandals",shoeColor:"#6b4226",nose:"button",earrings:true};
const style={proportions:"cartoon",eyes:"oval",blush:true,ink:"#2E1A10",line:2.6} as const;
const a=styledAnatomy(cartoonAnatomy(look), style as any, look);
a.body.head=Math.round(a.body.head*1.06);
a.body.torso=Math.round(a.body.torso*1.14);
a.body.shoulders=Math.round(a.body.shoulders*1.04);
a.body.waist=Math.round(a.body.waist*1.06);
a.body.hips=Math.round(a.body.hips*1.14);
a.limbs.arm=[Math.round(a.limbs.arm[0]*0.96),Math.round(a.limbs.arm[1]*0.96)];
a.limbs.leg=[Math.round(a.limbs.leg[0]*0.96),Math.round(a.limbs.leg[1]*0.96)];
a.limbs.hand=+(a.limbs.hand*1.3).toFixed(2); // grip fingers span plate rim
a.face.eye=[+(a.face.eye[0]*0.9).toFixed(3), +(a.face.eye[1]*0.93).toFixed(3)];
a.face.eyeX=+(a.face.eye[0]+0.27).toFixed(3);
a.face.pupil=+(a.face.eye[0]*0.62).toFixed(3); // iris not dot (Arif v3 lesson)
a.face.nose=[0.1,0.08,0.12]; a.face.noseOut=0.03;
const ma=cartoonCharacter(look,{style:style as any, anatomy:a});
writeFileSync(new URL("./ma.toon.json",import.meta.url),JSON.stringify(ma));
console.log("ma slim-natural generated", Object.keys((ma as any).clips||{}).filter(k=>["scold","gasp","bendPick","sitDown"].includes(k)));
