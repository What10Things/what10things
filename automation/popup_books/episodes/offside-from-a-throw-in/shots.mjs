import {readFileSync} from 'node:fs';
import {preloadAssets, draw, creditsForAssets} from '../../production/assets/bank/bank.mjs';
import {line, shape, disc, studioPaper} from '../../production/assets/studio.mjs';

const request = JSON.parse(readFileSync(new URL('./asset-choices/two-hands-at-touchline/request.json',import.meta.url)));
const stadium='painted-night-match-in-a-football-stadium', ballId='props-panelled-football';
const selection=request.selection?.assetId;
const ids=[...(selection?[selection]:[]),ballId,stadium];
await preloadAssets(ids,{maxEdge:1920});
const palette={ink:'#102c38',white:'#fff4d5',yellow:'#ffcb69',blue:'#81ccf1',keeper:'#b8e9fb',grass:'#29674f', coral:'#ffb9a9'};
const {ink,white,yellow,blue,keeper,coral}=palette;
const red='#ed6e60';
const clamp=x=>Math.max(0,Math.min(1,x));
const ease=x=>{let u=clamp(x);return u*u*(3-2*u)};
const mix=(a,b,u)=>a+(b-a)*u;
function box(g,x,y,w,h,fill,r=8){
  g.fillStyle=fill;g.beginPath();g.roundRect(x,y,w,h,r);g.fill();
}
function label(g,s,x,y,sz=19,c=white,align='left',family='sans-serif'){
  g.font='bold '+sz+'px '+family;g.textAlign=align;g.textBaseline='middle';g.fillStyle=c;g.fillText(s,x,y);
}
function heading(g,s,k='TOUCHLINE   /   PAPER REPLAY'){
  label(g,k,22,29,14,yellow);label(g,s,20,69,31,white,'left','serif');
}
function badge(g,s,x,y,c=white){
  g.font='bold 16px sans-serif';let w=g.measureText(s).width+20;
  box(g,x,y,w,28,ink);label(g,s,x+10,y+14,16,c);
}
function ball(g,x,y,r){
  draw(g,ballId,x-r*1.42,y-r*1.42,r*2.84,r*2.84);
}
function marker(g,x,y,color,number,scale=1) {
  g.save();g.translate(x,y);g.scale(scale,scale);
  g.fillStyle='#12382d99';g.beginPath();g.ellipse(4,8,21,13,0,0,Math.PI*2);g.fill();
  // Low-relief playing pieces have boots and a head as well as squad numbers.
  for(const x of [-7,7]){box(g,x-2,12,4,8,ink,1);box(g,x-4,17,9,4,color===red?'#d6554d':ink,2);}
  disc(g,0,-21,6.5,'#dfad86',ink,1.2);
  shape(g,[[-9,-18],[-24,-8],[-19,1],[-12,-2],[-12,15],[12,15],[12,-2],[19,1],[24,-8],[9,-18],[4,-15],[-4,-15]],color,ink,2);
  line(g,[[-6,-16],[0,-12],[6,-16]],ink,2);label(g,String(number),0,1,20,ink,'center','sans-serif');
  g.restore();
}
function arrow(g,x,y,xx,yy,c){
  line(g,[[x,y],[xx,yy]],c,2);const a=Math.atan2(yy-y,xx-x);
  shape(g,[[xx,yy],[xx-9*Math.cos(a-.48),yy-9*Math.sin(a-.48)],[xx-9*Math.cos(a+.48),yy-9*Math.sin(a+.48)]],c);
}
function pitch(g,{rx=333,dx=263,kx=405,tx=100,relay=false,reference=false,keeperNumber='1',attackNumber='9',pass=false,swap=false,swapPhase=1}={}){
  // A cropped attacking half. The throwing spot is OUTSIDE the near touchline.
  box(g,14,299,452,236,'#97784b');box(g,18,298,444,230,'#356b51');
  for(let i=0;i<8;i++)box(g,21+i*55,301,55,220,i%2?'#367759':'#43805d',0);
  line(g,[[23,309],[440,309],[440,515],[23,515],[23,309]],'#d1ddaf',2);
  g.beginPath();g.arc(23,412,39,-Math.PI/2,Math.PI/2);g.strokeStyle='#cbdba7';g.lineWidth=1.5;g.stroke();disc(g,23,412,2,white);
  line(g,[[440,345],[379,345],[379,479],[440,479]],'#bdd5a6',1.6);
  line(g,[[440,380],[416,380],[416,443],[440,443]],'#bdd5a6',1.4);
  shape(g,[[440,388],[452,385],[452,437],[440,434]],'#819e8a',white,1.5);
  for(let i=0;i<5;i++)line(g,[[440,391+i*10],[452,390+i*10]],'#49685d',1);
  if(reference){
    const u=swap?swapPhase:0,nearLine=Math.min(mix(dx,kx,u),mix(kx,dx,u));
    g.save();g.setLineDash([6,4]);line(g,[[nearLine,313],[nearLine,510]],blue,2.7);g.restore();
    line(g,[[rx,316],[rx,500]],'#fbd78166',1.2);
  }
  const travel=swap?swapPhase:0;
  marker(g,mix(kx,dx,travel),mix(403,373,travel)+Math.sin(travel*Math.PI)*29,keeper,keeperNumber,.87);
  marker(g,mix(dx,kx,travel),mix(373,403,travel)-Math.sin(travel*Math.PI)*26,blue,4,.9);marker(g,rx,445,red,attackNumber,1.02);
  if(relay)marker(g,183,463,red,7,.86);
  marker(g,tx,pass?465:540,red,2,.78);
  arrow(g,323,286,432,286,yellow);label(g,'Attack',309,286,14,yellow,'right');
}
const throwStart=[100,517], footStart=[113,481];
function arc(g,from,to,fraction,loft=27,trail=true){
  const at=q=>[mix(from[0],to[0],q),mix(from[1],to[1],q)-4*loft*q*(1-q)];
  if(trail&&fraction>.01){g.save();g.setLineDash([4,5]);const pts=[];for(let i=0;i<22;i++)pts.push(at(fraction*i/21));line(g,pts,'#fff3d2',2);g.restore()}
  ball(g,...at(fraction),8.5);
}
function technique(g,choice,x,y,w,h){
  box(g,x,y,w,h,'#e9d7ae');
  g.save();g.beginPath();g.roundRect(x,y,w,h,8);g.clip();
  if(h<200){
    // Crop lower shirt, retaining the complete ball and both hands in the phone insert.
    const size=h*1.36;choice.draw(g,x+(w-size)/2,y-5,size,size,'contain');
  } else choice.draw(g,x+3,y+2,w-6,h-4,'contain');
  g.restore();
}
function foot(g,x,y,s,kick=0){
  g.save();g.translate(x,y);g.scale(s,s);g.rotate(-.24*kick);
  shape(g,[[-24,-91],[-1,-92],[4,-48],[12,-19],[-5,-10],[-17,-46]],'#f1c49b',ink,2);
  shape(g,[[-25,-94],[0,-96],[2,-65],[-22,-60]],red,ink,2);
  shape(g,[[-9,-21],[10,-27],[17,-17],[38,-11],[43,-3],[38,2],[-11,4],[-15,-1]],'#bb4841',white,2);
  line(g,[[5,-14],[12,-16],[8,-10],[17,-12]],white,2);g.restore();
}
function foreground(g,kind,ctx,p){
  if(kind==='hands'){const lift=ctx.t<.48?4*(1-ease(ctx.t/.48)):0;technique(g,ctx.assetChoice,22,107+lift,172,152);label(g,'At release',216,155,26);label(g,'Two hands',216,192,20,yellow);}
  if(kind==='boot'){box(g,22,108,172,150,'#37634d');foot(g,78,227,1.02,ease(p));ball(g,129+19*ease(p),223,15);label(g,'First touch',216,155,26);label(g,'From the boot',216,192,20,yellow);}
}
function message(g,s,sub){
  box(g,21,567,438,62,'#132c39');label(g,s,35,587,22,yellow);if(sub)label(g,sub,35,613,16,white);
}
function head(g,x,y,s){
  g.save();g.translate(x,y);g.scale(s,s);
  shape(g,[[-47,39],[-32,9],[-10,1],[8,1],[33,12],[49,40]],red,ink,2);
  box(g,-8,-3,17,14,'#c7805e',3);disc(g,0,-17,21,'#e8af88',ink,1.5);
  shape(g,[[-21,-13],[-23,-27],[-18,-36],[0,-42],[18,-35],[22,-23],[12,-28],[-1,-29],[-13,-21],[-17,-9]],'#382c30');
  disc(g,12,-18,1.6,ink);line(g,[[12,-5],[16,-6]],ink,1.4);label(g,'7',0,25,18,white,'center');g.restore();
}
function lens(g,mode,p,ctx){
  if(mode==='hands'){foreground(g,'hands',ctx,p);return}
  if(mode==='boot'||mode==='contact'){
    foreground(g,'boot',ctx,mode==='boot'?p:0);return
  }
  if(mode==='head'){
    box(g,22,108,177,151,'#597779');head(g,103,205,1.14);ball(g,115,153,11);
    label(g,'Glancing touch',218,155,25);label(g,'Red number 7',218,192,19,coral);return
  }
  if(mode==='trap'){
    box(g,22,108,177,151,'#37634d');foot(g,76,224,.96);ball(g,126,223,13);
    label(g,'At the receiver',212,158,24);label(g,'Red number 9',212,195,19,coral);return
  }
  if(mode==='count'||mode==='swap'){
    box(g,19,115,441,123,'#234354');marker(g,90,165,mode==='swap'?keeper:blue,mode==='swap'?1:4,1.6);
    marker(g,354,165,mode==='swap'?blue:keeper,mode==='swap'?4:1,1.6);
    label(g,'Second-last',90,220,18,white,'center');label(g,'Nearest goal',354,220,18,white,'center');return
  }
  if(mode==='grass'){
    box(g,21,113,436,130,'#305e48');for(let i=0;i<26;i++){let x=34+i*16;line(g,[[x,237],[x+4,223],[x+9,235]],'#7ca26b',1.5)}
    foot(g,169,211,.84);line(g,[[220,226],[313,226]],yellow,2.3);label(g,'Same spot',321,227,17);return
  }
  if(mode==='wait'||mode==='gone'){
    box(g,20,112,440,130,'#315c47');line(g,[[247,121],[247,234]],blue,3);
    marker(g,247,148,blue,4,1.03);marker(g,mode==='wait'?247:348,204,red,9,1.03);
    label(g,mode==='wait'?'Level':'Beyond',44,178,24,white);return
  }
  if(mode==='restart-kick'){
    box(g,20,112,440,130,'#315747');marker(g,106,176,blue,4,1.48);ball(g,129,208,12);
    label(g,'Blue restart',189,160,26);label(g,'Indirect free kick',189,197,20,white);return
  }
  // Rules-board establishing view keeps the generic setting out of positional evidence.
  g.save();g.beginPath();g.roundRect(20,111,440,140,8);g.clip();
  draw(g,stadium,20,52,440,244,{fit:'cover'});g.restore();
}
function restart(g,mode,p,ctx){
  if(mode==='hands'){technique(g,ctx.assetChoice,35,111,410,389);badge(g,'Facing the pitch',40,525);return}
  if(mode==='over'){
    const u=ease(Math.min(1,p/.63)), free=ease((p-.63)/.37);
    box(g,19,120,442,389,'#2c5256');box(g,19,427,442,82,'#43815a',0);
    line(g,[[231,428],[226,506]],white,5);
    // Side elevation: move hands and ball from behind the head, then separate at release.
    const a=mix(-2.44,-.71,u), ex=176+69*Math.cos(a), ey=305+69*Math.sin(a);
    shape(g,[[143,312],[176,298],[195,332],[194,378],[143,378]],red,ink,2);
    for(const [xx,footx] of [[149,141],[178,196]]){
      line(g,[[xx,378],[footx,399],[footx,427]],'#ebc19b',10);box(g,footx-8,422,25,9,'#bb4841',3);
    }
    disc(g,168,279,22,'#e8b08c',ink,1.6);
    shape(g,[[145,280],[148,264],[159,255],[177,256],[188,265],[171,264],[156,274],[151,284]],'#342a2e');
    disc(g,183,276,2,ink);shape(g,[[186,279],[194,285],[185,286]],'#e8b08c');
    for(const offset of [-5,5]){
      const elbowX=mix(112,202,u)+offset, elbowY=mix(281,287,u)+offset;
      line(g,[[157+offset,318],[elbowX,elbowY],[ex+offset*1.9,ey+1]],offset>0?'#dd9a79':'#f1c5a0',8);
      disc(g,ex+offset*1.9,ey+1,5,'#f1c5a0');
    }
    ball(g,ex+free*138,ey-11-free*20-Math.sin(Math.PI*free)*24,13);
    badge(g,'Side view',39,145);return
  }
  const edge=306;
  box(g,19,125,442,365,'#916948');box(g,19,125,442,edge-125,'#3d7854',0);box(g,19,edge-4,442,8,white,0);
  label(g,'IN',40,163,18,white);label(g,'OUT',40,463,18,white);
  if(mode==='feet'){
    for(const x of [181,274]){
      box(g,x-12,292,25,60,'#303a43',12);box(g,x-8,320,17,42,red,5);
      line(g,[[x-8,310],[x+8,310]],white,2);
    }
    badge(g,'Touchline',318,318);return
  }
  if(mode==='out'||mode==='spot'){
    marker(g,173,236,blue,4,1.15);const x=238,y=mode==='spot'?326:mix(283,330,ease(p));ball(g,x,y,14);
    line(g,[[238,284],[238,330]],'#f8cb70',1.3);if(mode==='spot')badge(g,'Restart here',273,347);
  }else{
    const u=mode==='cross'?ease(p):1;ball(g,220,mix(328,242,u),15);
    arrow(g,259,345,259,272,yellow);if(mode==='in')badge(g,'Back in play',289,229);
  }
}
function sideBySide(g,when,p){
  for(const [i,x] of [22,249].entries()){
    box(g,x,142,209,348,i?'#305746':'#444f51');
    label(g,i?'Wait level':'Already beyond',x+12,172,20,white);
    const y=265,dx=x+92,rx=when==='finish'?x+140:i?dx:x+140;
    line(g,[[dx,y-48],[dx,y+138]],blue,2.1);
    marker(g,dx,y,blue,4,.75);marker(g,rx,y+65,red,9,.80);
    marker(g,x+179,y+14,keeper,1,.66);marker(g,x+50,y+118,red,7,.76);
    ball(g,when==='finish'?rx+12:x+50,when==='finish'?y+79:y+97,7);
    if(when==='finish')badge(g,'Ball arrives',x+17,430);else badge(g,'Header',x+18,430);
  }
}
function credits(g){
  const words=creditsForAssets(ids).map(x=>x.credit).join('   •   ').split(/\s+/);
  g.font='bold 14px sans-serif';const lines=[];let row='';
  for(const word of words){if(row&&g.measureText(row+' '+word).width>423){lines.push(row);row=word}else row=row?row+' '+word:word}
  if(row)lines.push(row);let y=627-lines.length*18;box(g,18,y-14,444,lines.length*18+13,'#112a36');for(const l of lines){label(g,l,28,y,14);y+=18}
}
export function renderShot(g,id,p,ctx){
  const s=ctx.shot.scene;
  if(!s)return false;
  const dt=ctx.t-ctx.shot.start;
  studioPaper(g,'midnight');heading(g,s.title);
  if(s.detail==='restart')restart(g,s.mode,p,ctx);
  else if(s.detail==='pair'){sideBySide(g,s.mode,p)}
  else{
    const level=s.receiver==='level',running=s.receiver==='run';
    const progress=s.flight==='opening'?ease((ctx.t+.22)/4.44):ease(p*1.32);
    const rx=running?mix(263,333,progress):level?263:333;
    let dx=263;
    const receive=[rx+15,464];
    lens(g,s.lens,p,ctx);
    pitch(g,{rx,dx,pass:s.pass,swap:s.swap,swapPhase:s.swapMotion?ease(p):1,reference:s.reference!==false,relay:s.relay});
    if(s.winger)marker(g,s.winger==='run'?mix(179,215,progress):179,349,red,11,.85);
    const from=s.pass?footStart:throwStart;
    const headPoint=[183,435];
    switch(s.flight){
      case 'opening':arc(g,throwStart,receive,progress,28);break;
      case 'original':arc(g,throwStart,receive,1,28);break;
      case 'ball':ball(g,...from,9);break;
      case 'travel':arc(g,from,receive,progress,s.pass?0:28);break;
      case 'arrived':arc(g,from,receive,1,s.pass?0:28);break;
      case 'rolled':arc(g,footStart,[s.winger==='run'?mix(179,215,progress)+8:188,363],s.winger==='run'||s.winger==='hold'?1:progress,0);break;
      case 'tohead':arc(g,throwStart,headPoint,progress,29);break;
      case 'header':arc(g,throwStart,headPoint,1,29);break;
      case 'afterhead':arc(g,headPoint,receive,progress,20);break;
      case 'after':arc(g,headPoint,receive,1,20);break;
    }
    if(s.frozen&&dt>=.08){badge(g,'Freeze',29,315,white)}
    if(s.annotate==='goal'){badge(g,'Halfway',27,474,white);badge(g,'Goal line',357,315,white)}
    if(s.annotate==='shirt')badge(g,'Striker',300,475,coral);
  }
  if(s.footer)message(g,s.footer,s.note);
  if(s.credits)credits(g);
  return true;
}
