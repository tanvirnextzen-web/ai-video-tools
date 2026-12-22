import { writeFileSync } from "node:fs";
import { cartoonCharacter, animalCharacter } from "@anime-studio/kit";
const arif = cartoonCharacter({name:"Arif",build:"kid",skin:"#e0ac82",hair:"tuft",hairColor:"#3a2415",top:"stripes",topColor:"#ff6b5b",top2:"#ffc93c",bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#2b6cb0",socks:"#ffffff",nose:"button"});
const puchu = animalCharacter({name:"Puchu",species:"cat",color:"#f28c28",color2:"#ffffff",markings:["chest","belly","tailTip","socks","stripes","muzzle"],nose:"#ff8fab",earInner:"#ffb3c1",size:1.35,build:"chunky",eyes:1.2});
writeFileSync(new URL("./arif.toon.json",import.meta.url),JSON.stringify(arif,null,1));
writeFileSync(new URL("./puchu.toon.json",import.meta.url),JSON.stringify(puchu,null,1));
console.log("ok", Object.keys((arif as any).clips||{}).slice(0,40));
console.log("cat", Object.keys((puchu as any).clips||{}));
