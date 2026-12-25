import {paint as f} from './paths.mjs'
import {paint as d} from './pull.mjs'
import {paint as c} from './fibres.mjs'
import {paint as a} from './opening.mjs'
import {paint as b} from './impact.mjs'
export function paint(g,t,i,p){(i<5?a:i<10?b:i<22?c:i<32?f:d)(g,t,i,p)}
