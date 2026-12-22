import {writeFileSync} from "node:fs";
import {cartoonCharacter, animalCharacter, cartoonAnatomy, styledAnatomy} from "@anime-studio/kit";
// v2: Gemini feedback validated with own eyes. Chibi anatomy: bigger head, wider torso,
// thicker limbs, smaller wider-spaced eyes with iris+highlight, ink #2E1A10.
function chibi(look:any, headK:number, eyeK=0.68){
  const style={proportions:"cartoon",eyes:"oval",blush:true,ink:"#2E1A10",line:2.6} as const;
  const a=styledAnatomy(cartoonAnatomy(look), style as any, look);
  a.body.head=Math.round(a.body.head*headK);
  a.body.shoulders=Math.round(a.body.shoulders*1.18);
  a.body.waist=Math.round(a.body.waist*1.22);
  a.body.hips=Math.round(Math.max(a.body.hips*1.15, a.body.waist*0.95));
  a.face.eye=[+(a.face.eye[0]*eyeK).toFixed(3), +(a.face.eye[1]*eyeK).toFixed(3)];
  a.face.eyeX=+(a.face.eye[0]+0.24).toFixed(3);
  a.face.pupil=+(a.face.eye[0]*0.42).toFixed(3);
  return cartoonCharacter(look,{style:style as any, anatomy:a});
}
const cast:any={
 arif:chibi({name:"Arif",build:"kid",heavy:0.18,limbs:"thick",jaw:"chubby",skin:"#e8b48c",hair:"curly",hairColor:"#3a2415",eyeColor:"#4a2c17",top:"stripes",topColor:"#ff6b5b",top2:"#ffc93c",stripeWidth:0.3,bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#2b6cb0",socks:"#ffffff",nose:"button"},1.18),
 puchu:animalCharacter({name:"Puchu",species:"cat",color:"#f28c28",color2:"#ffffff",markings:["chest","belly","tailTip","socks","stripes","muzzle"],nose:"#ff8fab",earInner:"#ffb3c1",size:1.5,build:"chunky",legs:0.62,muzzle:0.75,eyes:0.95,eyeColor:"#1f9d55",head:1.45,earSize:1.15,tailW:1.7,legW:1.45,whiskers:true}),
 ma:chibi({name:"Ma",build:"woman",heavy:0.3,limbs:"normal",jaw:"chubby",female:true,skin:"#e8b48c",hair:"bun",hairColor:"#241610",eyeColor:"#3a2415",bindi:true,top:"dress",topColor:"#0a5f5e",top2:"#d9a441",saree:{color:"#17a2a8",border:"#d9a441"},bottom:"longSkirt",bottomColor:"#0e7c7b",shoes:"sandals",shoeColor:"#6b4226",nose:"button",earrings:true},1.22),
 karim:chibi({name:"Karim",build:"man",heavy:0.62,limbs:"thick",jaw:"chubby",skin:"#c68642",hair:"sidePart",hairColor:"#1a1a1a",eyeColor:"#2a1a10",moustache:true,top:"shirt",pattern:"checks",topColor:"#a8d8a8",top2:"#eaf6ea",stripe:"#1d7a6b",gamchha:"#c62828",bottom:"longSkirt",bottomColor:"#2b4c9b",lungi:"#9fc7ee",shoes:"sandals",shoeColor:"#6b4226",nose:"round"},1.15),
 rasel:chibi({name:"Rasel",build:"kid",heavy:0.15,limbs:"thick",jaw:"chubby",skin:"#d99a63",hair:"tuft",hairColor:"#1a1a1a",eyeColor:"#3a2415",hat:"capBack",hatColor:"#2b6cb0",top:"tee",topColor:"#2e9e5b",bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#2b6cb0",socks:"#ffffff",nose:"button"},1.18),
 mitu:chibi({name:"Mitu",build:"child",heavy:0.35,limbs:"thick",jaw:"chubby",female:true,skin:"#f0c09a",hair:"braids",hairColor:"#2a1a10",eyeColor:"#3a2415",accent:"#ff5b8f",top:"dress",topColor:"#ffc93c",top2:"#ff8fab",bottom:"skirt",bottomColor:"#ffc93c",shoes:"sandals",shoeColor:"#ff5b8f",nose:"button"},1.2),
 bhulu:animalCharacter({name:"Bhulu",species:"dog",color:"#8a5a33",color2:"#f5e6c8",markings:["chest","belly","socks","muzzle"],nose:"#2a1a10",collar:"#d93a2b",size:1.2,build:"chunky",legs:0.8,eyes:0.95,head:1.4,earSize:1.35,tailW:1.5,legW:1.4}),
};
for(const [k,v] of Object.entries(cast)) writeFileSync(new URL(`./${k}.toon.json`,import.meta.url),JSON.stringify(v));
console.log("cast v2",Object.keys(cast));
