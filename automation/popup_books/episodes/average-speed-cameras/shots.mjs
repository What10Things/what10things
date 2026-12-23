import {comparison} from './comparison.mjs'
import {journey} from "./journey.mjs"
import {tracking} from "./tracking.mjs"
import {stage} from './motor.mjs'
import {elapsed} from './elapsed.mjs'
import {preloadAssets} from '../../production/assets/bank/bank.mjs'
await preloadAssets(['commissioned-c007141b74f14cc6c7a20d2ef8900847a9e6611b9a1df874b02f23e92fab9d48'],{maxEdge:1920})
export function renderShot(g,id,progress,{t,assetChoice}){
 g.save()
 try{
 const h=stage(g,t)
 h.plate=()=>assetChoice.draw(g,0,0,480,480*16/9,'cover')
 const i=Number(id.slice(1))
 h.insert=i===6
 if(i>=16&&i<=18)comparison(g,t,h)
 else if(i<11)tracking(g,t,h)
 else if(i>=11&&i<21)elapsed(g,t,h)
 else journey(g,t,h)
 return true
 }finally{g.restore()}
}
