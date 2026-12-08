// The two heights always share the same mustard roof/gauge reference. Sections
// illustrate where a sample is taken; distances, brightness and time are schematic.
import {readFileSync} from 'node:fs';
import {creditsForAssets, preloadAssets} from '../../production/assets/bank/bank.mjs';
import {line, shape, disc, studioPaper} from '../../production/assets/studio.mjs';

const choice = JSON.parse(readFileSync(new URL('./asset-choices/virga-clear-gap/request.json', import.meta.url)));
if (choice.selection) await preloadAssets([choice.selection.assetId], {maxEdge:1920});
const artCredit = choice.selection ? creditsForAssets([choice.selection.assetId])[0].credit : '';
const C = {ink:'#173242', dark:'#192d44', night:'#24364c', slate:'#38566a', blue:'#a8eff4', gold:'#f8c37d', peach:'#f4cead', paper:'#fff5df', brick:'#ad715e', roof:'#3a4a60', grey:'#758e98'};
const clamp = x=>Math.max(0,Math.min(1,x));
const ease = x=>{x=clamp(x);return x*x*(3-2*x)};
const mix = (a,b,u)=>a+(b-a)*u;
const rect=(g,x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
function txt(g,str,x,y,size,col=C.paper,align='left',face='sans-serif'){
  g.fillStyle=col;g.font='bold '+size+'px '+face;g.textAlign=align;g.textBaseline='middle';g.fillText(str,x,y);
}
function panel(g,x,y,w,h,fill,edge=''){
  g.beginPath();g.roundRect(x,y,w,h,8);g.fillStyle=fill;g.fill();if(edge){g.strokeStyle=edge;g.lineWidth=1.5;g.stroke()}
}
function tag(g,str,x,y,w){panel(g,x,y,w,34,C.ink);txt(g,str,x+10,y+18,17)}
function wash(g,top,centre,base){let bg=g.createLinearGradient(0,66,0,825);bg.addColorStop(0,top);bg.addColorStop(.55,centre);bg.addColorStop(1,base);rect(g,0,0,480,854,bg)}
function plate(g,title,small){
  txt(g,small,22,32,14,C.gold);
  txt(g,title,21,70,31,C.paper,'left','serif');
  line(g,[[22,95],[457,95]],'#a8b8b5',1);
}
function ellipse(g,x,y,rx,ry,c){g.fillStyle=c;g.beginPath();g.ellipse(x,y,rx,ry,0,0,Math.PI*2);g.fill()}
function cloud(g,x,y,w,h){
  g.save();g.translate(x,y);g.scale(w/260,h/74);
  g.beginPath();g.moveTo(0,63);g.bezierCurveTo(-4,46,7,35,21,37);g.bezierCurveTo(21,18,38,10,59,18);g.bezierCurveTo(70,-3,93,-2,113,9);g.bezierCurveTo(141,-11,164,3,174,17);g.bezierCurveTo(194,7,212,20,217,34);g.bezierCurveTo(244,27,263,42,260,62);g.bezierCurveTo(244,80,217,65,200,70);g.bezierCurveTo(167,83,151,66,130,73);g.bezierCurveTo(100,80,88,68,65,73);g.bezierCurveTo(40,78,16,75,0,63);
  const cg=g.createLinearGradient(0,0,0,75);cg.addColorStop(0,'#d7ddd0');cg.addColorStop(.4,'#9db9b7');cg.addColorStop(1,'#557886');g.fillStyle=cg;g.fill();
  g.beginPath();g.moveTo(23,57);g.bezierCurveTo(41,50,54,59,63,53);g.bezierCurveTo(82,40,101,54,117,47);g.bezierCurveTo(147,36,152,53,175,46);g.strokeStyle='#b0c5bd';g.lineWidth=2;g.stroke();g.restore();
}
// Receding roof silhouettes, lit upper windows and perspective paving make
// a continuous reference behind the shaft, even as the last drops vanish.
function terrace(g,roofY=493){
  shape(g,[[0,roofY-24],[52,roofY-47],[104,roofY-38],[160,roofY-54],[238,roofY-40],[320,roofY-64],[409,roofY-43],[480,roofY-55],[480,680],[0,680]],'#738e92');
  for(let i=-1;i<7;i++){
    let x=i*87+10, y=roofY+(i%2)*8;
    rect(g,x,y,87,111,['#c68b72','#d2a084','#b7806e'][(i+3)%3]);
    rect(g,x+66,y-36,9,29,C.roof);rect(g,x+63,y-38,15,6,'#263949');
    shape(g,[[x-5,y+4],[x+13,y-20],[x+74,y-20],[x+91,y+4]],C.roof);
    line(g,[[x-2,y+6],[x+87,y+6]],'#e2b58a',3);
    for(let k=0;k<3;k++){let xx=x+7+24*k;rect(g,xx,y+18,17,24,'#f2d7ad');rect(g,xx+2,y+21,13,18,C.slate);line(g,[[xx+8,y+20],[xx+8,y+41]],'#f2d7ad',1.4);}
    rect(g,x+8,y+57,21,49,'#4a5f5f');rect(g,x+43,y+58,29,30,'#e0bd97');rect(g,x+46,y+60,23,25,'#55717b');
  }
  rect(g,0,roofY+103,480,100,'#c4aa8c');rect(g,0,roofY+117,480,7,'#837c70');rect(g,0,roofY+124,480,854-roofY-124,'#54606a');
  for(let x=-40;x<580;x+=75)line(g,[[x,roofY+104],[x+18,roofY+116]],'#958573',1);
}
function traces(g,t,x,y,w,h,wet=false){
  // Drop density stays attached to the cloud. Each streak gets smaller and
  // fainter near the lower edge, never continuing across the evaporated gap.
  const veil=g.createLinearGradient(0,y,0,y+h);
  veil.addColorStop(0,'rgba(161,193,201,0.38)');veil.addColorStop(.62,'rgba(156,177,186,0.17)');veil.addColorStop(1,'rgba(160,180,191,0)');
  for(let k=0;k<11;k++){
    const left=x+w*k/11, end=y+h*(.82+.16*Math.sin((k+1)*2.2)**2);
    shape(g,[[left,y],[left+w*.105,y],[left+15+w*.048,end-8],[left+10,end]],veil);
  }
  for(let i=0;i<65;i++){
    const q=(i*.618034+t*(.15+(i%5)*.012))%1, xx=x+((i*137)%997)/997*w+q*9;
    let yy=y+h*q*(.83+.17*Math.sin(Math.PI*((xx-x)/w))**2);
    let a=wet?1:Math.min(1,(1-q)*2.8);g.save();g.globalAlpha=.25+.7*a;
    line(g,[[xx,yy],[xx+2*a,yy+2+9*a]],C.blue,1.4+1.2*a);g.restore();
  }
}
function bracket(g,x,y1,y2,s){
  line(g,[[x-8,y1],[x+7,y1],[x,y1],[x,y2],[x-8,y2],[x+7,y2]],C.gold,2.4);
  if(s)tag(g,s,x+10,(y1+y2)/2-16,79)
}
function drop(g,x,y,r){
  if(r<.35)return;
  ellipse(g,x,y,r,r*.94,'#9ce6ee');ellipse(g,x-r*.28,y-r*.26,r*.25,r*.17,'#ecffff');
}
function street(g,p,t,mode){
  wash(g,C.night,'#657e90','#eac399');
  const yy=464, cy=155, y0=cy+66, hh=119;
  terrace(g,yy);cloud(g,57,cy,357,68);traces(g,t,79,y0,300,hh);
  if(mode==='gap'||mode==='empty') {
    bracket(g,311,y0+hh+7,yy-27,'Dry gap');
    txt(g,'PAVEMENT',26,yy+110,13,C.ink);
  }else{
    // A true magnification: one falling drop reduces to zero, while the roof
    // elevation stays fixed in the surrounding street view.
    const phase=ease(Math.min(.999,p/.82)), top=272;
    g.save();g.beginPath();g.arc(204,335,77,0,Math.PI*2);g.clip();
    const grad=g.createLinearGradient(0,252,0,411);grad.addColorStop(0,'#41677b');grad.addColorStop(1,'#9a9185');rect(g,120,249,168,171,grad);
    drop(g,204,top+104*phase,26*(1-phase));g.restore();
    g.beginPath();g.arc(204,335,77,0,Math.PI*2);g.lineWidth=5;g.strokeStyle=C.gold;g.stroke();
    line(g,[[150,393],[106,438],[76,438]],C.gold,2);tag(g,'Close-up',20,417,92);
  }
  plate(g,mode==='gap'?'Where did the rain go?':mode==='empty'?'The street stays dry':'Follow one drop','VIRGA   /   ILLUSTRATED STREET');
}
function tower(g,x,y,s){
  g.save();g.translate(x,y);g.scale(s,s);
  shape(g,[[-17,0],[-11,-50],[11,-50],[18,0]],'#546b75','#233f4b',2);
  for(let i=0;i<3;i++)line(g,[[-13,-5-i*13],[12,-16-i*13]],'#aac2bc',1.5);
  disc(g,0,-56,19,'#e4e3d1',C.ink,2);line(g,[[-17,-52],[-4,-63],[10,-54],[15,-61]],'#a4b5b1',1);g.restore();
}
function arrow(g,x1,y1,x2,y2,col){
  const a=Math.atan2(y2-y1,x2-x1);line(g,[[x1,y1],[x2,y2]],col,3);
  shape(g,[[x2,y2],[x2-10*Math.cos(a-.52),y2-10*Math.sin(a-.52)],[x2-10*Math.cos(a+.52),y2-10*Math.sin(a+.52)]],col)
}
function radar(g,p,t,mode){
  wash(g,C.ink,'#537487','#cbbb98');
  shape(g,[[0,464],[38,448],[80,438],[137,467],[229,487],[345,484],[480,460],[480,854],[0,854]],'#627a70');
  shape(g,[[0,501],[71,480],[131,496],[200,510],[332,506],[419,483],[480,493],[480,854],[0,854]],'#425b5b');
  const x=58,y=396, tx=376,ty=276;
  const overshoot=mode==='overshoot';cloud(g,290,overshoot?342:162,160,56);
  traces(g,t,301,overshoot?395:220,127,overshoot?87:132,overshoot);
  shape(g,[[x,y],[455,232],[455,259]],'rgba(242,193,112,.18)');
  line(g,[[x,y],[455,246]],'#e7c780',1.4);tower(g,x,y+47,.84);
  let outbound=mode!=='return';let progress=ease(p*1.15), fraction=outbound?progress:1-progress;
  if(['pulse','return','time','echo','aim'].includes(mode)){
    if(mode==='time'||mode==='echo'){fraction=p<.5?ease(2*p):1-ease(2*p-1);outbound=p<.5}
    let xx=mix(x,tx,fraction), yy=mix(y,ty,fraction);
    disc(g,xx,yy,7,outbound?C.gold:C.blue,C.ink,1.5);
    if(mode==='return'||mode==='echo')arrow(g,tx-35,ty+24,tx-79,ty+41,C.blue);
    if(mode!=='return')arrow(g,x+51,y-27,x+90,y-42,C.gold);
  }else if(!overshoot){
    g.save();g.setLineDash([4,6]);line(g,[[tx,ty+8],[tx,477]],C.peach,2);g.restore();
    bracket(g,400,365,468);
  }else{bracket(g,327,306,342)}
  tag(g,'Radar',22,493,72);tag(g,overshoot?'Low rain':'Rain aloft',311,overshoot?562:133,112);
  plate(g,({pulse:'The outward pulse',return:'A faint echo returns',time:'Time the round trip',aim:'A tilted beam',echo:'One out. One back.',overshoot:'Rain below the beam',height:'Two different heights',range:'Farther from the radar'})[mode]||'A slice through the sky','WEATHER RADAR   /   SECTION');
}
function gaugeExterior(g,x,y,s){
  g.save();g.translate(x,y);g.scale(s,s);
  shape(g,[[-16,-70],[17,-70],[13,-7],[-12,-7]],'#d9d8c5',C.ink,2);ellipse(g,0,-70,17,5,C.ink);
  line(g,[[-19,-71],[-12,-67],[13,-67],[19,-71]],'#d0e6e1',2);
  rect(g,-4,-7,8,7,C.ink);rect(g,-19,0,38,4,C.ink);g.restore()
}
function shelter(g,x,y,s){
  g.save();g.translate(x,y);g.scale(s,s);
  shape(g,[[2,-107],[113,-107],[113,-4],[2,-4]],'rgba(182,224,222,.58)',C.ink,2);
  for(const v of [5,75,109])rect(g,v,-110,4,110,C.ink);
  shape(g,[[-10,-116],[108,-116],[124,-107],[-5,-107]],C.gold,C.ink,2);
  rect(g,16,-37,73,5,C.brick);rect(g,20,-31,4,29,C.ink);rect(g,80,-31,4,29,C.ink);
  panel(g,8,-99,42,23,C.ink);txt(g,'BUS',29,-88,13,C.paper,'center');g.restore()
}
function props(g){shelter(g,203,570,1.12);gaugeExterior(g,381,567,.85)}
function wideStreet(g,p,t,mode){
  street(g,p,t,mode==='macro'?'macro':['gap','hem'].includes(mode)?'gap':'empty');props(g);
  if(mode==='gap'){
    const unfold=.55+.45*ease(t/.45);
    g.save();g.translate(301,354);g.scale(unfold,1);
    shape(g,[[0,-9],[-6,1],[-44,1],[-44,-9]],C.gold);g.restore();
  }
  if(mode==='hem'||mode==='trace'){
    let xx=mix(90,367,ease(p));let yy=221+119*(.83+.17*Math.sin(Math.PI*(xx-79)/300)**2);
    line(g,[[xx-7,yy+15],[xx,yy+4],[xx+7,yy+15]],C.gold,3);
  }
  if(mode==='dry-gauge'){
    line(g,[[380,507],[347,459],[170,414]],C.gold,2);
    panel(g,32,288,166,138,C.dark,C.gold);
    txt(g,'Inside the gauge',45,310,16);
    shape(g,[[53,330],[165,330],[114,353],[112,365],[106,365],[105,354]],'#acc3c6',C.paper,1);
    line(g,[[62,375],[83,388],[108,377],[135,389],[159,373]],C.gold,4);
    disc(g,109,388,4,C.paper);txt(g,'Empty buckets',47,407,16,C.paper);
  }
  if(mode==='gauge') {line(g,[[381,505],[418,478],[418,453]],C.gold,2);tag(g,'Gauge',383,421,77)}
  if(mode==='umbrella'){g.save();g.translate(100,540);g.rotate(-.15);shape(g,[[0,-82],[-11,-11],[4,-11],[10,-15]],C.gold,C.ink,2);line(g,[[0,-83],[0,1],[-3,4],[-7,4]],C.ink,3);g.restore()}
}
function radarSite(g,x,y){disc(g,x,y,7,C.gold,C.ink,2);disc(g,x,y,2,C.ink)}
function mapLayer(g,p,mode){
  rect(g,0,115,480,500,'#c8c9ac');
  shape(g,[[0,170],[57,183],[171,141],[243,179],[306,157],[444,186],[480,175],[480,278],[310,263],[119,283],[0,220]],'#a5b698');
  for(let i=-1;i<8;i++){
    const x=i*83;shape(g,[[x,246],[x+68,259],[x+51,324],[x-17,306]],'#b6bd9e');
    line(g,[[x,205],[x+37,295],[x-4,473],[x+45,605]],'#eee2c5',9);
    for(let j=0;j<4;j++){let y=349+j*47;shape(g,[[x+12,y],[x+26,y+2],[x+24,y+13],[x+10,y+11]],'#ac947f')}
  }
  line(g,[[-20,489],[57,474],[156,436],[265,443],[374,410],[498,402]],C.paper,14);
  line(g,[[-20,489],[57,474],[156,436],[265,443],[374,410],[498,402]],'#ae947b',2);
  let mx=297,my=439;
  if(mode!=='maponly'){
    g.save();g.globalAlpha=.84;shape(g,[[186,282],[239,254],[298,268],[322,312],[369,335],[384,385],[342,400],[324,454],[269,470],[221,435],[233,381],[190,345]],'#49a8bb');shape(g,[[238,300],[283,289],[303,326],[335,353],[333,395],[301,412],[276,391],[266,360],[235,337]],'#38718e');g.restore();
  }
  disc(g,mx,my,8,C.gold,C.ink,2);line(g,[[mx,my+9],[mx,my+30],[mx+30,my+38]],C.ink,2);tag(g,'Bus stop',mx+15,my+30,100);
  if(['direction','sweep','locator'].includes(mode)){
    const ox=73,oy=483,angle=mode==='sweep'?mix(-1,-.12,ease(p)):-.22;
    shape(g,[[ox,oy],[ox+320*Math.cos(angle-.043),oy+320*Math.sin(angle-.043)],[ox+320*Math.cos(angle+.043),oy+320*Math.sin(angle+.043)]],'rgba(232,167,63,.6)');
    radarSite(g,ox,oy);
    g.save();g.translate(ox,oy);g.rotate(angle);
    g.beginPath();g.moveTo(0,-12);g.quadraticCurveTo(-12,0,0,12);g.strokeStyle=C.ink;g.lineWidth=4;g.stroke();
    line(g,[[-4,0],[8,0]],C.ink,2);g.restore();tag(g,'Radar',24,527,72)
  }
}
function mapView(g,p,mode){
  studioPaper(g,'midnight');mapLayer(g,p,mode);
  plate(g,({sweep:'Turn the aerial',direction:'Which direction?',locator:'Locate the echo',uncertain:'One patch, one point',maponly:'A street in plan'})[mode]||'Rain on the map','PLAN VIEW   /   ILLUSTRATIVE MAP');
}
function hinge(g,p,t){
  // Model sheet folds from plan to elevation around a horizontal hinge at
  // the same bus stop, rather than simply cross-fading to a different place.
  wideStreet(g,p,t,'trace');
  const h=Math.cos(ease(t/.95)*Math.PI/2);
  if(h>.01){g.save();g.translate(0,570);g.scale(1,h);g.translate(0,-570);mapLayer(g,0,'map');g.restore()}
  if(h>.15)plate(g,'Turn the map','ONE STREET   /   PAPER SECTION');
}
function curved(g,p,mode){
  wash(g,C.dark,'#567383','#bec1a5');
  g.fillStyle='#536e68';g.beginPath();g.moveTo(-25,477);g.quadraticCurveTo(233,442,505,530);g.lineTo(505,854);g.lineTo(-25,854);g.fill();
  g.beginPath();g.moveTo(-25,477);g.quadraticCurveTo(233,442,505,530);g.strokeStyle='#a8ba94';g.lineWidth=4;g.stroke();
  const x=42,y=430; tower(g,x,472,.74);
  shape(g,[[x,y],[448,280],[448,313]],'rgba(240,202,121,.28)');line(g,[[x,y],[448,297]],C.gold,2);
  if(mode==='low-shower'){
    cloud(g,321,385,92,36);traces(g,p*5,334,417,70,89,true);line(g,[[332,507],[407,521]],'#96d6da',4);
    tag(g,'Low shower',297,340,117)
  }else{
    const xx=mode==='near'?133:mix(133,401,ease(p*1.4)), yy=430-(xx-42)*.328;
    const ground=465+46*((xx-125)/315)**2;bracket(g,xx,yy+9,ground-5);
    tag(g,mode==='near'?'Near':'Farther out',Math.min(325,xx-28),ground+14,mode==='near'?66:125);
  }
  plate(g,mode==='low-shower'?'Under the beam':'The growing gap','VERTICAL SECTION   /   HEIGHT EXAGGERATED');
}
function tail(g,p,t,mode){
  wash(g,C.dark,'#71919c','#c7b699');cloud(g,32,136,421,83);
  traces(g,t,43,217,386,184);terrace(g,478);shelter(g,213,582,1);
  if(mode==='finger'||mode==='name'){
    const xx=mix(75,384,ease(p*1.25)), yy=217+184*(.83+.17*Math.sin(Math.PI*(xx-43)/386)**2);
    line(g,[[xx,yy+7],[xx,yy+32],[xx+19,yy+40]],C.gold,2.2);
    tag(g,'Virga',Math.min(xx+11,397),yy+32,66);
  }else if(mode==='side'){bracket(g,348,406,473)}
  plate(g,mode==='name'?'Virga':mode==='finger'?'Trace the ragged hem':'Look underneath','CLOUD WATCH   /   SIDE ELEVATION');
}
function dropClose(g,p,mode){
  wash(g,'#253e53','#566f7c','#c59d80');
  cloud(g,-47,112,272,79);terrace(g,517);shelter(g,296,620,1);
  const end=({start:.16,drier:.38,shrink:.94,gone:1,gas:1,last:1})[mode];
  const start=({start:.03,drier:.16,shrink:.38,gone:.91,gas:1,last:.63})[mode];
  const q=mix(start,end,ease(p*1.35));const y=225+q*218;const x=165+q*23;
  g.save();g.setLineDash([3,7]);line(g,[[162,205],[189,443]],'#e8d6ac',1.5);g.restore();
  drop(g,x,y,28*(1-q));if(mode==='drier'||mode==='shrink')tag(g,'Drier air',249,380,103);
  if(mode==='gone'||mode==='last'||mode==='gas'){bracket(g,239,450,499);txt(g,'Roof',249,486,16,C.paper)}
  plate(g,mode==='gas'?'Water vapour':mode==='gone'?'No drop reaches the roof':'One drop, enlarged','ILLUSTRATED SECTION   /   NOT TO SCALE');
}
function gauge(g,p,mode,elapsed){
  studioPaper(g,'indigo');const cx=229,cy=413;
  const whole=mode==='whole'||mode==='opening';
  panel(g,50,150,380,421,'#786f61','#e4cf9c');
  rect(g,74,177,332,367,'#cdbd97');panel(g,85,180,310,352,'#344b54','#7c8d8c');
  // Black section edge denotes the rim. The funnel discharges straight into
  // the upper bucket; the second pivots into the stream after tipping.
  shape(g,[[105,220],[375,220],[283,285],[250,308],[250,327],[239,327],[239,305],[183,281]],'#c9d6c9',C.ink,3);
  ellipse(g,240,220,135,12,'#8ba7ac');ellipse(g,240,220,123,7,'#455f6a');
  const tipped=mode==='tip'?ease((elapsed-.30)/.22):mode==='count'?1:0;
  const angle=mix(.32,-.47,tipped);
  const full=mode==='tip'?1-tipped:mode==='pour'?ease(p):mode==='partial'?.26:0;
  // The pivot sits under the bucket divider. At rest the raised bucket's
  // inside lip is centred below the downspout.
  g.save();g.translate(cx+16,cy);g.rotate(angle);
  shape(g,[[-91,-59],[-84,-20],[-46,-4],[0,0],[47,-4],[84,-20],[91,-59],[74,-47],[33,-28],[0,-56],[-33,-28],[-73,-47]],'#dcb779',C.ink,3);
  if(full>.01)shape(g,[[-78,-34-full*14],[-12,-34-full*14],[-31,-25],[-47,-13],[-68,-24]],'#80dbe5');
  g.restore();shape(g,[[cx+16,cy],[cx-2,cy+42],[cx+34,cy+42]],'#d6cab3',C.ink,2);disc(g,cx+16,cy,6,C.gold,C.ink,2);
  if(mode==='pour'){
    let x=244;for(let i=0;i<5;i++)drop(g,x,328+((elapsed*68+i*11)%52),2.4);
    line(g,[[190,185],[204,200],[207,215]],C.blue,4)
  }
  if(mode==='tip'&&tipped>.8&&elapsed<1.4){for(let j=0;j<5;j++)drop(g,163-j*1.2,411+((elapsed*80+12*j)%70),2.5)}
  if(mode==='count')tag(g,'Tips: 1',179,477,91);
  if(mode==='partial')tag(g,'Below the tipping point',109,474,240);
  if(whole)tag(g,'Collecting opening',128,161,201);
  plate(g,({tip:'One bucket tips',pour:'Pour into the funnel',count:'The counter advances',partial:'Too little to tip',opening:'A single opening',whole:'A gauge on the ground'})[mode]||'Inside a rain gauge','GAUGE WORKSHOP   /   CUTAWAY MODEL');
}
function earnedCredits(g){
  g.font='bold 16px sans-serif';
  const lines=[];
  let current='';
  for(const word of artCredit.split(/\s+/)){
    const proposed=current?current+' '+word:word;
    if(current&&g.measureText(proposed).width>411){lines.push(current);current=word}
    else current=proposed;
  }
  if(current)lines.push(current);
  const h=lines.length*23+18;
  panel(g,19,624-h,442,h,C.dark);
  lines.forEach((line,i)=>txt(g,line,32,624-h+19+i*23,16));

}
function closing(g){
  studioPaper(g,'midnight');plate(g,'What next?','THE OBSERVING INSTRUMENTS');
  panel(g,18,182,211,271,'#3a5664');panel(g,247,182,214,271,'#665f53');
  tower(g,121,367,1.3);gaugeExterior(g,355,374,1.85);
  txt(g,'Radar sweep',124,419,21,C.paper,'center');txt(g,'Rain gauge',355,419,21,C.paper,'center');
  earnedCredits(g);
}
function fieldInstrument(g,p,t,mode){
  radar(g,p,t,mode==='back'?'return':mode==='range'||mode==='vertical'?'height':mode==='stop-clock'?'return':mode==='dish'?'aim':'pulse');
  // Re-establish the shelter under the sampled volume; its roof sits well
  // below the shaft. Place the observation gauge on the same ground plane.
  shelter(g,317,495,.46);gaugeExterior(g,394,495,.42);
  if(['pulse','back','start-clock','stop-clock'].includes(mode)){
    // Lens reveals the antenna inside the stationary radome, oriented along
    // the ascending beam. The labelled return uses the same physical aerial.
    g.save();g.translate(113,231);disc(g,0,0,52,C.ink,'#b4c9bf',2);
    line(g,[[-28,43],[-8,12],[3,4]],'#93a7a2',6);
    g.rotate(-.36);
    g.beginPath();g.moveTo(7,-27);g.quadraticCurveTo(-31,0,7,27);
    g.strokeStyle=C.paper;g.lineWidth=5;g.stroke();
    line(g,[[-9,0],[19,0]],C.gold,2.5);disc(g,20,0,4,C.gold);
    g.restore();
    line(g,[[91,277],[59,365]],'#b4c9bf',1.3);tag(g,'Aerial',84,163,66);
  }
  if(mode==='vertical'){
    const y=mix(439,276,ease(p*1.25));disc(g,376,y,5,C.gold,C.ink,1);
    g.save();g.setLineDash([3,5]);line(g,[[376,438],[376,y]],C.gold,2);g.restore()
  }
  if(['start-clock','stop-clock','longer'].includes(mode)){
    panel(g,132,511,206,83,C.ink);disc(g,167,550,23,C.paper);
    const a=-Math.PI/2+({ 'start-clock':p, 'stop-clock':1,'longer':1+p }[mode])*2.05;
    line(g,[[167,550],[167+17*Math.cos(a),550+17*Math.sin(a)]],C.ink,3);
    txt(g,mode==='stop-clock'?'Echo back':mode==='longer'?'Longer wait':'Pulse away',199,552,17);
  }
}
function planAndGauge(g,p){
  mapView(g,p,'uncertain');gaugeExterior(g,297,441,.6);tag(g,'One collection point',43,557,206);
}
function choiceView(g,p,ctx,focus){
  ctx.assetChoice.draw(g,0,0,480,854,'contain');
  if(focus==='both')earnedCredits(g);
}
function timeSplit(g,p,t){
  // Two tracks on the same path with arrowheads facing opposite directions,
  // separated vertically here solely for legibility.
  studioPaper(g,'midnight');tower(g,64,460,1);cloud(g,325,228,119,48);traces(g,t,348,274,83,73);
  arrow(g,78,396,363,301,C.gold);arrow(g,366,323,81,420,C.blue);
  tag(g,'Out',145,302,57);tag(g,'Back',240,390,67);
  let q=p<.5?ease(2*p):1-ease(2*p-1);
  disc(g,mix(79,362,q),mix(399,303,q)+(p>.5?21:0),6,p>.5?C.blue:C.gold);
  plate(g,'One round trip','RADIO PULSE   /   PATHS SEPARATED TO SHOW DIRECTION');
}
export function renderShot(g,id,p,ctx){
  const [family,mode]=id.split('--');
  const t=ctx.t,dt=t-ctx.shot.start;
  g.save();
  try{
    switch(family){
      case 'street':wideStreet(g,p,t,mode);break;
      case 'map':mapView(g,p,mode);break;
      case 'model':hinge(g,p,dt);break;
      case 'radar':fieldInstrument(g,p,t,mode);break;
      case 'routes':timeSplit(g,p,t);break;
      case 'earth':curved(g,p,mode);break;
      case 'macro':dropClose(g,p,mode);break;
      case 'cloud':tail(g,p,t,mode);break;
      case 'gauge':gauge(g,p,mode,dt);break;
      case 'sites':planAndGauge(g,p);break;
      case 'section':choiceView(g,p,ctx,mode);break;
      case 'choice':closing(g);break;
      default:return false;
    }
  }finally{g.restore()}
  return true;
}
