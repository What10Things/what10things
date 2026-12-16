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
function base(g,accent=C.green){studioPaper(g,'midnight');rect(g,17,35,446,572,C.navy,24);rect(g,31,49,418,6,accent,3);disc(g,53,78,8,accent);disc(g,77,78,5,C.yellow);txt(g,'WHAT10THINGS · EXPLAINED',98,78,12,C.muted,'left');}
function footer(g,label='SIMPLIFIED RECONSTRUCTION'){rect(g,304,560,130,30,C.deep,10);txt(g,label,369,575,9,C.muted);}
function service(g,x,y,w,h,label,col,sub=''){rect(g,x+5,y+7,w,h,'#0a162b',13);rect(g,x,y,w,h,col,13);txt(g,label,x+w/2,y+h*.42,17,C.ink);if(sub)txt(g,sub,x+w/2,y+h*.70,10,C.ink);}
function card(g,x,y,w,h,label,sub='',rot=0,col=C.white){g.save();g.translate(x,y);g.rotate(rot);rect(g,-w/2+4,-h/2+5,w,h,'#0c1628',9);rect(g,-w/2,-h/2,w,h,col,9);txt(g,label,0,sub?-5:0,14,C.ink);if(sub)txt(g,sub,0,14,9,C.rust);g.restore();}
function miniTill(g,x,y,scale=1){draw(g,'model-mini-market-cash-register',x,y,110*scale,110*scale,{fit:'contain'});}
function selectedModel(g,assetChoice,t,cardOut=1){
  if(!assetChoice)return drawerModel(g,{t,cardOut});
  assetChoice.draw(g,55,92,370,478,'contain');
  const u=ease(cardOut);card(g,268+104*u,204+42*u,118,62,'NAME','EMAIL · PHONE',.20*u,C.white);
  miniTill(g,326,402,.72);const receipt=(t*.34)%1;rect(g,337+54*receipt,486,47,7,C.cream,2);
  footer(g,'SIMPLIFIED RECONSTRUCTION');
}
function drawerModel(g,{t=0,cardOut=0,active=true,shutter=0,labels=true}={}){
  const pulse=.5+.5*Math.sin(t*4);
  service(g,55,125,370,108,'FOOD TO ORDER',C.red,'SEPARATE WEBSITE');
  service(g,55,262,172,96,'GROCERIES',C.green,'WEBSITE');
  service(g,253,262,172,96,'APP',C.green,'UNAFFECTED');
  service(g,55,384,172,96,'SHOP TILL',C.mint,active?'WORKING':'');
  service(g,253,384,172,96,'ARGOS',C.blue,'UNAFFECTED');
  if(active){disc(g,205,432,5+2*pulse,C.cream);disc(g,403,310,5+2*(1-pulse),C.cream);}
  const u=ease(cardOut); card(g,282+105*u,176+45*u,118,62,'NAME','EMAIL · PHONE',.20*u,C.white);
  line(g,274,178,384,224,C.yellow,6,[10,8]);
  if(shutter>0){const s=ease(shutter);rect(g,44+365*s,112,18,135,C.yellow,5);txt(g,'ISOLATED',416,103,10,C.yellow);}
  if(labels)footer(g);
}
function categoryCards(g,u=1,labelled=true){
  const labels=[['NAME',C.yellow],['EMAIL',C.blue],['HOME ADDRESS',C.green],['PHONE',C.mint]];
  rect(g,42,86,396,142,C.red,14);txt(g,'FOOD TO ORDER',240,105,18,C.ink);txt(g,'FOUR DETAILS INSIDE ONE SERVICE',240,124,10,C.ink);
  line(g,52,250,428,250,C.red,8,[13,10]);txt(g,'REPORTED BOUNDARY',240,270,12,C.red);
  const starts=[[130,156],[130,202],[350,156],[350,202]];
  const targets=[[130,310],[130,382],[350,310],[350,382]];
  labels.forEach(([s,c],i)=>{
    const p=ease(clamp(u*1.45-i*.13));
    const [startX,startY]=starts[i];
    const [endX,endY]=targets[i];
    card(g,startX+(endX-startX)*p,startY+(endY-startY)*p,150,68,labelled?s:'?',labelled?'MAY HAVE BEEN ACCESSED':'',0,c);
  });
}
function excluded(g,question=false){
  categoryCards(g,1);rect(g,45,402,390,126,C.deep,18);txt(g,'REPORTED NOT ACCESSED',240,420,14,C.muted);
  [['PASSWORDS',110],['NECTAR',240],['PAYMENT CARD',370]].forEach(([s,x])=>card(g,x,476,112,58,s,'CLOSED SIDE',0,C.cream));
  rect(g,46,438,388,8,C.yellow,4);if(question){txt(g,'WHAT STAYED BEHIND?',240,554,23,C.yellow);}
}
function dial(g,x,y,r,label,on){disc(g,x,y,r+7,C.deep);disc(g,x,y,r,C.cream);line(g,x,y,x+(on?-.75:.5)*r,y-(on?.45:.7)*r,on?C.red:C.green,9);txt(g,label,x,y+r+27,13,C.muted);txt(g,on?'CHANGED':'WORKING',x,y,12,on?C.red:C.green);}
function dials(g,t){dial(g,145,285,80,'WHO CAN SEE IT',true);dial(g,335,285,80,'CAN I USE IT',false);const u=(t*.18)%1;card(g,70+340*u,452,78,46,'ORDER','MOVING',0,C.green);line(g,55,505,425,505,C.green,7);footer(g,'TWO DIFFERENT EFFECTS');}
function message(g,{filled=false,verified=false,report=false}={}){
  rect(g,74,126,332,400,C.deep,28);rect(g,92,150,296,64,C.red,16);txt(g,'CHRISTMAS ORDER',240,179,20,C.white);txt(g,filled?'12 EXAMPLE STREET':'ADDRESS',118,260,17,C.cream,'left');line(g,110,287,370,287,C.muted,3);txt(g,filled?'PAY NOW — URGENT':'MESSAGE',118,328,19,filled?C.red:C.muted,'left');rect(g,109,360,262,61,filled?C.red:C.muted,15);txt(g,filled?'UNVERIFIED LINK':'LINK',240,391,16,C.white);
  if(verified){rect(g,92,438,296,66,C.green,15);txt(g,'OPEN OFFICIAL ROUTE',240,471,17,C.ink);line(g,114,391,363,471,C.yellow,8);txt(g,'✕',240,391,28,C.white);}
  if(report){rect(g,50,434,178,100,C.blue,16);rect(g,252,434,178,100,C.mint,16);txt(g,'EMAIL',139,457,13,C.ink);txt(g,'report@phishing.gov.uk',139,490,11,C.ink);txt(g,'TEXT',341,457,13,C.ink);txt(g,'7726',341,492,24,C.ink);}
}
function payoff(g,t,assetChoice){if(assetChoice)assetChoice.draw(g,55,88,370,500,'contain');else drawerModel(g,{t,cardOut:1});rect(g,54,487,372,67,C.deep,12);txt(g,'4 MAY · 3 NOT ACCESSED · OTHER SERVICES WORKING',240,512,12,C.cream);rect(g,300,527,126,25,C.green,8);txt(g,'VERIFY THE ROUTE',363,540,10,C.ink);}

export function renderShot(g,id,p,{t,shot,assetChoice}){
  const state=shot.scene?.state||'hook',sec=t-(shot.start??0);base(g,state.includes('question')?C.yellow:C.green);
  if(state==='hook'){selectedModel(g,assetChoice,sec,clamp(sec/1.4));txt(g,'ONE BREACH · ONE WORKING TILL',240,548,18,C.yellow);}
  else if(state==='separate'){selectedModel(g,assetChoice,sec,1);}
  else if(state==='categories-question'){categoryCards(g,0,false);txt(g,'WHAT CROSSED THE LINE?',240,548,22,C.yellow);}
  else if(state==='categories'){categoryCards(g,clamp((sec-6.0)/3.2));txt(g,sec<6?'NAME THE FOUR DETAILS':'WATCH ALL FOUR CROSS',240,548,17,C.yellow);}
  else if(state==='excluded-question'){excluded(g,true);}
  else if(state==='excluded'){excluded(g,false);}
  else if(state==='dials'){dials(g,sec);}
  else if(state==='model-question'||state==='model'){if(assetChoice)assetChoice.draw(g,55,95,370,520,'contain');else drawerModel(g,{t:sec,cardOut:1});rect(g,86,519,308,42,C.deep,9);txt(g,"NOT SAINSBURY'S ACTUAL NETWORK",240,540,13,C.yellow);}
  else if(state==='shutter-question'){drawerModel(g,{t:sec,cardOut:1,shutter:0});txt(g,'WHY SEPARATE?',240,548,21,C.yellow);}
  else if(state==='shutter'){drawerModel(g,{t:sec,cardOut:1,shutter:clamp((sec-14.2)/2.2)});}
  else if(state==='phish-question'){message(g,{filled:false});txt(g,'WHY DO CONTACT DETAILS MATTER?',240,558,16,C.yellow);}
  else if(state==='phish'){message(g,{filled:sec>2.2});txt(g,'REAL DETAIL ≠ REAL SENDER',240,558,17,C.yellow);}
  else if(state==='verify-question'){message(g,{filled:true});}
  else if(state==='verify'){message(g,{filled:true,verified:sec>2.7});}
  else if(state==='report-question'){message(g,{filled:true});txt(g,'WHERE SHOULD IT GO?',240,558,20,C.yellow);}
  else if(state==='report'){message(g,{filled:true,report:true});}
  else if(state==='recap-question'){payoff(g,sec,assetChoice);txt(g,'EXPLAIN IT WITHOUT GUESSING',240,581,14,C.yellow);}
  else if(state==='payoff'){payoff(g,sec,assetChoice);}
  else {drawerModel(g,{t:sec,cardOut:1});}
  return true;
}
