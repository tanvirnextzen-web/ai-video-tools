import {writeFileSync} from "node:fs";
import {cartoonCharacter, animalCharacter, cartoonAnatomy, styledAnatomy} from "@anime-studio/kit";
// v4: Gemini v3 fixes. Compact chibi animals, curls, braids/bows, pallu, plaid lungi.
function chibi(look:any, headK:number, kid=false){
  const style={proportions:"cartoon",eyes:"oval",blush:true,ink:"#2E1A10",line:2.6} as const;
  const a=styledAnatomy(cartoonAnatomy(look), style as any, look);
  a.body.head=Math.round(a.body.head*headK);
  if(kid){ a.body.hip=Math.round(a.body.hip*0.86); a.body.torso=Math.round(a.body.torso*0.94); }
  a.body.shoulders=Math.round(a.body.shoulders*1.3);
  a.body.waist=Math.round(a.body.waist*1.34);
  a.body.hips=Math.round(Math.max(a.body.hips*1.32, a.body.waist*1.0));
  a.body.depth=Math.round(a.body.depth*1.15);
  a.limbs.arm=[Math.round(a.limbs.arm[0]*1.22),Math.round(a.limbs.arm[1]*1.22)];
  a.limbs.leg=[Math.round(a.limbs.leg[0]*1.24),Math.round(a.limbs.leg[1]*1.24)];
  a.limbs.hand=Math.round(a.limbs.hand*1.18);
  a.limbs.shoe=+(a.limbs.shoe*1.3).toFixed(2);
  a.face.eye=[+(a.face.eye[0]*0.68).toFixed(3), +(a.face.eye[1]*0.68).toFixed(3)];
  a.face.eyeX=+(a.face.eye[0]+0.26).toFixed(3);
  a.face.pupil=+(a.face.eye[0]*0.42).toFixed(3);
  return cartoonCharacter(look,{style:style as any, anatomy:a});
}
const cast:any={
 arif:chibi({name:"Arif",build:"kid",heavy:0.22,limbs:"thick",jaw:"chubby",skin:"#e8b48c",hair:"curly",hairColor:"#3a2415",eyeColor:"#4a2c17",top:"stripes",topColor:"#ff6b5b",top2:"#ffc93c",stripeWidth:0.3,bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#2b6cb0",socks:"#ffffff",nose:"button"},1.38,true),
 puchu:animalCharacter({name:"Puchu",species:"cat",color:"#f28c28",color2:"#fff8ee",color3:"#c96a1e",markings:["chest","belly","tailTip","socks","stripes","muzzle"],nose:"#ff8fab",earInner:"#ffb3c1",size:1.4,build:"chunky",bodyLen:0.78,legs:0.42,muzzle:0.55,eyes:1.25,eyeColor:"#1f9d55",head:2.15,earSize:1.3,tailW:3.8,tailLen:0.8,legW:2.7,whiskers:true}),
 ma:chibi({name:"Ma",build:"woman",heavy:0.34,limbs:"normal",jaw:"chubby",female:true,skin:"#e8b48c",hair:"bun",hairColor:"#241610",eyeColor:"#3a2415",bindi:true,top:"dress",topColor:"#0a5f5e",top2:"#d9a441",saree:{color:"#1b9aaa",border:"#d9a441"},bottom:"longSkirt",bottomColor:"#0e7c7b",shoes:"sandals",shoeColor:"#6b4226",nose:"button",earrings:true},1.3),
 karim:chibi({name:"Karim",build:"man",heavy:0.62,limbs:"thick",jaw:"chubby",skin:"#c68642",hair:"sidePart",hairColor:"#1a1a1a",eyeColor:"#2a1a10",moustache:true,top:"shirt",pattern:"checks",topColor:"#a8d8a8",top2:"#eaf6ea",stripe:"#1d7a6b",gamchha:"#c62828",bottom:"longSkirt",bottomColor:"#7fb2e5",lungi:"#1d4e89",shoes:"sandals",shoeColor:"#6b4226",nose:"round"},1.24),
 rasel:chibi({name:"Rasel",build:"kid",heavy:0.18,limbs:"thick",jaw:"chubby",skin:"#d99a63",hair:"tuft",hairColor:"#1a1a1a",eyeColor:"#3a2415",hat:"capBack",hatColor:"#2b6cb0",top:"tee",topColor:"#2e9e5b",bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#2b6cb0",socks:"#ffffff",nose:"button"},1.38,true),
 mitu:chibi({name:"Mitu",build:"child",heavy:0.4,limbs:"thick",jaw:"chubby",female:true,skin:"#f0c09a",hair:"braids",hairColor:"#2a1a10",eyeColor:"#3a2415",accent:"#ff5b8f",top:"dress",puffSleeves:true,topColor:"#ffc93c",top2:"#e0a81e",bottom:"skirt",bottomColor:"#ffc93c",shoes:"sandals",shoeColor:"#ff5b8f",nose:"button"},1.4,true),
 bhulu:animalCharacter({name:"Bhulu",species:"dog",color:"#9a683c",color2:"#f5e6c8",color3:"#6e3f22",markings:["chest","belly","socks","muzzle"],nose:"#2a1a10",collar:"#d93a2b",collarW:1.9,size:1.12,build:"chunky",bodyLen:0.8,legs:0.54,muzzle:0.65,eyes:1.1,head:2.1,earSize:1.25,tailW:3.0,tailLen:0.9,legW:2.6}),
};
for(const [k,v] of Object.entries(cast)) writeFileSync(new URL(`./${k}.toon.json`,import.meta.url),JSON.stringify(v));
console.log("cast v4",Object.keys(cast));
