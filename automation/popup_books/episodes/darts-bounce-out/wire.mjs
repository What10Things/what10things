import {paint as f} from './paths.mjs'
import {paint as d} from './pull.mjs'
import {paint as c} from './fibres.mjs'
import {paint as a} from './opening.mjs'
import {paint as b} from './impact.mjs'
import {paint as releaseTip} from './exit.mjs'
import {dart,wd,fib} from './impact.mjs'
import {overhead} from './fibres.mjs'
export function paint(g,t,i,p){
 if(i>=34)releaseTip(g,t,i,p,dart,wd,fib)
 else if(i===33&&p<.45)d(g,t,32,p/.45)
 else if(i===33)b(g,t,9,(p-.45)/.55)
 else (i<5?a:i<10?b:i<22?c:i<32?f:d)(g,t,i,p)
 const start=t>=1.55&&t<=4.25
 if(start||t>245.25){
  const u=start?(t-1.55)/2.7:Math.min(1,(t-245.25)/4)
  g.save();g.beginPath();g.rect(0,105,480,490);g.clip()
  g.globalAlpha=start?Math.min(1,u*10,(1-u)*8):Math.min(1,u*4)
  g.fillStyle='#f7f6ee';g.fillRect(0,105,480,490)
  const z=start?1+6*u**3:1+6*(1-u)**3
  g.translate(240,350);g.scale(z,z);g.translate(-240,-350+108*(1-1/z))
  overhead(g,t,.18,true)
  g.restore()
 }
}
