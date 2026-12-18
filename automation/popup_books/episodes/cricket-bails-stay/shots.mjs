import {preloadAssets} from '../../production/assets/bank/bank.mjs';
import {finale} from './wicket.mjs';
import {draw as opening} from './opening.mjs';
import {draw as middle} from './middle.mjs';
await preloadAssets(['commissioned-4ef73199ba3e32bd22e6310939e590d22eee0814f4e2c9d939601cc9d04ff154'],{maxEdge:1920});
export function renderShot(g,id,progress,{t,shot,assetChoice}){
  g.save();
  try {
    if (shot.turn>=18) finale(g,t,assetChoice);
    else if (shot.turn>=8) middle(g,t);
    else opening(g,t);
  } finally { g.restore(); }
  return true;
}
