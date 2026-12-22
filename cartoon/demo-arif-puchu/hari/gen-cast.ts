import {writeFileSync} from "node:fs";
import {cartoonCharacter} from "@anime-studio/kit";
const rasel=cartoonCharacter({name:"Rasel",build:"kid",skin:"#c68642",hair:"tuft",hairColor:"#1a1a1a",hat:"capBack",hatColor:"#2b6cb0",top:"tee",topColor:"#2e9e5b",bottom:"shorts",bottomColor:"#22315e",shoes:"sneakers",shoeColor:"#333333",nose:"button"});
const ma=cartoonCharacter({name:"Ma",build:"woman",female:true,skin:"#e0ac82",hair:"bun",hairColor:"#241610",top:"dress",topColor:"#0e7c7b",top2:"#d9a441",bottom:"longSkirt",bottomColor:"#0e7c7b",shoes:"sandals",shoeColor:"#6b4226",nose:"button"});
for(const [k,v] of Object.entries({rasel,ma})) writeFileSync(new URL(`./${k}.toon.json`,import.meta.url),JSON.stringify(v,null,1));
console.log("cast ok");
