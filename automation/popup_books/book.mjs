import {loadDirector} from './production/director.mjs';
import {prepareCaptions} from './production/captions.mjs';
import {workshop} from './workshop.mjs';
import {createCanvas} from '@napi-rs/canvas';
import fs from 'node:fs';import{spawn}from'node:child_process';import{once}from'node:events';
import {stroke} from './lib/marks.js';import{paperSheet}from'./lib/paperkit.js';import{FlapSpring,smootherstep as smooth}from'./lib/motion.js';
globalThis.OffscreenCanvas=class{constructor(w,h){return createCanvas(w,h)}};
const slug=process.argv[2];
if (!/^[a-z0-9-]+$/.test(slug)) throw Error('Invalid episode slug');
const episodeDir = (process.argv.includes('--excerpt') ? 'examples/' : 'episodes/') + slug;
const episode=JSON.parse(fs.readFileSync(episodeDir + '/episode.json'));
const {illustrate,camera,cutaway}=await import('./' + episodeDir + '/art.mjs');
const meta=JSON.parse(fs.readFileSync('timing.json')),T=meta.turns.map(a=>a[0]);
const narration=meta.sound_design||{};
const voiceMetadata=narration.provider==='ElevenLabs'
 ? `Voices: ElevenLabs ${narration.model}; voice IDs ${(narration.voices||[]).join(' and ')}.`
 : 'Voices: Piper northern_english_male (OpenSLR 83, CC BY-SA 4.0) and Alba (University of Edinburgh CSTR, CC BY 4.0).';
const director = await loadDirector(episodeDir, episode, meta);
const archiveShot = episode.archive_shots?.length
  ? await (await import('./production/archive_media.mjs')).loadArchiveShots(episode, slug, meta)
  : () => false;
const width = director ? 1080 : 720, height = width * 16 / 9;
const C = createCanvas(width, height); let g = C.getContext('2d');
const captions = director ? prepareCaptions(g, meta.cues) : (_, t) => textLines(t);
const PI=Math.PI,cl=x=>Math.min(1,Math.max(0,x)),mix=(a,b,v)=>a+(b-a)*v,paper='#f3e4c9',dark='#22333b',gold='#eac688',navy='#21475d',cream='#fff0d4',red='#c65140';
const tex=new Map();function mat(c){if(!tex.has(c))tex.set(c,paperSheet({size:160,color:c,seed:715,mottle:.06,tooth:.065,grain:.052,fibres:.9}));return g.createPattern(tex.get(c),'repeat')}
function path(a){g.beginPath();a.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath()}
function fill(a,c){path(a);g.fillStyle=c;g.fill()}
function line(a,c,w=1){g.beginPath();a.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.strokeStyle=c;g.lineWidth=w;g.stroke()}
function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function txt(s,x,y,n,c,font='Georgia',weight='bold'){g.font=weight+' '+n+'px '+font;g.textAlign='center';g.fillStyle=c;g.fillText(s,x,y)}
const pp=(...v)=>Array.from({length:v.length/2},(_,i)=>[v[2*i],v[2*i+1]]),rectp=(x,y,w,h)=>pp(x,y,x+w,y,x+w,y+h,x,y+h),ellipse=(x,y,rx,ry)=>Array.from({length:40},(_,i)=>[x+rx*Math.cos(i*PI/20),y+ry*Math.sin(i*PI/20)]);
function mark(pts,col,w=2,edge=dark){return {pts,col,m:stroke(col?[...pts,pts[0]]:pts,{w,col:edge,a:1,taper:.2,smooth:false})}}
const P=(pts,c,w=2)=>mark(pts,c,w),L=(pts,w=1.5,c=dark)=>mark(pts,null,w,c),R=(x,y,w,h,c)=>P(rectp(x,y,w,h),c);
function drawMarks(ms,u){let n=ms.reduce((s,k)=>s+Math.sqrt(k.m.cost),0)*cl(u);
 for(let a of ms){let k=Math.sqrt(a.m.cost),p=cl(n/k);n-=k;if(!p)break;if(a.col&&p>.59){g.save();path(a.pts);g.clip();let xs=a.pts.map(v=>v[0]),ys=a.pts.map(v=>v[1]),x=Math.min(...xs),y=Math.min(...ys);rect(x-1,y-1,Math.max(...xs)-x+2,(Math.max(...ys)-y+2)*cl((p-.59)/.41),mat(a.col));g.restore()}a.m.draw(g,Math.min(1,p/.77))}}
const springs=[0];{let s=new FlapSpring({size:.44});s.set(1);for(let i=0;i<100;i++)springs.push(s.step(1/48))}
let objs=[];function obj(pg,x,y,start,span,ms,extra){let a={pg,x,y,start,span,ms,extra};objs.push(a);return a}
function cue(fragment){const hit=meta.cues.find(c=>c[3].includes(fragment));if(!hit)throw Error('Unknown cue '+fragment);return hit[0]}
const coverArt=illustrate({P,L,R,pp,ellipse,obj,T,cue,txt,fill,dark,cream,gold});
objs.sort((a,b)=>Number(Boolean(b.ground))-Number(Boolean(a.ground)) || a.y-b.y);
function artCanvas(w,h,fn,f=2){let old=g,c=createCanvas(w*f,h*f);g=c.getContext('2d');g.scale(f,f);fn();g=old;return c}
const board=artCanvas(226,359,()=>{rect(0,0,226,359,mat('#225050'));rect(0,0,11,359,mat('#1a3d40'));
 for(let j=0;j<84;j++){let yy=4+j*4.2;line(pp(4,yy,6,yy+1), '#748374',.65)}
 for(let [x,y,dx,dy] of [[24,20,1,1],[203,20,-1,1],[24,340,1,-1],[203,340,-1,-1]]){
 for(let k=0;k<4;k++){let q=4+k*3;line(pp(x+dx*q,y,x+dx*q,y+dy*q,x,y+dy*q),gold,.6)}}for(let i of [17,21]){g.strokeStyle=gold;g.lineWidth=i===17?1.4:.6;g.strokeRect(i,13+i-17,226-2*i,333-2*(i-17))}txt('WHAT10THINGS',116,47,10,gold,'sans-serif');txt(episode.title[0],115,84,27,cream);txt(episode.title[1],115,107,21,cream);txt('A POP-UP BOOK',115,130,8,gold,'sans-serif');
 g.save();g.translate(115,255);g.scale(.54,.54);drawMarks(coverArt,1);g.restore();for(let j=0;j<3;j++){let a=[];for(let k=0;k<45;k++)a.push([47+k*3,261+j*5+2*Math.sin(k*.6+j)]);line(a,gold,.9)}line(pp(61,305,100,305),gold,.8);line(pp(130,305,169,305),gold,.8);fill(pp(115,300,120,305,115,310,110,305),gold)});
const desk=artCanvas(480,854,()=>workshop(g),1.5);
const cached=new Map();function print(a,u){
 let k=Math.floor(u*42);if(!k)return;let id=objs.indexOf(a)+'-'+k;if(!cached.has(id)){let all=a.ms.flatMap(m=>m.pts),xs=all.map(p=>p[0]),ys=all.map(p=>p[1]),x=Math.floor(Math.min(...xs))-3,y=Math.floor(Math.min(...ys))-3,w=Math.ceil(Math.max(...xs))-x+4,h=Math.ceil(Math.max(...ys))-y+4;x-=3;y-=3;w+=6;h+=6;let c=artCanvas(w,h,()=>{g.translate(-x,-y);
 if(k===42&&a.ms[0].col){path(a.ms[0].pts);g.strokeStyle='#fff3d9';g.lineWidth=5;g.lineJoin='round';g.stroke()}
 drawMarks(a.ms,k/42)},2);if(a.cacheKey!==undefined&&a.cacheKey!==id)cached.delete(a.cacheKey);a.cacheKey=id;cached.set(id,[c,x,y,w,h])}let [c,x,y,w,h]=cached.get(id);g.drawImage(c,x,y,w,h)}
let currentTime=0;
function extra(a,t){if(a.extra)a.extra(t)}
const bounds=[-160,190];let project;
function aff(o,x,y){g.transform(x[0]-o[0],x[1]-o[1],y[0]-o[0],y[1]-o[1],...o)}
function sceneObj(a,t,collapse,flat=false){if(t<=a.start)return;let age=t-a.start,prog=cl(age/a.span),ft=age-a.span-.07,angle=(a.ground?0:1)*springs[Math.max(0,Math.min(100,Math.floor(ft*48)))]*PI/2*(1-collapse),base=project(a.x,a.y,1),right=project(a.x+1,a.y,1),down=project(a.x,a.y+Math.cos(angle),1-Math.sin(angle));
 if(!flat&&angle>.1&&a.ms[0].col){
   const w=Math.max(...a.ms[0].pts.map(p=>p[0]))-Math.min(...a.ms[0].pts.map(p=>p[0]));
   if(w>60){const x=a.x+Math.min(20,w*.22),h=Math.min(28,w*.22);
    const tab=[project(x,a.y,1),project(x,a.y-h*.8,1),project(x,a.y-h*Math.cos(angle),1+h*Math.sin(angle))];
    fill(tab,'#d1bea0');line(tab,'#aa967c',.8)}
 }
 if(!flat&&angle>.01){let all=a.ms[0].pts.map(([x,y])=>project(a.x+x-y*.22*Math.sin(angle),a.y+y*(Math.cos(angle)+.18*Math.sin(angle)),.6));g.save();g.globalAlpha=.24;g.filter='blur(2px)';fill(all,'#665044');g.restore()}
 g.save();aff(base,right,down);if(angle>.1){g.save();g.translate(1.1,1.4);path(a.ms[0].pts);g.strokeStyle='#b6a080';g.lineWidth=2;g.stroke();g.restore()}print(a,prog);if(prog>=1)extra(a,t);g.restore()}
const pageW=219,pageH=350;
function flatPrinted(){let old=project;project=(x,y,z)=>[x+pageW,y+160];let c=artCanvas(pageW*2,pageH,()=>{rect(0,0,pageW*2,pageH,mat(paper));for(let a of objs.filter(a=>a.pg===0))sceneObj(a,T[4],1,true)},1.5);project=old;return c}
const printed=flatPrinted(), blank=artCanvas(219,350,()=>rect(0,0,219,350,mat(paper)),1.5);
function quad(x0,x1,y0,y1,z,c){fill([[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]].map(v=>project(...v)),c)}
function mapimg(c,x,y,z,w,h){let o=project(x,y,z);g.save();aff(o,project(x+1,y,z),project(x,y+1,z));g.drawImage(c,0,0,w,h);g.restore()}
function textLines(t){let c=meta.cues.find(a=>t>=a[0]&&t<a[0]+a[1]+.025);if(!c)return;let [st,d,who,s]=c,words=s.split(' '),parts=[];if(words.length>12){let split=words.findIndex((v,i)=>i>=5&&/[,.;?]/.test(v));if(split<0||split>words.length-4)split=Math.floor(words.length/2)-1;parts=[words.slice(0,split+1),words.slice(split+1)];words=(t-st)/d<(split+1)/words.length?parts[0]:parts[1]}
 let lines=[''];g.font='bold 24px sans-serif';for(let w of words){let n=lines.length-1,v=(lines[n]+' '+w).trim();if(lines[n]&&g.measureText(v).width>391)lines.push(w);else lines[n]=v}g.save();g.font='bold 24px sans-serif';let width=Math.min(440,Math.max(...lines.map(v=>g.measureText(v).width))+32);g.fillStyle='rgba(23,34,37,.94)';g.beginPath();g.roundRect(240-width/2,675,width,lines.length*30+13,10);g.fill();for(let i=0;i<lines.length;i++)txt(lines[i],239,705+30*i,24,who?cream:'#ccf1e1','sans-serif');g.restore()}
// Follow the same weighted stroke sequence that produces the ink on the page.
function pencil(t,page){
 const active=objs.filter(a=>a.pg===page&&!a.ground&&t>a.start&&t<a.start+a.span);
 if(!active.length)return;
 const a=active.reduce((first,next)=>next.start<first.start?next:first),age=t-a.start;
 let remaining=a.ms.reduce((total,m)=>total+Math.sqrt(m.m.cost),0)*age/a.span;
 let chosen=a.ms[0],partial=0;
 for(const m of a.ms){let w=Math.sqrt(m.m.cost);chosen=m;partial=cl(remaining/w);if(remaining<w)break;remaining-=w}
 const pts=chosen.m.cl,k=cl(partial/.77)*(pts.length-1),i=Math.floor(k),j=Math.min(i+1,pts.length-1);
 const u=k-i,x=mix(pts[i][0],pts[j][0],u),y=mix(pts[i][1],pts[j][1],u);
 const tip=project(a.x+x,a.y+y,1);
 g.save();g.translate(...tip);g.rotate(-.93+.045*Math.sin(t*5));let alpha=cl(Math.min(age,a.span-age)/.12);g.globalAlpha=alpha;
 fill(pp(0,0,16,-4.6,16,4.6),'#dfb17d');fill(pp(0,0,4,-1.2,4,1.2),'#242d32');
 fill(pp(16,-4.6,108,-4.6,110,-3.5,109,4.5,16,4.6),'#bc6e37');
 fill(pp(16,-4.6,108,-4.6,108,-1.4,16,-1.4),'#f0bb60');
 fill(pp(16,2,109,2,109,4.6,16,4.6),'#935232');
 rect(106,-4.6,9,9.2,'#939b8c');for(let n=0;n<3;n++)rect(107+n*2.5,-4.6,.7,9.2,'#e3d7b7');
 rect(115,-4,7,8,'#c58072');g.restore()
}
// Each insert is drawn in portrait design coordinates, before the shared captions.
function render(t){
 g.reset(); g.scale(width / 480, width / 480);
 if (archiveShot(g, t) || director?.draw(g, t)) { captions(g, t); return }
 if (!director && typeof cutaway === 'function') {
   g.save();
   const visible = cutaway(g,t,T,cue);
   g.restore();
   if (visible) {textLines(t);return}
 }
 g.drawImage(desk,0,0,480,854);
 let open=smooth(.90,T[1]-.55,t),fold=smooth(T[4]+.05,T[4]+.78,t),turn=smooth(T[4]+.67,T[5]-.39,t),cam=smooth(T[1]-.14,T[1]+2.65,t)*(1-smooth(T[4]-.12,T[4]+1.15,t))+smooth(T[5]-.12,T[5]+2.8,t);
 let ang=mix(-.09,-.036,open)-cam*.038,el=mix(1.22,.66,cam),z=mix(1.53,1.008,open)*(1+cam*.024),cx=240-(1-open)*158,cy=413+cam*62;
 const shot=typeof camera==='function'?camera(t,T,cue):{zoom:1.22,x:0,y:0};
 const blend=cam;z*=mix(1,shot.zoom,blend);cx-=(shot.x||0)*blend*z;cy+=(32+(shot.y||0))*blend;ang+=blend*(.16*Math.sin(t*.18)-.035);el-=blend*.14;
 project=(x,y,h)=>[cx+z*(x*Math.cos(ang)-y*Math.sin(ang)),cy+z*((x*Math.sin(ang)+y*Math.cos(ang))*Math.sin(el)-h*Math.cos(el))];
 // Soft contact under the hardbound cover.
 g.save();g.filter='blur(8px)';g.globalAlpha=.4;quad(open>.5?-223:0,230,-155,203,-22,'#392c26');g.restore();
 // Cloth board and raised fore edge of the book.
 quad(0,226,-164,195,-12,'#183a3c');for(let k=10;k>=1;k-=2)quad(0,221,-162,192,-k,k%4?'#ae976f':'#ded0ae');
 if(open>.97){for(let k=9;k>=2;k-=2)quad(-222,0,-162,192,-k,k%4===1?'#c5a87c':'#e6d3ab');quad(-226,0,-164,195,-9,'#1b4243');quad(-221,0,-162,192,-4,'#c8ac82');mapimg(blank,-219,-160,0,219,350)}
 mapimg(blank,0,-160,0,219,350);
 if(open<1){let f=open*PI, o=project(0,-164,2),x=project(Math.cos(f),-164,2+Math.sin(f)),y=project(0,-163,2);g.save();aff(o,x,y);if(Math.cos(f)>0)g.drawImage(board,0,0,226,359);else{rect(0,0,226,359,mat('#1d4949'));g.drawImage(blank,2,4,219,350)}g.restore()}
 if(open>=.97){let o=project(0,-160,.1);g.save();aff(o,project(1,-160,.1),project(0,-159,.1));let grad=g.createLinearGradient(-13,0,15,0);grad.addColorStop(0,'rgba(61,46,24,0)');grad.addColorStop(.46,'rgba(61,46,24,.18)');grad.addColorStop(.53,'rgba(61,46,24,.22)');grad.addColorStop(1,'rgba(61,46,24,0)');rect(-13,0,28,350,grad);g.restore()}
 if(turn<=0){for(let a of objs.filter(a=>!a.pg))sceneObj(a,t,fold)}
 else if(turn<1){g.save();let o=project(-219,-160,1);aff(o,project(-218,-160,1),project(-219,-159,1));g.drawImage(printed,0,0,printed.width/2,printed.height,0,0,219,350);g.restore();
 let th=turn*PI;function slice(x){let u=x/219,angle=th-.38*Math.sin(th)*u;return [x*Math.cos(angle),2+x*Math.sin(angle)]}
 for(let i=0;i<43;i++){let u=i*219/43,dx=219/43,[x,h]=slice(u),[xn,hn]=slice(u+dx),p=project(x,-160,h),q=project(xn,-160,hn),dy=project(x,-159,h);g.save();g.transform((q[0]-p[0])/dx,(q[1]-p[1])/dx,dy[0]-p[0],dy[1]-p[1],...p);if(xn>x){let k=printed.width/(438);g.drawImage(printed,(219+u)*k,0,dx*k,printed.height,0,0,dx+.65,350)}else{rect(0,0,dx+.7,350,paper);g.globalAlpha=.11*Math.sin(th);rect(0,0,dx+.7,350,'#806840')}g.restore()}
 }else{for(let a of objs.filter(a=>a.pg))sceneObj(a,t,0)}
 if(open>=1&&(turn===0||turn===1))pencil(t,turn===0?0:1);
 captions(g, t)}
if (!process.argv.includes('--check')) {
 const [minS,maxS]=['2026-12-22','2026-12-23','2026-12-24'].includes(episode.publication_date)?[89.5,90.5]:[240,300];
 if (!process.argv.includes('--excerpt') && !(meta.duration>=minS && meta.duration<=maxS)) throw Error('Narration outside episode runtime window');
 if (!director && (typeof cutaway !== 'function' || !cutaway(g,0,T,cue))) throw Error('Missing first-frame visual hook');
}
if(process.argv.includes('--check')){for(let t of [0,.8,2.15,4.4, ...T.slice(1), meta.duration-2]){render(t);fs.writeFileSync('f'+t+'.jpg',C.toBuffer('image/jpeg',88))}}else{
let f=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','-','-i','mix.wav','-c:v','libx264','-threads','3','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-af','loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,asetpts=N/SR/TB','-ar','48000','-c:a','aac','-b:a','128k','-metadata',`comment=${voiceMetadata} Artwork: What10Things, with Anidoodle (Apache 2.0) and Papercraft (MIT).`,'-movflags','+faststart',process.env.BOOK_OUTPUT || 'episode.mp4'],{stdio:['pipe','inherit','inherit']});let end=once(f,'exit');for(let j=0;j<Math.ceil(meta.duration*24);j++){render(j/24);if(!f.stdin.write(C.toBuffer('image/jpeg',91)))await once(f.stdin,'drain')}f.stdin.end();let [status]=await end;process.exitCode=status}
