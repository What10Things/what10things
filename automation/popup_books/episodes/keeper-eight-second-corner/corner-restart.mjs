// Original overhead in-book insert. One metre is 245 plate units in the
// plane of the turf. The quarter arc is centred on the fixed left flagpost.
// Geometry: IFAB Law 1.7. Stationary ball, kick and movement: Law 17.1.
import {studioPaper, line, shape, disc} from '../../production/assets/studio.mjs';

const chalk = '#fff3d6', ink = '#203034';
const flag = [83,201], radius = 245, ballRadius = 27;
const start = [157,315], finishX = 226;
const clamp = (x) => Math.max(0,Math.min(1,x));
function ease(x) { const u=clamp(x); return u*u*(3-2*u); }

function pitchPage(g) {
  studioPaper(g,'parchment');
  for(const [x,y,w,h,c] of [[12,75,456,505,'#925731'],[17,68,446,505,'#ceba87'],[23,63,434,505,chalk],[31,75,418,469,'#3f7252']]){
    g.fillStyle=c;g.fillRect(x,y,w,h);
  }
  g.save();g.beginPath();g.rect(31,75,418,469);g.clip();
  for(let i=0;i<4;i++){
    g.fillStyle=i%2?'#4b805c':'#467b59';g.fillRect(31+i*109,75,109,469);
  }
  for(let i=0;i<185;i++){
    const x=33+(i*131%408), y=85+(i*71%447);
    line(g,[[x,y],[x+2,y-3]],i%2?'#639361':'#417052',1.5);
  }
  // The two boundary strips and the arc meet without gaps.
  line(g,[[flag[0],544],flag,[450,flag[1]]],chalk,7);
  g.beginPath();g.arc(...flag,radius,0,Math.PI/2);g.strokeStyle=chalk;g.lineWidth=7;g.stroke();
  line(g,[[83,201],[60,174]],'#315741',5);
  shape(g,[[84,197],[101,181],[131,174],[117,188],[94,194]],'#e6a642');
  shape(g,[[90,193],[102,182],[116,180],[104,188]],'#ffd581');
  disc(g,...flag,5.5,ink);disc(g,...flag,3.5,chalk);
  // Tall blades provide a fixed registration mark for the small roll.
  shape(g,[[216,327],[212,308],[218,319],[222,301],[222,325]],'#bed988');
  g.restore();
}

function paintBall(g,x,y,travel,lift) {
  g.fillStyle='rgba(14,41,34,.30)';g.beginPath();g.ellipse(x+3+lift*.26,y+5+lift*.56,27,24,0,0,Math.PI*2);g.fill();
  g.save();g.translate(x,y-lift);
  const scale=1+lift*.005;g.scale(scale,scale);
  const glow=g.createRadialGradient(-10,-11,2,0,0,30);
  glow.addColorStop(0,'#fff9e6');glow.addColorStop(.72,'#f3ead3');glow.addColorStop(1,'#c9baa1');
  disc(g,0,0,ballRadius,glow,ink,1.4);
  g.beginPath();g.arc(0,0,ballRadius-.5,0,Math.PI*2);g.clip();
  // Each panel rotates around a transverse axis as the sphere moves right.
  // Visible hemispherical panels narrow at the rim rather than spinning flat.
  const rotation=travel/ballRadius;
  for(const [theta,h,w] of [[-.12,-.59,.32],[1.22,.60,.32],[-1.7,.44,.32],[2.8,-.38,.37],[.70,-.87,.24],[-2.0,-.82,.22]]){
    const a=theta+rotation;
    if(Math.cos(a)<-.24)continue;
    const pts=[];
    for(let j=0;j<5;j++){
      const u=2*Math.PI*j/5-Math.PI/2, yy=Math.max(-.98,Math.min(.98,h+w*Math.sin(u)));
      pts.push([ballRadius*Math.sqrt(1-yy*yy)*Math.sin(a+w*Math.cos(u)),ballRadius*yy]);
    }
    shape(g,pts,'#283940');
  }
  g.restore();
}

function boot(g,toeX,toeY,angle,awayColour=false) {
  g.save();g.translate(toeX,toeY);g.rotate(angle);
  const sole=[[0,0],[-2,-7],[-10,-13],[-22,-15],[-41,-11],[-57,-12],[-63,-7],[-62,7],[-52,12],[-34,11],[-20,13],[-7,9]];
  shape(g,sole,'#1e3634',ink,2);
  g.save();g.translate(-1,-2);
  shape(g,sole,awayColour?'#b15c46':'#cd793e',ink,1);
  shape(g,[[-34,-11],[-28,-11],[-21,12],[-26,12]],'#f5d18a');
  for(let i=0;i<3;i++)line(g,[[-20-i*5,-6],[-17-i*5,5]],chalk,1.8);
  shape(g,[[-68,-9],[-52,-9],[-46,-4],[-47,6],[-55,10],[-71,11]],awayColour?'#c3e1d0':'#f3e3bf');
  g.restore();g.restore();
}

function setDownHand(g,x,y,withdraw) {
  g.save();g.translate(x+withdraw*80,y-10-withdraw*109);g.rotate(-.63);
  shape(g,[[9,-81],[32,-80],[28,-22],[31,-8],[25,5],[18,8],[19,-4],[12,-6],[4,1],[-2,-3],[6,-14],[10,-29]],'#af7754',ink,1.3);
  g.restore();
}

export function renderCornerRestart(g,id,p,{t,shot}) {
  const state=shot.scene.state, seconds=Math.max(0,t-shot.start);
  pitchPage(g);
  g.save();g.beginPath();g.rect(31,75,418,469);g.clip();
  // Phrase-local anchors from the turn 19 provider word alignment (generation 21.meta).
  const cue=shot.scene.cue_s??({ 'corner-place':12.16, 'corner-touch':1.44, 'corner-roll':1.68 }[state]??0);
  if(state==='corner-predict') {
    paintBall(g,...start,0,13);
    setDownHand(g,start[0],start[1]-13,0);
  } else if(state==='corner-place') {
    // Indicate the named marking without shifting any chalk or moving the pole.
    g.strokeStyle='#ffd987';g.lineWidth=2;
    if(seconds>=2.08&&seconds<3.1)line(g,[[83,211],[83,388]],'#ffd987',3);
    if(seconds>=3.12&&seconds<4.15)line(g,[[88,201],[278,201]],'#ffd987',3);
    if(seconds>=5.92&&seconds<=9.38){g.beginPath();g.arc(...flag,radius,0,Math.PI*.5*clamp((seconds-5.92)/2.76));g.stroke();}
    const drop=ease((seconds-cue)/.8), retreat=ease((seconds-cue-.9)/.8);
    paintBall(g,...start,0,13*(1-drop));if(retreat<1)setDownHand(g,start[0],start[1]-13*(1-drop),retreat);
  } else if(state==='corner-touch') {
    paintBall(g,...start,0,0);
    const approach=ease((seconds-.18)/1.22);
    boot(g,start[0]-36+approach*49,start[1]+42-approach*38,-.22);
  } else if(state==='corner-roll') {
    const pull=ease(seconds/.32), kick=ease((seconds-cue+.24)/.24);
    const rolled=1-(1-clamp((seconds-cue)/4.45))**2;
    const x=start[0]+(finishX-start[0])*rolled;
    const leftEdge=start[0]-ballRadius;
    const toeX=start[0]+13-62*pull+22*kick;
    const toeY=start[1]+4-4*pull;
    if(rolled===0&&pull<1){
      paintBall(g,x,start[1],0,0);boot(g,toeX,toeY,-.22*(1-pull));
    }else{
      boot(g,Math.min(leftEdge,toeX),toeY,0);paintBall(g,x,start[1],x-start[0],0);
    }
    // A differently coloured second boot arrives only after the ball rolls.
    const meet=ease((seconds-(shot.scene.receive_s??15.92))/.65);
    if(meet>0)boot(g,x+ballRadius+48*(1-meet),start[1]+2,Math.PI,true);
  }
  g.restore();return true;
}
