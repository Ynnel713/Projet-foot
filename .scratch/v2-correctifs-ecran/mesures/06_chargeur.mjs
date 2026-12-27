import {registerHooks} from "node:module"; import fs from "node:fs"; import {fileURLToPath} from "node:url";
registerHooks({resolve(s,c,n){try{return n(s,c)}catch(e){return n(s+".js",c)}},
 load(u,c,n){if(u.endsWith(".json"))return{format:"module",shortCircuit:true,source:"export default "+fs.readFileSync(fileURLToPath(u),"utf8")};return n(u,c)}});
