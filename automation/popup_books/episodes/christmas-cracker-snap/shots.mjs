import {paint} from './motion.mjs'
import {preloadAssets} from '../../production/assets/bank/bank.mjs'
await preloadAssets(['commissioned-206660457945efb7d551d4df6ce8302892a75eeb3e6faa85d8815cf16a64f62d'],{maxEdge:1920})
export function renderShot(g,id,progress,{t,assetChoice}){
 const i=parseInt(id.slice(1),10)
 g.save()
 try{paint(g,t,i,assetChoice&&(()=>assetChoice.draw(g,0,0,480,480*16/9,'cover')))}finally{g.restore()}
 const text=t>=10.22&&t<14.1?"Which came first?":t>=36.47555555555556&&t<38.97555555555556?"Follow for more hidden mechanisms":t<3.2?"":''
 if(text){g.save();g.font='bold 19px DejaVu Sans';g.fillStyle='#122b41';g.fillRect(24,48,410,45);g.textAlign='center';g.fillStyle='white';g.fillText(text,229,77,392);g.restore()}
 return true
}
