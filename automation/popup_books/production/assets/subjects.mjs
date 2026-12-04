// Original reusable illustrations. Local coordinates keep the subjects independent
// of the set, captions and camera. Illustrative subjects are not documentary records.
import {disc, line, shape} from './studio.mjs';

function noise(seed) {
  return () => { seed = (Math.imul(seed,1664525) + 1013904223) >>> 0; return seed / 4294967296; };
}

function paintMoon(g) {
  const r=128;
  g.save();disc(g,0,0,r,'#acb7ad');
  g.beginPath();g.arc(0,0,r,0,Math.PI*2);g.clip();
  const random=noise(56186);
  // Soft, irregular low-albedo regions painted in a fixed local coordinate system.
  for(const [x,y,rx,ry,a] of [[-58,-62,33,21,-.4],[-15,-74,30,20,.23],[19,-50,32,21,.7],
    [46,-32,27,30,-.7],[-53,-16,30,28,-.25],[-67,17,19,26,.1],[-24,19,28,20,-.7],[26,48,17,12,.7]]){
    for(let k=0;k<5;k++){
      const pts=[];
      for(let i=0;i<30;i++){
        const angle=i*Math.PI/15, rough=(.81+random()*.22)*(1-k*.1);
        const du=Math.cos(angle)*rx*rough,dv=Math.sin(angle)*ry*rough;
        pts.push([x+du*Math.cos(a)-dv*Math.sin(a),y+du*Math.sin(a)+dv*Math.cos(a)]);
      }
      shape(g,pts,'#647e7b27');
    }
  }
  for(let k=0;k<4000;k++){
    const x=random()*256-128,y=random()*256-128;
    g.fillStyle=k%3?'#f0e6c42a':'#314e5442';g.fillRect(x,y,random()*1.7+.5,random()*.85+.4);
  }
  // Rims flatten towards the limb of the sphere. Their shadow is consistent with upper-left key light.
  for(let i=0;i<470;i++){
    const angle=random()*Math.PI*2,dist=Math.sqrt(random())*126,x=Math.cos(angle)*dist,y=Math.sin(angle)*dist;
    const size=i<28?3.3+random()*5.7:.5+Math.pow(random(),2)*3.5;
    g.save();g.translate(x,y);g.rotate(angle);g.scale(Math.sqrt(1-(dist/132)**2),1);g.rotate(-angle);
    disc(g,-size*.10,-size*.13,size,'#d3d1b474');
    disc(g,size*.05,size*.09,size*.83,'#788c8266');
    g.beginPath();g.arc(0,0,size*.72,3.40,5.40);g.strokeStyle='#425e5a96';g.lineWidth=Math.max(.55,size*.18);g.stroke();
    g.beginPath();g.arc(0,0,size*.9,.28,2.28);g.strokeStyle='#e1d9bba8';g.lineWidth=Math.max(.55,size*.15);g.stroke();
    if(size>6)disc(g,size*.06,-size*.05,size*.13,'#d4d0b5');
    g.restore();
  }
  const light=g.createRadialGradient(-7,-7,12,0,0,132);
  light.addColorStop(0,'#fff1c723');light.addColorStop(.48,'#f2dfac0a');
  light.addColorStop(.74,'#283d440d');light.addColorStop(.91,'#182b3c28');light.addColorStop(1,'#11253364');
  g.fillStyle=light;g.fillRect(-128,-128,256,256);
  g.restore();disc(g,0,0,r,null,'#d8dbc468',.8);
}

let moonTexture;
// Optional Sun-to-observer angle in radians. Zero is fully illuminated and the
// new phase is pi. The sign selects which limb receives the projecting light.
export function lunarRelief(g,x,y,radius,phaseAngle=0) {
  g.save();g.translate(x,y);g.scale(radius/128,radius/128);
  if(typeof globalThis.OffscreenCanvas==='function'){
    if(!moonTexture){
      moonTexture=new globalThis.OffscreenCanvas(768,768);
      const ctx=moonTexture.getContext('2d');ctx.scale(2.9,2.9);ctx.translate(768/5.8,768/5.8);paintMoon(ctx);
    }
    const size=768/2.9;g.drawImage(moonTexture,-size/2,-size/2,size,size);
  } else paintMoon(g);
  const angle=Math.acos(Math.cos(phaseAngle));
  if(angle>.0001){
    g.save();if(Math.sin(phaseAngle)<0)g.scale(-1,1);
    const edge=[];
    for(let i=0;i<=90;i++){
      const a=-Math.PI/2+Math.PI*i/90;
      edge.push([-128*Math.cos(angle)*Math.cos(a),128*Math.sin(a)]);
    }
    for(let i=90;i>=0;i--){
      const a=-Math.PI/2+Math.PI*i/90;
      edge.push([-128*Math.cos(a),128*Math.sin(a)]);
    }
    shape(g,edge,'#10212eeb');g.restore();
  }
  g.restore();
}

// A broadside harbour tug; the centre of its waterline is (x,y). Move the entire
// subject through the scene, attaching any towline at the stern near x - 0.38w.
export function harbourTug(g,x,y,width,heading=1) {
  g.save();g.translate(x,y);g.scale((heading<0?-1:1)*width/320,width/320);
  // Mast, signal lamp and rigging remain legible as fine silhouettes on a pale sky.
  line(g,[[-18,-92],[-18,-144]],'#484a3c',2.4);
  line(g,[[-34,-130],[1,-130]],'#8e8063',2);
  line(g,[[-18,-141],[-68,-52]],'#68685a',1);
  line(g,[[-17,-132],[70,-51]],'#66695e',.9);disc(g,-18,-146,2.4,'#e6b876');
  line(g,[[-18,-138],[-2,-135],[-16,-131]],'#ae654a',2);
  g.fillStyle='#514e40';g.fillRect(-58,-104,6,47);
  shape(g,[[-75,-95],[-51,-97],[-44,-57],[-69,-52]],'#ab7650','#394442',1.2);
  shape(g,[[-75,-95],[-51,-97],[-50,-88],[-74,-86]],'#374444');
  line(g,[[-68,-88],[-64,-59]],'#e2ac69',2.5);
  // The working deck is a little aft of the cabin, with winch, bollard and rail.
  shape(g,[[-133,-35],[-73,-39],[-67,-46],[-55,-46],[-36,-37],[128,-37],[147,-45],[142,-30],[-132,-24]],'#b6a584','#3b4948',1.5);
  for(const bx of [-128,-99,114]){line(g,[[bx,-34],[bx,-45]],'#384647',3);line(g,[[bx-3,-45],[bx+4,-45]],'#384647',3);}
  disc(g,-88,-47,7,'#566260','#3a494a',1.4);disc(g,-88,-47,3,'#d9c59c');
  line(g,[[-114,-39],[-114,-47],[-74,-47]],'#7e7f6e',1.35);
  // Wheelhouse and chart room.
  shape(g,[[-45,-37],[-43,-61],[-20,-66],[-16,-89],[28,-92],[45,-79],[46,-58],[70,-53],[72,-37]],'#ddc99e','#545a49',1.6);
  shape(g,[[28,-92],[45,-79],[46,-58],[28,-62]],'#a9a587');
  shape(g,[[-18,-91],[27,-95],[49,-81],[47,-77],[26,-89],[-19,-86]],'#4a5953','#384642',1);
  for(const xx of [-12,1,14]){
    shape(g,[[xx,-83],[xx+8,-84],[xx+8,-70],[xx-1,-69]],'#35565e');
    line(g,[[xx+2,-81],[xx+5,-81]],'#8fb2b0',1.1);
  }
  shape(g,[[30,-84],[39,-78],[40,-68],[30,-71]],'#425f63');
  for(const xx of [-35,-22,46,58])disc(g,xx,-48,3.6,'#334d52','#c1b389',1.3);
  shape(g,[[2,-57],[16,-58],[16,-38],[2,-38]],'#9a997f','#767e6d',1);
  disc(g,8,-51,3.2,'#415554');disc(g,13,-43,1.1,'#c6b486');
  line(g,[[-43,-62],[-17,-66],[27,-66],[48,-58]],'#a38c66',2.1);
  // Fenders and the hull follow its sheer line.
  shape(g,[[-147,-32],[-122,-27],[-73,-26],[21,-26],[79,-28],[125,-39],[151,-49],[143,-31],[128,-12],[103,-4],[36,0],[-99,0],[-127,-7]],'#374d50','#273e40',1.4);
  shape(g,[[-134,-14],[-95,-8],[37,-7],[95,-11],[127,-19],[118,-8],[102,-4],[33,0],[-100,-1],[-126,-7]],'#aa684f');
  line(g,[[-141,-28],[-101,-23],[19,-23],[81,-26],[132,-39]],'#e0bf86',2.3);
  for(const xx of [-110,-58,55,99]){
    const yy=xx>80?-24:-17;
    line(g,[[xx-6,yy-10],[xx,yy+1],[xx+6,yy-10]],'#a79977',1);
    disc(g,xx,yy+1,6.5,'#293b3e','#75817a',.9);disc(g,xx,yy+1,2.7,'#4f6665');
  }
  g.restore();
}

export function waterStrips(g,x,y,width,depth,phase=0) {
  const water=g.createLinearGradient(0,y,0,y+depth);
  water.addColorStop(0,'#729992');water.addColorStop(.29,'#548188');water.addColorStop(1,'#385d68');
  g.save();g.beginPath();g.rect(x,y,width,depth);g.clip();g.fillStyle=water;g.fillRect(x,y,width,depth);
  const random=noise(2029);
  for(let i=0;i<230;i++){
    const xx=x+random()*width, yy=y+random()*depth, span=2+random()*17;
    const offset=Math.sin(phase+i)*1.8;
    line(g,[[xx+offset,yy],[xx+offset+span*.44,yy-.55],[xx+offset+span,yy+.14]],
         i%4?'#bfd1b94a':'#214a5b69',.5+random()*.55);
  }
  g.restore();
}

// Generic, vertically exaggerated continental margin. This is a teaching cutaway,
// with no georeferenced coastline or implied surveyed depth. The optional cursor
// picks a position on the section for a sounder, caption, or comparison.
export function shelfSection(g,x,y,width,height,observation=null) {
  g.save();g.translate(x,y);g.scale(width/320,height/130);
  const surface=29;
  const floor=[[0,5],[17,7],[32,12],[43,18],[54,27],[62,31],[83,33],[111,35],[129,36],
    [143,39],[154,46],[169,65],[184,84],[198,92],[222,99],[254,103],[284,102],[320,106]];
  const silhouette=[...floor,[320,130],[0,130]];
  const water=g.createLinearGradient(0,surface,0,110);
  water.addColorStop(0,'#9bbfaf');water.addColorStop(.28,'#638f8c');water.addColorStop(1,'#3a606f');
  g.fillStyle=water;g.fillRect(0,surface,320,130-surface);
  const random=noise(24801);
  for(let i=0;i<260;i++){
    const px=random()*320,py=surface+random()*80;
    line(g,[[px,py],[px+1+random()*5,py-.3]],'#d5d9b735',.45);
  }
  shape(g,silhouette,'#a7835e');
  g.save();g.beginPath();g.moveTo(...silhouette[0]);for(const pt of silhouette.slice(1))g.lineTo(...pt);g.closePath();g.clip();
  for(let band=0;band<7;band++){
    const ribbon=floor.map(([px,py],j)=>[px,py+4+band*6+Math.sin(j*.9+band)*2.2]);
    line(g,ribbon,['#cead7c','#815f4c','#ae946d','#897358','#d1b38a'][band%5],1+band%3);
  }
  for(let i=0;i<430;i++){
    const px=random()*320,py=random()*130;line(g,[[px,py],[px+random()*2+.4,py-.45]],'#4d493833',.5);
  }
  g.restore();
  line(g,floor,'#71624b',1.8);
  line(g,floor.slice(0,7),'#969b69',3);
  line(g,[[61,29],[320,29]],'#e4dcb3',1.1);
  if(Number.isFinite(observation)){
    const px=Math.max(70,Math.min(316,observation*320));
    const hi=floor.findIndex(pt=>pt[0]>=px);
    const [ax,ay]=floor[hi-1], [bx,by]=floor[hi], py=ay+(px-ax)*(by-ay)/(bx-ax);
    line(g,[[px,surface],[px,py]],'#f2bf74',1.1);disc(g,px,py,2.25,'#edb66e','#594c3f',.7);
  }
  g.restore();
}
