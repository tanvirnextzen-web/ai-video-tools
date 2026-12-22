import {writeFileSync} from "node:fs";
import {cartoonCharacter, animalCharacter} from "@anime-studio/kit";
const cast:any={
 bhulu:animalCharacter({name:"Bhulu",species:"dog",color:"#8a5a33",color2:"#f5e6c8",markings:["chest","belly","socks","muzzle"],nose:"#333333",size:1.2,build:"chunky"}),
 mitu:cartoonCharacter({name:"Mitu",build:"kid",skin:"#e0ac82",hair:"tuft",hairColor:"#2a1a10",top:"stripes",topColor:"#ffc93c",top2:"#ff8fab",bottom:"shorts",bottomColor:"#ff8fab",shoes:"sneakers",shoeColor:"#ff8fab"}),
 rasel:cartoonCharacter({name:"Rasel",build:"kid",skin:"#c68642",hair:"tuft",hairColor:"#1a1a1a",top:"stripes",topColor:"#2e9e5b",top2:"#ffffff",bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#333333"}),
};
for(const [k,v] of Object.entries(cast)) writeFileSync(new URL(`./${k}.toon.json`,import.meta.url),JSON.stringify(v,null,1));
console.log(Object.keys(cast));
