import {impact} from './impact.mjs'
import {pivot} from './pivot.mjs'
import {paint} from './motion.mjs'
import {preloadAssets} from '../../production/assets/bank/bank.mjs'
await preloadAssets(['commissioned-5680b0ffbd08d5c1879455dfde95613aa6a8eacfbfd563b9d7c93c47cc45f56c'],{maxEdge:1920})
export function renderShot(g,id,progress,{t,assetChoice}){
 const i=Number(id.slice(1))
 g.save()
 try{if(i>=14)impact(g,t);else if(i===5)pivot(g,t);else paint(g,t,i,()=>assetChoice.draw(g,0,0,480,480*16/9,'cover'))}finally{g.restore()}
 const text=t>=36.24861678004535&&t<38.74861678004535?"Follow for more dart flight puzzles":t<3.2?"10 Things About Darts \u2022 02/10":''
 if(text){g.save();g.font='bold 19px DejaVu Sans';g.fillStyle='#122b41';g.fillRect(24,48,410,45);g.textAlign='center';g.fillStyle='white';g.fillText(text,229,77,392);g.restore()}
 return true
}
