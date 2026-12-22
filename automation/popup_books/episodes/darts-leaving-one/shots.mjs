import {preloadAssets} from '../../production/assets/bank/bank.mjs'
import {hostFor} from './host.mjs'
import {compare} from './compare.mjs'
import {finish} from './finish.mjs'
import {wire} from './wire.mjs'
import {visit} from './visit.mjs'
await preloadAssets(['commissioned-1d97028d23eabc792a3dc2849e5c7ae1f4de8bb8b7bf3a1f65e5633778cf1abb'],{maxEdge:1920})
export function renderShot(g,id,progress,{t,assetChoice}){
 g.save()
 try{
 if(assetChoice)assetChoice.draw(g,0,0,480,480*16/9,'cover')
 const grad=g.createLinearGradient(0,0,0,854)
 grad.addColorStop(0,'#fff7da');grad.addColorStop(1,'#d6dfcd');g.fillStyle=grad;g.fillRect(0,0,480,855)
 const host=hostFor(g,assetChoice)
 if(id==='s9') return wire(g,t,host)
 if(['s0','s1','s2','s3'].includes(id)) return visit(g,t,host)
 if(['s4','s5','s6','s7','s8'].includes(id))return compare(g,t,host)
 if(id==='s10')return finish(g,t,host)
 throw Error('Unknown shot '+id)
 }finally{g.restore()}
}
