import {readFileSync} from 'node:fs';
import {preloadAssets, draw, creditsForAssets} from '../../production/assets/bank/bank.mjs';
import {disc, line, shape} from '../../production/assets/studio.mjs';

const request = JSON.parse(readFileSync(new URL('./asset-choices/liverpool-pot-two/request.json', import.meta.url)));
const ground = 'painted-night-match-in-a-football-stadium';
const visibleIds=[ground, request.selection?.assetId].filter(Boolean);
await preloadAssets(visibleIds, {maxEdge:1920});
const endCredits=creditsForAssets(visibleIds).map(row=>row.credit);
const ink = '#14273a', cream = '#fff3ce', gold = '#ffd174', rose = '#df785e', teal = '#68c3af';
const home = ['Atlético de Madrid', 'Porto', 'Villarreal', 'Lens'];
const away = ['Inter', 'Club Brugge', 'Fenerbahçe', 'LASK'];
const clamp = u => Math.min(1, Math.max(0, u));
const ease = u => {const n=clamp(u);return n*n*(3-2*n)};
function rect(g,x,y,w,h,c,r=4){
  g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill();
}
function letters(g,s,x,y,size,c=ink,align='left',family='sans-serif',limit=450){
  g.textAlign=align;g.textBaseline='middle';g.font='bold '+size+'px '+family;
  while(g.measureText(s).width>limit && size>10)g.font='bold '+(--size)+'px '+family;
  g.fillStyle=c;g.fillText(s,x,y);
}
function sheet(g,x,y,w,h,c){
  rect(g,x+3,y+7,w,h,'#0a1c29');rect(g,x+1,y+3,w,h,'#b6a48c');rect(g,x,y,w,h,c);
}
function setting(g,title,sub){
  draw(g,ground,0,0,480,854,{fit:'cover'});
  rect(g,0,0,480,854,'#091b30a6',0);
  rect(g,12,67,450,542,'#192e42',12);rect(g,10,62,450,542,'#4b615d',12);
  rect(g,15,67,440,532,ink,10);
  // Linen corners and a thread sewn along the top edge of the folded case.
  for(let x=28;x<437;x+=12)rect(g,x,76,7,1.4,'#778887',0);
  letters(g,sub,29,103,15,gold);letters(g,title,29,142,35,cream,'left','serif',401);
  line(g,[[30,168],[431,168]],'#627979',1.2);
}
function ticket(g,name,venue,x,y,w=362,h=94){
  const c=venue==='HOME'?teal:gold;
  sheet(g,x,y,w,h,cream);
  rect(g,x,y,8,h,c,2);
  // The printed stub has a perforation and two cut notches.
  const split=x+w*.28;
  for(let k=7;k<h-6;k+=10)line(g,[[split,y+k],[split,y+k+5]],'#958d75',1);
  disc(g,split,y,4,ink);disc(g,split,y+h,4,ink);
  if(h>75){
    const cx=x+w*.14,cy=y+h*.27;
    if(venue==='HOME'){
      shape(g,[[cx-12,cy],[cx,cy-10],[cx+12,cy]],ink);
      rect(g,cx-8,cy,16,8,ink,0);rect(g,cx-2,cy+2,4,6,c,0);
    }else{
      line(g,[[cx-13,cy],[cx+11,cy]],ink,3);
      line(g,[[cx+4,cy-6],[cx+11,cy],[cx+4,cy+6]],ink,3);
    }
  }
  letters(g,venue,x+w*.14,y+h*(h>75?.67:.54),21,ink,'center','sans-serif',w*.24);
  letters(g,name,split+11,y+h*.54,33,ink,'left','serif',w*.69-12);
}
function pocket(g,x,y,w,h,label){
  rect(g,x,y,w,h,'#2e4657',6);rect(g,x+8,y+6,w-16,h-12,ink,4);
  letters(g,label,x+w/2,y+h/2,20,'#98aaa9','center');
}
function strip(g,s){
  letters(g,s,235,564,21,cream,'center','sans-serif',388);
}
function pair(g,s,t){
  setting(g,'Liverpool’s draw','UEFA CHAMPIONS LEAGUE  •  2026/27');
  letters(g,'POT 2',45,209,23,gold);
  ticket(g,'Porto','HOME',42,242,376,96);
  pocket(g,42,379,376,96,'AWAY');
  const u=s==='start'?0:s==='entry'?ease(t/.72):1;
  if(s==='wrong'||s==='swap'){
    const p=s==='wrong'?0:ease(t/.68);
    g.save();g.globalAlpha=1-p;if(p<1)ticket(g,'Porto','AWAY',42+90*p,379-8*p,376,96);g.restore();
    if(p>0){g.save();g.globalAlpha=p;ticket(g,'Club Brugge','AWAY',42-28*(1-p),379,376,96);g.restore();}
  } else {
    // The away ticket is already present on the table. Insert it in the *same*
    // labelled pocket; keep both the name and the venue above the captions.
    const y=450-71*u;g.save();g.translate(225,y+44);g.rotate((1-u)*.042);
    ticket(g,'Club Brugge','AWAY',-183,-44,376,96);g.restore();
  }
  if(s==='wrong')strip(g,'Return fixture?');else if(s==='swap')strip(g,'Two different opponents');
}
function cups(g,opt,t){
  setting(g,'Four seeding pots','LEAGUE PHASE  •  36 CLUBS');
  for(let p=0;p<4;p++){
    let left=33+(p%2)*203,top=192+Math.floor(p/2)*164;
    sheet(g,left,top,193,147,'#ece3c9');
    letters(g,'POT '+(p+1),left+13,top+22,18,ink);
    for(let i=0;i<9;i++){
      let x=left+47+(i%3)*46,y=top+56+Math.floor(i/3)*31;
      let self=p===0&&i===4,lit=opt==='two'&&(i===0||i===8);
      if(self&&opt==='aside'){
        const u=ease(t/.7);disc(g,x,y,11,'#a8997e',ink,1);
        x+=(301-x)*u;y+=(534-y)*u;
      }
      if(opt==='lay'&&i>=1+t*10)continue;
      disc(g,x+1,y+2,11,'#a39275');disc(g,x,y,11,self?rose:lit?teal:'#bdc2aa',ink,1);
      if(self){letters(g,'L',x,y+.5,15,ink,'center');}
      else if(lit){letters(g,i===0?'H':'A',x,y+.5,13,ink,'center');}
    }
  }
  strip(g,opt==='two'?'2 from each pot  =  8 opponents':opt==='aside'?'Liverpool + 35 other clubs':'4 × 9  =  36 clubs');
}
function own(g,s,t){
  setting(g,'Liverpool’s own pot','SEEDING  •  POT 1');
  for(let i=0;i<9;i++){
    const x=51+(i%3)*128,y=199+Math.floor(i/3)*104;
    const label=i===4?'Liverpool':i===0?'Atlético':i===8?'Inter':'Club';
    const chosen=(s==='selected'||s==='reopen')&&(i===0||i===8);
    sheet(g,x,y,113,83,chosen?teal:i===4?rose:'#eee2c2');
    if(i===0){
      letters(g,'Atlético',x+56,y+31,22,ink,'center','serif',101);
      letters(g,'de Madrid',x+56,y+54,19,ink,'center','serif',101);
    }else letters(g,label,x+56,y+42,21,ink,'center','serif',101);
    if(i===4&&(s==='cover'||s==='selected')){
      const d=s==='cover'?ease(t/.62):1;
      g.save();g.translate(x+55,y+93+(1-d)*87);g.rotate(.16);rect(g,-23,-83,46,103,'#aa6a4d',20);rect(g,-17,-79,34,36,'#efb5a0',13);line(g,[[-17,-36],[8,-38]],'#794b40',1.5);g.restore();
    }
  }
  strip(g,s==='selected'?'Atlético at home  •  Inter away':'Nine clubs in the first pot');
}
function fixtures(g,s,t){
  setting(g,'Eight opponents','LIVERPOOL  •  LEAGUE-PHASE DRAW');
  const left=65,right=250,width=174;
  letters(g,'POT',43,199,14,gold,'center');letters(g,'HOME',left+width/2,199,21,teal,'center');
  letters(g,'AWAY',right+width/2,199,21,gold,'center');
  for(let i=0;i<4;i++){
    const y=224+74*i;letters(g,String(i+1),42,y+26,25,cream,'center','serif');
    for(const [x,name] of [[left,home[i]],[right,away[i]]]){
      const index=2*i+(x===left?0:1);
      const counted=s==='end-count' && index<=Math.min(7,Math.floor(t*1.22));
      const selected=s==='end-away' && x===right;
      if(counted||selected)rect(g,x-3,y-3,width+6,56,x===left?teal:gold,6);
      sheet(g,x,y,width,50,x===left?'#d4e6cc':'#ffe2a0');
      letters(g,name,x+width/2,y+25,21,ink,'center','serif',width-12);
    }
  }
  if(s.startsWith('end')) {
    g.font='bold 15px sans-serif';
    const lines=[];
    for(const credit of endCredits){
      let row='';
      for(const word of credit.split(/\s+/)){
        if(row && g.measureText(row+' '+word).width>389){lines.push(row);row=word;}
        else row=row?row+' '+word:word;
      }
      if(row)lines.push(row);
    }
    const y=613-lines.length*18;
    rect(g,23,y-11,418,lines.length*18+14,ink);
    lines.forEach((l,i)=>letters(g,l,34,y+18*i,15,cream));
  } else strip(g,s==='calendar'?'Sorted by pot, not by matchday':'4 home     +     4 away');
}
function venues(g,s,t){
  setting(g,'One row of the draw','VENUE CHECK  •  POT 2');
  const y=263;letters(g,'HOME',119,212,22,teal,'center');letters(g,'AWAY',338,212,22,gold,'center');
  pocket(g,37,y,173,173,'');pocket(g,252,y,173,173,'AWAY');
  sheet(g,42,y+12,162,59,'#d4e6cc');letters(g,'Porto',123,y+42,25,ink,'center','serif');
  let p=s==='fix'?ease(t/.9):s==='wrong'?1-ease(t/.8):s==='fixed'?1:0;
  const x=42+215*p,yy=y+88-75*p;sheet(g,x,yy,162,59,p===1?'#ffe2a0':'#efe3bc');
  letters(g,'Club Brugge',x+81,yy+29,23,ink,'center','serif',149);
  strip(g,p>=1?'One club in each venue':'Test fixture');
}
function reverse(g,s,t){
  setting(g,'One fixture','THE VENUE  •  BRUGES');
  const moving=s==='turn'||s==='back';
  const f=moving?ease(t/1.0):0;
  const other=s==='other'||(s==='turn'&&f>=.5)||(s==='back'&&f<.5);
  letters(g,other?'Club Brugge’s list':'Liverpool’s list',237,195,21,gold,'center');
  g.save();g.translate(235,0);g.scale(moving?Math.max(.055,Math.abs(Math.cos(Math.PI*f))):1,1);g.translate(-235,0);
  ticket(g,other?'Club Brugge':'Liverpool',other?'HOME':'AWAY',38,225,389,90);
  ticket(g,other?'Liverpool':'Club Brugge',other?'AWAY':'HOME',38,366,389,90);
  g.restore();strip(g,'Club Brugge host Liverpool');
}
function association(g,s,t){
  setting(g,'The association check','DRAW RULES  •  EXAMPLE');
  let labels=s==='own'?['Liverpool','English club']:s==='two'?['Club A','Club B']:['Club A','Club B','Club C'];
  for(let i=0;i<labels.length;i++){
    let y=211+i*92;
    const third=s==='third'&&i===2;
    if(third&&t<4.0)continue;
    const appear=third?ease((t-4.0)/.65):1;
    g.save();g.globalAlpha=appear;y+=14*(1-appear);
    sheet(g,40,y,371,70,(s==='own'&&i===1)||third?'#ffcbb1':'#e9e4c9');
    letters(g,labels[i],57,y+35,23,ink,'left','serif',136);
    const assoc=s==='own'?'ENGLAND':'ASSOCIATION X';
    letters(g,assoc,391,y+35,17,ink,'right','sans-serif',175);g.restore();
  }
  strip(g,s==='own'?'Same association: normally excluded':s==='third'&&t>=4.0?'A third from X exceeds the limit':'Two clubs from association X');
}
export function renderShot(g,id,progress,{shot,assetChoice,t}){
  const {view,state}=shot.scene, elapsed=t-shot.start;
  if(view==='pair')pair(g,state,elapsed);
  else if(view==='pots')cups(g,state,elapsed);
  else if(view==='own')own(g,state,elapsed);
  else if(view==='list')fixtures(g,state,elapsed);
  else if(view==='lastrows'){
    setting(g,'The other two pots','LIVERPOOL  •  FIXTURE DETAIL');
    for(const [side,clubs] of [['HOME',home],['AWAY',away]]){
      const y=side==='HOME'?189:370;
      letters(g,side,40,y,21,side==='HOME'?teal:gold);
      for(const i of [2,3]){
        const yy=y+20+(i-2)*66;
        sheet(g,40,yy,379,56,side==='HOME'?'#d4e6cc':'#ffe2a0');
        letters(g,'POT '+(i+1),56,yy+28,18,ink);
        letters(g,clubs[i],136,yy+28,28,ink,'left','serif',262);
      }
    }
  }
  else if(view==='venue')venues(g,state,elapsed);
  else if(view==='reverse')reverse(g,state,elapsed);
  else if(view==='assoc')association(g,state,elapsed);
  else if(view==='choice'){
    setting(g,'Two different clubs','LIVERPOOL  •  DRAW DETAIL');
    assetChoice.draw(g,31,178,400,326,'contain');
    strip(g,'One home fixture. One away fixture.');
  } else if(view==='blank'){
    setting(g,'Spot the return fixture','POT 2  •  REBUILD THE CARD');
    pocket(g,40,222,379,85,'HOME');pocket(g,40,355,379,85,'AWAY');
    ticket(g,'Porto','HOME',47,472,171,56);ticket(g,'Club Brugge','AWAY',234,472,173,56);
  } else if(view==='table'){
    setting(g,'One table for 36 clubs','LEAGUE PHASE  •  FORMAT');
    sheet(g,36,192,375,329,cream);
    for(let n=0;n<36;n++){
      const x=53+Math.floor(n/12)*121,y=215+n%12*24;
      letters(g,String(n+1),x,y,14,ink);
      line(g,[[x+22,y],[x+94,y]],'#b7ac90',2);
    }
    strip(g,'Shared standings, different fixtures');
  } else throw new Error('Unknown draw view '+view);
  return true;
}
