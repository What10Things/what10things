import {draw,preloadAssets} from '../../production/assets/bank/bank.mjs';
import {studioPaper} from '../../production/assets/studio.mjs';

await preloadAssets(['model-mini-market-cash-register'],{maxEdge:640});

const C={navy:'#13233f',deep:'#182b4a',cream:'#fff4d6',muted:'#9fc1d1',red:'#ef5c67',rust:'#ba3f55',orange:'#f2a93b',yellow:'#ffd452',green:'#39c69b',mint:'#65d27c',blue:'#62a8ff',ink:'#17243a',white:'#fffaf0'};
const clamp=x=>Math.max(0,Math.min(1,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x);};
function rect(g,x,y,w,h,c,r=0){g.fillStyle=c;if(!r){g.fillRect(x,y,w,h);return;}g.beginPath();g.roundRect(x,y,w,h,r);g.fill();}
function line(g,x,y,X,Y,c,w=3,dash=[]){g.save();g.strokeStyle=c;g.lineWidth=w;g.lineCap='round';g.setLineDash(dash);g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke();g.restore();}
function disc(g,x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();}
function txt(g,s,x,y,n=18,c=C.cream,align='center',weight='700'){g.textAlign=align;g.textBaseline='middle';g.fillStyle=c;g.font=`${weight} ${n}px sans-serif`;g.fillText(s,x,y);}
function frame(g,x,y,w,h,c,lw=4,r=10){g.save();g.strokeStyle=c;g.lineWidth=lw;g.beginPath();g.roundRect(x,y,w,h,r);g.stroke();g.restore();}
function base(g,accent=C.green){studioPaper(g,'midnight');g.save();g.translate(240,322);g.rotate(-.012);rect(g,-224,-290,448,580,'#d9c590',26);g.restore();rect(g,23,43,446,572,'#0a162b99',24);rect(g,17,35,446,572,C.navy,24);rect(g,31,49,418,6,accent,3);rect(g,31,57,418,2,'#ffffff22',1);disc(g,53,78,8,accent);disc(g,77,78,5,C.yellow);txt(g,'WHAT10THINGS · EXPLAINED',98,78,12,C.muted,'left');}
function footer(g,label='SIMPLIFIED RECONSTRUCTION'){rect(g,304,560,130,30,C.deep,10);txt(g,label,369,575,9,C.muted);}
function service(g,x,y,w,h,label,col,sub=''){rect(g,x+5,y+7,w,h,'#0a162b',13);rect(g,x,y,w,h,col,13);txt(g,label,x+w/2,y+h*.42,17,C.ink);if(sub)txt(g,sub,x+w/2,y+h*.70,11,C.ink);}
function card(g,x,y,w,h,label,sub='',rot=0,col=C.white,dash=false){
  g.save();g.translate(x,y);g.rotate(rot);
  rect(g,-w/2+5,-h/2+7,w,h,'#0c1628',9);rect(g,-w/2,-h/2,w,h,col,9);rect(g,-w/2+4,-h/2+3,w-8,3,'#ffffff66',2);
  if(dash){g.save();g.strokeStyle=C.ink;g.lineWidth=2;g.setLineDash([7,5]);g.beginPath();g.roundRect(-w/2+4,-h/2+4,w-8,h-8,6);g.stroke();g.restore();}
  const n=Math.min(Math.max(13,Math.round(h*.26)),Math.floor((w-16)/(label.length*.62)));
  txt(g,label,0,sub?-h*.1:0,n,C.ink);
  if(sub){const m=Math.min(11,Math.floor((w-16)/(sub.length*.6)));txt(g,sub,0,h*.24,m,C.rust);}
  g.restore();
}
function miniTill(g,x,y,scale=1){draw(g,'model-mini-market-cash-register',x,y,110*scale,110*scale,{fit:'contain'});}
function selectedModel(g,assetChoice,t,cardOut=1){
  if(!assetChoice)return drawerModel(g,{t,cardOut});
  g.save();g.beginPath();g.rect(36,92,408,374);g.clip();assetChoice.draw(g,55,92,370,478,'contain');g.restore();
  rect(g,272,220,78,51,C.navy,0);
  rect(g,272,204,78,27,'#f05b61',0);
  line(g,110,247,370,247,C.red,4,[10,8]);const u=ease(cardOut);card(g,317+18*u,207+18*u,114,54,'NAME','EMAIL · PHONE',.20*u,C.white);
  miniTill(g,326,402,.72);const receipt=cardOut;rect(g,356,422-24*receipt,22,7+24*receipt,C.cream,2);
  txt(g,'ONE SITE · OTHER SERVICES STILL WORK',240,496,15,C.cream);footer(g,'SIMPLIFIED RECONSTRUCTION');
}
function drawerModel(g,{t=0,cardOut=0,active=true,labels=true}={}){
  const pulse=.5+.5*Math.sin(t*4);
  service(g,55,125,370,108,'FOOD TO ORDER',C.red,'SEPARATE WEBSITE');
  service(g,55,262,172,96,'GROCERIES',C.green,'WEBSITE');
  service(g,253,262,172,96,'APP',C.green,'UNAFFECTED');
  service(g,55,384,172,96,'SHOP TILL',C.mint,active?'WORKING':'');
  service(g,253,384,172,96,'ARGOS',C.blue,'UNAFFECTED');
  if(active){disc(g,205,432,5+2*pulse,C.cream);disc(g,403,310,5+2*(1-pulse),C.cream);}
  const u=ease(cardOut); card(g,282+105*u,176+45*u,118,62,'NAME','EMAIL · PHONE',.20*u,C.white);
  line(g,274,178,384,224,C.yellow,6,[10,8]);
  if(labels)footer(g);
}
function shutterModel(g,t,s){
  const e=ease(s),pulse=.5+.5*Math.sin(t*4);
  rect(g,60,107,370,140,'#0a162b',13);rect(g,55,100,370,140,C.orange,13);
  txt(g,'FOOD TO ORDER',75,122,18,C.ink,'left');
  card(g,170,194,150,62,'NAME','EMAIL · PHONE',0,C.white);
  line(g,250,194,340,194,C.ink,5,[10,8]);
  rect(g,350,140,66,96,'#0a162b',8);
  if(e>0){const h=96*e;rect(g,350,140,66,h,C.red,6);for(let y=152;y<140+h-4;y+=12)line(g,352,y,414,y,'#8e2638',2);rect(g,350,140+h-7,66,7,'#8e2638',3);}
  frame(g,348,138,70,100,C.yellow,4,9);
  txt(g,e>.95?'ISOLATED':'DEDICATED OPENING',372,254,10,C.yellow);
  service(g,55,262,172,96,'GROCERIES',C.green,'WEBSITE');
  service(g,253,262,172,96,'APP',C.green,'UNAFFECTED');
  service(g,55,384,172,96,'SHOP TILL',C.mint,'WORKING');
  service(g,253,384,172,96,'ARGOS',C.blue,'UNAFFECTED');
  disc(g,205,432,5+2*pulse,C.cream);disc(g,403,310,5+2*(1-pulse),C.cream);
  footer(g,'ILLUSTRATION ONLY');
}
function categoryCards(g,{m=0,labelled=true,compact=false}={}){
  const dH=compact?120:192,dy=compact?124:190,h=compact?48:60;
  const rows=compact?[152,208]:[164,238];
  const bY=84+dH+20;
  rect(g,42,90,396,dH-6,C.red,14);
  if(!compact)rect(g,54,132,372,138,'#a93f4a',10);
  txt(g,'FOOD TO ORDER',240,104,18,C.ink);txt(g,'FOUR DETAILS INSIDE ONE SERVICE',240,122,11,C.ink);
  line(g,52,bY,428,bY,C.red,8,[13,10]);if(m===0||m===1)txt(g,'REPORTED BOUNDARY',240,bY+(compact?16:18),12,C.red);
  const items=[['NAME',C.yellow,130,0],['EMAIL',C.blue,350,0],['HOME ADDRESS',C.green,130,1],['PHONE',C.mint,350,1]];
  const p=ease(m);
  items.forEach(([s,c,x,r])=>{
    card(g,x,rows[r]+dy*p,140,h,labelled?s:'?',labelled?'POSSIBLE ACCESS':'',0,c,true);
  });
}
function excluded(g,question=false){
  categoryCards(g,{m:1,compact:true});rect(g,45,402,390,126,C.deep,18);txt(g,'REPORTED NOT ACCESSED',240,420,14,C.muted);
  [['PASSWORDS',110],['NECTAR',240],['PAYMENT CARD',370]].forEach(([s,x])=>card(g,x,478,112,58,s,'CLOSED SIDE',0,C.cream));
  rect(g,46,436,388,6,C.yellow,3);if(question){txt(g,'WHAT STAYED BEHIND?',240,554,23,C.yellow);}
}
function dial(g,x,y,r,label,on){disc(g,x,y,r+7,C.deep);disc(g,x,y,r,C.cream);line(g,x,y,x+(on?-.75:.5)*r,y-(on?.45:.7)*r,on?C.red:C.green,9);txt(g,label,x,y+r+27,13,C.muted);txt(g,on?'CHANGED':'WORKING',x,y+31,15,C.ink);}
function dials(g,t){dial(g,145,285,80,'WHO CAN SEE IT',true);dial(g,335,285,80,'CAN I USE IT',false);const u=(t*.18)%1;card(g,70+340*u,452,78,46,'ORDER','MOVING',0,C.green);line(g,55,505,425,505,C.green,7);footer(g,'TWO DIFFERENT EFFECTS');}
function reportPanel(g){
  rect(g,90,92,300,34,C.yellow,10);txt(g,'REPORT A SUSPICIOUS MESSAGE',240,109,14,C.ink);
  rect(g,50,142,380,176,C.blue,18);txt(g,'FORWARD THE EMAIL TO',240,174,22,C.ink);txt(g,'report@phishing.gov.uk',240,236,25,C.ink);txt(g,'EMAIL',240,288,16,C.deep);
  rect(g,50,338,380,200,C.mint,18);txt(g,'FORWARD THE TEXT TO',240,370,22,C.ink);txt(g,'7726',240,442,72,C.ink);txt(g,'TEXT',240,508,16,C.deep);
}
function message(g,{address=false,link=false,verified=false,report=false}={}){
  if(report){reportPanel(g);return;}
  rect(g,74,126,332,400,C.deep,28);rect(g,80,132,332,400,'#0a162b44',28);rect(g,74,126,332,400,C.deep,28);
  rect(g,140,92,200,28,C.yellow,9);txt(g,'EXAMPLE MESSAGE',240,106,15,C.ink);
  rect(g,92,150,296,64,C.red,16);txt(g,'CHRISTMAS ORDER',240,179,20,C.white);
  txt(g,address?'12 EXAMPLE STREET':'ADDRESS',118,260,address?19:17,address?C.cream:C.muted,'left');line(g,110,287,370,287,C.muted,3);
  txt(g,link?'PAY NOW — URGENT':'MESSAGE',118,328,link?20:19,link?C.red:C.muted,'left');
  if(verified){
    rect(g,109,360,262,61,C.cream,15);txt(g,'UNVERIFIED LINK',250,391,16,C.ink);
    line(g,176,406,324,406,C.red,4);disc(g,138,391,16,C.red);txt(g,'✕',138,392,20,C.white);
    rect(g,92,438,296,66,C.green,15);frame(g,92,438,296,66,C.mint,4,15);disc(g,118,471,13,C.ink);txt(g,'✓',118,472,17,C.green);
    txt(g,'Open official app yourself',254,471,16,C.ink);
  } else {
    rect(g,109,360,262,61,link?C.red:C.muted,15);txt(g,link?'UNVERIFIED LINK':'LINK',240,391,16,C.white);
  }
}
function contactSource(g,t,asking){
  rect(g,56,105,368,54,C.red,12);txt(g,'CONTACT DETAILS',240,132,21,C.ink);
  card(g,145,219,158,70,'NAME','EXAMPLE',0,C.yellow);
  card(g,335,219,158,70,'PHONE','EXAMPLE',0,C.mint);
  const fly=ease((t-11)/2);
  rect(g,64,362,352,144,C.deep,15);
  txt(g,asking?'NO PAYMENT CARD':t<4?'A FAMILIAR DETAIL':'EMAIL  ·  TEXT  ·  CALL',240,393,19,C.cream);
  if(t<11)txt(g,asking?'WHY DOES IT MATTER?':'DOES THAT PROVE WHO SENT IT?',240,451,17,C.yellow);
  card(g,240,304+150*fly,290,71,'12 EXAMPLE STREET','HOME ADDRESS',0,C.green,true);
  txt(g,'ILLUSTRATIVE DETAILS ONLY',240,556,16,C.muted);
}
function payoff(g,t,assetChoice,question=false){
  selectedModel(g,assetChoice,t,question?ease(t/2):1);
  rect(g,31,473,418,121,C.navy);
  if(question){txt(g,'ONE BREACH · ONE WORKING TILL',240,530,18,C.yellow);return;}
  if(t<4){frame(g,115,166,250,70,C.yellow,4);txt(g,'ONE SEPARATE WEBSITE',240,530,19,C.yellow);return;}
  if(t<17){
    rect(g,42,474,396,116,C.deep,16);
    txt(g,'4 POSSIBLY ACCESSED',240,497,21,C.yellow);
    if(t>=8)txt(g,'OTHER SERVICES WORKING',240,531,18,C.mint);
    if(t>=10)txt(g,'3 REPORTED NOT ACCESSED',240,564,20,C.cream);
    return;
  }
  card(g,138,530,180,76,'12 EXAMPLE ST','FAMILIAR DETAIL',0,C.cream);
  card(g,342,530,180,76,'PAY NOW','UNVERIFIED LINK',0,C.red);
}
export function renderShot(g,id,p,{t,shot,assetChoice}){
  const state=shot.scene?.state||'hook',sec=t-(shot.start??0);base(g,state.includes('question')?C.yellow:C.green);
  if(state==='hook'){selectedModel(g,assetChoice,sec,clamp(sec/1.4));txt(g,'ONE BREACH · ONE WORKING TILL',240,548,18,C.yellow);}
  else if(state==='separate'){selectedModel(g,assetChoice,sec,1);}
  else if(state==='categories-question'){categoryCards(g,{m:0,labelled:false});txt(g,'WHAT CROSSED THE LINE?',240,548,22,C.yellow);}
  else if(state==='categories'){
    const m=clamp((sec-9.6)/2.8);categoryCards(g,{m,labelled:true});
    txt(g,sec<9.6?'FOUR DETAILS MAY HAVE BEEN ACCESSED':(m<1?'ALL FOUR MOVE TOGETHER · UNCERTAIN':'POSSIBLY ACCESSED · NOT CONFIRMED'),240,548,17,C.yellow);
  }
  else if(state==='excluded-question'){excluded(g,true);}
  else if(state==='excluded'){excluded(g,false);}
  else if(state==='dials'){dials(g,sec);}
  else if(state==='model-question'||state==='model'){
    if(assetChoice){selectedModel(g,assetChoice,sec,1);rect(g,31,475,418,117,C.navy);
      if(state==='model'&&sec>2&&sec<9){frame(g,116,261,111,63,C.yellow);frame(g,245,261,111,63,C.yellow);}
      if(state==='model'&&sec>=9)txt(g,'SIMPLIFIED RECONSTRUCTION',240,489,16,C.muted);
    }
    else drawerModel(g,{t:sec,cardOut:1,labels:false});
    rect(g,82,95,316,58,C.orange,8);txt(g,"SAINSBURY’S",240,124,21,C.ink);rect(g,60,512,360,46,C.deep,10);txt(g,`NOT SAINSBURY'S ACTUAL NETWORK`,240,535,15,C.yellow);
  }
  else if(state==='shutter-question'){shutterModel(g,sec,0);txt(g,'WHY SEPARATE?',200,548,21,C.yellow);}
  else if(state==='shutter'){shutterModel(g,sec,clamp((sec-14.2)/2.2));}
  else if(state==='phish-question'){contactSource(g,0,true);}
  else if(state==='phish'){
    if(sec<13){contactSource(g,sec,false);return true;}message(g,{address:sec>=13.0,link:sec>=18.0});
    txt(g,sec>=18.0?'REAL DETAIL ≠ REAL SENDER':(sec>=13.0?'AN ADDRESS ARRIVES FIRST':'EXAMPLE ONLY · NOTHING REAL'),240,558,17,C.yellow);
  }
  else if(state==='verify-question'){message(g,{address:true,link:true});}
  else if(state==='verify'){message(g,{address:true,link:true,verified:sec>2.7});}
  else if(state==='report-question'){message(g,{address:true,link:true});txt(g,'WHERE SHOULD IT GO?',240,558,20,C.yellow);}
  else if(state==='report'){message(g,{report:true});}
  else if(state==='recap-question'){payoff(g,sec,assetChoice,true);}
  else if(state==='payoff'){payoff(g,sec,assetChoice,false);}
  else {drawerModel(g,{t:sec,cardOut:1});}
  return true;
}
