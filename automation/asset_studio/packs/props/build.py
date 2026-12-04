"""Original editorial cut-paper props. All artwork is authored as SVG geometry."""
from html import escape
from math import cos, sin, pi, sqrt, atan2
from itertools import combinations

INK = "#173b3b"
DEEP = "#123438"
MOSS = "#32786e"
TEAL = "#52a397"
PALE = "#b9d8c0"
CREAM = "#f6e8ca"
BONE = "#e1cc9d"
GOLD = "#e4ad50"
BRASS = "#bd803b"
RED = "#bd5943"
RUST = "#844936"
SLATE = "#52727a"
BLUE = "#77adba"
WHITE = "#fff5dc"
DARK = "#283a41"
METAL = "#99aaa3"

def n(x):
    return format(x, ".3f").rstrip("0").rstrip(".") if isinstance(x, float) else str(x)

def paint(fill, width, edge):
    return f'fill="{fill}" stroke="{edge if width else "none"}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"'

def p(d, fill=CREAM, w=4, edge=INK):
    return f'<path d="{d}" {paint(fill,w,edge)}/>'

def l(d, c=INK, w=3):
    return p(d,"none",w,c)

def r(x,y,w,h,fill,rad=0,sw=0,edge=INK):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(rad)}" {paint(fill,sw,edge)}/>'

def e(x,y,rx,ry,fill,sw=0,edge=INK):
    return f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(rx)}" ry="{n(ry)}" {paint(fill,sw,edge)}/>'

def dot(x,y,rad,fill,sw=0,edge=INK):
    return e(x,y,rad,rad,fill,sw,edge)

def group(bits,transform=""):
    return f'<g transform="{transform}">{"".join(bits)}</g>' if transform else "".join(bits)

def rot(bits,angle,cx=256,cy=256):
    return group(bits,f"rotate({angle} {cx} {cy})")

def label(t,x,y,size,color=INK,anchor="middle",bold=True):
    return (f'<text x="{n(x)}" y="{n(y)}" font-family="DejaVu Sans,Arial,sans-serif" text-anchor="{anchor}" '
            f'font-size="{size}" font-weight="{700 if bold else 500}" fill="{color}">{escape(str(t))}</text>')

def radial(cx,cy,r0,r1,count,first=0,last=360,major=5,color=INK,w=2,extra=4):
    marks=[]
    for i in range(count+(last-first<360)):
        a=(first+(last-first)*i/count)*pi/180
        inside=r0-(extra if i%major==0 else 0)
        marks.append(l(f'M{n(cx+inside*sin(a))} {n(cy-inside*cos(a))}L{n(cx+r1*sin(a))} {n(cy-r1*cos(a))}',color,w+(.7 if i%major==0 else 0)))
    return ''.join(marks)

def midline(points):
    return 'M'+' L'.join(' '.join(n(v) for v in xy) for xy in points)

def poly(points,c,w=3,edge=INK):
    return p(midline(points)+'Z',c,w,edge)

def screw(x,y,size=5):
    return dot(x,y,size,METAL,1.5)+l(f'M{x-size*.47} {y+size*.27}l{size*.94} {-size*.54}',INK,1.3)

def knurl(x,y,w,h,step=7):
    return ''.join(l(f'M{a} {y+2}v{h-4}',INK,1.7) for a in range(x+3,x+w-2,step))

DEFS='''<defs>
  <linearGradient id="metal" x2=".8" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#f5e9cc"/><stop offset=".25" stop-color="#b5c7b9"/><stop offset=".6" stop-color="#75959a"/><stop offset="1" stop-color="#496b70"/></linearGradient>
  <linearGradient id="teal" x2=".8" y2="1"><stop stop-color="#74b4a5"/><stop offset=".48" stop-color="#448f84"/><stop offset="1" stop-color="#26645e"/></linearGradient>
  <linearGradient id="ivory" x2=".8" y2="1"><stop stop-color="#fff3d7"/><stop offset=".6" stop-color="#f2dfbc"/><stop offset="1" stop-color="#d8be8d"/></linearGradient>
  <linearGradient id="gold" x2=".9" y2="1"><stop stop-color="#f4cf78"/><stop offset=".56" stop-color="#e5a952"/><stop offset="1" stop-color="#b8793b"/></linearGradient>
  <linearGradient id="terra" x2=".8" y2="1"><stop stop-color="#e58b62"/><stop offset=".52" stop-color="#c26d4f"/><stop offset="1" stop-color="#854839"/></linearGradient>
  <radialGradient id="glass" cx=".32" cy=".24" r=".86"><stop stop-color="#94c5bb"/><stop offset=".24" stop-color="#518888"/><stop offset=".49" stop-color="#2d5b65"/><stop offset=".8" stop-color="#153b44"/><stop offset="1" stop-color="#102c34"/></radialGradient>
  <radialGradient id="lemon" cx=".33" cy=".24" r=".86"><stop stop-color="#dbe884"/><stop offset=".5" stop-color="#bbc962"/><stop offset="1" stop-color="#8a9a52"/></radialGradient>
  <radialGradient id="orange" cx=".3" cy=".25" r=".85"><stop stop-color="#f5b568"/><stop offset=".58" stop-color="#dc884d"/><stop offset="1" stop-color="#b65f3d"/></radialGradient>
  <filter id="paper-edge" x="-10%" y="-10%" width="125%" height="125%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="1.25" result="blur"/><feOffset in="blur" dx="1.8" dy="3.6" result="offset"/>
    <feFlood flood-color="#183a37" flood-opacity=".32" result="shade"/><feComposite in="shade" in2="offset" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <pattern id="fibres" width="24" height="19" patternUnits="userSpaceOnUse" patternTransform="rotate(-12)">
    <path d="M2 4h3.5m9 1h4m-11 8h3m9 4h2" stroke="#fff1d2" opacity=".36" stroke-width="1.2" stroke-linecap="round"/>
    <path d="M6 2h2m7 9h3m-17 6h4" stroke="#143b3d" opacity=".22" stroke-width="1" stroke-linecap="round"/>
  </pattern>
  <pattern id="pebble" width="10" height="9" patternUnits="userSpaceOnUse"><circle cx="2" cy="3" r="1.15" fill="#673c2c" opacity=".52"/><circle cx="7" cy="7" r="1.2" fill="#f9cf86" opacity=".6"/></pattern>
</defs>'''
G='url(#gold)'; M='url(#metal)'; T='url(#teal)'; I='url(#ivory)'; V='url(#glass)'; TERR='url(#terra)'; F='url(#fibres)'

def wood_ruler():
    body=r(31,199,450,115,G,6,5)
    body+=r(36,204,440,105,F,3)+l('M38 304h435',BRASS,4)
    for i in range(101):
        x=55+i*4
        body+=l(f'M{x} 201v{30 if i%10==0 else 21 if i%5==0 else 12}',INK,2 if i%5==0 else 1)
        if i%10==0: body+=label(i//10,x,251,14)
    body+=label("cm",57,283,12)+l('M86 277q65 -8 151 -2t134 -4m-232 19q63 -7 121 -3',BRASS,1.2)
    body+=dot(457,283,8,CREAM,3)+dot(458,284,4,INK)
    return rot([body],-15)

def tape():
    b=r(186,272,269,62,G,3,5)+r(192,276,255,48,F)
    for j in range(52):
        x=446-j*5
        b+=l(f'M{x} 274v{20 if j%10==0 else 13 if j%5==0 else 8}',INK,1.6)
        if j%10==0: b+=label(j//10,x-4,311,13)
    b+=p('M446 269h14v71h-30v-9h16Z',M,4)+screw(451,317,3)
    outline='M43 311v-83q0-86 86-102 74-12 108 48 12 22 12 65v85q0 28-31 30H87q-44-3-44-43Z'
    b+=p(outline,T,6)+p(outline,F,0)+p('M57 241q0-77 58-94l4 11q-50 13-51 86Z',PALE,0)
    b+=r(91,123,65,20,INK,7,3)+knurl(96,125,55,17,8)+p('M45 305q17 19 44 22h130l27-19v26q0 22-31 23H88q-40-1-43-31Z',INK,3)
    b+=dot(146,239,63,CREAM,5)+dot(146,239,50,MOSS,2)+dot(146,239,39,GOLD,2)+dot(146,239,20,T,3)+screw(146,239,7)
    return rot([b],-7)

def calliper():
    b=r(44,240,438,34,M,3,4)+p('M49 240v-99h13l21 55v45M56 273v76l25-28 8-48',M,4)
    for i in range(67):
        x=107+i*5
        b+=l(f'M{x} 242v{13 if i%5==0 else 6}',INK,1.4)
    b+=p('M159 233v-98h-12l-21 61v38m34 47v68l-27-26-7-42',M,4)
    b+=r(100,221,128,68,T,7,4)+r(109,227,103,30,CREAM,4,3)+label("16.24",159,249,22)
    b+=dot(121,273,5,RED,2)+dot(140,273,5,PALE,2)+e(196,293,16,8,M,3)+knurl(183,287,26,11,4)
    return rot([b],-14)

def protractor():
    b=p('M38 344a218 218 0 0 1 436 0Z M106 324a151 151 0 0 1 300 0Z','#b6d7c4',5)
    # The inner semicircle is a genuine cut-out using even-odd winding.
    b=b.replace('<path ','<path fill-rule="evenodd" ',1)
    b+=radial(256,344,189,209,36,-90,90,6,INK,2,9)
    for deg in [0,30,60,90,120,150,180]:
        a=(deg-90)*pi/180
        b+=label(deg,256+175*sin(a),345-175*cos(a),13)
    b+=l('M42 342h428 M256 335v15 M245 344h22',MOSS,2)
    return rot([b],-7)

def set_square():
    # Legs in a 1:sqrt(3) ratio yield the conventional 30/60/90 drawing tool.
    b=p('M65 379V159l381.05 220Z M104 341h205.5L104 222.35Z',G,5).replace('<path ','<path fill-rule="evenodd" ',1)
    b+=l('M72 370h355',CREAM,2)+l('M76 334h18v20',BRASS,2)
    for i in range(35):
        x=76+i*10;b+=l(f'M{x} 378v{-15 if i%5==0 else -7}',INK,1.6)
    return rot([b],-6)

def level():
    b=r(32,209,448,94,G,12,5)+r(45,219,422,72,F,6)+r(30,207,31,99,INK,7,3)+r(450,207,31,99,INK,7,3)
    b+=r(184,222,139,65,INK,23,2)+r(193,233,121,42,'#d5df85',18,3)+l('M199 245q54-17 109-2',CREAM,3)
    b+=e(254,247,19,8,CREAM,2)+l('M233 234v39m40-39v39',INK,2)
    for x,angle in [(119,-40),(384,90)]:
        b+=dot(x,255,32,M,3)+rot([r(x-23,246,46,17,'#c9d884',8,2),e(x,253,7,4,CREAM)],angle,x,255)
    return rot([b],-8)

def gauge():
    b=r(242,319,28,87,M,3,4)+r(229,403,54,22,BRASS,4,4)
    b+=dot(256,220,139,INK,4)+dot(256,218,128,M,3)+dot(256,218,110,I,4)
    b+=radial(256,218,84,104,40,-120,120,5,INK,2,9)
    for i in range(9):
        a=(-120+i*30)*pi/180
        b+=label(i,256+72*sin(a),224-72*cos(a),14)
    b+=label('bar',256,263,17)+p('M245 226l78-80-62 89Z',RED,2)+dot(256,218,11,BRASS,3)
    return b

def thermometer():
    b=r(207,50,93,403,I,37,5)+r(216,59,75,383,F,26)+r(234,82,19,287,WHITE,10,3)
    b+=r(240,181,7,179,RED,3)+dot(244,378,25,RED,3)+l('M229 376q0-11 9-15',WHITE,3)
    for i in range(31):
        y=96+i*8;b+=l(f'M258 {y}h{15 if i%5==0 else 7}',INK,1.6)
        if i%5==0:b+=label(40-i,278,y+4,9,'#375754',anchor='start')
    b+=label('°C',267,412,13)
    return rot([b],12)

def jug():
    b=p('M322 170q94-27 107 49 9 71-87 106l-3-26q66-31 61-74-3-43-76-25Z',M,5)
    b+=p('M95 139l52 9h197l-15 248q-80 27-178 0l-29-216Z','#c9e3d3',5)
    b+=p('M147 261q39-13 87-1t100-3l-9 132q-84 26-170 1Z','#70b2a2',2,MOSS)+l('M139 174l19 148',WHITE,5)
    for i in range(9):
        y=184+i*21; b+=l(f'M254 {y}h{46 if i%2==0 else 25}',INK,2.4)
        if i%2==0:b+=label(500-i*50,246,y+4,13,INK,'end')
    b+=label('ml',294,174,13)+l('M151 402q84 28 176-1',INK,5)
    return b

def hourglass():
    b=p('M160 111h192q1 82-72 128-25 16-1 31 72 46 73 129H160q-1-82 73-129 23-15-1-31-72-49-72-128Z','#bedacd',4)
    b+=p('M175 153q46 15 84 4t78 0q-13 43-64 77-15 9-17 24-3-17-18-26-45-28-63-79Z',G,2,BRASS)
    b+=l('M256 260v70',BRASS,2)+p('M170 390q25-5 60-32 22-17 28-24 25 28 82 56Z',G,2,BRASS)
    b+=l('M183 119q2 42 23 70m103 105q15 15 20 34',WHITE,4)
    for x in [137,375]:
        b+=r(x-7,105,14,300,BRASS,4,3)+l(f'M{x-2} 116v274',GOLD,2)
    for y in [76,401]:b+=r(112,y,288,33,T,9,5)+l(f'M124 {y+8}h264',PALE,3)
    return rot([b],4)

def clock_face(cx,cy,size):
    b=dot(cx,cy,size,I,4)+radial(cx,cy,size*.86,size*.96,60,major=5,extra=size*.07)
    for j in (12,3,6,9):
        a=j*pi/6;b+=label(j,cx+size*.68*sin(a),cy-size*.68*cos(a)+5,round(size*.16))
    b+=l(f'M{cx-size*.33} {cy-size*.31}L{cx} {cy}l{size*.43} {-size*.55}',INK,6)+dot(cx,cy,5,BRASS,2)
    return b

def wristwatch():
    b=p('M200 60q56-9 112 0l-9 125h-95Zm9 272h94l9 120q-56 9-112 0Z',TERR,5)
    for x in [215,294]:
        b+=l(f'M{x} 68l3 91m-1 194-3 88',CREAM,2)
    for y in range(371,434,15):b+=e(255,y,4,3,INK)
    b+=r(345,239,28,36,M,5,4)+knurl(349,245,20,26,4)
    b+=r(181,142,151,65,M,15,4)+r(181,301,151,65,M,15,4)+dot(256,255,113,M,5)+dot(256,255,102,INK,2)
    b+=clock_face(256,255,91)+l('M219 295l83-87',RED,1.8)+dot(256,255,4,RED)
    return rot([b],-13)

def stopwatch():
    b=r(231,58,50,43,M,5,4)+knurl(236,62,40,31,6)+r(243,97,26,32,BRASS,3,3)
    b+=rot([r(244,81,26,53,M,6,4),r(237,77,40,20,T,4,3)],39,256,252)
    b+=dot(256,269,159,M,6)+dot(256,269,145,INK,2)+dot(256,269,133,I,3)+radial(256,269,108,125,60,extra=8)
    for j in range(0,60,5):
        a=j*pi/30;b+=label(j,256+94*sin(a),275-94*cos(a),17)
    b+=dot(256,319,29,BONE,2)+radial(256,319,21,25,15,extra=2,w=1)+l('M256 319l12 10',INK,2)
    b+=p('M251 273l86-79-77 84Z',RED,2)+dot(256,269,8,BRASS,2)+l('M121 230q14-56 63-86',WHITE,3)
    return rot([b],-5)

def kitchen_timer():
    b=p('M114 377q-17-146 58-200 77-57 158-6 72 46 75 192l-12 34H128Z',T,5)+p('M128 383q137 27 261-2l-3 15q-130 29-253 1Z',INK,2)
    b+=p('M190 169q29-55 119-38l12 22q-87-16-119 24Z',TERR,4)
    b+=e(255,284,101,95,M,4)+e(255,284,89,82,I,3)+radial(255,284,63,77,30,-150,150,5,INK,2,5)
    for i in range(7):
        a=(-150+i*50)*pi/180;b+=label(i*10,255+51*sin(a),289-51*cos(a),13)
    b+=rot([r(243,231,25,87,TERR,10,3),l('M250 241v53',CREAM,2)],46,255,284)
    return b

def compass():
    b=dot(256,82,31,G,5)+dot(256,82,18,CREAM,3)+r(241,101,31,34,BRASS,5,3)
    b+=dot(256,272,159,G,6)+dot(256,272,144,INK,3)+dot(256,272,132,I,4)+radial(256,272,112,124,72,extra=4)
    for a,name in enumerate(['N','E','S','W']):
        angle=a*pi/2;b+=label(name,256+91*sin(angle),279-91*cos(angle),23,RED if a==0 else INK)
    for i in range(8):
        a=i*pi/4;b+=poly([(256,272),(256+62*sin(a),272-62*cos(a)),(256+14*sin(a+.56),272-14*cos(a+.56))],PALE,1,MOSS)
    b+=rot([p('M256 179l15 93-15 94-16-94Z',INK,3),p('M256 179l15 93-15-6-16 6Z',RED,2),l('M256 191v68',CREAM,2)],25,256,272)+dot(256,272,9,G,2)
    return b

def phone(back=False):
    b=r(151,49,214,412,INK,30,5)+r(155,53,204,402,M if back else SLATE,28,3)
    b+=r(151,113,5,29,INK,2)+r(151,153,5,42,INK,2)+r(359,159,5,58,INK,2)
    if back:
        b+=r(161,59,192,389,T,24,3)+r(166,64,182,378,F,21)
        b+=r(174,73,91,114,MOSS,18,4)
        for x,y in [(200,100),(239,131),(200,159)]:
            b+=dot(x,y,17,M,2)+dot(x,y,12,V,2)+dot(x-3,y-4,3,BLUE)
        b+=dot(240,95,7,CREAM,2)+dot(240,161,3,INK)+l('M334 238v163q0 26-23 29',PALE,2)
    else:
        b+=r(163,61,184,386,DEEP,23,2)
        b+=p('M165 304q44 10 91-58t89-53v196q-96-39-180 1Z',MOSS,0)+p('M165 366q59-85 95-72t85-38v135H165Z',TEAL,0)+l('M174 343q42-28 73-65t91-51',PALE,2)
        b+=r(218,68,75,14,INK,7)+dot(277,75,3,SLATE)+label('09:41',255,159,42,CREAM)
        b+=r(176,391,157,34,'#315558',13)
        for j,col in enumerate([PALE,GOLD,BLUE,RED]):
            xx=190+j*38;b+=r(xx,398,19,19,col,5)
        b+=r(227,435,57,4,CREAM,2)
    return rot([b],8 if back else -7)

def telephone():
    b=p('M122 213h267l49 156-10 34q-170 21-345 0l-10-27Z',T,6)+p('M82 373q178 19 350-1l-8 27q-167 19-336 0Z',DEEP,3)
    b+=e(255,291,76,70,INK,3)+e(255,288,65,59,M,3)
    for i in range(10):
        a=(-130+i*28)*pi/180;x=255+47*sin(a);y=288-43*cos(a)
        b+=e(x,y,10,9,INK,2)+label((i+1)%10,x,y+3,8,CREAM)
    b+=e(255,288,25,22,I,3)+l('M241 286h28m-25 5h21',SLATE,1.5)
    body='M80 205q-16-21 9-53 41-47 164-49 115-2 169 45 25 23 19 44l-22 28-69-9-15-32q-83-27-162 2l-13 32-62 11Z'
    b+=p(body,DEEP,6)+p('M99 154q139-86 297-14 16 8 23 18-175-70-317 10Z',TEAL,0)
    b+=l('M88 191l64 14m195-14 79 12',SLATE,3)
    for i in range(10):
        x=364+i*8;y=375-4*sin(i*.6);b+=l(f'M{n(x)} {n(y)}q-3 11 3 15t6-11',INK,3)
    return b

def radio():
    b=l('M131 169L358 48',INK,7)+l('M132 166L358 47',METAL,3)+dot(360,46,5,CREAM,2)
    b+=p('M155 179v-37q0-23 25-24h125q26 0 26 26v34h-17v-31q0-13-13-13H183q-11 0-11 12v32Z',DARK,4)
    b+=r(64,170,387,231,TERR,21,6)+r(73,180,370,210,F,16)+r(77,185,359,62,I,9,3)
    b+=r(91,201,267,26,DEEP,4,2)
    for i in range(35):
        x=100+i*7;b+=l(f'M{x} 206v{13 if i%5==0 else 6}',PALE,1.5)
    b+=l('M225 199v30',RED,3)+label('FM',395,224,17)
    b+=r(84,262,244,113,DEEP,9,3)
    for row in range(9):
        for col in range(19):
            b+=dot(99+col*12+(row%2)*3,274+row*11,2.0,SLATE)
    for y in [280,349]:
        b+=dot(383,y,27,INK,4)+dot(383,y,21,G,2)+l(f'M383 {y}l10-12',INK,3)
    return rot([b],-3)

def battery(kind):
    if kind=='aa':
        b=r(201,93,110,319,G,11,5)+r(228,72,56,26,M,3,4)+r(202,105,108,39,M,5,3)
        b+=r(206,163,100,183,T,5,2)+r(211,166,90,177,F,4)+r(201,385,110,26,DEEP,4,3)
        b+=label('+',256,208,45,CREAM)+label('AA',256,287,34,CREAM)+label('1.5 V',256,321,15,CREAM)+l('M242 369h28',INK,3)
        return rot([b],21)
    if kind=='9v':
        b=r(155,129,201,283,G,17,5)+r(163,147,185,247,F,12)+r(155,121,201,43,INK,10,4)
        b+=poly([(184,122),(175,112),(182,93),(208,88),(225,100),(224,119)],M,3)+e(201,107,15,8,DEEP,2)
        b+=r(272,102,43,23,M,6,3)+e(293,103,20,9,CREAM,3)+e(293,103,10,4,INK)
        b+=r(160,222,191,127,T,0,2)+label('9V',257,296,57,CREAM)+label('ALKALINE',256,328,15,CREAM)+label('−',209,198,21)+label('+',302,198,21)
        return rot([b],-12)
    b=p('M90 256q0-70 168-87 167 0 169 67v53q-19 65-177 70-151-4-160-53Z',M,5)
    b+=e(258,245,168,87,I,5)+e(258,245,149,71,M,2)+e(258,245,129,58,CREAM,1)
    for i in range(27):
        x=105+i*12;y=281+57*max(0,1-((x-257)/163)**2)**.5
        b+=l(f'M{x} {n(y-10)}l2 10',SLATE,1.5)
    b+=label('+',254,251,48)+label('3 V',254,281,15)
    return rot([b],-14)

def camera():
    b=p('M68 179q0-21 24-21h83l22-36h101l30 38h81q24 0 24 22v177q0 21-26 21H92q-24 0-24-25Z',M,5)
    b+=r(71,202,359,154,DEEP,6,4)+r(79,211,74,136,T,9,2)+r(84,218,64,124,F,7)+r(104,146,41,15,DARK,5,3)
    b+=r(217,133,62,23,INK,5,3)+r(225,139,45,10,BLUE,3)+r(364,170,39,19,I,4,2)+r(370,175,26,7,BONE,2)
    b+=dot(263,272,93,INK,4)+dot(263,272,83,M,3)+dot(263,272,73,INK,3)+dot(263,272,57,V,3)+dot(263,272,38,'none',2,SLATE)+dot(265,272,23,DEEP,2)+e(244,250,12,6,BLUE,1)+dot(278,278,5,PALE)
    b+=l('M163 195h35',CREAM,3)+screw(412,361,3)
    return rot([b],-7)

def lens():
    b=p('M133 142q130-86 243-1l-14 219q-100 72-215-8Z',DARK,6)+e(255,146,119,65,M,4)
    for y in [187,204,239,267,309,329]:
        b+=l(f'M140 {y}q108 75 230 3',SLATE,4)
    for i in range(21):
        x=151+i*10;y=211+36*(1-((x-251)/110)**2)
        b+=l(f'M{x} {n(y)}l1 20',METAL,2)
    b+=e(254,144,104,51,INK,4)+e(254,144,85,39,V,4)+e(254,144,51,24,DEEP,3)+e(228,134,23,6,BLUE)+dot(318,315,5,RED)
    b+=label('50 mm',237,335,17,CREAM)
    return rot([b],16)

def magnify():
    b=rot([r(241,313,34,65,M,7,4),r(230,355,58,125,TERR,18,5),r(237,362,44,110,F,12),l('M244 370v75',CREAM,2)],-36,232,203)
    b+=dot(229,201,127,G,6)+dot(229,201,113,M,3)+dot(229,201,104,'#a7d0bf',4)
    b+=p('M149 202q-3-61 63-82-41 25-51 81Z',WHITE,0)+l('M269 279q24-9 37-34',MOSS,3)
    return b

def binoculars():
    b=p('M196 179q61 34 120-1l8 67q-64-23-137-3Z',M,4)+r(228,204,56,40,T,5,3)+knurl(233,210,45,29,6)
    for x,ang in [(163,10),(349,-10)]:
        b+=rot([r(x-39,111,78,57,DEEP,10,4),p(f'M{x-39} 146h78l20 96 20 80-5 43q-65 51-146 0l-4-42 26-88Z',T,5),
                e(x,336,71,51,INK,4),e(x,335,60,42,M,3),e(x,335,50,34,V,3),
                e(x-15,325,14,6,BLUE),l(f'M{x-23} 158l-18 100',PALE,2)],ang,x,214)
    return b

def prism():
    b=p('M81 344l103-218 107-52 133 245-111 85Z','#a7cdbf',5)
    b+=p('M81 344l103-218 129 278Z','#c3ddcf',4)+p('M184 126l107-52 133 245-111 85Z','#80b6b1',4)
    b+=p('M122 327l63-150 74 178Z','#d7e8d5',2,PALE)+l('M199 129l83-38m28 287 94-56',WHITE,4)
    b+=l('M46 257l93-4 81 6',CREAM,6)+l('M220 259l118-15 118-24','#c25b48',4)+l('M220 259l119-8 120-9',GOLD,4)+l('M220 259l119 1 117 7',TEAL,4)
    return b

def soccer():
    # Truncate an icosahedron to obtain the actual twelve pentagons and twenty
    # hexagons. Normalising edge subdivisions curves seams around the ball.
    phi=(1+sqrt(5))/2
    pts=[v for a in (-1,1) for b in (-phi,phi) for v in [(0,a,b),(a,b,0),(b,0,a)]]
    def unit(v):
        m=sqrt(sum(x*x for x in v));return tuple(x/m for x in v)
    def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    def dot3(a,b): return sum(x*y for x,y in zip(a,b))
    def neighbour(i,j):return abs(sum((a-b)**2 for a,b in zip(pts[i],pts[j]))-4)<.00001
    def cut(i,j):return unit(tuple(2*a+b for a,b in zip(pts[i],pts[j])))
    faces=[]
    for i,v in enumerate(pts):
        normal=unit(v);right=unit(cross(normal,(.2,.7,1)));up=cross(normal,right)
        neighbours=[j for j in range(12) if neighbour(i,j)]
        neighbours.sort(key=lambda j:atan2(dot3(pts[j],up),dot3(pts[j],right)))
        faces.append(([cut(i,j) for j in neighbours],True))
    for i,j,k in combinations(range(12),3):
        if neighbour(i,j) and neighbour(j,k) and neighbour(k,i):
            faces.append(([cut(i,j),cut(j,i),cut(j,k),cut(k,j),cut(k,i),cut(i,k)],False))
    ax,ay,az=.28,-.49,-.19
    def project(v):
        x,y,z=v;y,z=y*cos(ax)-z*sin(ax),y*sin(ax)+z*cos(ax)
        x,z=x*cos(ay)+z*sin(ay),-x*sin(ay)+z*cos(ay)
        return (x*cos(az)-y*sin(az),x*sin(az)+y*cos(az),z)
    faces.sort(key=lambda f:sum(project(v)[2] for v in f[0])/len(f[0]))
    b=dot(256,256,180,I,5)
    for corners,dark in faces:
        verts=[]
        for j,start in enumerate(corners):
            end=corners[(j+1)%len(corners)]
            for m in range(7):
                u=m/7;verts.append(project(unit(tuple(a*(1-u)+bb*u for a,bb in zip(start,end)))))
        clipped=[]
        for a,bb in zip(verts,verts[1:]+verts[:1]):
            if a[2]>=0:clipped.append(a)
            if (a[2]>=0)!=(bb[2]>=0):
                u=a[2]/(a[2]-bb[2]);clipped.append(tuple(x+u*(y-x) for x,y in zip(a,bb)))
        if len(clipped)<3: continue
        # A panel cut by the visible hemisphere follows the spherical rim.
        # Joining the two horizon crossings with a straight line adds a false
        # chord across the first and last visible panel on that edge.
        rimmed=[]
        for a,bb in zip(clipped,clipped[1:]+clipped[:1]):
            rimmed.append(a)
            if abs(a[2])<1e-7 and abs(bb[2])<1e-7:
                angle=atan2(a[1],a[0]); other=atan2(bb[1],bb[0])
                turn=atan2(sin(other-angle),cos(other-angle))
                for j in range(1,9):
                    theta=angle+turn*j/9;rimmed.append((cos(theta),sin(theta),0))
        xy=[(256+178*x,256+178*y) for x,y,z in rimmed]
        col=INK if dark else CREAM
        b+=poly(xy,col,2.2)
        if dark:
            xx=sum(x for x,y in xy)/len(xy);yy=sum(y for x,y in xy)/len(xy)
            patch=[(xx+(x-xx)*.88,yy+(y-yy)*.88) for x,y in xy]
            b+=p(midline(patch)+'Z','none',1.4,SLATE).replace('<path ','<path stroke-dasharray="3 5" ',1)
    b+=dot(256,256,177,F)+dot(256,256,179,'none',4,INK)
    return b

def basketball():
    b=dot(256,256,177,'url(#orange)',6)+dot(256,256,173,'url(#pebble)')
    for d in ['M81 252q165-5 350 0','M248 80q-11 166 12 352','M131 131C228 170 223 330 131 381','M381 131C285 171 293 334 381 381']:
        b+=l(d,'#ae613e',9)+l(d,INK,4)
    b+=l('M109 188q21-48 74-74',CREAM,3)
    clip='<defs><clipPath id="ball-rim"><circle cx="256" cy="256" r="176"/></clipPath></defs>'
    return rot([clip+'<g clip-path="url(#ball-rim)">'+b+'</g>'+dot(256,256,177,'none',5,INK)],-20)

def tennis():
    b=dot(256,256,166,'url(#lemon)',5)+dot(256,256,162,F)
    for d in ['M160 121q103 19 98 85-5 50-60 65-52 15-71 78','M383 148q-61 55-43 110 11 39 63 67']:
        b+=l(d,'#89964d',13)+l(d,WHITE,8)
    for i in range(100):
        a=i*2*pi/100;x=256+164*cos(a);y=256+164*sin(a)
        b+=l(f'M{n(x)} {n(y)}l{n(3*cos(a+.5))} {n(3*sin(a+.5))}',BONE,1.2)
    return rot([b],14)

def cricket():
    b=dot(256,256,168,TERR,6)+dot(256,256,163,F)
    for offset in [-12,-7,-3,3,7,12]:
        d=f'M{106+offset} 177Q{239+offset} 244 {379+offset} 364'
        b+=l(d,CREAM,2.1).replace('<path ','<path stroke-dasharray="5 4" ',1)
    b+=l('M107 177q132 65 274 188',RUST,3.5)+l('M130 166q27-39 70-55','#f0af84',3)
    return rot([b],7)

def baseball():
    b=dot(256,256,164,I,5)+dot(256,256,160,F)
    for mirror in [False,True]:
        points=[]
        for i in range(29):
            y=120+i*9.6;x=155+52*sin(i*pi/28)
            points.append((512-x if mirror else x,y))
        b+=l(midline(points),RED,2.5)
        for i in range(1,28):
            x,y=points[i]
            sign= -1 if mirror else 1
            b+=l(f'M{n(x-6*sign)} {n(y-3)}l{n(6*sign)} 4  {n(6*sign)} -6',RED,2.7)
    return rot([b],23)

def rugby():
    shape='M59 263q54-94 188-128 126-26 204 105-25 80-154 128-157 45-238-105Z'
    b=p(shape,I,6)+p(shape,F,0)
    b+=p('M75 268q89-24 198-37 94-11 161 14-66 8-165 17-115 9-190 18Z',TERR,2)
    b+=l('M70 260q103-54 223-70 87-11 137 42M74 274q91 54 203 49 103-5 159-71',MOSS,3)
    b+=l('M185 231l104-14',DEEP,6)
    for i in range(8):
        x=191+i*13;y=230-i*1.8;b+=l(f'M{x-2} {n(y-7)}l5 14',WHITE,4)
    return rot([b],-18)

def puck():
    b=p('M84 219q1-74 173-86 160-2 170 69v96q-11 68-173 72-170-5-170-70Z',DEEP,6)
    b+=e(255,214,171,76,SLATE,4)+e(255,214,151,59,DARK,2)+e(255,215,125,44,F,1,INK)
    for i in range(41):
        x=93+i*8;y=228+60*sqrt(max(0,1-((x-254)/165)**2))
        b+=l(f'M{x} {n(y+8)}l6 36m-6 2 6-37',SLATE,1)
    b+=l('M101 315q152 90 305 7',MOSS,2)
    return rot([b],-12)

def shuttle():
    b=''
    for i in range(11):
        angle=-40+8*i
        blade=p('M248 333q-12-49-18-186-3-33 18-63 24 27 20 62-6 114-12 187Z',I,2.6)
        blade+=l('M251 312l-3-213',BONE,2)
        for j in range(8):
            yy=122+j*16;blade+=l(f'M248 {yy+9}l-11-12m11 12 11-15',BONE,1)
        b+=rot([blade],angle,253,331)
    b+=l('M177 249q80 29 155-2m-135 34q58 19 113 0',MOSS,4)
    b+=p('M209 320q46 14 90-1l-9 46q-4 43-39 45-32-3-37-41Z',I,5)+p('M209 318q47 13 91 0l-4 22q-42 14-83-1Z',T,3)
    return rot([b],23)

def ping_pong():
    b=p('M224 297h58l11 114-7 24q-31 15-58-1l-9-25Z',G,5)+l('M235 329l2 89m11-94 3 99m14-103 8 102',BRASS,2)
    b+=p('M251 74q108-1 124 106 15 83-59 130l-25 18h-72q-78-35-88-116-12-119 120-138Z',TERR,5)
    b+=p('M237 81q-81 10-97 87', 'none',3,CREAM)+p('M224 294q26 16 65 0l6 39q-35 13-75 0Z',DEEP,3)
    b+=dot(360,354,36,I,3)+p('M335 351q3-19 17-23','none',2,WHITE)
    return rot([b],24)

def whistle():
    b=p('M94 226q8-53 67-65l77-12 42 23 131-3v54l-116 34-25 65q-46 63-123 28-69-39-53-124Z',M,6)
    b+=p('M237 157l40 29 120-7-113 28-61-18Z',CREAM,3)+p('M262 218l-28 67q-11 31-37 45', 'none',3,WHITE)
    b+=e(185,255,66,71,T,4)+e(183,254,49,53,MOSS,2)+p('M139 233q14-28 38-28','none',3,PALE)
    b+=p('M289 179l41 1-9 18-43 4Z',DEEP,2)+r(398,166,16,59,DARK,3,3)
    b+=e(97,291,20,26,'none',7,INK)+e(97,291,19,26,'none',3,BRASS)
    return rot([b],-7)

def keys():
    ring=e(176,156,51,43,'none',12,INK)+e(176,154,50,42,'none',6,METAL)
    key1=p('M196 187q-16-47 27-69 41-17 63 14 21 32-8 56l79 92-1 19-22 8-14-14-16 5-18-20-12 3-56-71Z',M,5)
    key1+=dot(244,152,10,CREAM,2)+l('M267 202l63 75',WHITE,3)
    key2=p('M128 235q-35-18-20-60 15-42 67-38 51 9 46 55-3 32-28 44l-13 170-15 15-22-18 4-16-13-9 5-21 11-5-3-18 10-91Z',G,5)
    key2+=e(162,171,18,11,INK,3)+l('M177 249l-14 126',BRASS,3)
    return rot([ring,key1,key2,l('M156 137q8-23 32-24',WHITE,2)],-12)

def tickets():
    shape='M72 187h367v34q-24 1-24 25t24 25v40H72v-40q24 0 24-25t-24-25Z'
    b=rot([p(shape,T,4),p(shape,F,0)],-17)
    b+=rot([p(shape,G,4),p(shape,F,0),r(99,203,232,93,'none',5,2,BRASS),
        l('M343 188v122',INK,2).replace('<path ','<path stroke-dasharray="6 4" ',1),
        label("ADMIT ONE",216,246,31),label("A  •  0174",218,277,16),label('0174',379,255,17),
        l('M117 263h51m99 0h47',BRASS,1.5)],8)
    return b

def padlock():
    b=p('M158 226v-54q0-97 98-102 96 0 100 100v64h-34v-60q0-65-66-68-61 3-64 68v58Z',M,5)
    b+=l('M168 204v-33q1-80 77-89',WHITE,3)
    b+=r(119,207,275,202,G,20,6)+r(130,220,253,176,F,13)+l('M132 231h249m-246 159h243',BRASS,3)
    b+=p('M241 308a23 23 0 1 1 29 0l9 41h-47Z',DEEP,4)
    for x in [147,367]:b+=screw(x,246,5)+screw(x,370,5)
    return rot([b],-7)

def scissors():
    b=poly([(235,244),(142,67),(208,129),(274,244),(256,272)],M,4)+poly([(261,244),(379,72),(354,153),(273,282)],M,4)
    b+=l('M158 89l79 146m128-141-89 141',WHITE,2)
    b+=p('M248 252l-74 70q-41-12-68 15-36 37-5 71 31 32 72 4 29-22 20-61l70-78Z',TERR,5)
    b+=e(143,374,31,25,CREAM,4)+p('M263 250l62 76q45-12 69 22 22 39-15 65-35 29-70-2-29-28-14-63l-56-76Z',TERR,5)
    b+=e(350,375,28,24,CREAM,4)+screw(256,257,12)
    cutouts='<defs><mask id="scissor-loops"><rect width="512" height="512" fill="white"/><ellipse cx="143" cy="374" rx="28" ry="22" fill="black"/><ellipse cx="350" cy="375" rx="25" ry="21" fill="black"/></mask></defs>'
    return rot([cutouts+'<g mask="url(#scissor-loops)">'+b+'</g>'],8)

def flask():
    b=p('M213 76h87v16l-13 6v111l95 159q18 36-17 49H148q-33-11-17-45l94-161V99l-12-7Z','#c6dccc',5)
    b+=p('M178 299q40-15 76 0t78-1l43 78q7 20-14 25H152q-18-4-13-21Z','#60aa99',2,MOSS)
    b+=l('M232 113v91l-59 105',WHITE,4)+l('M268 113v60',PALE,3)+r(208,72,95,20,M,5,3)
    for i in range(5):
        y=281+i*21;b+=l(f'M{286+i*8} {y}h{23 if i%2==0 else 12}',INK,2)
    for x,y,ra in [(185,355,5),(213,331,3),(235,368,6),(262,347,4)]:b+=dot(x,y,ra,'none',1.8,PALE)
    return rot([b],5)

def beaker():
    b=p('M120 116l45 6h211l-15 263q-111 30-222 0l-8-241Z','#c9ddce',5)
    b+=p('M144 259q46-13 111 0t113-2l-9 122q-109 30-218 0Z','#72a9ac',2,SLATE)
    b+=l('M146 135l7 140',WHITE,5)+l('M161 130h204',WHITE,3)
    for i in range(6):
        y=165+i*35;b+=l(f'M278 {y}h{45 if i%2==0 else 22}',INK,2)
        if i%2==0:b+=label(250-i*25,270,y+4,13,INK,'end')
    return b+label('ml',316,151,13)

def pipette():
    b=p('M241 243h30l-2 95-10 61-4 20-6-21-8-60Z','#b9d8ca',4)+p('M245 321h20l-10 78Z','#609b9b',1.3)
    b+=r(225,166,62,90,I,9,4)+r(219,181,75,19,M,7,3)
    b+=p('M225 171l-9-48q-6-55 39-61 44 0 43 52l-13 58q-29 10-60-1Z',T,5)
    b+=l('M228 115q0-31 20-39',PALE,4)
    for i in range(5):b+=l(f'M254 {266+i*11}h11',SLATE,1.4)
    b+=p('M255 423q-20 27 0 32 19-3 0-32Z','#78aaaf',2)
    return rot([b],34)

def slide():
    b=r(61,163,390,190,'#c6ded0',5,4)+r(67,170,67,176,I,3,1)+l('M77 211h43m-43 16h32m-32 19h38',SLATE,2)
    b+=r(179,186,143,141,'#acd0c1',4,2,SLATE)+r(182,189,137,135,'none',2,1,WHITE)
    b+=p('M215 279q-32-26 0-51 20-10 34 5 14 13 33 6 35-4 17 24-14 20-42 15-20-7-42 1Z',TERR,2)
    for x,y,size in [(223,244,4),(238,259,6),(262,256,3),(285,253,4),(215,263,2)]:b+=dot(x,y,size,RUST)
    b+=l('M146 172h291m-266 171h264',WHITE,2)
    return rot([b],-18)

def magnet():
    b=p('M111 131h63v124q0 82 80 86 81-3 83-86V131h63v134q-6 140-145 146-141-6-144-146Z',TERR,6)
    b+=p('M116 133h55v67h-55Zm224 0h57v67h-57Z',M,3)
    b+=label('N',144,178,24)+label('S',369,178,24)+l('M123 220v37q0 91 74 126',CREAM,3)
    return rot([b],-18)

def microscope():
    b=p('M237 166q103-70 143 35 25 106-89 166l-30-46q79-44 62-107-13-45-56-13Z',T,5)
    b+=p('M201 333h91l26 69h-117Z',T,4)+p('M142 398q15-18 53-21h115q47 5 64 34l-9 15H134Z',DEEP,4)
    b+=rot([r(208,77,48,50,INK,4,4),r(200,112,63,91,M,5,5),r(196,193,69,24,T,3,3),
            r(211,212,39,37,DEEP,5,3),r(218,246,27,24,M,3,3)],26,230,180)
    b+=p('M120 281l132-23 53 16-144 28Z',INK,4)+p('M161 302l144-28v10l-144 28Z',M,3)
    b+=p('M173 275l54-9 17 6-52 10Z','#b9d9cf',1)+e(204,274,6,2,TERR)
    b+=dot(312,212,30,M,4)+dot(312,212,18,INK,3)+dot(312,212,8,BRASS,2)+e(210,334,31,10,M,3)
    return b

def torch():
    b=p('M211 254q0-26 17-37h58q21 12 21 41l-8 159q-38 20-79-1Z',T,5)+p('M219 272h78l-6 134q-30 11-63 0Z',F,0)
    b+=p('M191 135q61-35 132-1l9 31-26 70q-37 24-86 2l-33-69Z',DEEP,6)
    b+=e(260,144,70,35,M,4)+e(260,145,59,25,I,3)+e(260,145,30,13,G,2)+e(260,144,13,6,WHITE,1)
    b+=r(239,265,35,53,INK,11,2)+r(243,271,27,21,TERR,6)
    for y in range(343,406,12):b+=l(f'M227 {y}q31 9 64 0',DEEP,2)
    b+=p('M220 405q42 12 80-1l-2 17q-39 17-76 0Z',DARK,3)
    return rot([b],32)

def fountain_pen():
    b=p('M231 210h49l-7 175q-1 35-17 59-16-24-19-59Z',T,5)+l('M243 238l4 142',PALE,3)
    b+=r(229,191,54,59,DEEP,6,3)+r(231,238,51,12,G,2,2)
    b+=p('M233 194l-10-54 33-72 35 73-12 53Z',G,4)
    b+=p('M235 147l20-63 10 65-10 17Z',CREAM,1.2,BRASS)+l('M256 79v75',INK,2)+dot(256,158,4,INK)
    b+=l('M232 163l9 14m38-16-9 18',BRASS,2)
    return rot([b],45)

def calculator():
    b=r(143,63,224,387,DEEP,17,5)+r(152,72,205,365,T,14,2)+r(170,90,168,72,INK,6,3)+r(177,100,154,51,'#c1ce9c',4)
    b+=label('128.40',319,136,29,INK,'end')+r(172,178,71,16,BRASS,3,2)+l('M189 179v13m17-13v13m16-13v13',INK,1.7)
    keys=['7','8','9','÷','4','5','6','×','1','2','3','−','0','.','=','+']
    for i,k in enumerate(keys):
        x=168+(i%4)*45;y=213+(i//4)*46
        b+=r(x+1,y+3,37,37,DEEP,5,2)+r(x,y,37,35,TERR if i%4==3 else I,5,2)+label(k,x+18,y+24,18)
    return rot([b],-9)

def envelope():
    b=r(61,141,390,245,I,6,5)+r(69,147,374,229,F,4)+p('M64 380l151-135h82l152 135Z','#e7d1aa',3)
    b+=p('M63 146l193 135 192-135Z',I,4)+p('M255 260q24 1 27 21 1 28-26 31-24-3-25-26-2-21 24-26Z',TERR,3)
    b+=l('M245 283q10-10 21-2m-18 8 13-2',RUST,2)
    return rot([b],-8)

def cassette():
    b=r(49,141,414,240,TERR,17,5)+r(63,156,386,173,I,9,3)+r(72,165,368,43,G,3)
    b+=l('M92 191h192m-154 38h213',BRASS,2)
    b+=r(107,226,301,68,DEEP,27,4)+r(203,240,108,36,'#c29362',4,2)
    for x in [148,365]:
        b+=dot(x,259,25,I,2)+dot(x,259,17,INK,2)
        for j in range(6):
            a=j*pi/3;b+=rot([r(x-3,237,6,10,BONE,1)],j*60,x,259)
    b+=p('M137 341h236l18 34H120Z',BRASS,3)
    for x in [78,433]:
        b+=screw(x,360,5)+screw(x,162,4)
    b+=label('A',416,194,22)
    return rot([b],-7)

def luggage_tag():
    b=l('M214 136q-76-71-20-93 60-18 40 51t-7 42',INK,6)+l('M215 134q-72-67-19-87 52-18 34 50',GOLD,3)
    b+=p('M180 116l76-29 80 31 5 287-145 18Z',G,5)+p('M191 125l65-24 68 27 4 264-122 16Z',F,2,BRASS)
    b+=dot(251,125,13,BRASS,3)+dot(251,125,6,INK)+r(212,184,95,146,I,4,3)
    b+=label('TO',226,208,12,SLATE,'start')+l('M223 229h71m-69 17h66m-62 31h55m-56 16h49',SLATE,2)
    return rot([b],17)

def bulb():
    b=p('M188 267q-51-46-38-113 13-72 95-82 89-8 117 70 21 70-31 122-38 36-41 70h-77q-2-34-25-67Z','#eed6a0',5)
    b+=l('M218 327l-18-112 29 20 15-28 15 27 18-28 18 19-21 102',BRASS,3)
    b+=l('M166 179q4-54 53-76',WHITE,6)+l('M321 240q15-14 21-31',CREAM,3)
    b+=p('M210 330h84v53l-17 23h-52l-15-23Z',M,5)
    for i in range(4):b+=l(f'M212 {343+i*12}l79-8',INK,3)
    b+=p('M231 405h43l-8 16h-27Z',INK,3)
    return rot([b],12)

def cup():
    b=p('M326 197q84-32 101 21 20 78-98 103l-2-26q85-19 75-61-7-24-65-8Z',T,5)
    b+=p('M93 180q105-25 251-1l-13 161q-3 34-34 42-83 26-161-9-25-10-26-35Z',T,5)
    b+=e(218,181,125,36,I,4)+e(218,184,110,24,'#70523f',3)+p('M124 180q37-22 94-12-66-1-69 13Z','#c4a472',0)
    b+=l('M111 212l12 112q1 18 12 27',PALE,4)+l('M160 373q57 18 118 2',MOSS,4)
    return rot([b],-6)

def folded_map():
    b=p('M59 145l125-35 143 36 125-37-7 252-124 41-143-36-125 31Z',I,5)
    b+=p('M183 115l-4 245 141 37 5-246Z','#decaa5',2,BRASS)
    b+=p('M75 194l53-36 46 8-7 41-64 43-27-16Zm174 39 62-48-7 69-57 38-48-26Z','#a5ba8e',2,MOSS)
    b+=l('M71 324q54-1 80-49t59-15q36 35 73 10t58 9q36 23 89-34',BLUE,13)
    b+=l('M71 324q54-1 80-49t59-15q36 35 73 10t58 9q36 23 89-34',PALE,2)
    b+=l('M79 179l66 47 76-9 47 67 57 29 101 2',BRASS,5)+l('M79 179l66 47 76-9 47 67 57 29 101 2',CREAM,2)
    b+=l('M184 115l-5 246m146-211-4 242',BRASS,1.5).replace('<path ','<path stroke-dasharray="5 4" ',1)
    return rot([b],-7)

def clockwork_key():
    b=p('M202 266q-72 10-94-41-13-52 36-69 46-12 79 39 5-62 53-79 51-11 65 35 14 61-70 97l27 115 2 21-29 13-17-13-32-111Z',G,5)
    b+=e(160,204,22,17,CREAM,3)+e(288,165,19,25,CREAM,3)+l('M240 258l32 103',BRASS,3)
    mask='<defs><mask id="bow-holes"><rect width="512" height="512" fill="white"/><ellipse cx="160" cy="204" rx="19" ry="14" fill="black"/><ellipse cx="288" cy="165" rx="16" ry="22" fill="black"/></mask></defs>'
    return rot([mask+'<g mask="url(#bow-holes)">'+b+'</g>'],-10)

def assets():
    catalogue=[
        ("wooden-metric-ruler","Wooden metric ruler","measurement ruler scale centimetres millimetres workshop",wood_ruler),
        ("retractable-tape","Retractable measuring tape","measurement tape ruler length construction workshop",tape),
        ("digital-calliper","Digital calliper","measurement jaws vernier precision machining",calliper),
        ("half-circle-protractor","Semicircular protractor","measurement angle geometry degrees school",protractor),
        ("drafting-set-square","Drafting set square","measurement angle geometry triangle drawing",set_square),
        ("spirit-level","Three-vial spirit level","measurement level bubble construction workshop",level),
        ("pressure-gauge","Bourdon pressure gauge","measurement pressure bar dial engineering",gauge),
        ("glass-thermometer","Glass thermometer","measurement temperature science celsius weather",thermometer),
        ("measuring-jug","Graduated measuring jug","measurement liquid volume kitchen water",jug),
        ("hourglass","Brass-framed hourglass","measurement time sand history timer",hourglass),
        ("wristwatch","Mechanical wristwatch","time watch leather clock dial",wristwatch),
        ("stopwatch","Mechanical stopwatch","time measurement race sport seconds",stopwatch),
        ("kitchen-timer","Mechanical kitchen timer","time timer minutes dial cooking",kitchen_timer),
        ("compass","Brass pocket compass","navigation direction north magnet outdoors",compass),
        ("smartphone-front","Smartphone front","technology phone screen modern device",lambda:phone(False)),
        ("smartphone-back","Smartphone rear cameras","technology phone camera modern device",lambda:phone(True)),
        ("rotary-telephone","Rotary desk telephone","communication phone landline dial history",telephone),
        ("portable-radio","Portable FM radio","communication broadcast portable antenna history",radio),
        ("aa-battery","Alkaline AA cell","battery electricity energy AA power",lambda:battery('aa')),
        ("nine-volt-battery","Nine-volt battery","battery electricity energy nine volt terminals",lambda:battery('9v')),
        ("coin-cell","Lithium coin cell","battery electricity energy button cell",lambda:battery('coin')),
        ("camera","Film SLR camera","photography camera film optics",camera),
        ("prime-lens","Prime camera lens","photography lens optics glass focal",lens),
        ("magnifier","Hand magnifier","optics lens evidence magnify inspection",magnify),
        ("binoculars","Field binoculars","optics observation nature lens outdoors",binoculars),
        ("glass-prism","Glass prism and spectrum","optics light refraction colour physics",prism),
        ("panelled-football","Panelled football","sport football soccer pentagon hexagon ball",soccer),
        ("basketball","Pebbled basketball","sport basketball orange ball seam court",basketball),
        ("tennis-ball","Felt tennis ball","sport tennis court ball seam",tennis),
        ("cricket-ball","Stitched cricket ball","sport cricket red leather ball seam",cricket),
        ("baseball","Stitched baseball","sport baseball leather ball seam",baseball),
        ("rugby-ball","Vintage laced rugby ball","sport rugby ball laces oval",rugby),
        ("hockey-puck","Hockey puck","sport hockey ice rubber puck",puck),
        ("shuttlecock","Feather shuttlecock","sport badminton feather shuttle racket",shuttle),
        ("table-tennis-bat","Table tennis bat and ball","sport paddle bat table tennis",ping_pong),
        ("whistle","Referee whistle","sport referee sound signal whistle",whistle),
        ("keyring","Pair of cut keys","security keys lock brass everyday",keys),
        ("admission-tickets","Perforated admission tickets","ticket admission theatre paper event",tickets),
        ("padlock","Brass padlock","security lock key workshop everyday",padlock),
        ("scissors","Dressmaking scissors","cutting scissors paper craft fabric",scissors),
        ("conical-flask","Conical laboratory flask","science laboratory liquid chemistry glass",flask),
        ("beaker","Graduated laboratory beaker","science laboratory liquid chemistry volume",beaker),
        ("glass-dropper","Glass dropper","science laboratory pipette drop liquid",pipette),
        ("specimen-slide","Microscope specimen slide","science microscopy specimen glass laboratory",slide),
        ("horseshoe-magnet","Horseshoe magnet","physics science poles magnetism force",magnet),
        ("microscope","Compound microscope","science microscope optics biology observation",microscope),
        ("hand-torch","Hand torch","light flashlight torch power battery",torch),
        ("fountain-pen","Split-nib fountain pen","writing stationery ink fountain pen",fountain_pen),
        ("calculator","Pocket calculator","calculation numbers finance maths keypad",calculator),
        ("sealed-envelope","Wax-sealed envelope","letter mail post correspondence history",envelope),
        ("tape-cassette","Compact audio cassette","audio recording analogue music tape",cassette),
        ("luggage-tag","Card luggage tag","travel baggage tag label ticket",luggage_tag),
        ("filament-bulb","Tungsten filament bulb","light electricity filament lamp energy",bulb),
        ("coffee-mug","Glazed coffee mug","drink coffee tea mug kitchen",cup),
        ("folded-map","Folded topographic map","travel geography route map navigation",folded_map),
        ("clockwork-key","Clockwork winding key","mechanical clock winding key spring",clockwork_key)
    ]
    for slug,title,tags,draw in catalogue:
        svg=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img">'
             f'<title>{escape(title)}</title>{DEFS}<g filter="url(#paper-edge)">{draw()}</g></svg>')
        yield {"id":"props-"+slug,"title":title,"kind":"cutout","tags":tags.lower().split(),"svg":svg}
