import {flight} from "./flight.mjs"
import {radius} from "./radius.mjs"
import {sectional} from "./sectional.mjs"
import {preloadAssets} from '../../production/assets/bank/bank.mjs'
import {stage} from './stage.mjs'
import {chase} from './chase.mjs'
import {offsets} from './offsets.mjs'
import {section} from './insert.mjs'
await preloadAssets(['commissioned-cb2657fb157acf9eb7fef33606458a76c3257565ac7abc737416ccab5fc562a4'],{maxEdge:1920})
export function renderShot(g,id,progress,{t,assetChoice}){
 g.save()
 try{
  const h=stage(g,t)
  g.fillStyle='#fff4da';g.fillRect(0,0,480,855)
  h.plate=()=>assetChoice.draw(g,0,0,480,480*16/9,'cover')
  h.section=(...args)=>section(g,h,...args)
  const i=Number(id.slice(1))
  if(i<3)chase(g,t,h)
  else if(i<7)offsets(g,t,h)
  else if(i<11)sectional(g,t,h)
  else if(i<15)radius(g,t,h)
  else flight(g,t,h)
  return true
 }finally{g.restore()}
}
