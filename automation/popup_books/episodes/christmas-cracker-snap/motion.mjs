import {paint as pull} from './pull.mjs'
import {paint as workshop} from './workshop.mjs'
import {paint as snap} from './snap.mjs'
export function paint(g,t,i,insert) {
 const render = i < 4 ? pull : i < 12 ? workshop : snap
 render(g,t,i,insert)
}
