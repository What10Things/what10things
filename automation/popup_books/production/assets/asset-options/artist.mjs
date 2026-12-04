/**
 * Offline artwork for a director's missing-asset call.
 * A production artist may supply any subject as three original drawings.
 * The built-in subjects are narrow on purpose: the drawing must explain the requested action.
 */
import { readFile, realpath } from 'node:fs/promises';
import { dirname, extname, isAbsolute, resolve, relative, sep } from 'node:path';

const studio = 'What10Things original procedural illustration';
const projectLicense = 'Project artwork';
const ink = '#152c36';
const brass = '#edbc66';
const bone = '#f6eacd';
const teal = '#28787a';
const foam = '#a6dbcb';

const path = (d, fill, stroke = '', width = 2, extra = '') =>
  `<path d="${d}" fill="${fill}" ${stroke ? `stroke="${stroke}" stroke-width="${width}"` : ''} stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
const line = (d, stroke, width = 2, extra = '') => path(d, 'none', stroke, width, extra);
const rect = (x, y, w, h, fill, rx = 0) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}"/>`;
const circle = (x, y, r, fill) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"/>`;
const oval = (x, y, rx, ry, fill, stroke = '', width = 2) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill}" ${stroke ? `stroke="${stroke}" stroke-width="${width}"` : ''}/>`;
const group = (transform, art) => `<g transform="${transform}">${art}</g>`;
const repeat = (n, fn) => Array.from({length:n}, (_,i)=>fn(i)).join('');
const grad = (id, stops, x2 = '0%', y2 = '100%') =>
  `<linearGradient id="${id}" x1="0%" y1="0%" x2="${x2}" y2="${y2}">${stops.map(([at,colour])=>`<stop offset="${at}%" stop-color="${colour}"/>`).join('')}</linearGradient>`;

function svg(art, kind, palette, view, family) {
  const scene = kind === 'scene';
  const h = scene ? 1280 : 720;
  const paint = grad('back',[[0,palette[0]],[55,palette[1]],[100,palette[2]]])
    + grad('metal',[[0,'#634d46'],[24,'#c79a5b'],[43,'#f6d591'],[67,'#a47c52'],[100,'#514a4a']],'100%','0%')
    + grad('glass',[[0,'#327b82'],[26,'#91d4c7'],[48,'#427c85'],[73,'#c0ece0'],[100,'#31606e']],'100%','0%')
    + grad('water',[[0,'#61afa6'],[12,'#397f83'],[100,'#205461']])
    + grad('tower',[[0,'#988d83'],[24,'#d8c7b1'],[46,'#f4e4ca'],[100,'#a69a92']],'100%','0%')
    + grad('red',[[0,'#854547'],[42,'#c66d53'],[100,'#934c4a']],'100%','0%');
  let ground = scene ? rect(0,0,720,h,'url(#back)') : '';
  let shift = 0;
  if (view === 'wide') {
    shift = {beacon:8,lock:-95,tide:-80}[family];
    if (scene) {
      const waterColours = family === 'beacon' ? ['#264952','#1c343e'] : ['#36757c','#264f5a'];
      ground += rect(0,860,720,420,waterColours[0])
        + path('M0 1020q178-38 314-20t406-18v298H0Z',waterColours[1])
        + ripples(15,919,695,31,family==='beacon'?'#557b82':'#548990');
      if (family === 'beacon') {
        ground += circle(135,268,37,'#f0ddb1') + circle(150,260,36,'#2d4157')
          + circle(534,303,2,'#dbcda9') + circle(586,228,1.7,'#dbcda9')
          + path('M0 1183l59-52 64 3 26 35 46 16 35 95H0Z','#263c41')
          + line('M3 1200l70-45 46 1m-9 53 29-18 30 4','#597071',3);
      } else {
        ground += line('M65 433q48-15 97-5t82-1m244-55q33-8 61-3t70-2', '#e6e6ce',4);
      }
    }
  } else if (scene) {
    // The framing leaves room for the episode's own headlines above and subtitles below.
    const wall = family === 'beacon' ? '#718b8c' : '#86a49c';
    ground += line('M42 259h144m-144 0v101m533 710h103v-88',wall,2);
    if (view === 'detail' && family === 'beacon') {
      ground += path('M222 895h276l-25 33H254Z','#675e54')
        + path('M271 924h185l29 178H240Z','#68685f')+oval(363,1099,147,17,'#4b5958');
    }
  }
  const transformed = scene ? group('translate(0 270)', art) : group(`translate(20 ${20+shift}) scale(.944444)`, art);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="720" height="${h}" viewBox="0 0 720 ${h}"><defs>${paint}</defs>${ground}${transformed}</svg>`;
}

function ripples(x, y, w, rows, colour) {
  return repeat(rows,i=>{
    const start=x+((i*67)%Math.max(1,w-65)), yy=y+i*9;
    return line(`M${start} ${yy}q16 -4 32 0t23 0`,colour,i%4===0?3:1.5);
  });
}

function rivets(x,y,n,dx,dy) {
  return repeat(n,i=>circle(x+dx*i,y+dy*i,3.3,'#584d48')+circle(x+dx*i-0.7,y+dy*i-0.8,1.3,'#f2d0a1'));
}

function beaconWide() {
  const shaft=path('M0 330 L219 346 L0 353Z','#f4cf76')+
    path('M243 341 L720 268 L720 386Z','#f0c477','',0,'opacity=".30"')+
    path('M247 342 L720 306 L720 348Z','#ffdda0','',0,'opacity=".65"');
  const rock=path('M0 555Q47 532 75 546L107 519 168 526 200 508 244 529 282 541 295 566 347 594 323 608 216 598 145 611 39 600 0 610Z','#35484b')
    +path('M25 573l102-38 47 6-52 15 86-10-17 15-94 18z','#67736c')
    +line('M48 591l76-13 31-15m27 18 37-11 39 8','#a4967d',3);
  const tower=path('M180 535Q196 474 204 367L250 367Q252 458 275 534Q229 553 180 535Z','url(#tower)',ink,3)
    +path('M196 453Q226 466 259 453L265 484Q226 497 190 482Z','url(#red)')
    +path('M179 531Q226 548 274 529l3 12q-48 17-101 0Z','#7e746b')
    +path('M202 377L251 377l4-10-56 0z','#344c4b')
    +rect(207,328,40,34,'url(#glass)')+circle(227,342,7,'#fff3af')
    +repeat(4,i=>line(`M${206+i*14} 327v37`,ink,3))
    +path('M199 326l28-21 29 21z','#8d554c',ink,3)+line('M227 306v-11','#475454',3)
    +path('M192 364h69l-5 7h-58z','#304748')+line('M194 364v-11h65v11','#435150',2)
    +repeat(9,i=>line(`M${196+i*7.6} 354v10`,'#435150',1.7))
    +rect(224,403,6,14,'#394a49',2)+rect(227,495,8,23,'#3b4b4a',3);
  const sea=path('M0 586Q83 581 145 591T289 587Q360 574 419 589T551 586Q621 576 720 584V638Q643 621 565 638T410 637Q332 627 257 643T98 645Q45 641 0 650Z','url(#water)')
    +ripples(6,591,684,6,'#aad2bc');
  const gull=line('M428 283q9-6 17 2q8-9 17-8m48 62q7-4 13 1q7-6 13-4','#ded9c2',2.3);
  const moonlitSea=path('M0 569q96-13 156 1t129-9q76-9 153 4t135-1q70-11 147-3v32H0Z','#48717a')
    +line('M344 576q46-5 72-1t75-1m61-5 48 1','#91b8b0',2);
  const cottage=path('M76 516l30-21 39 13v29l-68 4Z','#c0b6a0',ink,2)
    +path('M70 517l30-27 48 16-6 6-36-11-23 20Z','#86584d',ink,2)
    +rect(91,519,8,14,'#435758')+rect(119,516,8,8,'#566665');
  return group('translate(0 -78)',shaft)+moonlitSea+sea+rock+cottage+
    group('translate(-59 -216) scale(1.26 1.4)',tower)+gull;
}

function bezel(cx,cy,rx,ry) {
  let s=oval(cx,cy,rx+9,ry+9,'#514743','#745b47',5)+oval(cx,cy,rx+5,ry+5,'url(#glass)',brass,6);
  for(let n=1;n<=10;n++){
    const f=n/11;
    s+=oval(cx,cy,rx*f,ry*f,'none',n%2?'#edf0c5':'#326d75',n%2?4:6);
  }
  return s+oval(cx-2,cy,rx*.115,ry*.115,'#ffedaf','#b19158',3);
}

function beaconDetail() {
  const pillars=rect(118,146,17,415,'url(#metal)',3)+rect(589,147,17,416,'url(#metal)',3);
  const frame=path('M86 168Q362 94 637 166l4 25q-282-53-558 1Z','url(#metal)',ink,3)
    +path('M85 525q275 58 551-1l9 24q-264 85-567 3Z','url(#metal)',ink,4)
    +path('M134 555q226 55 453-1l-25 33q-202 48-404-1Z','#4b5854')
    +oval(360,593,154,16,'#86714f',ink,3)+rect(290,590,140,23,'url(#metal)',6)+oval(360,615,121,13,'#665749',ink,3);
  const optics=path('M143 201Q356 148 575 200v312q-208 57-433 0Z','url(#glass)',ink,3)
    +repeat(8,i=>line(`M146 ${215+i*39} Q360 ${174+i*47} 570 ${211+i*39}`,'#b4e2ce',4))
    +bezel(362,356,155,166)
    +path('M240 253Q277 202 319 200L298 220Q272 231 246 266Z','#f4eeca','',0,'opacity=".74"')
    +line('M452 456q29-31 42-71','#e3ebc4',6);
  return pillars+optics+frame+rivets(146,160,3,13,-2)+rivets(553,154,3,13,2);
}

function beaconSection() {
  const housing=path('M89 560h240l-12 18H91Z','#a68152',ink,3)+path('M104 559l18-143h65l15 143Z','url(#metal)',ink,3);
  const lamp=path('M129 423q-22-21-9-43l12-29q2-13-4-23h58q-5 12-3 23l12 29q13 24-8 43z','#8fc9bd',ink,3)
    +path('M145 404q-12-15 1-31 5-7 5-17 17 15 16 29 6 15-7 21z','#ffd873')
    +path('M131 408h47l4 14h-53z','#9a724c')+rect(143,423,23,18,'#745848');
  // One slab of stepped glass. The illustrated rays leave the lens horizontally.
  const left=321,right=381,cy=378;
  const lens=path('M345 144L390 144 352 168 384 168 353 193 381 193 353 218 377 218 353 244 372 244 352 270 368 270 353 299 365 299 351 329Q386 378 351 427L365 457 351 457 368 487 352 487 372 513 353 513 377 539 353 539 381 564 353 564 384 588 352 588 390 612 345 612Q300 379 345 144Z','url(#glass)','#5ca69c',3);
  const ray=(y,x0)=>line(`M155 383L${x0} ${y}H655`,'#f6bc51',4)+path(`M650 ${y-5}l12 5-12 5z`,'#f6bc51');
  const rays=[[184,365],[241,358],[309,351],[378,363],[447,351],[515,358],[572,365]].map(([y,x])=>ray(y,x)).join('');
  return housing+lens+line(`M${left+22} 152Q${left-19} ${cy} ${left+22} 605`,'#d3e8c8',5)
    +rect(right-42,130,57,12,'url(#metal)',3)+rect(right-42,615,57,13,'url(#metal)',3)+rays+lamp;
}

function narrowboat() {
  return path('M0 57l20 3h196l47-11-21 29q-5 4-17 4H34Q13 81 0 57Z','#263b45',ink,2)
    +path('M12 65q102 9 235-6l-5 8q-94 12-223 6Z','#a5594d')
    +path('M39 57l9-31h138l15 31Z','#326c6e',ink,2)+path('M38 29l9-6h147l8 5Z',bone,ink,2)
    +rect(56,33,16,17,'#d2c89d',2)+rect(59,36,10,11,'#37616a',1)
    +repeat(4,i=>rect(84+i*25,34,16,12,'#dcc99c',2)+rect(87+i*25,36,10,8,'#426973',1))
    +rect(68,13,9,10,'#3a4548',1)+rect(65,11,15,3,'#aa7150')
    +line('M210 55V43h14m-207 15V44','#424b46',2);
}

function bollard(x,y,s) {
  return group(`translate(${x} ${y}) scale(${s})`,oval(0,4,17,6,'#434d4b')+rect(-8,-15,16,18,'#464a47',3)+oval(0,-16,13,4,'#9b8c73',ink,2));
}

function lockWide() {
  const landscape=path('M0 321q49-40 99-22 29-43 69-15 32-20 68 4 40-17 67 4 83-31 139 1 25-11 48-1 66-41 119-4 59-25 111 1v58H0Z','#75978a')
    +path('M0 319q95-18 219-3t220-5q145-18 281 4v25H0Z','#a0ac87');
  const banks=path('M0 333L273 302l37 15-61 39-118 44L0 461Z','#c2a87f')
    +path('M0 461l131-61 127-49 54-32-15 54-54 66L0 566Z','#706d61')
    +path('M410 306l310 37v197L527 447l-99-80Z','#9c9981')
    +path('M421 331l66 32 79 34L720 461v67l-194-81-82-76Z','#716d65')
    +repeat(5,i=>line(`M${31+i*34} ${448-i*16}l30-9m313-62 38 18`,'#a69a80',2));
  const water=path('M299 302h113l18 28 71 62 219 96v145q-124 10-213 1T286 646q-139 15-286-1v-96l213-108 64-81Z','url(#water)')
    +ripples(22,521,668,12,foam);
  const upper=path('M278 321l73 29 75-27-5 34-72 27-71-33z','#70594a',ink,2)+line('M270 321l79 28 78-28','#e3c593',5)
    +repeat(9,i=>line(`M${285+i*7} ${328+i*2.7}v19m${74+i*-.2} -23v19`,'#524f46',2));
  const foreground=path('M0 516l103-36 56 26-13 60L0 591Z','#897256',ink,3)
    +path('M0 506l125-39 45 12-4 11L0 548Z','#d9bf8e',ink,3)
    +path('M720 529l-86-42-59 25 12 49 133 59Z','#8b7456',ink,3)
    +line('M718 542l-137-54m-577 57 147-59','#b99d73',5);
  const boat=path('M329 357q18-9 37 0l57 112q-14 32-73 56-56-24-81-55Z','#293e47',ink,3)
    +path('M270 469q38 29 80 42 47-16 71-41l-7 15q-33 31-64 42-39-14-73-40Z','#ad5d4c')
    +path('M318 389l15-22 31 1 22 23 16 66q-30 18-57 24-24-7-48-21Z','#34716e',ink,3)
    +path('M328 370l33-2 33 62q-20 13-49 16-21-5-36-14Z','#c1b89b',ink,3)
    +path('M311 438q17 5 32 8v25l-34-12zM349 448q17-3 33-10l5 16-38 19z','#abccc0',ink,3)
    +line('M329 379l29-2m-39 27 46-2m-45 6 48-3','#e7d8b4',2)
    +path('M335 393v-16l9-1v15Z','#4d5752',ink,2)+oval(339,376,6,2,'#8d6b52');
  const shut=path('M-4 546l356-52 370 58v36l-370-54-356 49Z','#6a6656',ink,3)
    +path('M-4 542l356-55 370 58v11l-370-58-356 55Z','#b7a281',ink,2)
    +repeat(14,i=>line(`M${i*25+4} ${555-i*3.7}v17m${348} -15v15`,'#8b7c65',1.6))
    +path('M332 544l-16-3 4-16 13-2 20 8z','#495553');
  const footbridge=line('M40 350l124-30m-118 18 120-29m-107 26v14m34-22v13m34-22v13m34-22v13','#6c776c',3);
  return landscape+water+banks+footbridge+upper+boat+shut+foreground
    +bollard(89,425,.82)+bollard(559,377,.65)+line('M102 430q88 80 205 43','#d6cba7',2);
}

function toothedGear(cx,cy,outer,inner) {
  const pts=[];
  for(let i=0;i<14;i++) for(const [fraction,r] of [[0,inner],[.2,outer],[.65,outer],[.85,inner]]) {
    const a=(i+fraction)*Math.PI*2/14;
    pts.push(`${(cx+Math.cos(a)*r).toFixed(1)} ${(cy+Math.sin(a)*r).toFixed(1)}`);
  }
  return path('M'+pts.join('L')+'Z','#a07c52',ink,4)+circle(cx,cy,inner*.65,'#565a51')
    +repeat(5,i=>group(`rotate(${i*72} ${cx} ${cy})`,line(`M${cx} ${cy}v-${inner*.65}`,'#c1a176',6)))+circle(cx,cy,8,'#d7bd8e');
}

function lockDetail() {
  const gate=path('M118 317l347-53 77 32v314l-416 30Z','#ac8460',ink,4)
    +repeat(11,i=>line(`M${136+i*36} ${324-i*3}v${300-i*1.4}`,'#685a48',3))
    +repeat(8,i=>line(`M${140+i*49} ${346-i*4}q-6 39 2 66t-2 52`,'#c7a178',1.8))
    +path('M119 345l417-41v20l-416 50z','#506260',ink,2)
    +path('M127 572l407-41v17l-407 48z','#526361',ink,2);
  const aperture=path('M251 440l151-14v110l-151 16Z','#213e48',ink,4)+path('M254 459l143-15v44l-143 23z','#78beb2')
    +path('M255 486q66-16 145-23 39 37 103 55 62 19 121 29l-16 22q-85-12-172-25l-156-28z','#6aa69e')+
    line('M284 493q110-24 150 9t173 57m-295-55q68-13 103-2t87 29',foam,4);
  const paddle=path('M244 357l162-16 1 100-163 15z','#575e53',ink,4)+path('M255 371l138-15v14l-138 15z','#99a18a')
    +path('M311 160l18-2v210l-18 2z','#87877b',ink,3)
    +repeat(19,i=>path(`M328 ${173+i*9}l10-2v6l-10 2Z`,'#685f53'));
  const housing=path('M258 312l-4-126 32-27 44 12 11 128-15 13-13-7-9-105-18-4-5 111z','url(#metal)',ink,4)
    +toothedGear(357,228,34,27)+line('M357 228l43-39 25 7','#4f5d5a',9)+line('M422 195l23-15',ink,15)+line('M422 192l19-13','#afaa87',3);
  return gate+aperture+paddle+housing+rivets(147,352,3,28,-3)+rivets(418,326,3,27,-3);
}

function lockSection() {
  const masonry=path('M12 358h143v188h398V418h154v183H12Z','#b29573',ink,4)
    +path('M12 574h694v27H12z','#7d766b')
    +repeat(13,i=>line(`M${19+i*53} 575v23m20-56 0 27`,'#937d65',2));
  const upstream=path('M12 312h127v223H12Z','url(#water)');
  const chamber=path('M156 403h395v138H156Z','url(#water)');
  const downstream=path('M570 468h136v72H570Z','url(#water)');
  const wall=(x,y,w,h)=>rect(x,y,w,h,'#725e4d',2)+rect(x+2,y+2,5,h-4,'#ba9a72')+
    repeat(3,i=>rect(x-3,y+16+i*50,w+6,6,'#4d5d5b',1))+line(`M${x+4} ${y+15}l${w-8} 120`,'#cab28e',2);
  const boat=group('translate(195 319) scale(1.03)',narrowboat());
  const sluice=path('M102 499h42q15 0 20 7t26 8l39-1v15h-42q-18 0-29-9t-26-7h-30z','#68b9ad','#327b80',2)
    +line('M113 504q22 0 31 1t19 7q11 8 37 7','#d8ead0',3)
    +path('M200 514l12 5-12 5z',foam);
  const lift=line('M494 467v-82','#f5c76c',5)+path('M484 391l10-17 10 17z','#f5c76c');
  return masonry+upstream+chamber+downstream+wall(137,292,21,252)+wall(550,355,21,187)+sluice+boat+lift
    +ripples(163,414,300,10,'#80bdb0')+line('M19 314h113m27 90h388m28 64h127',foam,3);
}

function staff(x,y,w,h,angle=0) {
  const step=h/10;
  let marks='';
  for (let i=0;i<10;i++) {
    const yy=y+i*step;
    marks+=rect(x+3,yy+1,w-6,step+0.4,i%2?'#eddfab':'#b14f43');
    const print=i%2?ink:'#f1e6c4';
    marks+=rect(x+4,yy+step*.13,w*.62,Math.max(1.6,step*.08),print);
    marks+=rect(x+4,yy+step*.42,w*.35,Math.max(1.3,step*.06),print);
    marks+=rect(x+4,yy+step*.70,w*.35,Math.max(1.3,step*.06),print);
  }
  return group(`rotate(${angle} ${x} ${y})`,rect(x,y,w,h,'#5d584a',2)+marks+circle(x+w*.76,y+5,2.1,ink)+circle(x+w*.76,y+h-5,2.1,ink));
}

function tideWide() {
  const shore=path('M0 353q72-46 121-36 47-13 93 4l63-13 77 18 67-22 91 21 70-13 138 20v35H0Z','#719585');
  const sheds=group('translate(442 289)',repeat(3,i=>rect(i*38,12,36,35,['#c5b394','#ab8f74','#919c86'][i])+path(`M${i*38-3} 13l21-16 23 16z`,'#66746c')+rect(i*38+17,29,8,18,'#536b65')));
  const pier=path('M0 307l236-7 42 20-277 10Z','#c3a880',ink,3)+rect(0,328,258,19,'#806f58')
    +path('M33 346h19l7 192-27 4zM188 340h22l2 213-25 4z','#786a56',ink,2)
    +line('M48 365l141 103m11-103L54 464','#83755d',10)+line('M0 301v-48m73 48v-53m76 50v-53m75 55v-52M0 257l222-10','#647b72',5)
    +staff(211,347,25,195);
  const sea=path('M0 421q72-12 143-4t131 0q66-11 141 0t139 0q86-11 166-3v191q-73 19-132 9t-150 6q-80 10-153-1t-156 3Q62 632 0 621Z','url(#water)')
    +ripples(0,435,646,15,'#c5ddbd');
  const foreground=path('M164 321l75-5 32 19-83 6Z','#d6bf95',ink,2)+path('M183 340l60-6v190l-57 6Z','#776a53',ink,3)
    +line('M194 354q4 65-2 158m43-169-1 165','#a78e6c',3)
    +staff(206,344,25,173)+path('M182 420q19-9 33-3t30 0l1 9q-16 6-33 0t-31 1Z',foam);
  return shore+sheds+pier+sea+foreground+line('M302 425q27-4 51 0t52 0m145 62q42-5 71 0','#def0cf',3);
}

function tideDetail() {
  const post=path('M248 106l158-11 29 18-1 481-161 10-28-16Z','#8b7359',ink,4)
    +path('M405 95l29 18v480l-29-14Z','#685d4e')
    +repeat(7,i=>line(`M${252+i*21} ${124-i}q6 48-2 93t2 133q7 63-1 137`,'#ad8d69',2));
  const gauge=staff(292,124,85,410,-1);
  const water=path('M48 415q58-21 128-4t112-2q33-10 49 1t44 2q45-19 95-6t103 1q43-13 94 2v164q-50 1-91 12t-135-3q-69-16-128 2t-129 4Q117 574 48 598Z','url(#water)')
    +path('M48 415q58-21 128-4t112-2q33-10 49 1t44 2q45-19 95-6t103 1q43-13 94 2l-2 8q-56-12-101 1t-104-1q-44-11-85 2t-57-1q-17-7-33-1-40 15-97 4T48 425Z',foam)
    +ripples(64,433,566,14,'#a0c9ad');
  return post+gauge+water+line('M247 416q28-14 49-9m68 8q20 1 34-9','#e3efcf',3);
}

function tideSection() {
  const pier=rect(56,254,585,21,'#b29977',3)+rect(62,273,576,9,'#766b5e')
    +rect(85,282,22,261,'#8e7d63')+line('M58 246h572','#ddd0aa',4);
  const ocean=path('M37 417q37-24 84-7t96 0q43-17 94-2v153H37Z','url(#water)')+
    line('M37 417q37-24 84-7t96 0q43-17 94-2',foam,4)+ripples(52,434,234,10,'#a1c6b4');
  const inlet=rect(268,484,148,37,'#a88e67',3)+rect(269,492,148,19,'#4f9d97')+
    line('M284 501h63',foam,3)+path('M342 496l10 5-10 5z',foam);
  const well=path('M379 268H526v299H379ZM394 280v273h117V280Z','#927d61',ink,3,'fill-rule="evenodd"')
    +rect(394,410,117,143,'url(#water)')+line('M395 410h115',foam,3)
    +path('M383 488h15v28h-15z','#4f9d97');
  const cap=path('M358 246h190l-16-20H374Z','#61716a',ink,3)+rect(376,246,155,17,'#b79d75');
  const pulley=rect(437,180,61,52,'#806c56',4)+circle(464,196,30,'#6e6b58')+
    circle(464,196,23,'#c3a476')+circle(464,196,8,ink);
  const cord=line('M435 397V196a29 29 0 0 1 58 0v113','#403e37',3);
  const weight=rect(484,308,18,53,'url(#metal)',3)+oval(493,308,9,3,'#9a8c6f');
  const float=oval(435,407,33,13,'#d58a51',ink,3)+path('M404 407q31 17 62 0-2 18-31 20t-31-20Z','#c56e47',ink,2)+line('M409 404q20-9 41-4',bone,3);
  return ocean+pier+inlet+well+cap+pulley+cord+weight+float+line('M64 566h497','#8b8b72',6);
}

const recipes = [
  {
    family:'beacon',
    subject: /\b(lighthouse|fresnel|lighthouse lantern)\b/i,
    mechanism: /\b(beam|light|lantern|focus\w*|refract\w*|prisms?|lens|lenses|shine\w*|illuminat\w*|rays?|optics?|project\w*)\b/i,
    evidence: /lighthouse|headland|sea|lantern|lamp|beam|light|bull.?s.?eye|concentric|rings?|flame|glass|glaz|rays?|lens|focus|steps?|ridge|prism|refract|brass|shore|rock|cliff|tower|parallel|optical/i,
    excluded: /foghorn|diffract|siren|theat(?:er|re)|automotive|headlamp|traffic|keeper|keyhole|eclipse|camera|clockwork|rotation|rotating|wind.?up|motor|gearbox/i,
    palette: ['#152a43','#425d6c','#253d4e'],
    shots: [
      ['The beam over the headland','wide',beaconWide],
      ['Inside the lantern room','detail',beaconDetail],
      ['How the lens straightens the light','cross-section',beaconSection],
    ],
  },
  {
    family:'lock',
    subject: /\b((?:sea|canal|navigation|boat|tidal|waterway)\s*locks?|lock\s+(?:chamber|gates?|paddles?))\b/i,
    mechanism: /\b(ris\w*|rais\w*|lift\w*|water|boat|paddle|sluice|fill\w*|level\w*|admit\w*|gain\w*)\b/i,
    evidence: /boat|vessel|lock|chamber|gate|paddle|opening|rack|gear|sluice|water|rise|rising|level|harbou?r|canal|hull|pinion|windlass|upstream|downstream|pound|culvert|inlet|inflow|admit/i,
    excluded: /(?:lower(?:s|ing)|sink(?:s|ing)?|drain(?:s|ing)?) (?:the |a )?(?:boat|vessel|chamber|water)|lower (?:the|a) (?:boat|chamber|water)|boat (?:falls|descends|sinks)|dry dock|sinking|descending|descending boat|boat lift wheel|rotating wheel|emptying|opens? (?:both|the downstream) gates?/i,
    palette: ['#b1c4b3','#dae2c8','#72959a'],
    shots: [
      ['The boat held between two gates','wide',lockWide],
      ['Opening the paddle','detail',lockDetail],
      ['Water lifts the boat in its chamber','cross-section',lockSection],
    ],
  },
  {
    family:'tide',
    subject: /\b((?:tide|tidal|harbou?r)\s*(?:gauge|staff)|tide\s*pole|stilling\s+well)\b/i,
    mechanism: /\b(tide|tidal|sea|water|float\w*|level\w*|measur\w*|record\w*|rise\w*|ris\w*|read\w*|chang\w*|height|fall\w*)\b/i,
    evidence: /harbou?r|pier|water|tidal|tide|level|wave|staff|mark|height|scale|float|counterweight|pulley|stilling|chamber|inlet|tube|calibrat|graduat|rod|pole|well|gauge|ocean|sea|port/i,
    excluded: /satellite|radar|laser|acoustic|ultrasound|pressure transducer|digital display|chart recorder|(?:recording|paper) drum|computer/i,
    palette: ['#b5c2aa','#d9d9be','#608995'],
    shots: [
      ['The harbour tide staff','wide',tideWide],
      ['Reading the waterline','detail',tideDetail],
      ['A float inside the stilling well','cross-section',tideSection],
    ],
  },
];

function asText(value) {
  if (Array.isArray(value)) return value.filter(v=>typeof v==='string').join(' ');
  return typeof value==='string' ? value : '';
}

function chooseRecipe(brief) {
  const subject = [brief.query,brief.subject,brief.title,brief.asset].map(asText).filter(Boolean).join(' ');
  const action = asText(brief.action);
  const required = Array.isArray(brief.mustShow) ? brief.mustShow : [];
  const detail = [action,brief.description,brief.purpose,required].map(asText).join(' ');
  const phrase=s=>s.replace(/[-_/]/g,' ');
  const subjectMatches=recipes.filter(r=>r.subject.test(phrase(subject)));
  const combined=phrase(subject+' '+detail);
  const candidates=subjectMatches.length ? subjectMatches : recipes.filter(r=>
    r.subject.test(phrase(detail)) ||
    (r.family==='lock' && /\blocks?\b/i.test(combined) && /boat|barge|canal/i.test(combined))
  );
  if(candidates.length!==1) return;
  const recipe=candidates[0];
  // A request for a different mechanism on the same structure needs its own artist.
  if(action && !recipe.mechanism.test(phrase(action)))return;
  if(recipe.excluded.test(combined) || required.some(item=>!recipe.evidence.test(asText(item))))return;
  return recipe;
}

function selectShots(brief, recipe, directions) {
  if (!directions.length) return recipe.shots;
  if (directions.length !== 3) throw artistRequired(brief);
  const requestedViews = directions.map(direction => {
    const text = asText(direction).toLowerCase();
    if (/aerial|bird.s.eye|top.down|overhead|first.person|underwater|drone|reverse angle|worm.s.eye/.test(text) ||
        recipe.excluded.test(text)) return;
    if (/cutaway|cut[ -]through|cross[ -]section|section|ray diagram|still(?:ing)? well interior/.test(text)) return 'cross-section';
    if (/detail|close|macro|magnif|inside the lantern|contact point|zoom/.test(text)) return 'detail';
    if (/wide|establish|surroundings|landscape|headland|in context|long shot/.test(text)) return 'wide';
  });
  if (requestedViews.some(view => !view) || new Set(requestedViews).size !== 3) throw artistRequired(brief);
  return requestedViews.map(view => recipe.shots.find(shot => shot[1] === view));
}

function artistRequired(brief) {
  const target=[brief.query,brief.subject,brief.action].map(asText).filter(Boolean).join(' · ');
  const err=new Error('Original artist required for '+(target||'this brief')+'. Supply three subject-specific designs.');
  err.code='ARTIST_REQUIRED';
  return err;
}

async function prepareDesign(design, directory) {
  if(!design || typeof design !== 'object') throw new TypeError('Each design must be an object');
  if(typeof design.label!=='string' || !design.label.trim() || typeof design.view!=='string' || !design.view.trim()){
    throw new TypeError('Each design needs a label and an editorial view');
  }
  const contents=['svg','file','bytes'].filter(key=>design[key]!=null);
  if(contents.length!==1)throw new TypeError('Each design must supply one of svg, file or bytes');
  let bytes,ext;
  if(contents[0]==='file'){
    if(!directory || typeof design.file!=='string' || !design.file.trim() || isAbsolute(design.file)) {
      throw new TypeError('A design file must be a relative path beside its JSON document');
    }
    const root=await realpath(directory);
    const declared=resolve(root,design.file);
    const local=relative(root,declared);
    if(!local || local==='..' || local.startsWith('..'+sep))throw new TypeError('A design file must be inside its design directory');
    const location=await realpath(declared);
    const actual=relative(root,location);
    if(actual==='..' || actual.startsWith('..'+sep))throw new TypeError('A design file must be inside its design directory');
    bytes=await readFile(location);
    ext=extname(declared).slice(1).toLowerCase();
  }else if(contents[0]==='svg'){
    if(typeof design.svg!=='string')throw new TypeError('svg must contain an original SVG document');
    bytes=Buffer.from(design.svg,'utf8');ext='svg';
  }else{
    if(!(design.bytes instanceof Uint8Array))throw new TypeError('bytes must be a Buffer or Uint8Array');
    bytes=Buffer.from(design.bytes);ext=design.ext;
  }
  if(!['svg','png','webp'].includes(ext)||!bytes.length)throw new TypeError('Design must contain SVG, PNG or WebP artwork');
  if(design.ext && ext!==design.ext)throw new TypeError('Declared design format does not match its file');
  for(const field of ['source','license','source_url','credit','license_url']){
    if(design[field]!=null && (typeof design[field]!=='string' || !design[field].trim()))throw new TypeError('Invalid artwork '+field);
  }
  for(const field of ['source_url','license_url']){
    if(design[field] && !/^https?:\/\//i.test(design[field]))throw new TypeError('Invalid artwork '+field);
  }
  if((design.source || design.source_url) && !design.license)throw new TypeError('Specify the licence for the credited source');
  const row={label:design.label.trim(),view:design.view.trim(),bytes,ext,
    source:design.source?.trim()||'What10Things original production artwork',license:design.license?.trim()||projectLicense};
  for(const field of ['source_url','license_url','credit']){
    if(design[field])row[field]=design[field];
  }
  return row;
}

/**
 * designsPath is a JSON array or {"designs":[...]} with three original works.
 * A row supplies label, view and either literal svg or a relative artwork file.
 * An async artist({brief,directions}) can also return {bytes,ext} per design.
 * Callers proof the returned images before making an editorial selection.
 */
export async function generateArtwork(brief, directions = [], options = {}) {
  if(!brief || typeof brief!=='object')throw new TypeError('A structured artwork brief is required');
  const supplied=['designsPath','designs','artist'].filter(key=>options[key]!=null);
  if(supplied.length>1)throw new TypeError('Choose one artwork source for this request');
  let document, directory;
  if(options.designsPath!=null){
    const file=resolve(options.designsPath);
    directory=dirname(file);
    document=JSON.parse(await readFile(file,'utf8'));
  }else if(options.designs!=null){
    document=options.designs;
  }else if(options.artist!=null){
    if(typeof options.artist!=='function')throw new TypeError('artist must be an async function');
    document=await options.artist({brief,directions});
  }else{
    const recipe=chooseRecipe(brief);
    if(!recipe)throw artistRequired(brief);
    const kind=brief.kind==='scene'?'scene':'cutout';
    document=selectShots(brief,recipe,directions).map(([label,view,paint])=>({
      label,view,svg:svg(paint(),kind,recipe.palette,view,recipe.family),source:studio,license:projectLicense,
    }));
  }
  const drafts=Array.isArray(document)?document:document?.designs;
  if(!Array.isArray(drafts)||drafts.length!==3)throw new TypeError('The artist must supply three editorial alternatives');
  const images=await Promise.all(drafts.map(design=>prepareDesign(design,directory)));
  if(new Set(images.map(image=>image.view.toLowerCase())).size<2)throw new TypeError('Supply distinct editorial views');
  return images;
}
