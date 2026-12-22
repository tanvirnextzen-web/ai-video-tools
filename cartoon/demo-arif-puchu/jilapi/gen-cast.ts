import {writeFileSync} from "node:fs";
import {cartoonCharacter, animalCharacter} from "@anime-studio/kit";
// Arif: curly = perm (clump curls, crown not flattened), coral tee+yellow stripe, navy shorts, blue sneakers
const arif=cartoonCharacter({name:"Arif",build:"kid",skin:"#e0ac82",hair:"puffs",hairColor:"#3a2415",top:"stripes",topColor:"#ff6b5b",top2:"#ffc93c",bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#2b6cb0",socks:"#ffffff",nose:"button"});
// Puchu: orange tabby, white chest/tail tip, GREEN eyes (eyeColor patch), pink nose/ears
const puchu=animalCharacter({name:"Puchu",species:"cat",color:"#f28c28",color2:"#ffffff",markings:["chest","belly","tailTip","socks","stripes","muzzle"],nose:"#ff8fab",earInner:"#ffb3c1",size:1.35,build:"chunky",eyes:1.25,eyeColor:"#1f9d55"});
// Mitu: braids + pink accent ribbons, yellow frock (dress), pink sandals
const mitu=cartoonCharacter({name:"Mitu",build:"child",female:true,skin:"#e8b48c",hair:"braids",hairColor:"#2a1a10",accent:"#ff5b8f",top:"dress",topColor:"#ffc93c",top2:"#ff8fab",bottom:"skirt",bottomColor:"#ffc93c",shoes:"sandals",shoeColor:"#ff5b8f",nose:"button"});
// Karim Chacha: man, moustache, green checked shirt, red gamchha (sweater over shoulders), blue lungi (longSkirt), sandals
const karim=cartoonCharacter({name:"Karim",build:"man",heavy:0.35,skin:"#c68642",hair:"sidePart",hairColor:"#1a1a1a",moustache:true,top:"shirt",pattern:"checks",topColor:"#2e9e5b",top2:"#1d6b3c",sweater:"#d93a2b",bottom:"longSkirt",bottomColor:"#2b4c9b",shoes:"sandals",shoeColor:"#6b4226",nose:"round"});
for(const [k,v] of Object.entries({arif,puchu,mitu,karim})) writeFileSync(new URL(`./${k}.toon.json`,import.meta.url),JSON.stringify(v,null,1));
console.log("cast ok",Object.keys((puchu as any).clips||{}).join(","));
