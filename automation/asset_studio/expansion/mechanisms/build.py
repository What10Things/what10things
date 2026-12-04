"""Original matched-state illustrations for engineering stories. Each SVG is a self-contained cutout."""
import math
from html import escape

INK='#253c42'; DARK='#40565b'; IRON='#809294'; ALLOY='#bec7b6'
IVORY='#eee6cc'; LIGHT='#faf4dc'; GOLD='#d6a354'; RED='#bf674d'
TEAL='#528d89'; WATER='#70afb9'; PALE='#c3ded7'; SHADOW='#334a4c'


def f(n):
    return f'{n:.2f}'.rstrip('0').rstrip('.')


def pt(x,y):
    return f'{f(x)},{f(y)}'


def path(d,fill='none',stroke=INK,width=3):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>'


def line(d,colour=INK,width=2):
    return path(d,'none',colour,width)


def points(pts):
    return 'M'+' L'.join(pt(*p) for p in pts)


def shape(d,colour,outline=3):
    return ('<g transform="translate(1 3)">'+path(d,SHADOW,SHADOW,outline)+'</g>'
            +path(d,colour,INK,outline)+path(d,'url(#wash)','none',0)+path(d,'url(#speckle)','none',0))


def poly(pts,colour):
    return shape(points(pts)+'z',colour)


def rect(x,y,w,h,colour,r=0,stroke=INK,n=2):
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(r)}" fill="{colour}" stroke="{stroke}" stroke-width="{n}"/>'


def circ(x,y,r,colour,stroke=INK,n=2):
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{colour}" stroke="{stroke}" stroke-width="{n}"/>'


def ring(x,y,r,width,colour):
    return circ(x,y,r,'none',colour,width)


def bolt(x,y,r=5):
    return circ(x,y,r,ALLOY,INK,1.5)+line(points([(x-r*.48,y+r*.44),(x+r*.48,y-r*.44)]),DARK,1.4)


def base(x=66,y=357,w=376):
    return (poly([(x,y),(x+w-10,y),(x+w,y+8),(x+w-5,y+18),(x+6,y+18),(x-2,y+11)],IRON)
            +line(f'M{x+9} {y+6}h{w-25}',IVORY,2)+bolt(x+18,y+11,3)+bolt(x+w-21,y+11,3))


def stand(x,y=300,foot=357):
    return (poly([(x-26,foot),(x-12,y),(x+12,y),(x+27,foot)],TEAL)+bolt(x-13,foot-8,3)+bolt(x+14,foot-8,3))


def link(a,b,colour=GOLD,w=14):
    d=points([a,b])
    return line(d,INK,w+4)+line(d,colour,w)+line(d,'#f1dcab',1.3)


def rot(g,x,y,a):
    return f'<g transform="rotate({f(a)} {f(x)} {f(y)})">{g}</g>'


def polar(x,y,r,degrees):
    a=math.radians(degrees)
    return x+r*math.cos(a),y+r*math.sin(a)


def axle(x,y,r=10):
    return circ(x,y,r+3,DARK)+circ(x,y,r,ALLOY)+bolt(x,y,r*.48)


def load(x,y,w=58,h=44):
    return (shape(f'M{f(x-w/2)} {f(y+5)}l5-5h{f(w-10)}l5 5v{f(h-5)}h-{f(w)}z',RED)
            +rect(x-w/2+8,y+8,w-16,h-16,'none',2,IVORY,1.5)+line(f'M{f(x-w/2+12)} {f(y+14)}l{f(w-24)} {f(h-27)}',IVORY,1.5))


def drum(x,y,r,angle=0,spokes=5):
    g=circ(x,y,r,IRON,INK,3)+circ(x,y,r-6,TEAL,INK,2)
    for n in range(spokes):
        p=polar(x,y,r-11,angle+n*360/spokes)
        g+=link((x,y),p,ALLOY,4 if r<35 else 7)
    tip=polar(x,y,r-9,angle-90)
    return g+axle(x,y,max(5,r*.19))+circ(*tip,max(2,r*.07),GOLD,INK,1)


def gear(x,y,n,r,angle,col):
    p=[]
    for i in range(n):
        for u,rr in [(-.5,r-6),(-.31,r-6),(-.2,r+4),(.19,r+4),(.31,r-6),(.49,r-6)]:
            p.append(polar(x,y,rr,angle+(i+u)*360/n))
    g=poly(p,col)+ring(x,y,r-13,1.8,LIGHT)
    for k in range(4):
        a=angle+45+k*90; px,py=polar(x,y,r*.52,a)
        g+=circ(px,py,max(4,r*.115),DARK,INK,1.4)
    a=polar(x,y,r*.34,angle);b=polar(x,y,r*.77,angle)
    return g+line(points([a,b]),IVORY,4)+axle(x,y,max(7,r*.18))


def spring(x1,y1,x2,y2,amp=14,n=8):
    dx=x2-x1;dy=y2-y1;mag=math.hypot(dx,dy)
    nx,ny=-dy/mag,dx/mag
    pts=[(x1,y1)]
    for i in range(n*2):
        t=(i+.8)/(n*2+.6);off=amp*(1 if i%2==0 else -1)
        pts.append((x1+dx*t+nx*off,y1+dy*t+ny*off))
    pts.append((x2,y2))
    d=points(pts)
    return line(d,INK,6)+line(d,ALLOY,3)


def rope(d):
    return line(d,INK,6)+line(d,GOLD,3)


def water(d):
    return path(d,WATER,'none',0)+path(d,'url(#ripple)','none',0)


def foundation(x,y,w,h=54):
    d=f'M{x} {y}h{w}v{h}h-{w}z'
    return shape(d,ALLOY)+path(d,'url(#section)','none',0)


def drive_style(name,b):
    if name=='balance-lever':
        a=18 if b else -18
        l=polar(250,228,146,180+a);r=polar(250,228,146,a)
        return (base()+stand(250,225)+link(l,r,TEAL,18)+bolt(*l)+bolt(*r)
                +rope(points([l,(l[0],l[1]+26)]))+load(l[0],l[1]+26)
                +rope(points([r,(r[0],r[1]+24)]))+load(r[0],r[1]+24,84,50)+axle(250,228,10))
    if name in ('fixed-pulley','moving-pulley'):
        s=foundation(99,99,313,19)
        if name=='fixed-pulley':
            x,y,r=261,180,44
            ly,ry=(244,323) if b else (318,249)
            s+=link((x,117),(x,y),DARK,13)+drum(x,y,r,60*b)
            s+=rope(f'M{x-r} {ly}V{y}a{r} {r} 0 0 1 {2*r} 0v{ry-y}')
            return s+load(x-r,ly,56,48)+rect(x+r-11,ry-3,22,9,GOLD,3)+axle(x,y,8)
        lo=233 if b else 274; free=286 if b else 204
        s+=link((320,116),(320,159),DARK,10)+bolt(181,118)+drum(227,lo,46,42*b)+drum(320,159,47,-66*b)
        s+=rope(f'M181 120V{lo}a46 46 0 0 0 92 0V159a47 47 0 0 1 94 0V{free}')
        return s+link((227,lo),(227,lo+53),IRON,8)+load(227,lo+52,67,39)+rect(356,free,21,8,GOLD,3)
    if name=='wedge-lift':
        w=100 if b else 0; top=234 if b else 279
        return (base(58,340,397)+rect(263,181,12,149,DARK,3)+rect(357,181,12,149,DARK,3)
                +poly([(60+w,335),(60+w,237),(276+w,335)],GOLD)
                +shape(f'M245 {top}h141v17h-70l-39 34h-18z',TEAL)
                +load(312,top-46,73,45)+line(f'M{78+w} 322h97',IVORY,3))
    if name=='spur-pair':
        return (base(78,337,352)+stand(192,240,337)+stand(310,240,337)
                +gear(192,240,18,72,35*b,TEAL)+gear(309,240,12,48,15-52.5*b,GOLD))
    if name=='rack-pinion':
        dx=55*b;s=base(57,336,397)+rect(71,309,357,20,IRON,4)
        pts=[(67+dx,302),(67+dx,279)]
        for i in range(18):
            x=68+dx+i*15;pts.extend([(x,279),(x+3,270),(x+9,270),(x+13,279)])
        pts.extend([(338+dx,279),(338+dx,302)])
        return s+poly(pts,GOLD)+rect(117+dx,285,22,10,RED,2)+gear(256,225,19,48,5-64*b,TEAL)+axle(256,225,9)
    if name=='pawl-ratchet':
        px,py=340,169;s=base()+stand(217,245)+stand(px,py)
        teeth=[]
        for k in range(12):
            teeth.extend([polar(217,246,75,-5*b+k*30),polar(217,246,55,-5*b+k*30+3),polar(217,246,60,-5*b+k*30+17)])
        s+=poly(teeth,TEAL)+ring(217,246,43,3,ALLOY)+axle(217,246,14)
        s+=rot(shape('M333 157l17 17-19 13-46 5-21 17-8-11 16-24z',GOLD),px,py,0 if b else 25)
        return s+axle(px,py,9)
    if name=='jaw-clutch':
        x=0 if b else 62
        s=base(66,326,369)+stand(126,240,326)+stand(388,240,326)+rect(79,226,355,27,IRON,5)
        return (s+shape('M119 191h70v3h46v20h-46v23h46v20h-46v23h46v14h-116z',TEAL)
                +shape(f'M{237+x} 189h81v107h-81v-18h-46v-19h46v-25h-46v-18h46z',GOLD)
                +line('M129 202v75',PALE,3)+line(f'M{308+x} 201v75',IVORY,3))
    if name=='disc-brake':
        gap=3 if b else 27
        s=base(83,339,337)+stand(256,235,339)+rect(144,251,225,17,IRON,5)
        s+=rect(243,154,24,153,TEAL,7)+line('M254 161v136',PALE,3)
        s+=shape('M130 198h35v-51h175v51h32v-78H130z',GOLD)
        s+=rect(167,205,76-gap,50,DARK,4)+rect(267+gap,205,76-gap,50,DARK,4)
        return s+rect(231-gap,190,12,79,RED,2)+rect(267+gap,190,12,79,RED,2)
    if name=='belt-tensioner':
        y=269 if b else 235
        s=base(73,341,365)+stand(139,225,341)+stand(361,225,341)
        s+=drum(138,221,48,25*b)+drum(362,221,48,25*b)
        belt=('M138 171h224a50 50 0 1 1 0 100Q299 274 266 294Q250 305 232 294Q199 274 138 271a50 50 0 1 1 0-100z' if b else
              'M138 171h224a50 50 0 1 1 0 100Q251 333 138 271a50 50 0 1 1 0-100z')
        s+=line(belt,DARK,7)+line(belt,IVORY,1.2)
        return s+link((277,188),(251,y),GOLD,12)+drum(251,y,28,35*b)+axle(277,188,7)
    if name=='ball-bearing':
        x=y=251;s=ring(x,y,106,25,IRON)+ring(x,y,94,3,INK)+ring(x,y,119,3,INK)
        s+=ring(x,y,58,21,TEAL)+ring(x,y,48,3,INK)+ring(x,y,70,3,INK)
        for k in range(9):
            xx,yy=polar(x,y,82,-90+25*b+40*k);s+=circ(xx,yy,11,GOLD if not k else ALLOY)+circ(xx-3,yy-4,2.3,LIGHT,'none')
        for rr in (54,62):
            xx,yy=polar(x,y,rr,-90+64*b);s+=circ(xx,yy,2.5,IVORY,'none')
        return s+line('M246 137h10',RED,5)
    if name in ('slider-crank','scotch-yoke'):
        s=base(62,341,392)+stand(169,235,341)+rect(247,297,13,43,TEAL,2)+rect(398,297,13,43,TEAL,2)+rect(229,292,203,14,IRON,3)
        if name=='slider-crank':
            pin=polar(169,235,50,-70 if b else 150); end=(pin[0]+math.sqrt(154**2-(pin[1]-235)**2),235)
            s+=drum(169,235,61,43*b)+rect(275,200,145,11,DARK,3)+rect(275,265,145,11,DARK,3)
            s+=rect(end[0]-12,211,48,49,TEAL,5)+link(pin,end,GOLD,15)+axle(*pin,6)+bolt(*end,6)
        else:
            pin=(208,235) if b else (130,235);u=pin[0]
            s+=drum(169,235,53,180*b)+rect(u,228,237,15,IRON,3)+rect(u-14,171,28,132,GOLD,8)
            s+=rect(u-6,185,12,102,DARK,5)+axle(*pin,5)+rect(237,219,22,33,TEAL,3)+rect(333,219,22,33,TEAL,3)
        return s
    if name=='eccentric-cam':
        cy=168 if b else 206
        s=base()+stand(248,265)+rect(199,105,102,21,IRON,3)+rect(239,106,18,cy-104,DARK,4)
        # The lobe lifts the same spring-guided follower without moving its guide.
        s+=rot(shape('M247 171Q265 166 281 194q49 92-8 126-42 24-71-5-29-32-5-80 19-38 50-64z',TEAL),248,267,0 if b else 85)
        s+=rect(220,cy-7,57,12,GOLD,4)+spring(269,127,269,cy-10,7,5)
        return s+axle(248,267,13)
    if name=='lead-screw':
        x=268 if b else 112;s=base(56,334,398)+rect(89,315,18,19,TEAL,2)+rect(386,315,18,19,TEAL,2)+rect(72,301,358,18,IRON,4)
        s+=rect(68,228,361,17,ALLOY,4)
        for i in range(79,419,12):s+=line(f'M{i} 229l-6 14',DARK,2)
        s+=rect(70,214,18,46,TEAL,3)+rect(400,214,18,46,TEAL,3)
        s+=shape(f'M{x} 207h78v51h-12v39h-53v-39h-13z',GOLD)+bolt(x+11,219)+bolt(x+66,219)
        return s+link((424,235),(434,193 if b else 278),DARK,8)+circ(434,193 if b else 278,7,RED)
    raise KeyError(name)


def frame_style(name,b):
    if name=='iris-aperture':
        x,y=255,244;r=103;inner=29 if b else 70
        s=ring(x,y,r+12,20,IRON)+ring(x,y,r+22,3,INK)+ring(x,y,r+1,3,INK)
        for i in range(8):
            a=-90+i*45;p0=polar(x,y,r,a);p1=polar(x,y,r,a+45);q0=polar(x,y,inner,a+24);q1=polar(x,y,inner,a+69)
            d=f'M{pt(*p0)}A{r},{r} 0 0 1 {pt(*p1)}L{pt(*q1)}L{pt(*q0)}z'
            s+=shape(d,(TEAL,DARK,'#699a90','#546f71')[i%4],1.3)
        for a in (0,90,180,270):s+=bolt(*polar(x,y,r+12,a),5)
        return s
    if name=='scissor-platform':
        alpha=58 if b else 22
        dx=143*math.cos(math.radians(alpha));dy=143*math.sin(math.radians(alpha))
        x=253;y=343
        s=base(92,y+8,328)+rect(106,y-3,300,12,DARK,5)
        for j in range(2):
            bot=y-dy*j;top=bot-dy
            a=(x-dx/2,bot);bb=(x+dx/2,bot);c=(x-dx/2,top);d=(x+dx/2,top)
            s+=link(bb,c,TEAL,16)+link(a,d,GOLD,16)+axle(x,(bot+top)/2,5)
            for p in (a,bb,c,d):s+=bolt(*p,4)
        return s+rect(109,y-dy*2-14,286,14,IRON,4)+load(254,y-dy*2-60,51,45)
    if name=='toggle-clamp':
        s=base(69,328,370)+stand(190,242,327)+rect(280,291,59,34,TEAL,3)
        pivot=(190,242)
        arm=(312,267) if b else (268,181)
        knee=(228,226) if b else (190,199)
        grip=(146,201) if b else (212,145)
        s+=link(pivot,arm,GOLD,13)+link((153,273),knee,IRON,9)+link(knee,grip,RED,13)
        s+=link(knee,((pivot[0]+arm[0])/2,(pivot[1]+arm[1])/2),IRON,8)
        s+=link(arm,(arm[0],arm[1]+17),DARK,6)+rect(arm[0]-15,arm[1]+16,30,7,ALLOY,2)
        return s+axle(*pivot,7)+bolt(*knee)+bolt(*arm)
    if name=='telescopic-runner':
        dx=89 if b else 0
        s=base(67,319,343)+rect(76,233,184,70,IRON,6)
        s+=rect(83,246,164,43,DARK,4)+rect(96+dx,248,146,36,TEAL,4)
        s+=rect(107+dx*1.7,256,149,20,GOLD,3)
        for i in range(4):s+=bolt(89+i*48,294,3)
        return s+rect(250+dx*1.7,249,10,34,RED,3)+line(f'M{114+dx*1.7} 265h122',IVORY,2)
    if name=='spring-press':
        y=222 if b else 145
        s=base(118,360,276)+rect(141,138,15,210,DARK,2)+rect(355,138,15,210,DARK,2)+rect(142,339,230,16,TEAL,4)
        s+=spring(250,y+14,250,337,41,8)+rect(131,y,254,17,IRON,4)
        return s+load(251,y-51,91,50)+bolt(147,y+9,4)+bolt(365,y+9,4)
    if name=='leaf-spring':
        mid=283 if b else 226;s=base()
        for x in (102,406):s+=stand(x,287)+bolt(x,287)
        rise=2*mid-289
        s+=line(f'M102 288Q253 {rise} 406 288',INK,12)+line(f'M102 286Q253 {rise-2} 406 286',TEAL,8)
        for width,offset in ((105,11),(69,19),(34,26)):
            end=mid+offset+(286-mid)*(width/152)**2
            s+=line(f'M{253-width} {end}Q253 {2*(mid+offset)-end} {253+width} {end}',DARK,6)
        s+=rect(238,mid-8,31,36,'none',4,GOLD,5)+rect(210,mid-22,87,15,IRON,3)
        if b:s+=load(253,mid-68,78,45)
        return s+axle(102,287,7)+axle(406,287,7)
    if name=='oil-damper':
        piston=253 if b else 182
        s=base(120,363,270)+rect(199,144,116,201,IRON,11)+rect(214,158,86,171,DARK,4)
        s+=rect(218,163,78,161,PALE,1)+rect(218,piston+7,78,319-piston,WATER,0,'none',0)
        s+=rect(250,piston-112,15,115,ALLOY,4)+circ(257,piston-118,13,TEAL)+circ(257,piston-118,6,IVORY)
        s+=rect(218,piston,78,17,GOLD,3)+rect(236,piston+3,5,11,DARK,1)+rect(278,piston+3,5,11,DARK,1)
        return s+rect(199,338,117,12,TEAL,4)+link((257,350),(257,365),DARK,9)
    if name=='pendulum':
        p=polar(249,142,153,115 if b else 65)
        s=base(82,357,353)+rect(101,117,16,237,TEAL,3)+poly([(103,119),(116,102),(279,102),(279,124),(115,126)],IRON)
        s+=rect(241,121,16,23,IRON,3)+line('M183 279Q249 323 316 279',ALLOY,2)+link((249,142),p,GOLD,5)
        return s+circ(*p,24,RED)+circ(p[0]-5,p[1]-6,7,'#d38d6d','none')+axle(249,142,6)
    if name=='flyball-governor':
        span=77 if b else 40;y=213 if b else 251;lo=266 if b else 304
        s=base(111,356,285)+rect(245,128,13,222,IRON,3)+circ(251,130,9,GOLD)
        for sign in (-1,1):
            p=(251+sign*span,y);s+=link((251,146),p,TEAL,7)+link(p,(251,lo),GOLD,7)+circ(*p,17,DARK)+circ(p[0]-4,p[1]-5,4,ALLOY,'none')
        s+=rect(235,lo-6,34,18,RED,4)+rect(213,332,77,20,TEAL,5)
        return s+line('M209 322q37-11 83-2l-9-6m9 6-10 3',GOLD,3)
    if name=='thermal-strip':
        s=base(68,335,367)+rect(91,210,41,118,TEAL,6)+rect(111,199,39,47,IRON,3)+bolt(123,211)+bolt(123,232)
        d1='M146 216Q295 221 375 287' if b else 'M146 216Q260 215 381 216'
        d2='M146 226Q295 231 373 297' if b else 'M146 226Q260 225 381 226'
        s+=line(d1,INK,12)+line(d1,GOLD,8)+line(d2,INK,12)+line(d2,TEAL,8)
        s+=rect(349,306,52,10,IRON,3)+line('M375 304v-8',DARK,4)
        if b:
            for x in (193,225,257):s+=line(f'M{x} 291q-8-8 0-16t1-15',RED,2.5)
        return s
    if name=='expansion-joint':
        border=4 if b else 23;s=foundation(56,312,155,46)+foundation(304,312,151,46)
        for sign in (-1,1):
            end=255+sign*border
            x0=61 if sign<0 else end;w=(end-61) if sign<0 else 451-end
            s+=rect(x0,229,w,52,TEAL,4)+line(f'M{x0+4} 237h{w-8}',IVORY,3)
            start=76 if sign<0 else 358
            for x in (start,start+48):s+=drum(x,296,12,0,4)
        s+=line(f'M{255-border} 209v-13m0 7h{2*border}m0-7v13',GOLD,2)
        return s
    if name=='relay-contact':
        s=base(77,332,359)+rect(91,130,16,199,TEAL,3)+rect(89,117,120,17,DARK,3)+rect(125,133,76,61,IRON,5)
        for y in range(135,184,9):s+=rect(115,y,96,7,RED,3,DARK,1.4)
        tip=(360,215) if b else (356,171)
        s+=stand(242,207,327)+link((155,201 if b else 234),(242,207),IRON,10)+link((242,207),tip,GOLD,8)
        s+=rect(337,221,47,12,TEAL,3)+rect(353,231,12,98,IRON,3)+circ(*tip,6,ALLOY)
        return s+axle(242,207,6)+bolt(359,322)
    raise KeyError(name)


def fluid_style(name,b):
    if name=='diaphragm-pump':
        s=base(81,333,355)+stand(130,279,333)+stand(372,279,333)+shape('M102 287V222q0-44 53-51h200q45 2 48 48v68z',IRON)
        yy=199 if b else 265
        cavity=f'M119 220q0-32 44-34h188q34 0 35 35v48H119z'
        s+=path(cavity,IVORY)+water(f'M120 226Q253 {yy-(226-yy)} 386 226v43H120z')
        s+=line(f'M119 226Q253 {2*yy-226} 386 226',DARK,9)+rect(247,yy-55,14,54,GOLD,3)+rect(230,yy-61,48,9,TEAL,3)
        s+=rect(66,257,76,20,TEAL,4)+rect(366,257,77,20,TEAL,4)
        s+=link((133,264),(145 if b else 134,244),GOLD,5)+link((381,265),(391 if not b else 380,246),GOLD,5)
        return s+bolt(120,280)+bolt(384,280)
    if name=='piston-pump':
        yy=247 if b else 185
        s=base(83,347,354)+rect(178,314,17,33,TEAL,2)+rect(308,314,17,33,TEAL,2)+rect(167,160,169,159,IRON,9)+rect(180,168,143,139,IVORY,2)
        s+=rect(183,yy+13,137,297-yy,WATER,1,'none',0)+rect(184,yy,137,17,TEAL,2)+rect(244,yy-119,13,120,ALLOY,3)
        s+=rect(224,yy-126,55,9,GOLD,3)+rect(91,286,96,19,IRON,4)+rect(316,286,100,19,IRON,4)
        s+=path('M138 286l13 9-13 9z',IVORY)+path('M355 286l13 9-13 9z',IVORY)
        return s+circ(154 if not b else 147,295,6,GOLD)+circ(375 if b else 365,295,6,GOLD)+bolt(176,313)+bolt(326,313)
    if name=='flap-check':
        s=base(83,324,349)+stand(130,285,324)+stand(374,285,324)+shape('M66 247h77l27-38h119l52 38h102v47H66z',IRON)
        s+=water('M72 261h79l27-37h104l55 37h99v21H72z')+line('M177 227l-20 62',DARK,5)
        end=(263,237) if b else (157,281)
        return s+link((180,228),end,GOLD,9)+axle(180,228,7)+rect(73,237,12,65,TEAL,3)+rect(426,237,12,65,TEAL,3)
    if name=='butterfly-valve':
        s=base(99,334,316)+stand(146,285,334)+stand(364,285,334)+shape('M72 207h105q13-17 27-17h96q17 2 26 17h111v93H72z',IRON)
        s+=rect(78,220,352,67,PALE,3)+rect(242,160,16,39,ALLOY,2)+link((251,165),(302 if b else 255,142),GOLD,8)
        s+=rect(80,198,10,111,TEAL,3)+rect(420,198,10,111,TEAL,3)
        d='M207 252q42-7 85 0-45 8-85 0z' if b else 'M250 218q14 33 0 69-14-33 0-69z'
        return s+shape(d,RED)+axle(250,251,6)
    if name=='float-valve':
        level=211 if b else 274
        s=base(89,339,341)+water(f'M97 {level}h318v109H97z' if b else f'M97 {level}h318v46H97z')
        s+=line('M93 153v172h325V153',INK,11)+line('M93 153v172h325V153',ALLOY,6)
        s+=rect(65,174,95,19,TEAL,3)+rect(140,173,29,38,IRON,4)
        fx,fy=(298,202) if b else (284,262)
        s+=link((163,191),(fx-11,fy),GOLD,5)+circ(fx,fy,21,RED)+axle(163,191,5)
        if not b:s+=line('M150 214v42m7-39v26',WATER,4)
        return s
    if name=='accordion-bellows':
        w=150 if b else 243;x=103;y=251
        s=base(64,340,381)+stand(91,247,340)+rect(81,198,22,106,TEAL,4)
        upper=[(x,y-30)];lower=[(x,y+30)]
        for i in range(1,11):
            xx=x+i*w/10;offset=49 if i%2 else 30
            upper.append((xx,y-offset));lower.append((xx,y+offset))
        s+=poly(upper+lower[::-1],GOLD)
        for i in range(1,10):
            xx=x+i*w/10;off=48 if i%2 else 29;s+=line(f'M{xx} {y-off}v{2*off}',IVORY if i%2 else DARK,2.2)
        s+=rect(x+w,y-51,17,101,TEAL,4)+rect(x+w+16,y-8,34,17,ALLOY,3)
        if b:s+=line(f'M{x+w+58} {y}h39m-35-10 24-7m-24 28 24 7',WATER,3)
        return s
    if name=='u-tube':
        left,right=(179,245) if b else (212,212)
        s=base(114,354,284)+stand(252,277,353)+rect(118,164,18,118,IRON,2)+rect(375,164,18,118,IRON,2)
        tube='M165 133v124a91 69 0 0 0 182 0V133'
        s+=line(tube,INK,27)+line(tube,IVORY,21)
        s+=line(f'M165 {left}V257a91 69 0 0 0 182 0V{right}',TEAL,19)
        for y in range(153,278,14):s+=line(f'M123 {y}h7m250 0h7',DARK,1.5)
        s+=rect(334,124,26,12,TEAL,3)+line('M347 126q11-29 40-12',DARK,4)
        bulb='M384 111q11-9 21-6l13 9-7 9-19 1-10-4z' if b else 'M383 109q14-17 32-9 18 8 7 21-17 16-35 3l-5-6z'
        return s+shape(bulb,RED)+line(f'M151 {left}h28m154 {right-left}h28',GOLD,2)
    if name=='bourdon-gauge':
        s=base(123,355,270)+stand(256,297,352)
        s+=circ(253,236,105,IRON,INK,3)+circ(253,236,96,IVORY,INK,2)
        for i in range(15):
            a=154+i*17;x,y=polar(253,236,86,a);xx,yy=polar(253,236,77 if i%2==0 else 81,a);s+=line(points([(x,y),(xx,yy)]),DARK,2)
        # An opened C-shaped tube is visibly coupled to the spindle via a link.
        end=(322,249) if b else (311,266)
        s+=line(f'M219 287C145 251 180 165 247 175Q327 179 {end[0]} {end[1]}',INK,12)
        s+=line(f'M219 287C145 251 180 165 247 175Q327 179 {end[0]} {end[1]}',GOLD,8)
        s+=link(end,(267,254),ALLOY,4)+link((267,254),(253,236),TEAL,5)
        tip=polar(253,236,70,305 if b else 143)
        return s+link((253,236),tip,RED,4)+axle(253,236,6)+rect(203,285,31,22,TEAL,3)
    if name=='levelling-tanks':
        a,c=(229,229) if b else (183,275)
        s=base(67,342,380)
        s+=water(f'M89 {a}h103v{312-a}H89zM318 {c}h103v{312-c}H318zM187 292h137v19H187z')
        s+=line('M85 154v162h111V154m118 0v162h111V154',DARK,6)+rect(193,291,124,23,WATER,2)
        s+=rect(249,273 if b else 287,10,25,GOLD,2)+rect(240,269 if b else 282,28,6,TEAL,1)
        return s+line(f'M89 {a}h99m130 {c-a}h102',LIGHT,1.8)
    if name=='hydraulic-lift':
        y1,y2=(258,213) if b else (210,232)
        s=base(72,345,365)
        tube='M115 175v143h277V171m-199 6v94h79V172'
        s+=line(tube,INK,10)+line(tube,IRON,6)
        # Bottom channel stays at a fixed elevation as the pistons exchange volume.
        d=f'M120 {y1+8}h69V276h87V{y2+8}h111V314H120z'
        s+=water(d)+rect(120,y1,69,12,TEAL,2)+rect(276,y2,110,12,TEAL,2)
        s+=rect(148,y1-41,13,42,ALLOY,2)+rect(315,y2-33,28,33,ALLOY,2)+rect(277,y2-39,108,11,GOLD,2)+load(330,y2-73,49,33)
        return s+rect(134,y1-46,43,8,GOLD,2)
    raise KeyError(name)


def civil_style(name,b):
    if name=='lock-chamber':
        level=205 if b else 262
        s=water(f'M51 203h57v{level-203}h287v{265-level}h66v48H51z')
        s+=foundation(48,307,416,45)+foundation(53,267,49,41)+foundation(402,285,54,22)
        s+=rect(106,171,15,135,'#956e53',3)+rect(390,171,15,135,'#956e53',3)
        for x in (110,394):
            s+=line(f'M{x} 179v116',IVORY,2)+rect(x-5,173,16,6,DARK,1)+rect(x-5,290,16,6,DARK,1)
        by=level-5
        s+=shape(f'M158 {by-5}h159l27-9-19 31H185l-21-6z',TEAL)
        s+=poly([(181,by-6),(193,by-27),(285,by-27),(299,by-5)],IVORY)
        s+=rect(206,by-23,20,13,WATER,2)+rect(235,by-23,20,13,WATER,2)+rect(263,by-22,15,15,GOLD,1)
        return s+line(f'M51 203h52m305 62h49M130 {level}h24m195 0h32',PALE,3)
    if name=='bascule-bridge':
        s=water('M50 276h411v65H50z')+foundation(45,300,116,52)+foundation(365,232,97,120)
        s+=foundation(54,225,26,76)+foundation(144,225,23,76)+rect(56,223,111,12,DARK,3)
        body=poly([(111,225),(361,225),(361,236),(259,244),(148,252),(111,246)],TEAL)
        body+=link((154,224),(114,261),IRON,9)+rect(88,257,42,30,GOLD,4)
        body+=line('M153 222v-23h201v23m-165-23v22m40-22v22m42-22v22m43-22v22',DARK,3)
        return s+rot(body,151,234,-41 if b else 0)+axle(151,234,9)+rect(367,225,88,10,DARK,2)
    if name=='sliding-bridge':
        dx=-133*b;s=water('M61 285h398v54H61z')+foundation(48,267,178,82)+foundation(365,225,93,124)
        s+=foundation(49,229,167,23)+rect(51,252,158,10,DARK,2)
        for x in (73,121,173,214):s+=drum(x,245,9,25*b,4)
        deck=poly([(170,211),(371,211),(371,225),(175,231)],TEAL)
        deck+=line('M177 210v-25h185v25m-151-25v25m39-25v25m40-25v25m40-25v25',DARK,3)
        return s+f'<g transform="translate({dx} 0)">'+deck+'</g>'+rect(371,210,83,15,DARK,2)
    if name=='sluice-gate':
        s=foundation(48,330,411,35)
        s+=water('M53 213h183v112H53z')
        if b:s+=water('M237 283q19-12 44 2t55 3q55 4 118-3v40H235z')
        else:s+=water('M244 305h210v20H244z')
        s+=rect(204,151,11,176,IRON,3)+rect(279,151,11,176,IRON,3)+rect(192,146,109,14,TEAL,2)
        gy=189 if b else 232
        s+=rect(238,133,8,gy-130,ALLOY,2)+rect(216,gy,62,91,GOLD,4)
        s+=line(f'M220 {gy+15}h52m-52 24h52m-52 25h52',DARK,3)+bolt(221,gy+6,3)+bolt(271,gy+6,3)
        if b:s+=line('M184 302q42 8 64-1t57 0m-104 13q43 1 68-6',PALE,3)
        return s+rect(228,129,30,8,DARK,3)
    if name=='floating-load':
        sy=17 if b else 0;s=water('M51 269q17-4 32 0t29 0q74-3 141 0t130 0q38-4 74 0v76H51z')
        hull=shape('M113 238h201l83-13-33 52-38 12H168l-38-15z',TEAL)
        hull+=line('M146 269q108 13 212-2',IVORY,2)+rect(153,227,56,11,ALLOY,2)
        hull+=shape('M142 226l8-25h38l20 26z',IVORY)+rect(155,206,18,14,WATER,2)
        if b:hull+=load(253,195,68,41)+load(324,204,52,32)
        s+=f'<g transform="translate(0 {sy})">'+hull+'</g>'
        return s+line('M52 269q18-4 34 0t31 0m261 0q17-4 36 0t42 0',PALE,3)+line('M80 314q19-4 38 0m210 9q20-4 36 0',PALE,2)
    raise KeyError(name)


# Canonical state names are stable shot-selection metadata, shared anchors are
# intrinsic to the SVG coordinates. These are illustrative sections, not to scale.
SEQUENCES = [
 ('balance-lever','Counterweighted lever','left-end-low','right-end-low','lever pivot fulcrum mass rotation counterweight',drive_style),
 ('fixed-pulley','Fixed pulley redirecting a rope','load-lowered','load-raised','rope hoist fixed sheave lifting tension',drive_style),
 ('moving-pulley','Travelling pulley block','block-lowered','block-raised','pulley rope hoist mechanical advantage lifting',drive_style),
 ('wedge-lift','Wedge lifting a guided load','wedge-withdrawn','wedge-advanced','inclined plane wedge lifting linear motion',drive_style),
 ('spur-pair','Meshing spur gears with witness marks','input-at-start','input-turned','gear pinion wheel teeth ratio counter rotation',drive_style),
 ('rack-pinion','Rack and pinion with marked tooth','rack-left','rack-right','gear rack toothed rail rotation translation',drive_style),
 ('pawl-ratchet','Pawl and saw-tooth ratchet','pawl-lifted','pawl-seated','ratchet pawl one-way teeth latch',drive_style),
 ('jaw-clutch','Interlocking dog clutch','disengaged','engaged','clutch drive shaft coupling jaws interlock',drive_style),
 ('disc-brake','Brake pads across a disc section','pads-open','pads-clamped','brake disc pads cross-section friction',drive_style),
 ('belt-tensioner','Belt drive and pivoting tensioner','idler-clear','idler-engaged','belt drive pulley idler tension deflection',drive_style),
 ('ball-bearing','Ball bearing with a marked rolling element','marked-ball-at-top','marked-ball-advanced','bearing inner outer race balls rotation rolling',drive_style),
 ('slider-crank','Crank and connecting rod','piston-inboard','piston-outboard','crank rod slider piston rotation translation',drive_style),
 ('scotch-yoke','Scotch yoke with a slotted slider','left-end-of-travel','right-end-of-travel','yoke crank pin slot reciprocating linear motion',drive_style),
 ('eccentric-cam','Lobed cam and vertical follower','base-circle','full-lift','cam lobe follower spring rotation lift',drive_style),
 ('lead-screw','Lead screw and moving carriage','carriage-near','carriage-far','screw thread carriage nut linear actuator',drive_style),
 ('iris-aperture','Overlapping iris diaphragm blades','aperture-wide','aperture-narrow','camera lens iris aperture light blades optics',frame_style),
 ('scissor-platform','Two-stage scissor platform','platform-lowered','platform-raised','lift scissors linkage platform load elevation',frame_style),
 ('toggle-clamp','Pivoting toggle clamp and workpiece','jaw-open','jaw-down','toggle clamp linkage workbench lever',frame_style),
 ('telescopic-runner','Three nested sliding channels','runner-retracted','runner-extended','runner telescope slide extension rail channels',frame_style),
 ('spring-press','Compression spring under a moving platen','spring-relaxed','spring-compressed','spring compression elasticity plate force',frame_style),
 ('leaf-spring','Stacked leaf spring and central load','unloaded-arch','load-flattens-arch','suspension leaf spring elasticity load deflection',frame_style),
 ('oil-damper','Oil damper with visible piston ports','rod-extended','rod-compressed','damper oil piston suspension cutaway ports',frame_style),
 ('pendulum','Suspended pendulum and reference arc','bob-right','bob-left','pendulum swing gravity oscillation pivot',frame_style),
 ('flyball-governor','Flyball governor and sliding collar','balls-in','balls-out','governor flyball speed spindle linkage collar',frame_style),
 ('thermal-strip','Bonded bimetal strip beside a contact','strip-cool','strip-heated','bimetal strip thermostat differential thermal expansion',frame_style),
 ('expansion-joint','Bridge deck thermal expansion joint','gap-wide','gap-narrow','bridge expansion deck joint rollers temperature',frame_style),
 ('relay-contact','Electromagnetic relay and contact','contact-open','contact-closed','coil magnetic electrical relay switch armature',frame_style),
 ('diaphragm-pump','Flexible-diaphragm pump section','chamber-contracted','chamber-expanded','pump diaphragm fluid displacement chamber membranes',fluid_style),
 ('piston-pump','Reciprocating liquid pump and check balls','suction-stroke','delivery-stroke','pump reciprocating piston inlet outlet liquid',fluid_style),
 ('flap-check','Hinged non-return valve','flap-seated','flap-open','valve check flow water flap one-way',fluid_style),
 ('butterfly-valve','Butterfly valve viewed along the pipe section','flow-blocked','flow-open','valve butterfly disc flow pipe quarter-turn',fluid_style),
 ('float-valve','Float valve following a tank level','float-low','float-high','valve liquid tank water float level',fluid_style),
 ('accordion-bellows','Accordion bellows with an outlet','bellows-expanded','bellows-compressed','air bellows air volume pressure folds',fluid_style),
 ('u-tube','U-tube differential manometer','levels-equal','right-pressure-higher','manometer fluid pressure level gauge column',fluid_style),
 ('bourdon-gauge','Bourdon gauge with visible curved tube','lower-pressure','higher-pressure','pressure dial gauge tube bourdon needle flexure',fluid_style),
 ('levelling-tanks','Two communicating water vessels','valve-shut-levels-split','valve-open-levels-equal','water tanks communicating vessels equilibrium level',fluid_style),
 ('hydraulic-lift','Unequal hydraulic pistons in section','small-piston-raised','large-piston-raised','hydraulic pistons displacement lift pressure fluid',fluid_style),
 ('lock-chamber','Canal lock chamber and floating boat','chamber-at-low-level','chamber-at-high-level','canal lock boat water gate navigation lift',civil_style),
 ('bascule-bridge','Counterweighted bascule bridge','deck-down','deck-raised','bridge navigation rotation counterweight bascule',civil_style),
 ('sliding-bridge','Retracting bridge deck on rollers','deck-spanning','deck-retracted','bridge navigation retracting sliding deck rollers',civil_style),
 ('sluice-gate','Vertical sluice gate and downstream water','gate-shut','gate-lifted','sluice flow gate hydraulic channel water',civil_style),
 ('floating-load','Changing displacement of a cargo boat','boat-light','boat-loaded','buoyancy hull draft displacement cargo waterline',civil_style),
]

DEFS = ('<defs><linearGradient id="wash" x2=".12" y2="1"><stop stop-color="#fff6df" stop-opacity=".22"/>'
        '<stop offset=".45" stop-color="#fff6df" stop-opacity="0"/><stop offset="1" stop-color="#263b40" stop-opacity=".19"/></linearGradient>'
        '<pattern id="speckle" width="17" height="13" patternUnits="userSpaceOnUse"><path d="M2 3l2-.4M11 10l2-.5" stroke="#fff4d8" stroke-width=".8" opacity=".38"/>'
        '<path d="M6 8h1.5" stroke="#22363c" stroke-width=".8" opacity=".24"/></pattern>'
        '<pattern id="section" width="9" height="9" patternUnits="userSpaceOnUse"><path d="M-2 2l5-5m-4 14L11-1m-4 14 6-6" stroke="#536a68" stroke-width=".9" opacity=".47"/></pattern>'
        '<pattern id="ripple" width="31" height="19" patternUnits="userSpaceOnUse"><path d="M5 10q5-1.6 10 0m6-5 4-.4" stroke="#c8e4db" fill="none" stroke-width="1.1" opacity=".72"/></pattern></defs>')


def assets():
    for name,title,state0,state1,tag_text,draw in SEQUENCES:
        seq='mechanism-'+name
        for b,state in enumerate((state0,state1)):
            # A few pairs are intentionally shown as a mirror or symmetric move.
            # Both exports use the same viewBox, object scale and frame anchors.
            label=title+' — '+state.replace('-',' ')
            art=draw(name,b)
            uid=seq+'-'+state
            svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><title>{escape(label)}</title>{DEFS}{art}</svg>'
            for key in ('wash','speckle','section','ripple'):
                svg=svg.replace(f'id="{key}"',f'id="{uid}-{key}"').replace(f'url(#{key})',f'url(#{uid}-{key})')
            yield dict(id=uid,title=label,kind='cutout',tags=['engineering','mechanism','cutaway','matched-state',*tag_text.split(),state],
                       svg=svg,sequence=seq,state=state)
