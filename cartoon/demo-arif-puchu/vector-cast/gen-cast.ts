import {writeFileSync} from "node:fs";
import {cartoonCharacter, animalCharacter} from "@anime-studio/kit";
// Locked illustrated cast -> animeStudio vector kits (candidate, NOT locked until Tanvir says)
const kid={style:{proportions:"cartoon",eyes:"big",blush:true}} as const;
const adult={style:{proportions:"bigHead",eyes:"big",blush:true}} as const;
const cast:any={
 arif:cartoonCharacter({name:"Arif",build:"kid",skin:"#e0ac82",hair:"curly",hairColor:"#3a2415",top:"stripes",topColor:"#ff6b5b",top2:"#ffc93c",stripeWidth:0.3,bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#2b6cb0",socks:"#ffffff",nose:"button"},kid),
 puchu:animalCharacter({name:"Puchu",species:"cat",color:"#f28c28",color2:"#ffffff",markings:["chest","belly","tailTip","socks","stripes","muzzle"],nose:"#ff8fab",earInner:"#ffb3c1",size:1.45,build:"chunky",legs:0.68,muzzle:0.8,eyes:1.2,eyeColor:"#1f9d55"}),
 ma:cartoonCharacter({name:"Ma",build:"woman",female:true,skin:"#e0ac82",hair:"bun",hairColor:"#241610",top:"dress",topColor:"#0a5f5e",top2:"#d9a441",saree:{color:"#17a2a8",border:"#d9a441"},bottom:"longSkirt",bottomColor:"#0e7c7b",shoes:"sandals",shoeColor:"#6b4226",nose:"button",earrings:true},adult),
 karim:cartoonCharacter({name:"Karim",build:"man",heavy:0.35,skin:"#c68642",hair:"sidePart",hairColor:"#1a1a1a",moustache:true,top:"shirt",pattern:"checks",topColor:"#2e9e5b",top2:"#1d6b3c",sweater:"#d93a2b",bottom:"longSkirt",bottomColor:"#2b4c9b",shoes:"sandals",shoeColor:"#6b4226",nose:"round"},adult),
 rasel:cartoonCharacter({name:"Rasel",build:"kid",skin:"#c68642",hair:"tuft",hairColor:"#1a1a1a",hat:"capBack",hatColor:"#2b6cb0",top:"tee",topColor:"#2e9e5b",bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#333333",socks:"#ffffff",nose:"button"},kid),
 mitu:cartoonCharacter({name:"Mitu",build:"child",heavy:0.25,female:true,skin:"#e8b48c",hair:"braids",hairColor:"#2a1a10",accent:"#ff5b8f",top:"dress",topColor:"#ffc93c",top2:"#ff8fab",bottom:"skirt",bottomColor:"#ffc93c",shoes:"sandals",shoeColor:"#ff5b8f",nose:"button"},kid),
 bhulu:animalCharacter({name:"Bhulu",species:"dog",color:"#8a5a33",color2:"#f5e6c8",markings:["chest","belly","socks","muzzle"],nose:"#333333",collar:"#d93a2b",size:1.15,build:"chunky",eyes:1.2}),
};
for(const [k,v] of Object.entries(cast)) writeFileSync(new URL(`./${k}.toon.json`,import.meta.url),JSON.stringify(v));
console.log("cast",Object.keys(cast));
