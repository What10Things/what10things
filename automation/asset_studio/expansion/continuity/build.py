"""Original continuity drawings for What10Things. Python standard library only."""
from math import sin, cos, pi, hypot, atan2, degrees
from html import escape

INK='#243c40'; HAIR='#343e3a'; DARK='#244a50'; CREAM='#f4e7c9'; LIGHT='#fff1d2'
TEAL='#508a80'; PALE='#a7bca6'; CORAL='#c77152'; GOLD='#d6a34f'; BRASS='#a37643'
STEEL='#839c99'; BLUE='#719da7'; RED='#ad5545'; RUST='#885340'; PAPER='#e6d3ae'
DEFS='''<defs><pattern id="fibre" patternUnits="userSpaceOnUse" width="16" height="13" patternTransform="rotate(-11)"><path d="M1 3h3m7 5h2m-9 3h2" stroke="#fff1cf" opacity=".22" stroke-width=".8"/><path d="M5 1h1m2 5h2" stroke="#1f393d" opacity=".15" stroke-width=".7"/></pattern><linearGradient id="steel" x2=".8" y2="1"><stop stop-color="#e7e2c8"/><stop offset=".43" stop-color="#a7b9ae"/><stop offset="1" stop-color="#748e8d"/></linearGradient><linearGradient id="glass" x2=".85" y2="1"><stop stop-color="#cce0cd"/><stop offset="1" stop-color="#86b4ac"/></linearGradient></defs>'''
def num(x): return ('%.3f'%x).rstrip('0').rstrip('.') or '0'
def path(d,f='none',s=INK,w=2):return f'<path d="{d}" fill="{f}" stroke="{s if w else "none"}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def line(d,c=INK,w=2):return path(d,'none',c,w)
def cloth(d,c,w=2):return path(d,c,INK,w)+path(d,'url(#fibre)',w=0)
def rect(x,y,w,h,c,rr=0,sw=0,edge=INK):return f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="{rr}" fill="{c}" stroke="{edge if sw else "none"}" stroke-width="{sw}"/>'
def el(x,y,rx,ry,c,sw=0,edge=INK):return f'<ellipse cx="{num(x)}" cy="{num(y)}" rx="{num(rx)}" ry="{num(ry)}" fill="{c}" stroke="{edge if sw else "none"}" stroke-width="{sw}"/>'
def txt(v,x,y,size=12,c=INK):return f'<text x="{x}" y="{y}" text-anchor="middle" fill="{c}" font-weight="bold" font-size="{size}" font-family="DejaVu Sans,Arial,sans-serif">{escape(v)}</text>'
def g(b,x=0,y=0,k=1,angle=0,side=1):return f'<g transform="translate({num(x)} {num(y)}) rotate({num(angle)}) scale({num(k*side)} {num(k)})">{b}</g>'
def pts(coords):return ' '.join(f'{num(x)},{num(y)}' for x,y in coords)
def poly(coords,c,w=1.5):return path('M'+pts(coords)+'Z',c,INK,w)
def polyline(coords,c,w):return line('M'+pts(coords),c,w)
def colour(c,a):
    v=[int(c[i:i+2],16) for i in (1,3,5)]
    return '#'+''.join(f'{max(0,min(255,round(x*a))):02x}' for x in v)

# Skin, shadow, hair, hair shape, upper garment, leg, outfit construction, eyewear.
CAST={
 'ada':('#a77055','#87563f','#323c35','coils','#547d71','#384e59','jacket','round'),
 'bea':('#e1ac88','#bf8867','#774d3a','bob','#b46b51','#4c6263','knit',''),
 'chen':('#d6a982','#ad7f60','#343d37','knot','#708e95','#374e56','shirt',''),
 'dev':('#ae805f','#94694e','#423d34','wave','#cf9c53','#485b64','vest',''),
 'eve':('#deb897','#bf9477','#b7afa0','silver','#837584','#4b5e64','cardigan','square'),
 'fin':('#d69b75','#b17b5c','#76523f','crop','#607b87','#536157','jacket',''),
 'gio':('#996d58','#7d5545','#3f3935','beard','#68876b','#495a54','work',''),
 'hana':('#d4a080','#b07960','#51423e','braid','#aa755e','#405961','vest',''),
 'im':('#93654e','#774f40','#303833','shortcoils','#526e82','#465e5b','shirt',''),
 'jo':('#e4bc98','#c69777','#a26348','fringe','#b98144','#45636b','knit','round'),
 'kit':('#b68a69','#94694f','#353d38','cap','#667d80','#4a5a5e','work',''),
 'lou':('#c48f71','#a37157','#51453b','puff','#ba7858','#47676b','cardigan',''),
}
def iso(role):return CAST[role]
def hair_behind(role):
    _,_,hair,h,*_=iso(role)
    if h=='bob':return cloth('M-21-13Q-29-41-4-43 19-48 25-19l8 46q-21 17-49 5Z',hair,1.4)
    if h=='braid':return ''.join(el(-19+sin(i)*1.7,10+i*8.2,6.3-i*.36,7,hair,1,INK) for i in range(7))
    if h in ('silver','knot'):return el(-21,-26,13 if h=='knot' else 10,12,hair,1.5)+line('M-29-28q2-7 9-7',colour(hair,1.25),1)
    if h=='puff':return el(-21,-30,16,14,hair,2)+el(-27,-35,8,8,hair)+line('M-31-36q5-7 12-4',colour(hair,1.35),1.2)
    return ''

def front_hair(role,view):
    skin,shade,hair,h,*_=iso(role)
    shapes={
      'coils':'M-24 3q-8-4-7-13-4-7 2-13-1-9 6-11 2-9 12-7 7-6 13-1 9-3 12 3 9-2 11 6 8 3 4 12l-5-2-5-8q-8 5-12-1-6 5-12 0-5 4-9 2l-3 16Z',
      'shortcoils':'M-24 2q-7-17-3-26-2-9 7-11 2-7 10-5 6-6 13-1 12-3 16 3 10 2 9 13l-5-2q-11-4-17 0-9-3-17 0l-5 13Z',
      'bob':'M-24 7q-8-25 0-38 13-19 34-11 17 4 19 25l-7-3-5-10q-9 6-21-2l-8 9-4 25Z',
      'knot':'M-23 5q-10-23 0-36 13-15 30-11 18 3 21 20l-5-1q-12 0-21-9-8 8-15 8l-4 17Z',
      'silver':'M-23 4q-8-19-2-32 11-17 31-16 13-1 23 15l-3 8q-9-2-17-12-3 8-15 11l-11 18Z',
      'wave':'M-24 1q-7-18-3-27 3-13 18-13 8-5 17-11 0 7 14 4 7 1 7 9 6 4-1 15-6-9-13-6-13 5-23 1l-5 18Z',
      'crop':'M-24 5q-7-28 3-38 17-15 33-8 14 5 15 17-23-9-39 1l-4 15Z',
      'beard':'M-24 3q-10-21 1-36 12-15 32-8 14 3 18 18-19-5-29-3l-11 9-3 14Z',
      'braid':'M-23 5q-6-25 1-37 12-17 32-11 18 6 18 20-11 0-21-10-4 8-17 11l-5 20Z',
      'fringe':'M-24 4q-9-19-2-33 11-21 35-14 20 4 21 23l-7-5-3 8-7-9-6 7-3-8-9 8-6-2-4 15Z',
      'puff':'M-25 2q-6-25 6-36 16-13 35-6 12 5 12 17-16-2-23-10-4 7-17 10l-3 20Z',
      'cap':'M-25 3q-7-18-2-32 24-18 50-2l2 9q-19-6-37 3l-5 20Z',
    }
    out=cloth(shapes[h],hair,1.35)
    if h=='cap':out+=cloth('M-29-28q0-20 22-21 17-1 26 16l20 8q-1 4-13 3l-24-5-32 6Z',DARK,1.4)+line('M-18-33q16-6 34 0',PALE,1)
    elif h in ('coils','shortcoils','puff'):
        out+=line('M-19-31q2-6 8-5m4 2q3-5 8-3m4 4q3-5 8-2',colour(hair,1.55),1.2)
    else:out+=line('M-18-29q9-12 20-11m2 2q7 1 13 6',colour(hair,1.35),1.2)
    return out

def face(role,expr='listen',view='three',gaze='other'):
    skin,shade,hair,h,top,trouser,garment,glasses=iso(role)
    b=hair_behind(role)
    profile=view=='profile'
    facepath=('M-17-27Q-1-40 18-29q10 7 9 18l8 10q2 4-7 6l-1 8q-2 13-14 17l-13-3-14-12-9-25Z' if profile else
              'M-19-28q16-15 33-6 11 5 14 22l-1 14-2 13q-4 13-18 16-14-2-23-15-9-13-9-29Z')
    b+=path(facepath,skin,INK,1.3)+path('M-17-21q-2 30 15 43l10 8q-19 1-30-23Z',shade,w=0)
    b+=el(-19,-1,5.5,8,skin,1.2,colour(shade,.8))+line('M-21-3q4-4 5 1l-2 4',shade,1.25)
    b+=front_hair(role,view)
    eyes=[(16,-7,4.8)] if profile else [(-3,-7,6.2),(18,-8,4.6)]
    for x,y,sz in eyes:
        if expr in ['joy','relief']:
            b+=line(f'M{x-sz} {y}q{sz} -4 {2*sz} -.4',hair,1.6)
        else:
            lift=4 if expr in ['surprise','ask','realise'] else (1.1 if expr in ['squint','worry'] else 2.4)
            b+=path(f'M{x-sz} {y}q{sz} {-lift*1.7} {2*sz} 0q{-sz} {lift*1.25} {-2*sz} 0Z',LIGHT,'none',0)
            gx=2.4 if gaze=='other' else -1.2 if gaze=='back' else 0
            gy=1.3 if gaze=='down' else -1 if gaze=='up' else 0
            b+=el(x+gx,y+gy,1.9,min(2.3,lift+1),INK)+line(f'M{x-sz} {y}q{sz} {-lift*1.7} {2*sz} 0',hair,1.15)
        brow=-7 if expr in ['surprise','realise'] or (expr in ['ask','doubt'] and x>5) else -4
        incline=3 if expr in ['doubt','focus','squint'] else -1 if expr in ['worry','ask'] else 0
        b+=line(f'M{x-sz-1} {y+brow-incline}q{sz} -2 {2*sz+1} {incline}',hair,2.0)
    if not profile:b+=path('M12-9q-1 9-4 13 4 2 8 0',shade,'none',0)+line('M9 4q2 2 5 .5',colour(shade,.72),.8)
    mx=21 if profile else 11
    mouths={'ask':'M-5 11q5-3 12-2-1 8-6 8-6 0-6-6Z','say':'M-6 11q7-4 14-1-4 5-10 5Z',
            'surprise':'M-4 12q0-5 5-5 5 1 4 7-1 5-5 4-4 0-4-6Z',
            'joy':'M-8 8q9 5 18-2-2 12-10 12-6-1-8-10Z','relief':'M-7 10q8 4 15-2-4 7-12 6Z',
            'doubt':'M-7 12q6 0 15-3-4 6-15 3Z','worry':'M-7 14q6-7 13-3-7-1-12 4Z',
            'realise':'M-5 12q3-5 9-4 1 7-4 8-4 0-5-4Z'}
    b+=g(path(mouths.get(expr,'M-6 11q7 1 14-2-6 5-14 3Z'),colour(shade,.63),'none',0),mx,0,.83)
    if h=='beard':b+=path('M-19 5q5 9 12 10 5 0 11 6 6-1 11-3l10-8q-2 17-15 21-19-2-29-21Z',hair,w=0)
    if glasses:
        frame='#535c54' if h=='silver' else hair
        exs=[(16,11.2)] if profile else [(-3,16),(18,13.5)]
        for ex,ww in exs:
            b+=(el(ex,-6,ww*.5,7,'none',1.9,frame) if glasses=='round' else rect(ex-ww/2,-13,ww,13,'none',3,1.7,frame))
        b+=line('M-19-9l10 2M4-8l7-1' if not profile else 'M-18-8L10-7',frame,1.6)
    if h=='silver':b+=line('M10 3l-4 2m15 .5 2 .5M7 19q4 3 8 2',shade,.9)
    if h=='fringe':
        for x,y in [(-5,2),(0,3),(3,1),(18,1),(21,2)]:b+=el(x,y,.65,.65,RUST)
    return b

# Arms and legs are tapered silhouettes drawn from individual joints.
def ribbon(a,b,c,w0,w1,w2,fill,sw=1.5):
    def unit(x,y):
        length=hypot(x,y) or 1;return (-y/length,x/length)
    u=unit(b[0]-a[0],b[1]-a[1]);v=unit(c[0]-b[0],c[1]-b[1])
    q=(u[0]+v[0],u[1]+v[1]);ll=hypot(*q) or 1;q=(q[0]/ll,q[1]/ll)
    def side(point,norm,width,s):return (point[0]+norm[0]*width*s,point[1]+norm[1]*width*s)
    points=[side(a,u,w0,1),side(b,q,w1,1),side(c,v,w2,1),side(c,v,w2,-1),side(b,q,w1,-1),side(a,u,w0,-1)]
    return path('M'+pts(points)+'Z',fill,INK,sw)

def hand(role,style):
    skin,shade,*_=iso(role)
    # Wrist at (0,0); fingers travel along +x, with an opposed thumb.
    outlines={
     'point':'M-4-5q6-5 14-4l19-8q5-1 5 2 0 2-3 4L18-5l5-1q4 1 2 4 4 1 2 4 1 3-3 4L14 9Q6 11-4 5Z',
     'palm':'M-5-4l7-3 7-9q4-3 6 0l-4 9 16-6q3-1 4 1t-1 3q5-3 6 0t-2 4q4-1 3 2t-4 4L16 9Q5 13-4 6Z',
     'hold':'M-5-5Q2-14 12-14l9 1q4 0 4 4-1 3-6 2l-6 1 2 4 11-1q4 1 3 4 1 3-4 4l-12 3Q3 10-5 5Z',
     'fist':'M-4-5q4-9 13-9l8 1 6 5q3 4 0 6 1 3-3 5-2 4-10 5L-4 5Z',
     'relax':'M-4-6q7-2 12 0l12 4q3 2 1 4l-9-1 13 8q3 3 0 5l-5-2q1 3-3 3l-10-5-11-4Z',
     'stop':'M-4-5Q0-13 3-26q1-5 4-3 2 1 1 6l-1 9 4-16q1-4 4-2l1 4-2 13 4-11q2-4 5-1l-3 16 4-5q4-4 5 0l-8 17Q13 10 0 8Z',
     'cup':'M-5-5q6-9 15-10l12-4q5-1 5 3l-10 7 11-1q5 1 3 5l-9 5q-8 8-20 6Z',
     'flat':'M-5-6q10-3 19-3l15 1q5 0 5 3t-5 3l-6 1 7 2q4 2 1 4l-13 2-21-1Z',
     'pinch':'M-4-4q4-8 10-12l15-5q8-1 7 3l-11 5-4 5 6 2 6-3q5-2 6 1 0 4-8 8l-12 6L-5 5Z',
    }
    if style not in outlines:style='relax'
    marks={'hold':'M16-6l4 1m-5 6 7-1','point':'M14-5l-2 3m8 5 4-1','palm':'M13 1q4-3 8-4m1 3 6-2',
           'stop':'M6-12l3 2m6-3 3 1m-9 11q4-4 8-4','flat':'M17-3l10-1m-10 4 10 1',
           'pinch':'M12-11l3-2m2 12 5-2','cup':'M11 1q5-4 9-5','relax':'M11 3l7 4','fist':'M10-7l3 3m2-6 4 3'}
    return path(outlines[style],skin,colour(shade,.67),1.35)+line(marks[style],shade,1.0)

# head/hip, near and far elbows+wrists, knees+ankles in local full-body coordinates.
# A wrist carries its own hand attitude, independent of its forearm angle.
POSE={
 'ready':  ((0,0),(0,159),((9,111),(25,143),'relax',65),((-22,114),(-18,152),'relax',76),((17,223),(22,288)),((-19,223),(-28,286))),
 'ask':    ((1,-1),(0,158),((26,99),(55,84),'palm',-8),((-24,113),(-5,122),'relax',13),((16,225),(30,288)),((-17,221),(-21,286))),
 'tell':   ((2,-2),(-1,158),((21,112),(75,93),'point',-15),((-23,113),(-10,143),'relax',75),((12,225),(20,288)),((-17,221),(-23,286))),
 'listen': ((3,2),(-2,158),((18,105),(-1,85),'relax',-104),((-26,111),(10,119),'flat',0),((12,223),(16,288)),((-20,222),(-28,286))),
 'lean':   ((25,15),(0,159),((54,106),(82,125),'flat',19),((14,111),(36,130),'hold',19),((24,223),(13,287)),((-20,220),(-43,283))),
 'inspect':((22,22),(-2,162),((38,106),(60,110),'pinch',-15),((12,116),(40,130),'palm',-12),((23,223),(24,288)),((-17,218),(-38,285))),
 'offer':  ((3,0),(-3,158),((34,113),(93,112),'palm',-12),((4,123),(66,135),'flat',-4),((18,226),(30,288)),((-21,219),(-30,286))),
 'receive':((9,5),(-2,160),((30,115),(85,101),'hold',8),((1,120),(67,122),'palm',-10),((21,223),(16,287)),((-21,222),(-41,285))),
 'carry':  ((1,1),(0,158),((29,113),(51,97),'hold',-20),((-8,122),(36,123),'palm',-9),((24,222),(56,281)),((-30,225),(-56,282))),
 'bend':   ((62,75),(0,158),((65,168),(87,214),'hold',45),((29,167),(55,211),'palm',34),((38,216),(17,285)),((-24,218),(-42,282))),
 'crouch': ((39,87),(-4,195),((56,176),(94,189),'point',9),((10,182),(44,204),'palm',0),((61,220),(35,282)),((-24,268),(-67,283))),
 'step':   ((4,-2),(0,157),((22,98),(62,114),'relax',23),((-27,110),(-43,131),'relax',105),((39,210),(61,276)),((-26,226),(-55,281))),
 'dash':   ((35,10),(0,155),((42,91),(78,62),'fist',-42),((-43,107),(-75,89),'fist',-158),((69,174),(115,215)),((-39,223),(-91,202))),
 'brake':  ((-6,4),(-2,157),((28,91),(63,66),'stop',-6),((-20,110),(-48,97),'flat',174),((48,219),(83,278)),((-24,231),(-42,283))),
 'seat':   ((0,17),(-2,167),((22,121),(64,130),'palm',0),((-18,124),(10,145),'relax',28),((64,174),(75,256)),((28,190),(39,255))),
 'type':   ((14,16),(1,167),((41,122),(75,117),'flat',12),((9,119),(49,123),'point',14),((68,178),(75,254)),((36,188),(44,255))),
 'push':   ((13,11),(0,160),((39,111),(80,102),'hold',6),((5,114),(62,107),'hold',10),((24,220),(60,282)),((-35,221),(-50,285))),
 'reach':  ((10,-2),(1,158),((45,74),(88,43),'pinch',-35),((-23,118),(6,146),'relax',42),((18,219),(11,284)),((-23,216),(-46,279))),
 'lift':   ((10,35),(-1,172),((38,143),(73,149),'hold',13),((4,146),(54,157),'palm',0),((48,219),(18,283)),((-19,220),(-43,281))),
 'press':  ((9,18),(-1,168),((38,124),(86,106),'point',-17),((-12,124),(12,144),'relax',13),((62,178),(74,255)),((29,188),(40,255))),
 'ear':    ((6,1),(0,159),((34,82),(0,25),'cup',-137),((-23,116),(-3,141),'relax',55),((18,222),(22,287)),((-17,222),(-24,286))),
 'delight':((-3,1),(0,160),((39,75),(50,32),'palm',-70),((-38,75),(-49,44),'palm',-113),((16,224),(29,287)),((-19,221),(-32,285))),
 'sceptic':((1,5),(-4,159),((16,110),(17,39),'pinch',-112),((-25,110),(17,118),'flat',0),((16,222),(12,285)),((-22,221),(-37,285))),
 'secure': ((-2,1),(1,157),((27,108),(37,90),'hold',-45),((-15,121),(27,118),'palm',-3),((18,222),(34,286)),((-15,222),(-21,288))),
}

def shoe(a,role,raised=False):
    x,y=a;skin,shade,hair,h,top,btm,*_=iso(role)
    b=cloth('M-11-8l15-1 6 4 17 6q7 2 5 8-19 5-44 0Z',colour(btm,.66),1.8)
    b+=line('M-9 7q18 3 37 0',PAPER,1.9)+line('M4-3l5 3m0-3 5 3',STEEL,1.2)
    return g(b,x,y,1,-12 if raised else 0)

def wardrobe(role,head,hip,back=False):
    skin,shade,hair,h,c,trouser,style,_=iso(role);hx,hy=head;px,py=hip
    # Coat cut follows the actual spine. The forward placket and pockets stay
    # registered to the garment as the actor bends, sits or reaches overhead.
    x=hx-2;y=hy+41
    lateral,vertical=px-x,py-y
    rotation=degrees(atan2(-lateral,vertical));dx=0;dy=hypot(lateral,vertical)
    # Both hem corners are tied to the pelvis. This keeps the back seam
    # continuous when the shoulders swing far in front of the hips.
    outline=(f'M-20 5Q-9-7 8-6l18 9q8 11 7 29 '
             f'Q{dx+28} {dy*.7} {dx+29} {dy-2} '
             f'Q{dx+5} {dy+8} {dx-25} {dy} '
             f'Q{dx-23} {dy*.60} -23 29Q-25 11-20 5Z')
    b=cloth(outline,c,2)
    b+=path(f'M-20 10q7 19 13 22L{dx-11} {dy+1}l-13-1Q{dx-21} {dy*.62} -23 27Z',colour(c,.84),w=0)
    if style in ('jacket','cardigan','work','vest'):
        b+=path(f'M-4 0l13 25 14-23-10-5Z',CREAM,w=0)
        b+=line(f'M-10 1l10 23 7-2 5 7 {dx+11} {dy-2}',colour(c,.59),1.8)
        if style in ('work','vest'):b+=path('M-12 29l17 1-1 16-15-3Z',colour(c,.82),INK,1)+line('M-11 32l13 1',PALE,.8)
        b+=line(f'M{dx-17} {dy-26}l11-3m15 0 11-2',colour(c,.68),1.6)
        for i in range(3):b+=el(8+(dx+2)*i/3,35+(dy-48)*i/3,1.4,1.5,GOLD)
    elif style=='shirt':
        b+=path('M-12-2l10 16 9-9 8 5 9-11-13-4Z',colour(c,1.18),INK,1.4)+line(f'M9 8L{dx+13} {dy-2}',colour(c,.74),1.35)
    else:
        b+=path('M-13-2q12 20 36 0l-4-5q-18 10-28 0Z',colour(c,.75),w=0)
        for i in range(9):
            xx=dx-21+i*5;b+=line(f'M{xx} {dy-8}l1 8',colour(c,.79),1)
    b+=line(f'M{dx-22} {dy-9}q20 5 44-1',colour(c,1.17),1.25)
    return g(b,x,y,1,rotation)

def draw_arm(role,shoulder,node,light=1):
    skin,shade,_,_,shirt,_,sleeve,_=iso(role);elbow,wrist,handpose,ang=node
    shirt=colour(shirt,light);skin=colour(skin,light)
    # The sleeve ends in a cuff perpendicular to the distal arm, then the
    # wrist and gesture continue on their own line of action.
    length=.48 if sleeve in ('shirt','vest') else .86
    cuff=tuple(elbow[i]+(wrist[i]-elbow[i])*length for i in range(2))
    b=ribbon(shoulder,elbow,wrist,10,8,5.2,skin,1.45)
    b+=ribbon(shoulder,elbow,cuff,13.5,10.6,8.4,shirt,1.6)
    vec=(wrist[0]-elbow[0],wrist[1]-elbow[1]);z=hypot(*vec) or 1;normal=(-vec[1]/z,vec[0]/z)
    top=tuple(cuff[i]+normal[i]*7 for i in range(2));end=tuple(cuff[i]-normal[i]*7 for i in range(2))
    b+=polyline([top,end],colour(shirt,1.25),1.8)+g(hand(role,handpose),*wrist,.85,ang)
    return b

def actor(role,pose='ready',expression='listen',gaze='other',view='three',tilt=0):
    hp,hip,near,far,leg1,leg2=POSE[pose]
    skin,shade,_,_,top,pants,_,_=iso(role); hx,hy=hp;px,py=hip
    b=''
    for i,(knee,ankle) in enumerate((leg2,leg1)):
        seat=(px+(-10 if i==0 else 12),py-3)
        b+=ribbon(seat,knee,ankle,14,10.7,7.2,colour(pants,.79) if not i else pants,1.65)
        b+=polyline([(knee[0]+4,knee[1]+7),(ankle[0]+4,ankle[1]-5)],colour(pants,1.22),1.15)
        b+=shoe(ankle,role,pose in ['step','dash','carry'] and not i)
    trunk=atan2(hx-2-px,py-hy-41)
    def socket(lateral):
        return (hx-2+lateral*cos(trunk)-15*sin(trunk),
                hy+41+lateral*sin(trunk)+15*cos(trunk))
    b+=draw_arm(role,socket(-14),far,.86)
    b+=g(path('M-10 16l20 1 2 25 10 4-13 14-15-4-11-9 7-5Z',skin,INK,1.4)
         +path('M-9 20l19 2 1 12q-13 2-20-9Z',shade,w=0),hx,hy)
    b+=wardrobe(role,hp,hip)
    b+=g(face(role,expression,view,gaze),hx,hy+8,.76,tilt+(9 if pose in ('bend','crouch') and gaze=='down' else 0))
    b+=draw_arm(role,socket(11),near)
    return b

def seated(role,pose='seat',expression='listen',gaze='other',tilt=0):
    wheel=''
    for x,y,r in [(-9,226,58),(93,269,19)]:
        wheel+=el(x,y,r,r,INK,2)+el(x,y,r-6,r-6,CREAM,2,STEEL)
        for j in range(12):
            a=j*pi/6;wheel+=line(f'M{x} {y}l{num((r-6)*sin(a))} {num((r-6)*cos(a))}',STEEL,1.1)
        wheel+=el(x,y,4,4,DARK,1)
    wheel+=line('M-56 111l9 73 82 11 30 58 36 1m-80-65-47 37m-25-101-9-7',INK,5)
    wheel+=path('M-50 147l11 40h70l-2-10-58-5-4-29Z',CORAL,INK,2)+line('M63 257h36',DARK,6)
    b=actor(role,pose,expression,gaze,tilt=tilt)
    # Near push rim, rear rail and handrail remain visible outside the rider.
    return wheel+b+path('M-51 216q0-28 26-40', 'none',STEEL,4)+line('M-43 165h42',INK,5)

def bust(role,expression='listen',gaze='other',gesture='ask',angle=0,side=1,view='three'):
    skin,shade,hair,h,top,_,style,_=iso(role)
    # Portraits have a finished die-cut shoulder line and a soft lapel fold.
    b=path('M-9 16l22-1-1 24 17 8-9 18-36 3-9-22 16-7Z',skin,INK,1.3)
    b+=path('M-10 25q12 7 22-1v6q-14 9-21 2Z',shade,w=0)
    b+=cloth('M-19 40l14 7 17-8 19 5q18 9 30 48l7 49q-40 17-132-2l10-55q4-27 18-35Z',top,1.9)
    if style in ['jacket','work','vest','cardigan']:
        b+=path('M-12 40l14 27 15-28-12 4Z',CREAM,INK,1)+line('M-14 42l8 25 6-2 6 7 4 64',colour(top,.64),1.8)
        b+=line('M-36 111l22-4m42-14 18-5',colour(top,.70),1.6)
    elif style=='shirt':b+=path('M-17 42l13 16 9-10 10 7 7-15-15 3-9 2Z',colour(top,1.2),INK,1.25)+line('M4 50l8 87',colour(top,.7),1.5)
    else:b+=line('M-14 43q13 19 33-2',colour(top,.7),4)
    # A far sleeve hangs from the shoulder and returns across the waist.
    # Cut the silhouette to a tapered cuff; its lower hand tucks near the hem.
    b+=draw_arm(role,(-20,54),((-47,104),(-41,129),'relax',38),.88)
    b+=line('M-31 75q-9 13-10 22m38 39q12 3 18 0m27-14q9-3 12-8',colour(top,.79),1.22)
    b+=g(face(role,expression,view,gaze),0,0,1,angle)
    # A raised hand enters from the actor's own shoulder; it remains connected
    # even when this portrait is placed on a transparent plate.
    poses={
      'ask':((40,86),(48,73),'palm',-64),'tell':((43,66),(57,37),'point',-33),
      'sceptic':((35,86),(18,36),'pinch',-119),'ear':((36,70),(-9,19),'cup',-111),
      'delight':((44,78),(47,49),'palm',-66),'focus':((43,89),(41,103),'hold',62),
      'relief':((38,101),(4,78),'flat',-151),'read':((37,78),(55,83),'hold',-15),
      'touch':((28,89),(44,101),'flat',-1),'alert':((47,67),(54,38),'stop',-18),
    }
    if gesture in poses:b+=draw_arm(role,(21,55),poses[gesture])
    return b

def near_shoulder(role):
    skin,shade,hair,h,shirt,*_=iso(role)
    head=cloth('M-48-34q-7-27 17-43 32-18 59 1 19 13 19 35l-3 20-10 19-15 11-25 3-24-13Z',hair,1.7)
    if h in ('coils','shortcoils','puff'):
        for ix,iy,rr in [(-43,-38,8),(-44,-50,7),(-39,-60,8),(-29,-69,9),(-15,-75,10),(0,-77,9),(15,-72,9),(29,-65,9),(38,-55,7)]:
            head+=el(ix,iy,rr,rr,hair,1.0,hair)
        head+=line('M-27-63q4-6 9-3m4-2q5-6 10-2m8 2 6 1',colour(hair,1.38),1.2)
        if h=='puff':head+=el(-40,-63,17,17,hair,1.4)
    elif h in ('knot','silver'):head+=el(-42,-51,15,14,hair,1.5)+line('M-53-54q4-9 11-7',colour(hair,1.2),1.2)
    elif h=='bob':head+=cloth('M-46-42l-3 35-11 23q38 15 68 2l11-7-32-24Z',hair,1.1)
    elif h=='braid':
        for i in range(6):head+=el(-28+i*1.6,-2+i*8,6.9-i*.45,7,hair,1)
    elif h=='cap':head+=cloth('M-49-49q2-24 22-34 27-16 51-1 13 5 19 22l17 11-17 1q-37-13-90 10Z',DARK,1.6)
    else:head+=line('M-35-60q16-16 35-14m3 2q14 1 25 10',colour(hair,1.34),1.5)
    return (path('M-2 13l28-11 2 29 12 9-14 16-29-9Z',shade,INK,1.5)+head
            +el(34,-9,6,10,shade,1.5)+line('M32-10q3-5 5 0',skin,1.2)
            +cloth('M-17 31l23 9 19-10q24 2 37 27l23 72q-81 21-156-5l2-36q9-43 52-57Z',colour(shirt,.80),2)
            +path('M-18 30l22 8 19-10 11 7-23 14-33-8Z',colour(shirt,.94),INK,1.1)
            +line('M44 53q12 19 15 42m-98-23q-15 17-19 39',colour(shirt,1.15),1.4))
def wheel_badge():
    b=el(0,0,27,27,BRASS,2)+el(0,0,20,20,CREAM,1.5)
    for i in range(12):
        a=i*pi/6;b+=g(rect(-3,-34,6,11,BRASS,1,1),0,0,1,i*30)
    b+=el(0,0,11,11,TEAL,2)+line('M-17 5l8-3m16-5 8-3M0-18v7m1 22 2 6',BRASS,2)
    return b
def object_art(name,state=0):
    if name=='gear':
        return g(wheel_badge(),-17,6,1,10)+g(wheel_badge(),25,-13,.62,-10+state*17)+line('M-10-37q15-9 25-2',RUST,2)
    if name=='relief':
        b=path('M-56 13l75-32 49 26-78 37Z',PAPER,INK,2)+path('M-56 13v8l46 29v-6ZM-10 44l78-37v8l-78 35Z',BRASS,INK,1.8)
        for i in range(4):
            k=1-i*.20;b+=g(path('M-40 6q12-12 23-12-2-11 13-10 12-13 27-4 15 3 17 12 10 10-3 14-35 17-69 12Z',[PALE,'#9ba985','#cab782',GOLD][i],RUST,1),i*2,-i*3,k)
        return b
    if name in ('star','map','fares','captions','ledger','schoolbook','clipboard','photos','route','notice'):
        if name=='star':
            b=rect(-50,-37,100,74,DARK,4,2)+rect(-46,-33,92,66,'none',2,1,PAPER)
            stars=[(-31,12),(-20,-8),(-6,-2),(7,-24),(19,-11),(31,-16)]
            b+=polyline(stars,PALE,1.6)
            for i,(x,y) in enumerate(stars):b+=el(x,y,2+(i%2),2+(i%2),GOLD)
            return b
        if name in ('map','route'):
            b=path('M-54-24l35-9 34 9 38-8-2 60-36 11-35-10-37 9Z',CREAM,INK,2)
            b+=path('M-18-30l32 8v57l-34-9Z',PAPER,w=0)+line('M-48 18q16-19 27-8t28-6q14-17 36-15',BLUE,4)
            b+=line('M-45-13l27 10 18-9 23 16 20 1',CORAL,3)+el(22,4,5,5,'none',2,RED)+line('M-20-26v48m34-41v48',BRASS,1)
            return b
        if name in ('fares','captions','notice'):
            b=rect(-52,-31,104,62,DARK,4,2)+rect(-47,-26,94,52,'#32615c',2)+rect(-44,-22,88,13,GOLD,1)
            b+=txt('PLATFORM' if name!='notice' else 'STEP-FREE',-4,-12,6.5)+txt('02' if name in ('fares','captions') else 'LIFT',6,15,23,CREAM)
            return b+line('M-36 9h14m-6-4 6 4-6 4',CREAM,1.8)
        if name=='ledger':
            b=rect(-52,-34,104,68,TEAL,3,2)+path('M-48-29q24-5 49 4 25-9 48-4v57q-26-3-48 5-27-8-49-6Z',CREAM,INK,1.5)+line('M1-25v57',BRASS,1.2)
            for j in range(5):
                y=-18+j*9;b+=line(f'M-41 {y}h34m16 0h31',STEEL,.8)
            return b+el(24,0,12,6,'none',2,CORAL)
        if name=='schoolbook':
            return cloth('M-35-40l62-7 9 83-64 9q-8-2-9-8Z',TEAL,2)+path('M-31 35l65-8 1 7-64 9Z',CREAM,INK,1.2)+line('M-25-35l5 62',PALE,1.5)+rect(-15,-17,32,13,CREAM,2)+line('M-10-10h22',TEAL,1.5)
        if name=='clipboard':
            b=rect(-41,-43,82,91,BRASS,4,2)+rect(-35,-36,70,77,CREAM,2)+rect(-16,-47,32,13,STEEL,3,1)
            for j in range(4):b+=rect(-25,-17+j*12,6,6,'none',1,1,STEEL)+line(f'M-12 {-14+j*12}h32',STEEL,1.2)
            return b+line('M-25-2l3 3 7-9',TEAL,2)
        b=rect(-50,-31,66,64,CREAM,2,2)+rect(-46,-27,58,44,BLUE,1)+poly([(-46,13),(-22,-8),(9,11)],TEAL,1)
        b+=g(rect(-15,-22,59,61,CREAM,2,2)+rect(-10,-17,49,40,BLUE,1)+poly([(-9,19),(6,1),(22,15),(31,5),(38,18)],TEAL,1),8,-1,1,8)
        return b
    if name in ('cup','small-cup'):
        k=.79 if name=='small-cup' else 1
        b=path('M17-13q29-10 31 9 0 18-29 22l-1-10q19-3 20-11 0-7-16-4Z',GOLD,INK,2)
        b+=path('M-33-19q25-7 58-1l-4 38q-2 9-13 11-22 5-33-3Z',TEAL,INK,2.3)+el(-4,-19,29,8,CREAM,1.7)+el(-4,-18,23,4.5,'#73523c')
        return g(b,0,0,k)
    if name in ('parcel','crate'):
        col=BRASS if name=='crate' else '#ca9c66'
        b=path('M-50-15l59-22 43 18-59 24Z',PAPER,INK,2)+path('M-50-15L-7 5v43l-43-18Z',col,INK,2)+path('M-7 5l59-24v44L-7 48Z',GOLD,INK,2)
        if name=='parcel':return b+path('M-31-23l10-4 43 18-11 5Z',CREAM,INK,1)+path('M11-4l11-5v18L11 14Z',CREAM,INK,1)+line('M-39 6l13 7m-13-2 12 6',RUST,1)
        return b+line('M-46-6l33 43m4 0 53-47m-48 17v31m44-46v34',RUST,4)+line('M-46 13l33 14M0 19l45-17',BRASS,2)
    if name=='baton':return g(rect(-53,-8,106,16,CORAL,7,2)+rect(-39,-5,14,10,PAPER,2)+line('M-14-4h49',LIGHT,1.6),0,0,1,-8)
    if name=='tray':
        b=path('M-59 8l77-21 42 19-80 25Z',STEEL,INK,2)+path('M-59 8v8l39 24 80-25V6l-80 25Z',PALE,INK,1.5)
        for i in range(3):
            x=-29+i*23;y=0-i*4;b+=rect(x,y-23,13,29,'url(#glass)',4,1.5)+rect(x-1,y-25,15,6,TEAL,2,1)+rect(x+2,y-3,9,7,CORAL,2)
        return b
    if name=='button':
        return rect(-30,-42,60,84,STEEL,7,2)+el(0,2,21,21,CREAM,2)+el(0,2,15,15,TEAL,1.5)+path('M-5-7l10 9-10 9Z',CREAM,w=0)+el(0,-29,3,3,GOLD)
    if name=='cane':
        return g(line('M-60-33l115 67',INK,5)+line('M-57-31l110 64',CREAM,3)+line('M22 15l14 8',CORAL,3)+el(56,36,5,3,DARK,1),0,0,1)
    if name=='clock':
        b=cloth('M-36 35v-50q0-28 36-32 35 4 36 33v49Z',BRASS,2)+el(0,-6,27,27,CREAM,2)
        for j in range(12):
            a=j*pi/6;b+=line(f'M{num(19*sin(a))} {num(-6-19*cos(a))}l{num(4*sin(a))} {num(-4*cos(a))}',INK,1.2)
        return b+line('M-11-14L0-6l9-14',INK,2)+el(0,-6,2,2,RED)
    if name=='seed':
        return path('M-30 10h60l-8 33h-42Z',CORAL,INK,2)+rect(-33,5,66,11,RUST,2,1.5)+line('M1 6q3-19 0-36',TEAL,3)+path('M0-12q-27 2-30-19 22-1 30 19Zm2-10q4-23 27-19-1 18-27 19Z',TEAL,INK,1.5)
    raise KeyError(name)

def prop(item,x,y,k=1,angle=0,state=0):return g(object_art(item,state),x,y,k,angle)

def close_hand(role,mode):
    """A hand and cuff approaching the contact point (0,0) from screen left."""
    skin,shade,_,_,sleeve,*_=iso(role);edge=colour(shade,.70);glow=colour(skin,1.10)
    shapes={
      'point':'M-165-18l36 0q20-3 37-21 14-14 31-14 12-1 19 5l42 30q8 6 3 12-3 6-12 2l-36-17 7 12q7 11 0 15 6 9-1 15-1 8-8 10-11 10-29 6l-28-7-23 5-25 12Z',
      'offer':'M-166-5l43-4q23-7 39-20l16-16q7-7 14-3 6 5 0 11l-14 15 39-10q12-3 17 1 2 2 0 5l14-5q8-1 10 4 3 6-5 11l-6 3q10-1 12 5 2 5-8 10l-36 15q-20 9-42 6l-20-1q-18 1-22 8l-30 16Z',
      'grasp':'M-165-14l45-1q15-2 30-15l30-18q12-6 25-2l22 7q12 4 10 11-1 7-12 6l-25-5-16 14 21 2 24-9q11-3 14 4 3 7-7 12-6 4-15 7 8 0 10 5 4 5-5 10-3 5-14 8-16 8-34 5l-16-3-23 7-28 14Z',
      'pinch':'M-168-14q42 4 58-10l28-26q10-9 26-11 18-3 32 7l22 17q11 8 5 15-5 6-15-1l-23-13-18 17 13 21 25-6q10-2 13 4 1 7-9 11l-29 12q-12 5-22 0l-23-10-17 3-37 20Z',
      'release':'M-164-11l37-4q20-4 37-18l21-22q7-7 13-3 6 5 0 13l-8 12 40-26q7-4 11 0 3 5-2 10l-19 16 29-13q8-3 11 3 2 5-4 9l-27 16 22-6q9-2 11 4 2 6-6 10l-26 11 17-1q8-1 9 5 0 5-8 7l-43 12q-14 4-30 1l-23-3-31 16Z',
      'flat':'M-164-16l45 1q17-1 38-9 20-7 42-4l32 4q10 2 9 8-1 4-8 5l15 2q9 1 8 8 0 5-11 6l-10 1q7 1 8 6 1 5-10 7l-32 4q-17 2-40-1l-26-3-23 9-24 13Z',
    }
    mode=mode if mode in shapes else 'grasp'
    b=path(shapes[mode],skin,edge,2.6)+path(shapes[mode],'url(#fibre)',w=0)
    seams={
        'point':'M-45-22q9 1 15 7m-7 8q-8 2-9 6m9 7q-9 3-14 1m11 9q-7 3-16 0m-10-35q-5 14 4 24',
        'offer':'M-70-17q-2 10-17 19m31-7q13 1 28-6m5-6 19-8m-20 16 18-7m-20 17 15-5',
        'grasp':'M-63-15q-7 10 1 18m21-33q4 6 8 7m-2 21 15-5m-14 14 15-5m-21 15 12-3',
        'pinch':'M-54-37q8-7 15-7m-3 38q6 0 9 5m-28-9q-4 13 8 24m3-58 11 1',
        'release':'M-68-15q-6 11-16 15m33-18 12-7m-8 15 11-5m-9 14 9-3m-4-31 8-6',
        'flat':'M-58-11q18 1 38 2m-29 7 31 1m-27 9 20-1m-70-15q-7 13-20 18'}
    b+=line(seams[mode],shade,1.8)+line('M-128-5q13 0 23-7m1 30q11-4 19-4',shade,1.5)
    nail={
        'point':'M-10-16q5-1 9 3 5 5 1 8-5 0-11-5Z',
        'offer':'M-4-18q8-4 11-1 0 4-10 7Z',
        'grasp':'M-18-37q7 0 12 4 3 4-2 6l-11-3Z',
        'pinch':'M-8-32q8 2 12 9l-5 3-10-8Z',
        'release':'M-8-45q6-7 10-5 3 4-5 9Z',
        'flat':'M-9-19l9 1q7 2 6 5l-15-1Z'}
    b+=path(nail[mode],glow,shade,1.2)
    b+=cloth('M-182-28l43 4 11 68-40 14-18-69Z',sleeve,2)+line('M-144-18l10 56m-15-54 10 57',colour(sleeve,1.38),1.8)
    return b

def insert(item,giver,taker,mode='inspect',variant=0):
    # Contact X stays at the same anchor for the giver, grip and release cuts.
    # Object is layered over the far palm and under the near fingers.
    dz=0 if mode!='released' else 20
    scale={'baton':1.55,'crate':1.57,'parcel':1.6,'tray':1.58,'seed':1.62,'cane':1.50}.get(item,1.64)
    cx=256+dz;cy=252
    left=('offer',-8) if mode in ('exchange','cradle','map') else ('release',-17) if mode=='released' else ('grasp',-7)
    right=('grasp',16) if mode in ('exchange','released') else ('pinch',26) if mode in ('turn','cradle') else ('point',28)
    if mode=='cross':
        left=('grasp',-30);right=('offer',7)
    elif mode=='touch':
        left=('flat',-12);right=('point',27)
    b=g(close_hand(giver,left[0]),203+dz*.2-(29 if mode=='released' else 0),cy+17,1.04,left[1])
    b+=prop(item,cx,cy,scale,-7 if mode in ('cross','exchange') else 0,state=variant)
    b+=g(close_hand(taker,right[0]),314+dz,cy+(11 if mode in ('exchange','released') else -6),1.03,right[1],-1)
    # A foreground thumb crossing the object edge indicates an opposed grip.
    if mode in ('exchange','released','cross','cradle'):
        skin,shade,*_=iso(taker)
        d='M24 13Q12-1-1-3q-10-2-11 4-1 7 8 12l14 9 12 4'
        b+=g(path(d,skin,colour(shade,.74),1.8)+path('M-8 1q6-1 12 3L2 9q-7-1-9-5Z',colour(skin,1.13),shade,1),317+dz,cy+2,.96,14)
    return b

def bench(name,x=256,y=311,k=1):
    width={'counter':207,'table':195,'worktop':215,'plinth':109,'desk':198,'rail':237,'cafe':142}.get(name,181)
    if name=='plinth':
        return g(path('M-56-6l90-10 24 10-89 13Z',CREAM,INK,2)+path('M-56-6l25 13v95l-25-16Z',BRASS,INK,1.7)+path('M-31 7l89-13v94l-89 14Z',PAPER,INK,1.7),x,y,k)
    b=path(f'M{-width/2-3} -4l{width-16} -8 24 9 {-width} 9Z',PAPER,INK,2)
    b+=path(f'M{-width/2-3}-4l8 10 {width} -9v8l{-width} 9-8-10Z',BRASS,INK,1.5)
    if name in ('desk','counter','rail'):
        b+=path(f'M{-width/2+7} 14l{width-13} -8-4 78-12 3-2-63{-width+53} 6 4 61-12 2Z',TEAL,INK,1.5)
    elif name=='cafe':
        b+=rect(-6,10,12,81,STEEL,3,1.7)+el(0,93,43,6,DARK,1)
    else:
        for xx in [-width*.39,width*.38]:b+=path(f'M{xx} 12l9-1 4 86-9 2Z',DARK,INK,1.5)
    return g(b,x,y,k)

def equipment(name,state=0):
    if name=='shelf':
        b=rect(-44,-92,89,191,BRASS,4,2)
        for j in range(3):
            y=-80+j*53;b+=rect(-35,y,70,46,'#5e695e',1,1)
            for i in range(4 if j!=1 else 2):
                xx=-32+i*11;b+=g(rect(0,0,9,32+(i%3)*3,[TEAL,CREAM,CORAL,GOLD][i],1,1)+line('M2 6h5',LIGHT,.8),xx,y+12,1,(i==3)*5)
        return b
    if name in ('door','hatch'):
        if name=='hatch':
            return rect(-54,-52,109,110,STEEL,5,2)+rect(-45,-43,90,83,DARK,4,2)+path('M-48-44l76-35 33 17-16 21Z',TEAL,INK,2)+rect(-50,39,100,10,BRASS,1,2)
        b=rect(-45,-123,15,240,STEEL,2,2)+rect(-40,-126,104,13,STEEL,2,2)+rect(53,-121,12,236,STEEL,2,2)
        if state in (0,1):b+=rect(-28,-110,79,223,TEAL,1,2)+rect(-21,-101,63,100,'url(#glass)',3,2)+line('M30 14v17',CREAM,4)
        else:b+=path('M-27-110l23-16v222l-23 15Z',TEAL,INK,2)+line('M-12 4v19',CREAM,3)
        b+=rect(67,-18,14,24,STEEL,2,1.2)+el(74,-7,4,4,GOLD,1)
        return b
    if name=='pram':
        b=line('M-80-108l13 5 35 101 46 39 31 16m-78-47 11 25-9 24m1-15L23 8',DARK,5)
        b+=line('M-85-110l17 6',RUST,7)
        b+=path('M-30-25q19 9 32 0l26-12 10 35-9 28q-32 18-61-1Z',TEAL,INK,2.4)
        b+=path('M-25-22q-6-20 11-23 8-3 14 7l12 18-22 6Z',CREAM,INK,1.4)
        b+=path('M2-24Q-9-57 12-68q26-13 45 20L34-25Z',CORAL,INK,2.1)+line('M14-67q17 16 18 39',PAPER,1.7)
        b+=path('M-27 17q24 8 55-6l-4 14q-27 15-49 0Z',colour(TEAL,.78),INK,1.4)
        for xx in [-29,48]:b+=el(xx,55,13,13,INK,1.5)+el(xx,55,7,7,STEEL,1.5)+el(xx,55,2.5,2.5,BRASS,1)
        return b
    if name=='crate-post':return rect(-11,-110,22,225,TEAL,2,2)+line('M-4-103v207',PALE,2)+rect(-20,103,42,10,STEEL,1,2)
    if name=='rack':
        return rect(-54,-50,110,90,PAPER,2,2)+rect(-46,-44,94,73,'#665d4b',0,1)+g(object_art('clock'),0,-1,.65)+path('M55-49l34-11v87L55 40Z',BRASS,INK,2)
    if name=='bus-step':
        return path('M-78-14l126-13 38 18-126 16Z',PAPER,INK,2)+path('M-40 7L86-9V9L-40 27-78 5v-19Z',STEEL,INK,2)+path('M-39 12l77-12 25 10-80 14Z',GOLD,INK,1.6)
    raise KeyError(name)

def place_actor(role,x,ground,pose,expr='listen',face_to=1,scale=1,gaze='other',view='three',tilt=0,chair=False):
    height=284 if chair else 297
    draw=seated(role,pose,expr,gaze,tilt) if chair else actor(role,pose,expr,gaze,view,tilt)
    return g(draw,x,ground-height*scale,scale,0,face_to)
def on_hand(item,role,x,ground,pose,scale=1,side=1,near=True,k=.6,dx=0,dy=0,angle=0):
    node=POSE[pose][2 if near else 3];wx,wy=node[1]
    contact=(x+side*(wx+10)*scale+dx,ground-(297-wy)*scale+dy)
    return prop(item,*contact,k*scale,angle)

def reverse(speaker,listener,expression,gesture,gaze='other',tilt=0,view='three',right=True):
    # Keep the subject's nose toward their partner across the established axis.
    if right:
        return g(bust(speaker,expression,gaze,gesture,tilt,view=view),319,190,1.79,0,-1)+g(near_shoulder(listener),97,298,1.40,-5,1)
    return g(bust(speaker,expression,gaze,gesture,tilt,view=view),191,190,1.79)+g(near_shoulder(listener),410,299,1.40,5,-1)

def local_portrait(role,expression,gesture,gaze='other',tilt=0,face_to=1,item=None):
    b=g(bust(role,expression,gaze,gesture,tilt),242 if face_to>0 else 270,170,1.95,0,face_to)
    if item:
        right=face_to>0
        h_x,h_y=(350 if right else 162),343
        b+=g(hand(role,'palm'),h_x-13*face_to,h_y+18,1.25,-16,face_to)
        b+=prop(item,h_x,h_y,1.04,-8*face_to)
        b+=g(hand(role,'hold'),h_x-23*face_to,h_y+14,.77,-9,face_to)
    return b

def entry(bid,sequence,state,title,tags,body,kind='cutout'):
    close_hands={
        'parcel-pass-exchange','mug-pass-handle','mug-pass-release','relay-baton-grip',
        'specimen-tray-steady','shelf-return-slot','map-fold-trace','map-fold-fold',
        'chair-door-open','cane-crossing-probe','low-help-desk-choose','caption-platform-read',
        'photo-compare-compare','sound-location-open','shared-discovery-sprout',
    }
    portraits={'relay-baton-wait','shelf-return-check','map-fold-stow','cane-crossing-listen',
               'low-help-desk-ask','caption-platform-direct','photo-compare-doubt',
               'sound-location-listen','shared-discovery-look'}
    if state=='evidence' or bid in close_hands:shot_words='hands fingers close-up object evidence detail insert'
    elif state in ('response','reverse') or bid in portraits:shot_words='character actor person face portrait expression gaze eyeline'
    elif bid in ('chair-door-threshold','pram-kerb-wheel'):shot_words='mobility wheel close-up clearance detail insert'
    else:shot_words='character actor person full-body action blocking staging'
    words=[sequence,state,*tags.split(),*shot_words.split(),*sequence.split('-')]
    w,h=(720,1280) if kind=='scene' else (512,512)
    return {'id':'beat-'+bid,'title':title,'sequence':sequence,'state':state,'kind':kind,'tags':list(dict.fromkeys(word.lower() for word in words)),
            'svg':f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{escape(title)}</title>{DEFS}{body}</svg>'}
def a_rail_response(role):
    return (g(bust(role,'relief','other','relief',-4,view='profile'),242,192,1.75)
            +g(object_art('fares'),139,115,.76))
def dialog_entries():
    # Each sequence has a different physical question and uses a different object,
    # person responsible for it and response. Four camera views stay on one axis.
    specs=[
      ('clock-repair','ada','fin','gear','worktop','lean','tell','ask','tell','focus','sceptic','turn',
       ['Apprentice compares the loose wheel at the bench','Watchmaker explains which teeth should mesh','Two hands align the small gear with the larger wheel','Apprentice checks the mesh from above'],'clock gear watchmaker workshop diagnosis'),
      ('relief-tour','eve','chen','relief','plinth','inspect','tell','say','touch','relief','relief','touch',
       ['Visitor locates the raised ridge with the guide','Guide describes the ridge across the visitor’s shoulder','Fingertips follow a raised contour on a tactile model','Visitor recognises the ridge and describes its shape'],'tactile access museum contour visitor guide'),
      ('star-pattern','jo','im','star','rail','ask','reach','say','tell','realise','delight','inspect',
       ['Observers compare the star card with the view above','Astronomer traces an angle with an upturned gaze','One hand holds the chart while another singles out a star','Observer looks up and finds the pattern'],'astronomy outdoors sky observer chart constellation'),
      ('rail-platform','lou','kit','fares','counter','offer','tell','say','tell','relief','relief','touch',
       ['Passenger and clerk check the departure indicator','Clerk confirms the platform while facing the passenger','A pointing finger isolates the platform number','Passenger acknowledges the number and turns to depart'],'rail public transport platform route communication'),
      ('cafe-size','bea','dev','small-cup','cafe','sceptic','offer','ask','ask','joy','relief','cradle',
       ['Customer compares the two cup sizes on the café table','Server asks which size the customer wants','Customer indicates the smaller cup while it is supported','Customer smiles when the smaller cup arrives'],'cafe service choice customer conversation mug'),
      ('ledger-check','hana','ada','ledger','desk','listen','inspect','doubt','sceptic','realise','focus','map',
       ['Two editors find a discrepancy in the open ledger','Editor questions the pencilled total and looks back','Fingers hold the ledger open at the marked entry','Colleague looks down again after spotting the entry'],'office editor paperwork audit discrepancy reading'),
    ]
    for spec in specs:
        seq,left,right,item,fixture,lp,rp,exp,gst,re,rg,mode,titles,tags=spec
        ground=444;scale=.90;x1=136;x2=381
        b=place_actor(left,x1,ground,lp,'ask' if lp=='ask' else 'focus',1,scale,'down',tilt=5)
        b+=place_actor(right,x2,ground,rp,'say',-1,scale,'other',tilt=-3)
        b+=bench(fixture,256,318,.85)+prop(item,248,300,.61,-5)
        if seq=='cafe-size':b+=prop('cup',300,300,.48)
        view=reverse(right,left,exp,gst,'other',-3,right=True)
        answer=local_portrait(left,re,rg,'up' if seq=='star-pattern' else 'down' if seq in ('ledger-check','clock-repair') else 'other',-6,item=item if seq in ('ledger-check','clock-repair','cafe-size') else None)
        if seq=='star-pattern':
            view=g(bust(right,'say','up','tell',-15,view='profile'),279,206,1.62,0,-1)+g(near_shoulder(left),96,310,1.26)
            view+=g(object_art('star'),184,235,.65,-17)
            answer=g(bust(left,'realise','up','delight',-15,view='profile'),233,186,1.88)+g(object_art('star'),146,382,.83,-14)
        elif seq=='relief-tour':
            view+=g(object_art('relief'),227,373,.93)
            answer=g(bust(left,'say','down','touch',8),243,172,1.85)+g(object_art('relief'),337,375,.94)
        elif seq=='rail-platform':
            view=g(bust(right,'say','up','tell',-10,view='profile'),291,217,1.62,0,-1)+g(near_shoulder(left),113,324,1.19)
            view+=g(object_art('fares'),148,132,.82)
            answer=a_rail_response(left)
        elif seq=='clock-repair':
            view+=prop('gear',190,240,.60)
        elif seq=='cafe-size':
            view+=g(object_art('small-cup'),221,306,.71,0,-1)
            answer=local_portrait(left,re,'read','down',3,1,'small-cup')
        elif seq=='ledger-check':
            view+=g(object_art('ledger'),237,391,.68,-4)
        states=[('establish',b),('reverse',view),('evidence',insert(item,left,right,mode)),('response',answer)]
        for (state,body),title in zip(states,titles):yield entry(seq+'-'+state,seq,state,title,tags+' dialogue reaction reverse shot',body)

def beats(seq,tags,rows):
    for state,title,body,*format_ in rows:
        yield entry(seq+'-'+state,seq,state,title,tags,body,*format_)

def sample_hand(role,gesture,contact,scale=1,angle=0,side=1):
    return g(close_hand(role,gesture),*contact,scale,angle,side)

def folding_map():
    # Three-quarter folded accordion with an exposed route on its front flap.
    d=path('M-46-26l25-17 28 13 35-9-2 61L1 36l-22-12-27 12Z',PAPER,INK,2)
    d+=path('M-21-43L7-30 1 36l-22-12Z',BRASS,INK,2)+path('M7-30l34-9-2 61L1 36Z',CREAM,INK,2)
    return d+line('M5 12l13-13 8 5 9-12',RED,3)+line('M-40-10l11 7 4-4m30 27q16-11 28-2',BLUE,2)

def wall_angle(role,x,y,pose,side,k,body_item,dx=0,dy=0):
    return place_actor(role,x,y,pose,'focus',side,k,'down',tilt=4)+on_hand(body_item,role,x,y,pose,k,side,k=.67,dx=dx,dy=dy)

def actions():
    a=place_actor
    def P(n,x,y,k=1,ang=0):return prop(n,x,y,k,ang)
    seq='parcel-pass'; k=.97; floor=447
    yield from beats(seq,'delivery carton acceptance weight grip parcel handover left right',[
        ('collect','Courier reaches down for the taped carton',a('kit',150,452,'bend','focus',1,1.03,'down',tilt=8)+P('parcel',272,383,1.04)),
        ('offer','Courier offers the parcel across to the waiting neighbour',a('kit',135,floor,'offer','say',1,k)+a('lou',383,floor,'receive','focus',-1,k,'down')+P('parcel',257,269,.97)),
        ('exchange','Receiver closes a right-hand grip over the parcel corner',insert('parcel','kit','lou','exchange')),
        ('secure','Neighbour holds the carton against their body while the courier lets go',a('kit',161,floor,'ready','relief',1,.88)+a('lou',340,floor,'carry','relief',1,.92)+on_hand('parcel','lou',340,floor,'carry',.92,1,k=.86,dx=3,dy=4))])
    seq='mug-pass'
    yield from beats(seq,'ceramic cup cafe service right to left handle grasp release',[
        ('request','Customer seated at a café table requests a refill',bench('cafe',270,318,.81)+g(bench('rail',0,0,.40),134,362)+a('bea',147,441,'seat','ask',1,.99,'other')+a('dev',361,444,'ask','listen',-1,.94)+P('cup',260,300,.69)),
        ('present','Server presents the handle towards the customer',a('bea',137,444,'receive','focus',1,.94,'down')+a('dev',369,444,'offer','say',-1,.97)+g(object_art('cup'),256,265,1.0,0,-1)),
        ('handle','Customer hooks fingers in the handle while the server steadies the base',
         sample_hand('dev','offer',(309,282),1,-4,-1)+g(object_art('cup'),260,249,1.72,0,-1)+sample_hand('bea','pinch',(193,247),.94,-12)),
        ('release','Server withdraws the open hand as the customer takes the cup',
         sample_hand('dev','release',(363,221),.72,14,-1)+g(object_art('cup'),229,265,1.64,0,-1)+sample_hand('bea','grasp',(172,261),.83,-16))])
    seq='relay-baton'
    runner=a('jo',131,434,'dash','focus',1,.80,'other',tilt=-3)
    yield from beats(seq,'athletics running hand relay sports acceleration exchange incoming outgoing palm',[
        ('approach','Incoming runner brings the baton into the exchange zone',runner+P('baton',210,233,.55,-24)+a('im',347,434,'brake','focus',1,.79,'back',tilt=-9)+line('M77 422h72m185 0h70',STEEL,2)),
        ('wait','Outgoing runner looks back over the receiving shoulder',
          g(bust('im','focus','back','ask',-12,view='profile'),289,167,1.82)+sample_hand('jo','grasp',(124,346),.62,-20)+P('baton',161,319,.81,-32)),
        ('grip','Opposed hands meet on different ends of the relay baton',insert('baton','jo','im','cross')),
        ('break','Next runner accelerates with the baton held high',a('im',233,467,'dash','focus',1,1.14,'other',view='profile',tilt=-4)+on_hand('baton','im',233,467,'dash',1.14,1,k=.7,angle=-46)+line('M97 439h76m58 0h95',STEEL,1.8))])
    seq='specimen-tray'
    yield from beats(seq,'laboratory technician closed specimen vials transfer tray equipment rack steady hands',[
        ('lift','Technician raises a rack of sealed vials from the workbench',a('chen',147,444,'lift','focus',1,1,'down',tilt=8)+bench('worktop',300,334,.88)+P('tray',247,306,1.06)),
        ('carry','Two technicians coordinate a level handover beside the hatch',g(equipment('hatch'),434,230,.70)+a('chen',121,447,'offer','say',1,.94)+a('hana',368,447,'receive','focus',-1,.94,'down')+P('tray',251,266,.94)),
        ('steady','A receiving palm holds the tray level beneath the sealed vials',sample_hand('chen','flat',(211,275),.90,-14)+prop('tray',253,228,1.63)+sample_hand('hana','offer',(305,275),.90,11,-1)),
        ('dock','Technician slides the rack of vials onto the hatch ledge',g(equipment('hatch'),330,240,1.15)+a('hana',171,446,'offer','focus',1,.96,'down')+P('tray',286,267,.89))])
    seq='shelf-return'
    yield from beats(seq,'library volume filing book shelf hand reach release spine reading',[
        ('pick','Reader bends to retrieve a dropped hardback',a('eve',167,455,'bend','focus',1,1.05,'down',tilt=13)+P('schoolbook',298,388,.77,65)),
        ('check','Reader inspects the volume label before returning it',local_portrait('eve','focus','read','down',10,1,'schoolbook')),
        ('reach','Reader lifts the identified book to the open shelf',g(equipment('shelf'),335,252,1.42)+a('eve',147,447,'reach','focus',1,1.06,'up',tilt=-5)+P('schoolbook',264,184,.79,4)),
        ('slot','Open hand withdraws after the book is placed upright',
          g(equipment('shelf'),302,253,1.69)+P('schoolbook',314,262,.69,-2)+sample_hand('eve','release',(249,263),1.09,-11))])
    seq='map-fold'
    yield from beats(seq,'walkers folded map navigation paper route landmark compare fold stow',[
        ('orient','Walkers open the route map between them',a('fin',138,444,'offer','ask',1,.94,'down')+a('ada',382,444,'inspect','focus',-1,.93,'down',tilt=9)+P('map',253,282,.99,-4)),
        ('trace','One hiker traces a crossing along the printed route',insert('map','fin','ada','map')),
        ('fold','Thumb and forefinger crease the accordion map',
         sample_hand('fin','grasp',(197,269),.91,-13)+g(folding_map(),249,244,1.76,7)+sample_hand('ada','pinch',(296,250),.94,14,-1)),
        ('stow','Walker slips the folded map under the satchel flap',
         g(bust('fin','relief','down','touch',8),254,142,1.84)+path('M213 228l16-8 78 147-13 8Z',RUST,INK,2)
         +cloth('M240 332l87-20 27 82-90 24Z',BRASS,2)+g(folding_map(),297,326,.76,8)
         +cloth('M238 335l83-22 13 28-82 29Z',BRASS,2)+line('M245 341l76-20',PAPER,1.6))])
    seq='doorway-crate';tag='wooden crate cooperative two person carry lift doorway pivot obstacle handling'
    yield from beats(seq,tag,[
        ('lift','Two movers crouch at opposite handles of a wooden crate',a('gio',126,446,'bend','focus',1,.97,'down',tilt=4)+a('kit',383,446,'crouch','focus',-1,.97,'down')+P('crate',254,374,1.02)),
        ('balance','Movers level the crate between their hands',
         a('gio',132,444,'lift','say',1,.99,'down')+a('kit',383,444,'lift','focus',-1,.99,'down')+P('crate',257,305,1.11)),
        ('pivot','Movers pivot the crate past a painted doorpost',g(equipment('crate-post'),337,311,1.04)+a('kit',343,396,'carry','focus',-1,.79,'down')+a('gio',145,446,'offer','focus',1,.93,'other')+P('crate',256,269,.98,10)),
        ('lower','Movers lower the crate to its marked place',path('M174 407l100-30 61 27-100 36Z','none',STEEL,2)+a('gio',133,444,'crouch','focus',1,.97,'down')+a('kit',382,444,'bend','focus',-1,.97,'down',tilt=8)+P('crate',256,383,1.04))])

def beacon(x,y,k=1):
    b=rect(-3,11,7,104,STEEL,1,1)+rect(-17,-37,34,61,DARK,5,2)
    b+=el(0,-22,9,9,'#b57c62',1.4)+el(0,7,10,10,PALE,1.3)
    b+=line('M-2 1l4 2-1 5-4 4m3-7 5 2m-7 2-3 5m6-7 2 6',DARK,1.4)+el(0,0,1.9,1.9,DARK)
    return g(b,x,y,k)

def kerb(x,y,k=1,flat=False):
    if flat:
        b=path('M-103-7l102-17 97 8-99 21Z','#c6bc9f',INK,1.5)+line('M-100-2L-4 11 96-12',STEEL,2)
    else:b=path('M-105-7l100-23 104 11-102 24Z',PAPER,INK,1.8)+path('M-105-7L-3 5l102-24v15L-2 20-105 8Z',STEEL,INK,1.8)
    b+=path('M-80-10l70-16 36 6-67 16Z',GOLD,BRASS,1)
    for row in range(3):
        for i in range(8):b+=el(-70+i*8+row*7,-11-i*1.7+row*1.6,1.3,.86,BRASS)
    return g(b,x,y,k)

def caster():
    b=path('M-34-61l21-6 14 47-9 27-16-6 8-25Z',STEEL,INK,2.5)
    b+=el(2,9,34,34,INK,2)+el(2,9,25,25,'url(#steel)',2)
    for j in range(8):
        ang=j*pi/4;b+=line(f'M2 9l{num(19*sin(ang))} {num(19*cos(ang))}',STEEL,1.3)
    return b+path('M-24-28l14-6 20 38-3 10-9 1Z',TEAL,INK,2)+el(2,8,3,3,BRASS,1)

def white_cane(x1,y1,x2,y2):
    def pos(t):return x1+(x2-x1)*t,y1+(y2-y1)*t
    return polyline([(x1,y1),(x2,y2)],INK,5)+polyline([pos(.10),pos(.97)],LIGHT,3)+polyline([pos(.64),pos(.78)],CORAL,3)+el(x2,y2,4.7,3.3,INK)

def environment(place):
    exterior=place in ('crossing','park')
    ground=878
    b=rect(0,0,720,1280,'#c8d6c4' if exterior else '#d8cfb5')
    if exterior:
        b+=path('M0 278q79-47 154-9 67-70 149-20 72-47 129-8 61-53 131-18 107-35 157-5v94H0Z','#dce2cd',w=0)
        for x,yy,ww,col in [(-24,395,146,'#94a69c'),(93,339,111,'#afbbab'),(222,427,152,'#9cae9f'),(385,323,141,'#899f96'),(539,384,126,'#b4bda7'),(675,324,97,'#91a59b')]:
            b+=rect(x,yy,ww,ground-yy,col)+path(f'M{x-5} {yy}l{ww+8}-7v10l{-ww-8} 6Z',colour(col,.89),w=0)
            for row in range(3):
                for c in range(3):b+=rect(x+17+c*ww*.251,yy+28+row*54,ww*.13,24,colour(col,.88),2)
        b+=rect(0,694,720,183,'#b4bc9e')+path('M0 741q166-42 297-29 153-51 423-20v102H0Z','#829e84',w=0)
        for x in (60,620):
            b+=path(f'M{x} 748l8-185 10 6 4 177Z','#706e56',w=0)
            b+=g(path('M-78 10q-15-40 16-55-4-42 37-51 17-36 50-14 44-1 47 45 34 26 9 53-4 33-47 27-27 18-56 4-34 8-56-9Z','#77977c',w=0)+line('M-36-32q22 9 43 2m9-21q21-4 36 7','#95a886',3),x,570,.96)
        b+=rect(0,812,720,468,'#c7bca2')+path('M0 927l720-83v226L0 1221Z','#96a59d',w=0)+path('M0 916l720-77v12L0 941Z','#e6d8b8',w=0)
        for x in (-150,70,290,510,730):
            b+=path(f'M{x} 1058l84-14 91-91-62 9Z','#d9d4b9',w=0)
        b+=line('M0 1227l720-157','#7d9188',3)
    else:
        b+=rect(0,0,720,190,'#c4c3ab')+path('M0 151l720-37v33L0 185Z',CREAM,w=0)
        for x in (-24,160,344,528,712):
            b+=rect(x,210,152,270,'#78918b',4,3,STEEL)+rect(x+6,216,140,257,'url(#glass)',2)
            b+=path(f'M{x+7} 341l85-122h30l-115 163Z','#b8cfc0',w=0)+rect(x+77,217,5,255,'#839b92')+rect(x+6,359,140,5,'#82998e')
        b+=rect(0,531,720,252,'#a0aea0')+rect(0,533,720,12,'#6e8a7e')+rect(0,766,720,19,'#758e82')
        for x in range(10,720,91):b+=rect(x,558,71,179,'none',4,1.7,'#8d9f8e')
        b+=rect(0,785,720,495,'#c6bea6')
        for y in (812,867,947,1067,1228):b+=line(f'M0 {y+8}L720 {y-16}','#a7a895',2)
        for x in (-720,-230,125,570,910,1370):b+=line(f'M340 785L{x} 1280','#adb09b',2)
        if place=='platform':
            b+=path('M0 981l720-61v34L0 1038Z',GOLD,w=0)
            for i in range(33):b+=el(i*23,997-i*2.15,4,2.4,BRASS)
            b+=g(object_art('captions'),532,181,2.4)+line('M438 111V50m191 50V42',DARK,5)
        if place=='desk':
            b+=rect(513,509,152,100,PAPER,2,2,STEEL)+rect(522,518,14,82,TEAL)+line('M549 536h94m-94 17h72m-73 18h84',STEEL,3)
    b+=rect(0,0,720,1280,'url(#fibre)')
    return b

def stage(place,body):
    return environment(place)+g(body,-72,63,1.69)

def chair_contact(role,pose,state='focus',x=172,floor=451,k=1,side=1):
    return place_actor(role,x,floor,pose,state,side,k,'other' if state=='say' else 'down',chair=True)

def desk_clerk(x=345,y=445):
    return place_actor('hana',x,y,'seat','say',-1,.92,'other')+bench('counter',286,330,1.00)

def accessible():
    a=place_actor
    seq='chair-door'
    yield from beats(seq,'access wheelchair user automatic door button caster level threshold movement entrance',[
        ('activate','Wheelchair user reaches the automatic door control',stage('entry',g(equipment('door',0),336,276,1.48,0,-1)+chair_contact('ada','press',x=120,k=.99)), 'scene'),
        ('open','The control lights up beneath the user’s fingertip',
         prop('button',290,245,2.25)+sample_hand('ada','point',(286,250),1.17,-8)+el(290,180,6,6,GOLD,1)),
        ('threshold','Caster crosses the flush threshold of the open door',
          rect(144,310,226,9,STEEL,3,1.7)+line('M132 323l55-5 183-1',DARK,2)+g(caster(),262,241,1.64,3)+g(equipment('crate-post'),395,210,.85)),
        ('enter','Wheelchair user passes through the opened entrance',stage('entry',g(equipment('door',2),336,276,1.48,0,-1)+chair_contact('ada','seat','relief',x=288,k=.97)), 'scene')])
    seq='cane-crossing'
    def cane_actor(pos,ground,pose,sc,handx,handy,tipx,tipy):
        return a('eve',pos,ground,pose,'focus',1,sc,'down',view='profile',tilt=3)+white_cane(handx,handy,tipx,tipy)
    yield from beats(seq,'blind pedestrian long cane white tactile paving kerb crossing navigation mobility crossing signal',[
        ('detect','A pedestrian probes the tactile paving with a long cane',
         stage('crossing',kerb(303,430,.92)+beacon(395,264,1.0)+cane_actor(173,446,'step',.96,240,275,292,422)), 'scene'),
        ('listen','Pedestrian listens at the crossing while holding the cane',
         g(bust('eve','focus','other','ear',-4,view='profile'),240,166,1.86)+white_cane(179,414,300,468)),
        ('probe','Cane tip tests the dotted paving at the dropped kerb',
         kerb(253,305,1.88,True)+white_cane(104,131,258,278)+sample_hand('eve','grasp',(118,147),.52,28)),
        ('cross','Pedestrian crosses the level kerb with the cane travelling ahead',
         stage('crossing',beacon(120,256,.97)+kerb(249,429,.94,True)+cane_actor(307,444,'step',.93,374,280,437,424)), 'scene')])
    seq='low-help-desk'
    yield from beats(seq,'accessible museum visitor wheelchair seated staff information desk paperwork clipboard choice',
        [('meet','Clerk and visitor face each other across a lowered counter',
          stage('desk',desk_clerk(376)+chair_contact('ada','seat','say',x=125,k=.94)), 'scene'),
         ('ask','Clerk listens to the visitor at a shared seated eyeline',
          reverse('ada','hana','ask','ask','other',-4,right=False)),
         ('choose','Visitor points to the chosen option on the clipboard',
          insert('clipboard','hana','ada','touch')),
         ('record','Visitor completes the form on the lowered counter',
          stage('desk',desk_clerk(367)+chair_contact('ada','type',x=159,k=.98)+prop('clipboard',259,307,.64,31)), 'scene')])
    seq='caption-platform'
    yield from beats(seq,'station platform visual information hearing access passenger visual announcement railway companion',
        [('listen','Passenger and companion look for the platform announcement',
          stage('platform',a('lou',149,446,'ear','worry',1,.96,'other',tilt=-4)+a('kit',354,446,'listen','listen',-1,.95)), 'scene'),
         ('direct','Station worker directs attention towards the departure board',
          g(bust('kit','say','up','tell',-9,view='profile'),230,214,1.70)+g(object_art('captions'),354,113,1.03)),
         ('read','Fingertip identifies the platform on the illuminated board',
          g(object_art('captions'),264,223,2.26)+sample_hand('kit','point',(308,255),.82,33,-1)),
         ('acknowledge','Passenger acknowledges the information beneath the board',
          stage('platform',a('lou',208,447,'delight','relief',1,.95,'up',tilt=-8)+a('kit',364,447,'tell','say',1,.88,'up',tilt=-5)), 'scene')])
    seq='pram-kerb'
    def buggy(x=336,y=370,k=.91):return g(equipment('pram'),x,y,k)
    yield from beats(seq,'stroller pram parent infant kerb crossing ramp pushed walking inspection wheel',
        [('halt','Parent stops the pram before the raised kerb',
         stage('park',kerb(371,435,.73)+a('dev',142,444,'push','worry',1,.88,'down')+buggy(307,378,.93)), 'scene'),
         ('spot','Parent looks down the pavement and indicates the lowered crossing',
          a('dev',168,448,'crouch','realise',1,1.03,'down',tilt=7)+kerb(335,409,.89,True)),
         ('wheel','Front pram wheel rolls onto the dropped section',
          kerb(284,333,1.92,True)+g(equipment('pram'),208,228,1.49)),
         ('advance','Parent pushes the pram across the level crossing',
          stage('park',kerb(312,433,.83,True)+a('dev',194,444,'push','relief',1,.88,'other')+buggy(359,378,.93)), 'scene')])

def responses():
    a=place_actor
    seq='photo-compare'
    yield from beats(seq,'archive photographs mountain comparison detective recognition expression pair landmark mountain ridge',[
       ('question','Archivist brings two mountain prints to a colleague',a('im',142,445,'carry','ask',1,.94,'other')+a('bea',369,445,'sceptic','doubt',-1,.93,'down')+on_hand('photos','im',142,445,'carry',.94,k=.91,dx=3,dy=6)),
       ('compare','Fingers compare the ridgelines in two archival prints',insert('photos','im','bea','touch')),
       ('doubt','Colleague studies the mismatch with a raised brow',reverse('bea','im','doubt','sceptic','down',9,right=True)),
       ('resolve','Colleague points out the matching peak to the archivist',a('im',153,446,'offer','realise',1,.94,'down')+a('bea',373,446,'tell','say',-1,.94,'down',tilt=8)+prop('photos',271,273,.96,-7))])
    seq='sound-location'
    yield from beats(seq,'clock chime listener locating sound hearing clock repair reveal cupboard',[
       ('startle','Listener reacts to a chime from behind the cabinet',a('fin',177,444,'brake','surprise',1,.99,'other',tilt=-6)+g(equipment('rack'),370,253,.84)+bench('worktop',368,302,.75)),
       ('listen','Listener turns an ear towards the sound',local_portrait('fin','focus','ear','other',-9,1)),
       ('open','Hand opens the cabinet and reveals the small clock',g(equipment('rack'),272,249,1.65)+sample_hand('fin','pinch',(346,271),.76,15,-1)),
       ('identify','Listener points out the clock that made the chime',a('fin',143,444,'tell','say',1,.94,'other')+bench('worktop',331,312,.79)+g(equipment('rack'),327,257,.80)+a('jo',415,443,'listen','relief',-1,.72,'other'))])
    seq='shared-discovery'
    yield from beats(seq,'garden child guardian seedling plant growth point shared observation delight botany nature',
      [('notice','Child crouches beside a plant and calls a guardian over',a('chen',124,444,'lean','listen',1,.92,'down',tilt=7)+a('jo',343,444,'crouch','ask',-1,.62,'down',tilt=7)+prop('seed',259,395,.70)),
       ('look','Guardian follows the child’s gaze down towards the plant',reverse('chen','jo','realise','relief','down',9,right=False)),
       ('sprout','A child points to the new leaf while a guardian holds the pot',sample_hand('chen','offer',(216,289),.91,-8)+prop('seed',254,255,1.63)+sample_hand('jo','point',(284,214),.77,22,-1)),
       ('delight','Child shows the new seedling to the kneeling guardian',a('chen',137,446,'crouch','joy',1,.90,'other',tilt=-2)+a('jo',335,446,'secure','joy',-1,.67,'other')+on_hand('seed','jo',335,446,'secure',.67,-1,k=.85,dx=1,dy=-7))])

def assets():
    yield from dialog_entries()
    yield from actions()
    yield from accessible()
    yield from responses()
