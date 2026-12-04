// Run from any cwd with the popup_books packages installed. All displayed media is original.
import {createCanvas} from '@napi-rs/canvas';
import {writeFileSync} from 'node:fs';
import {archiveMount, brassLoupe, colours, compassRose, flangedWheel, leader, lettering, line, studioPaper, tracking} from './studio.mjs';
import {harbourTug, lunarRelief, shelfSection, waterStrips} from './subjects.mjs';
import {renderPitchShot} from './sliding-pitch.mjs';

globalThis.OffscreenCanvas ??= class { constructor(w,h){return createCanvas(w,h);} };
const canvas=createCanvas(1500,1184),g=canvas.getContext('2d');
const W=456,H=264;
const {ivory,brass}=colours;
g.fillStyle='#e9e3d2';g.fillRect(0,0,canvas.width,canvas.height);
tracking(g,'WHAT10THINGS  /  PRODUCTION',41,50,14,'#7f4938',2.1);
lettering(g,'The illustration cabinet',39,116,55,'#283b3b','Georgia, serif','bold');

function panel(index,name,scheme,paint) {
  const col=index%3,row=Math.floor(index/3), x=40+col*483,y=149+row*339;
  g.save();g.translate(x,y);
  g.fillStyle='#b8ae94';g.fillRect(3,4,W,H);
  g.save();g.beginPath();g.rect(0,0,W,H);g.clip();studioPaper(g,scheme);
  paint(g);g.restore();
  lettering(g,name,0,H+34,24,'#30403c','Georgia, serif','bold');g.restore();
}
function seaStudy(g,w,h){
  g.fillStyle='#d3c5a4';g.fillRect(0,0,w,h);
  const sky=g.createLinearGradient(0,0,0,h);sky.addColorStop(0,'#c6cdba');sky.addColorStop(1,'#f1d4a7');g.fillStyle=sky;g.fillRect(0,0,w,h*.68);
  // Low skyline for scale; all shapes are illustrative.
  g.fillStyle='#9daaa1';
  for(let i=0;i<14;i++){const y=h*.63-(i%5)*3;g.fillRect(i*w/13-3,y,w/13+3,h*.66-y);}
  waterStrips(g,0,h*.66,w,h*.34,.8);harbourTug(g,w*.57,h*.68,w*.78);
}
panel(0,'Lunar relief & phase','midnight',g=>{
  lunarRelief(g,185,131,102,.74);lunarRelief(g,331,187,37,2.05);
});
panel(1,'Harbour tug & water','parchment',g=>seaStudy(g,W,H));
panel(2,'Continental shelf section','parchment',g=>{
  shelfSection(g,0,48,W,194,.59);
  leader(g,[[W*.59,48+194*.67],[345,127],[403,127]],'#765333');
});
panel(3,'Cast wheel & bearing','midnight',g=>{
  line(g,[[64,217],[389,217]],'#929d8b',8);line(g,[[64,223],[389,223]],'#26383c',4);
  flangedWheel(g,225,123,91,.36);
});
panel(4,'Archive print mount','indigo',g=>{
  const study=createCanvas(500,315);seaStudy(study.getContext('2d'),500,315);
  g.translate(227,129);g.rotate(-.035);
  archiveMount(g,study,-163,-111,326,222);
});
panel(5,'Inspection loupe','parchment',g=>{
  lunarRelief(g,156,134,85);
  g.save();g.beginPath();g.arc(255,111,62,0,Math.PI*2);g.clip();lunarRelief(g,222,154,165);g.restore();
  brassLoupe(g,255,111,64,-.66);
});
panel(6,'Compass & annotation','midnight',g=>{
  for(let i=0;i<13;i++){
    const pts=[];
    for(let j=0;j<64;j++){const a=j*Math.PI/31.5,r=(67+i*9)*(1+.12*Math.sin(3*a)+.06*Math.cos(5*a));pts.push([312+r*1.3*Math.cos(a),183+r*.55*Math.sin(a)]);}
    line(g,pts,'#8da49380',1);
  }
  compassRose(g,105,120,54,-.17);leader(g,[[310,185],[258,103],[215,103]],brass);
});
function cropShot(ctx,shot,phase,source){
  const full=createCanvas(960,1708),fg=full.getContext('2d');fg.scale(2,2);renderPitchShot(fg,shot,phase);
  const [x,y,w,h]=source;ctx.drawImage(full,x*2,y*2,w*2,h*2,0,0,W,H);
}
panel(7,'Retractable pitch model','midnight',g=>cropShot(g,'pillars',.61,[8,210,470,341]));
panel(8,'Steel tray cutaway','parchment',g=>cropShot(g,'undercarriage',.5,[0,254,480,267]));
writeFileSync(process.argv[2]??'what10things-illustration-cabinet.jpg',canvas.toBuffer('image/jpeg',91));
