import {readFileSync} from 'node:fs';
import {preloadAssets} from '../../production/assets/bank/bank.mjs';
import {studioPaper, line, disc, shape} from '../../production/assets/studio.mjs';

const decision = JSON.parse(readFileSync(new URL('./asset-choices/district-reaping-count/request.json', import.meta.url)));
await preloadAssets([decision.selection.assetId], {maxEdge:1920});
const ink='#192f32', cream='#fff0cf', parchment='#f0ddbc', gold='#d3a24f', teal='#376164', russet='#924531', coral='#f49a7d';
const clamp = x=>Math.max(0,Math.min(1,x));
function smooth(x){const u=clamp(x);return u*u*(3-2*u);}
function rect(g,x,y,w,h,c,r=3){g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill();}
function label(g,text,x,y,size,color=ink,w=410,align='center',serif=false){
  g.textBaseline='middle';g.textAlign=align;
  const face=serif?'serif':'sans-serif';
  for(;;){g.font='bold '+size+'px '+face;if(g.measureText(text).width<=w||size<=10)break;size--;}
  g.fillStyle=color;g.fillText(text,x,y);
}
function card(g,x,y,w,h,c=cream){
  rect(g,x+3,y+6,w,h,'#514839');rect(g,x+1,y+2,w,h,'#c0aa87');rect(g,x,y,w,h,c);
}
function page(g,title,kicker){
  studioPaper(g,'midnight');
  rect(g,13,61,454,566,'#111f22',11);rect(g,10,54,454,565,'#784636',11);
  for(let i=4;i>=0;i--)rect(g,19+i,64+i*2,431,542, i%2?'#c2aa83':parchment,6);
  rect(g,19,65,10,542,russet,1);
  for(let y=77;y<=596;y+=20)line(g,[[22,y],[24,y+8]],'#daa97b',1.1);
  label(g,kicker,43,99,15,russet,390,'left');
  label(g,title,42,142,34,ink,393,'left',true);
  line(g,[[42,172],[431,172]],'#b8986f',1.3);
}
function note(g,txt){label(g,txt,237,566,22,ink,372);}
function credit(g){
  rect(g,36,478,400,119,ink,5);
  label(g,'District count illustration by What10Things.',236,497,19,cream,384);
  label(g,'What10Things original production artwork',236,522,18,cream,384);
  label(g,'Project artwork',236,547,18,gold,384);
  label(g,'https://github.com/What10Things/what10things',236,574,17,cream,386);
}
function slip(g,x,y,w,h,c){
  shape(g,[[x+2,y+4],[x+w-2,y+1],[x+w+1,y+h-1],[x+4,y+h+3]],'#1c292c');
  shape(g,[[x,y+2],[x+w-3,y-1],[x+w,y+h-3],[x+3,y+h]],c);
  line(g,[[x+w*.22,y+h*.39],[x+w*.71,y+h*.32]],teal,Math.max(.9,w*.037));
  line(g,[[x+w*.23,y+h*.60],[x+w*.55,y+h*.55]],teal,Math.max(.75,w*.027));
}
function grid(g,u,highlight=0){
  const x0=47, y0=213, row=26;
  label(g,'DISTRICT',90,193,14,russet);label(g,'FIRST STRIP',217,193,14,russet);label(g,'SECOND STRIP',348,193,14,russet);
  rect(g,136,y0-6,137,12*row+6,teal);
  if(u>0)rect(g,274,y0-6,139*u,12*row+6,'#784538');
  for(let i=0;i<12;i++){
    const y=y0+i*row;const lit=highlight===i+1;
    if(lit)rect(g,x0,y-4,84,25,ink);
    label(g,String(i+1).padStart(2,'0'),91,y+8,19,lit?cream:ink);
    for(let j=0;j<2;j++)slip(g,151+62*j,y,37,17,cream);
    if(u>0){g.save();g.beginPath();g.rect(274,y-4,139*u,26);g.clip();
      for(let j=0;j<2;j++)slip(g,289+62*j,y,37,17,coral);
      g.restore();}
  }
  if(u<1){line(g,[[274+139*u,y0-6],[274+139*u,524]],gold,4);}
}
function rowClose(g,n,u){
  label(g,'DISTRICT '+n,236,237,30,russet);
  card(g,42,299,392,128,teal);
  for(let j=0;j<2;j++)slip(g,53+j*90,329,67,61,cream);
  if(u>0){g.save();g.beginPath();g.rect(228,303,205*u,117);g.clip();
    for(let j=0;j<2;j++)slip(g,246+90*j,329,67,61,coral);g.restore();}
  line(g,[[232,310],[232,417]],gold,2);
  label(g,'FIRST STRIP',135,463,18,ink);label(g,'SECOND STRIP',332,463,18,ink);
}
function register(g,state,t,choice){
  page(g,'The district register','PANEM  /  PAPER DEMONSTRATION');
  if(state==='proof'){
    choice.draw(g,42,177,389,270,'contain');label(g,'12 districts × 4 tributes = 48',237,457,23,ink,380);credit(g);return;
  }
  const close=['row','row-open','row-four','pay-row','pay-open'].includes(state);
  const unfold=state==='unfold'||state==='row-open'||state==='pay-open';
  const closed=['start','same','normal','pay-row'].includes(state);
  const u=closed?0:unfold?smooth(t/.78):1;
  if(close)rowClose(g,12,u);else grid(g,u,state==='last'?12:0);
  if(closed)note(g,close?'Two places on the first strip':'12 districts × 2 tributes = 24');
  else if(unfold&&u<1)note(g,'The same twelve rows');
  else note(g,close?'Two places + two places':'12 districts × 4 tributes = 48');
}
function timeline(g,state,t){
  page(g,'Two points in the story','FICTIONAL TIMELINE  /  GAMES NUMBER');
  const slide=smooth(Math.max(0,t-2.95)/.84);
  line(g,[[66,325],[412,325]],teal,4);
  for(let i=0;i<=24;i++)line(g,[[76+13.5*i,318],[76+13.5*i,332]],ink,i%4===0?2:1);
  for(const [x,number,name] of [[76,'50','Haymitch'],[400,'74','Katniss']]){
    disc(g,x,325,11,russet,cream,2);label(g,number,x,263,39,ink);label(g,name,x,370,20,ink,107);
  }
  if(state==='back'){
    const x=400-(324*slide);shape(g,[[x,312],[x-10,294],[x+10,294]],gold);
  }
  if(state==='age'||state==='role'){
    card(g,48,411,374,90,ink);
    label(g,'HAYMITCH ABERNATHY  ·  AGE 16',235,439,18,gold,344);
    label(g,'Played by Joseph Zada',235,472,23,cream,346,'center',true);
  } else {
    line(g,[[77,404],[77,417],[400,417],[400,404]],russet,2);
    label(g,'24 years',238,452,27,russet);
  }
  note(g,state==='age'?'Age at the fiftieth Games':'Each tick marks one year');
}
function quells(g,state){
  page(g,'The Quarter Quells','ANNIVERSARY RULES  /  FICTIONAL HISTORY');
  if(state==='question'||state==='interval'){
    const interval=state==='interval';
    card(g,118,253,241,147,interval?teal:cream);
    label(g,interval?'25 years':'50',238,306,49,interval?cream:ink,209,'center',true);
    label(g,interval?'BETWEEN QUELLS':'GAMES NUMBER',238,367,19,interval?cream:russet,208);
    note(g,interval?'Each Quarter Quell has a special rule':'Why this year?');
    return;
  }
  for(let i=0;i<3;i++){
    const x=46+131*i;
    card(g,x,269,115,134,(state==='second'&&i===1)?teal:cream);
    label(g,''+(i+1)*25,x+58,323,39,state==='second'&&i===1?cream:ink);
    label(g,['FIRST','SECOND','THIRD'][i],x+58,370,17,state==='second'&&i===1?cream:russet);
  }
  line(g,[[103,425],[364,425]],russet,2);
  for(let i=0;i<3;i++)disc(g,103+131*i,425,5,russet);
  label(g,'25 years',169,450,17,russet);label(g,'25 years',301,450,17,russet);
  note(g,state==='second'?'The second Quell doubles the field':'One special rule per anniversary');
}
function alliance(g,state,t){
  page(g,'Two names from District 12','RELATIONSHIP DIAGRAM  /  FILM PREMISE');
  card(g,48,216,375,88,teal);label(g,'Haymitch Abernathy',236,259,29,cream,343,'center',true);
  if(state==='single'){note(g,'District 12');return;}
  card(g,48,392,375,88,russet);label(g,'Maysilee Donner',236,433,29,cream,340,'center',true);
  const u=state==='join'?smooth(t/.68):['allied','group'].includes(state)?1:0;
  if(u){line(g,[[235,306],[235,306+86*u]],teal,5);if(u===1){rect(g,171,333,128,30,parchment);label(g,'ALLIANCE',235,348,16,teal);}}
  note(g,state==='actor'?'Maysilee is played by Mckenna Grace':u?'Common cause':'Two tributes in the same district');
}
function source(g,state){
  page(g,'Who sets the terms?','SUZANNE COLLINS  /  STATED INSPIRATION');
  if(state==='order'||state==='bottom'||state==='top'){
    if(state==='top')rect(g,113,182,250,74,russet,8);
    if(state==='bottom')rect(g,46,278,388,197,teal,8);
    card(g,123,191,230,57,teal);label(g,'FOUR PER DISTRICT',238,220,19,cream,218);
    line(g,[[237,253],[237,276]],russet,3);
    for(let i=0;i<12;i++){
      const x=53+(i%3)*125,y=286+Math.floor(i/3)*47;
      rect(g,x,y,117,38,ink);
      label(g,''+(i+1),x+14,y+19,16,cream);
      for(let j=0;j<4;j++)slip(g,x+29+20*j,y+12,15,15,j<2?cream:coral);
    }
    note(g,state==='top'?'One instruction changes twelve rows':'Twelve districts receive one instruction');
  } else {
    card(g,56,205,361,105,ink);
    label(g,'SUZANNE COLLINS',236,235,18,gold);label(g,'The novelist',236,278,27,cream,340,'center',true);
    if(state==='collins'){note(g,'Scholastic  ·  6 June 2024');return;}
    line(g,[[236,315],[236,365]],russet,4);
    card(g,56,371,361,107,teal);
    label(g,state==='story'?'PROPAGANDA':'DAVID HUME',236,402,20,cream);
    label(g,state==='story'?'Who tells the story?':'How do the few govern many?',236,449,24,cream,332,'center',true);
    note(g,'Scholastic  ·  6 June 2024');
  }
}
const cast=[['Ralph Fiennes','President Snow'],['Elle Fanning','Effie Trinket'],['Jesse Plemons','Plutarch Heavensbee']];
function casting(g,state,t){
  page(g,'On the credits','SUNRISE ON THE REAPING  /  CAST');
  label(g,'PERFORMER',133,212,17,russet);label(g,'CHARACTER',331,212,17,russet);
  for(const [i,[actor,role]] of cast.entries()){
    const y=247+87*i,focused=state===String(i)||state==='snow'&&i===0;
    card(g,42,y,179,62,focused?teal:cream);card(g,249,y,184,62,focused?teal:cream);
    label(g,actor,132,y+32,21,focused?cream:ink,169,'center',true);label(g,role,341,y+32,21,focused?cream:ink,175,'center',true);
    if(focused){const u=smooth(t/.4);line(g,[[222,y+31],[222+26*u,y+31]],russet,3);}
  }
  note(g,'Read across each row');
}
function controls(g,state){
  page(g,'Behind the list','THE CAPITOL  /  OUR READING');
  const items=[['RULES','Four names per district'],['ARENA','Where the Games take place'],['NARRATIVE','What the audience sees']];
  for(const [i,[key,detail]] of items.entries()){
    const y=200+i*(state==='end'?90:102);card(g,49,y,369,85,i===0?teal:cream);
    label(g,key,68,y+25,16,i===0?gold:russet,328,'left');
    label(g,detail,68,y+57,24,i===0?cream:ink,333,'left',true);
  }
  if(state==='end')credit(g);else note(g,'A change of rule changes the register');
}
export function renderShot(g,id,progress,{shot,t,assetChoice}){
  const {view,state}=shot.scene, sec=t-shot.start;
  switch(view){
    case 'register':register(g,state,sec,assetChoice);break;
    case 'timeline':timeline(g,state,sec);break;
    case 'quells':quells(g,state);break;
    case 'alliance':alliance(g,state,sec);break;
    case 'source':source(g,state);break;
    case 'cast':casting(g,state,sec);break;
    case 'controls':controls(g,state);break;
    default:throw Error('Unknown district register shot '+id);
  }
  return true;
}
