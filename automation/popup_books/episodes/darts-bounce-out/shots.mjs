import {paint} from './wire.mjs'
import {preloadAssets} from '../../production/assets/bank/bank.mjs'
await preloadAssets(['commissioned-46fe0c0e8cab90ec6ec0275af9a918f50379717770107c4e842ec239878d4056'],{maxEdge:1920})
export function renderShot(g,id,p,{t,assetChoice}){
 const i=Number(id.slice(1))
 g.save()
 try{paint(g,t,i,p)}finally{g.restore()}
 if(i===4)assetChoice.draw(g,310,108,150,150*16/9,'cover')
 const follow=t>=35.15&&t<39.31
 if(follow||t<3.3){
  g.save();g.fillStyle='#102d41';g.beginPath();g.roundRect(22,28,424,follow?65:46,10);g.fill()
  g.textAlign='center';g.fillStyle='#fff9e2';g.font='bold 19px DejaVu Sans'
  g.fillText(follow?'Follow for more darts puzzles':'10 Things About Darts  •  03/10',234,57,399)
  if(follow)g.fillText('you can see in slow motion.',234,81,399)
  g.restore()
 }
 return true
}
