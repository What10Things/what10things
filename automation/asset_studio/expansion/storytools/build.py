"""Original cut-paper explainer overlays and camera/editing props for the studio."""
from html import escape
import math

INK='#143640';TEAL='#187e7a';MINT='#74d8c0';GOLD='#edb74e';PAPER='#fff0cc';CORAL='#e87953';DARK='#102c37';BLUE='#456784';GREY='#9cb2ac'
def path(d,fill='none',stroke=INK,w=5,more=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {more}/>'
def line(points,col=INK,w=6,more=''):
    return path('M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in points),'none',col,w,more)
def rect(x,y,w,h,c=PAPER,s=INK,r=4,sw=5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{s}" stroke-width="{sw}"/>'
def circ(x,y,r,c=PAPER,s=INK,sw=4):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{s}" stroke-width="{sw}"/>'
def arrow(a,b,col=GOLD,w=10):
    dx=b[0]-a[0];dy=b[1]-a[1];length=max(1,math.hypot(dx,dy));ux,uy=dx/length,dy/length
    base=(b[0]-ux*23,b[1]-uy*23)
    return line([a,base],INK,w+4)+line([a,base],col,w)+path(f'M{b[0]} {b[1]} L{base[0]-uy*12} {base[1]+ux*12} L{base[0]+uy*12} {base[1]-ux*12} Z',col,INK,3)
def ring(x,y,r,colour): return circ(x,y,r,'none',INK,9)+circ(x,y,r,'none',colour,4)
def screws(coords):
    return ''.join(circ(x,y,4,INK,INK,1)+line([(x-2,y+1),(x+2,y-1)],GREY,1) for x,y in coords)
def board(x=80,y=105,w=352,h=295):
    return rect(x+7,y+8,w,h,'#c1824b',INK,12,5)+rect(x,y,w,h,'url(#brass)',INK,12,6)
def scale(a,b,n,major=5):
    x,y=a;xx,yy=b;dx,dy=xx-x,yy-y;ll=max(1,math.hypot(dx,dy));nx,ny=-dy/ll,dx/ll
    return ''.join(line([(x+dx*i/n,y+dy*i/n),(x+dx*i/n+nx*(17 if i%major==0 else 8),y+dy*i/n+ny*(17 if i%major==0 else 8))],INK,3 if i%major==0 else 1.7) for i in range(n+1))
def paper(x=95,y=74,w=322,h=360):
    return rect(x+7,y+9,w,h,'#c5a875',INK,5,4)+rect(x,y,w,h,'url(#paper)',INK,5,5)
def fields(x,y,w,rows):
    return ''.join(line([(x,y+j*21),(x+w*(.68 if j%3==2 else 1),y+j*21)],'#8d9a8c',2) for j in range(rows))
def sprockets(x,y,cols,gap=29):
    return ''.join(rect(x+i*gap,y,13,12,PAPER,INK,2,1.5) for i in range(cols))
def reel(x,y,r):
    ans=circ(x+4,y+5,r,DARK,INK)+circ(x,y,r,'url(#steel)',INK)+circ(x,y,r*.82,'none',TEAL,2)
    for j in range(5):
        a=j*math.tau/5-.3;ans+=circ(x+r*.54*math.cos(a),y+r*.54*math.sin(a),r*.19,DARK,INK,2)
    return ans+circ(x,y,r*.13,GOLD,INK,3)
def dial(x,y,r,angle=35):
    a=circ(x,y,r,INK,INK)+circ(x,y,r*.86,'url(#paper)',INK,3)
    for k in range(11):
        ang=math.radians(140+k*26);a+=line([(x+math.cos(ang)*r*.72,y+math.sin(ang)*r*.72),(x+math.cos(ang)*r*.59,y+math.sin(ang)*r*.59)],INK,2)
    v=math.radians(angle);return a+line([(x,y),(x+math.cos(v)*r*.6,y+math.sin(v)*r*.6)],CORAL,5)+circ(x,y,4,INK,INK,1)

def thumbnail(x,y,w,h,scene,progress=0,negative=False):
    # These miniature exposures are original drawings so the archive props can
    # illustrate the idea of a photograph without implying any historical provenance.
    sky,far,near,accent=('#8e8179','#b5aaa0','#504e53','#dbb79c') if negative else (
        [('#b2bba3','#899b88','#506f6d','#e4c59d'),('#abaf98','#93866a','#6f796c','#dac4a1'),
         ('#a9bdba','#7d9996','#476f76','#e4c399')][scene%3])
    scene%=3
    parts=[rect(0,0,100,100,sky,'none',0,0)]
    if scene==0:
        parts.extend([circ(72,24,9,accent,'none',0),path('M0 57L20 37L31 46L55 21L85 58L100 45V100H0Z',far,'none',0),
                      path('M0 72L26 60L43 69L69 53L100 60V100H0Z',near,'none',0),
                      path('M51 65Q36 75 54 79T42 100H58Q72 92 62 87T51 65Z',accent,'none',0)])
    elif scene==1:
        parts.extend([path('M0 70Q25 59 48 67T100 54V100H0Z',far,'none',0),
                      rect(16,50,22,22,near,'none',0,0),path('M12 51L28 37L42 51Z',accent,'none',0),
                      rect(51,39,27,29,near,'none',0,0),path('M48 40L65 27L81 40Z',accent,'none',0),
                      path('M0 83Q50 66 100 78V100H0Z',near,'none',0)])
    else:
        shift=progress*31
        parts.extend([path('M0 57Q21 49 46 52T100 46V100H0Z',far,'none',0),
                      path(f'M{24+shift:.1f} 64L{58+shift:.1f} 64L{51+shift:.1f} 72H{30+shift:.1f}Z',near,'none',0),
                      path(f'M{41+shift:.1f} 60V28L{27+shift:.1f} 59Z',accent,'none',0),
                      path(f'M{44+shift:.1f} 35V59H{60+shift:.1f}Z',near,'none',0),
                      line([(13,82),(39,82)],accent,1.7),line([(63,76),(83,76)],accent,1.7)])
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({w/100:.4f} {h/100:.4f})">'
            +''.join(parts)+'</g>')

def filmstrip():
    top=lambda x:143+18*math.sin((x-70)/89)
    xs=list(range(60,446,7))+[450]
    perimeter='M'+' L'.join(f'{x:.1f} {top(x):.1f}' for x in xs)
    perimeter+=' L'+' L'.join(f'{x:.1f} {top(x)+189:.1f}' for x in reversed(xs))+'Z'
    holes=''.join(f' M{x} {top(x)+9:.2f} v11 h13 v-11Z M{x} {top(x)+165:.2f} v11 h13 v-11Z' for x in range(73,429,23))
    body=path(perimeter+holes,'url(#ink)',INK,3,'fill-rule="evenodd"')
    for i in range(4):
        x=75+92*i;y=top(x+37)+41
        body+=rect(x-2,y-2,81,104,PAPER,INK,0,2)+thumbnail(x,y,77,100,2,i/3)
    return body

def cinema(key):
    if key=='clapper': return rect(88,196,338,196,'url(#ink)',INK,8)+path('M88 196L420 129 409 82 78 148Z',PAPER,INK,5)+''.join(path(f'M{x} {151-(x-88)*.2}l27 -5 -21 48 -27 6Z',INK,INK,1) for x in [107,181,255,329])+line([(108,278),(405,278)],PAPER,3)+line([(173,286),(173,365)],GREY,3)+fields(201,313,184,2)+circ(103,201,12,GOLD,INK)
    if key=='film-can': return path('M65 228 Q258 145 447 228L447 305 Q255 406 65 305Z','url(#steel)',INK)+path('M65 229Q255 121 447 229Q267 336 65 229Z','#88b1af',INK)+path('M94 228Q255 149 419 228Q267 302 94 228Z','none',TEAL,4)+path('M159 211l128 -18 63 31 -137 24Z',PAPER,INK,3)+fields(95,290,25,1)
    if key=='splicer':return board(70,216,374,120)+rect(109,231,294,45,INK,INK)+sprockets(118,236,9,31)+path('M190 228L304 114 338 141 234 252Z','url(#steel)',INK)+rect(262,124,92,26,TEAL,INK,9)+circ(203,249,15,GOLD,INK)+screws([(85,315),(425,314)])
    if key=='strip':return filmstrip()
    if key=='viewer':return board(92,159,325,210)+rect(120,180,271,154,INK,INK,7)+rect(143,200,225,112,'url(#glass)',INK,3)+reel(131,139,54)+reel(365,139,54)+rect(192,353,111,31,TEAL,INK)+screws([(105,340),(406,340)])
    if key=='projector':return path('M109 214L308 186 357 216 358 328 105 353Z','url(#ink)',INK)+reel(151,153,65)+reel(286,135,62)+path('M349 229l56 -14 17 14 0 49 -72 -10Z','url(#brass)',INK)+rect(157,339,22,40,INK,INK)+rect(303,324,22,55,INK,INK)+line([(119,381),(367,381)],TEAL,10)+circ(164,275,23,BLUE,GREY,3)
    if key=='lens':return path('M118 192L281 122 372 190 371 307 208 380 118 307Z','url(#ink)',INK)+''.join(line([(146+i*14,191-i*6),(146+i*14,296-i*6)],BLUE,5) for i in range(7))+circ(301,247,88,TEAL,INK,7)+circ(301,247,67,'url(#glass)',INK,8)+path('M269 229Q285 196 320 202','none',PAPER,7)
    if key=='wave':return board(59,135,394,245)+rect(82,158,291,171,INK,INK)+''.join(line([(92,182+j*29),(363,182+j*29)],'#375554',2) for j in range(5))+path('M94 267L126 266Q140 268 150 229T171 192T193 289T217 283T248 223T273 239T298 258T358 249','none',MINT,5)+dial(406,220,27,210)+screws([(72,148),(439,365)])
    if key=='tape-recorder':return board(72,129,366,265)+reel(176,212,67)+reel(330,212,67)+path('M124 218Q153 296 209 287L292 287Q343 291 375 229','none',DARK,5)+rect(127,324,250,36,INK,INK)+''.join(rect(138+43*i,330,29,22,GOLD if i==0 else GREY,INK,2,2) for i in range(5))
    if key=='microphone':return rect(185,81,142,208,'url(#steel)',INK,60,7)+''.join(line([(207,128+i*17),(307,128+i*17)],INK,5) for i in range(7))+path('M161 211v37q0 74 97 74t93 -74v-37','none',TEAL,14)+line([(257,324),(257,393)],INK,13)+path('M175 421Q187 385 253 385Q327 383 344 421Z','url(#ink)',INK)
    if key=='light-meter':return rect(158,93,198,331,'url(#ink)',INK,24)+dial(257,219,72,307)+circ(257,133,26,PAPER,GREY,3)+rect(199,318,117,46,TEAL,INK,8)+line([(220,340),(295,340)],MINT,4)
    if key=='cue-sheet':return paper()+rect(115,101,281,46,'url(#ink)',INK)+''.join(line([(117,171+i*31),(395,171+i*31)],GREY,2) for i in range(7))+line([(173,153),(173,381)],TEAL,3)+line([(312,153),(312,381)],TEAL,3)+path('M128 210l9 10 17 -24','none',CORAL,6)+path('M128 271l9 10 17 -24','none',CORAL,6)
    raise KeyError(key)

def editorial(key):
    if key=='archive-box':return path('M93 174L282 119 421 180 424 344 234 404 93 335Z','url(#brass)',INK)+path('M93 173l140 67 191 -62 -143 -61Z',PAPER,INK)+line([(232,242),(234,401)],INK,5)+path('M272 252l100 -31 0 54 -100 33Z',PAPER,INK)+path('M297 278l50 -16','none',TEAL,5)
    if key=='photo-corners':return paper(73,104,362,299)+rect(107,141,292,206,'url(#glass)',INK,0,2)+thumbnail(109,143,288,202,0)+''.join(path(d,INK,INK,2) for d in ['M91 125l44 0 -44 44Z','M414 125v44l-43 -44Z','M91 365v-44l44 44Z','M414 365h-44l44 -44Z'])
    if key=='contact-sheet':
        base=paper(51,93,410,326)
        for i in range(6):
            x=78+i%3*120;y=121+i//3*124
            base+=rect(x,y,103,90,PAPER,INK,0,4)+thumbnail(x+3,y+3,97,84,i,progress=i/6)+fields(x,y+101,64,1)
        return base
    if key=='negative-sleeve':
        base=paper(65,113,382,279)
        for i in range(3):
            y=137+i*72;base+=rect(91,y,329,59,'url(#ink)',INK,2)
            for j in range(5):
                x=106+j*59;base+=thumbnail(x,y+12,45,34,i,progress=j/5,negative=True)
                base+=rect(x,y+4,4,4,PAPER,'none',0,0)+rect(x+18,y+4,4,4,PAPER,'none',0,0)
        return base
    if key=='card-index':return rect(78,225,352,154,'url(#brass)',INK,12)+''.join(path(f'M99 {240-i*19}l0 -38 22 -23h{41+i*39}l12 13h{191-i*39}v56Z',['#8fb9a9','#b8d6bb','#e5c894',PAPER][i],INK,4) for i in range(4))+path('M77 253l351 -2 -19 123 -311 5Z','url(#ink)',INK)+rect(201,287,106,45,PAPER,INK)+line([(217,309),(289,309)],TEAL,3)
    if key=='ink-stamp':return path('M143 329l53 -68h120l54 69 -1 49 -225 0Z','url(#brass)',INK)+rect(148,361,216,27,INK,INK)+path('M220 263l9 -78q-52 -49 -19 -87q49 -37 92 2q34 37 -17 84l12 79Z','url(#ink)',INK)
    if key=='catalogue-tag':return path('M66 234l141 -94 230 68 -58 177 -244 -76Z','url(#paper)',INK)+circ(148,219,11,DARK,GOLD,4)+path('M148 220Q99 130 69 170T99 225','none',TEAL,6)+line([(215,202),(364,247)],GREY,3)+line([(200,230),(328,269)],GREY,3)
    if key=='wax-seal':return path('M82 168L415 130 435 337 100 382Z','url(#paper)',INK)+path('M85 169L264 275 412 132M103 373l127 -124M430 333L301 247','none','#927855',4)+path('M230 264q-10 -26 11 -36q26 -17 45 2q28 -4 31 24q4 26 -21 32q-15 20 -39 9q-25 1 -27 -31Z',CORAL,INK)+ring(272,260,18,GOLD)
    if key=='folded-letter':return path('M103 106L382 100 409 205 388 304 415 411 127 417 107 311 129 211Z','url(#paper)',INK)+line([(129,211),(402,204)],'#bdab82',4)+line([(108,311),(385,304)],'#bdab82',4)+fields(159,142,171,3)+fields(153,244,204,2)+fields(162,350,170,2)
    if key=='name-pair':return paper(62,111,385,291)+rect(89,144,67,78,'url(#glass)',INK)+fields(178,151,185,3)+line([(87,249),(415,249)],TEAL,4)+rect(89,273,67,78,'url(#glass)',INK)+fields(178,280,162,3)+path('M379 210q40 36 1 72','none',CORAL,5)
    if key=='ticket-roll':return circ(174,234,77,'url(#brass)',INK)+circ(174,234,33,PAPER,INK)+path('M174 153q78 1 153 32t109 7l-20 91q-73 28 -130 -4t-111 -40Z','url(#paper)',INK)+''.join(line([(x,y),(x-15,y+59)],TEAL,3,'stroke-dasharray="5 6"') for x,y in [(235,171),(289,183),(350,203)])+line([(242,199),(267,205)],INK,3)
    if key=='filing-drawer':return path('M72 185L287 123 428 169 226 239Z','#68968c',INK)+path('M72 186l155 55v124L72 312Z','url(#ink)',INK)+path('M227 241L427 172v112l-199 81Z',TEAL,INK)+rect(106,246,87,34,PAPER,INK)+path('M132 299l34 12 0 12 -34 -12Z',GOLD,INK,2)
    raise KeyError(key)


def gradient(name, stops, direction):
    x1,y1,x2,y2=direction
    body=''.join(f'<stop offset="{at}" stop-color="{col}"/>' for at,col in stops)
    return f'<linearGradient id="{name}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{body}</linearGradient>'


def document(body):
    fills=[
        gradient('paper',[(0,'#fff1d1'),(.5,'#eedab0'),(1,'#dfc395')],(0,0,.8,1)),
        gradient('ink',[(0,'#46626c'),(.41,'#274750'),(1,'#162f38')],(0,0,1,.78)),
        gradient('brass',[(0,'#f0cc88'),(.34,'#dca963'),(.77,'#c79559'),(1,'#a8754e')],(0,0,.77,1)),
        gradient('steel',[(0,'#a6bdb9'),(.28,'#d1d7c3'),(.57,'#92aaa6'),(1,'#677e80')],(0,0,1,.67)),
        gradient('glass',[(0,'#4e7986'),(.45,'#719c9d'),(.57,'#82aaa4'),(1,'#426570')],(0,0,.86,1)),
    ]
    return '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><defs>'+''.join(fills)+'</defs>'+body+'</svg>'


def overlay(key):
    if key=='photo-mat':
        # Even-odd aperture keeps the underlying photograph unaltered.
        return path('M42 100Q42 93 49 93H465Q472 93 472 101V404Q472 411 465 411H49Q42 411 42 404Z M66 120V374H447V120Z','url(#paper)',INK,4,'fill-rule="evenodd"')+line([(75,389),(172,389)],'#b4a58a',2)
    if key=='stereo-mount':
        holes='M32 110H480V400H32Z M57 143V346H244V143Z M269 143V346H455V143Z'
        return path(holes,'url(#ink)',INK,5,'fill-rule="evenodd"')+line([(57,364),(243,364)],MINT,3)+line([(270,364),(454,364)],GOLD,3)+screws([(44,124),(469,125),(44,388),(469,388)])
    if key=='loupe':
        handle=path('M308 298l22 -20 99 97q15 15 0 30q-11 11 -25 -2Z','url(#brass)',INK,5)
        return handle+ring(230,213,105,TEAL)+circ(230,213,94,'none',GREY,3)+path('M149 193Q161 146 205 133','none',PAPER,6)+path('M130 244Q136 272 152 285','none',GOLD,3)
    if key=='compare-divider':
        return line([(256,66),(256,446)],INK,8)+line([(256,67),(256,445)],PAPER,3)+circ(256,256,27,'url(#ink)',GOLD,4)+path('M245 246l-11 10 11 10Z M267 246l11 10 -11 10Z',PAPER,'none',0)
    if key=='crop-corners':
        outer=[[(62,167),(62,106),(132,106)],[(380,106),(450,106),(450,167)],[(450,347),(450,407),(380,407)],[(132,407),(62,407),(62,347)]]
        return ''.join(line(pts,INK,10)+line(pts,PAPER,4) for pts in outer)+line([(244,106),(267,106)],GOLD,3)+line([(245,407),(268,407)],GOLD,3)
    if key=='topographic-route':
        pin=lambda x,y: path(f'M{x} {y+11} Q{x-18} {y-12} {x-15} {y-22} Q{x-10} {y-37} {x+4} {y-34} Q{x+22} {y-31} {x+15} {y-13}Z',CORAL,INK,3)+circ(x,y-22,5,PAPER,INK,1.5)
        return path('M82 357Q110 275 174 305T252 276Q261 223 316 232Q389 250 423 178','none',INK,8)+path('M82 357Q110 275 174 305T252 276Q261 223 316 232Q389 250 423 178','none',GOLD,4,'stroke-dasharray="9 8"')+pin(82,346)+pin(255,263)+pin(423,167)
    if key=='dimension-span':
        return line([(85,180),(85,322)],INK,5)+line([(428,180),(428,322)],INK,5)+line([(85,183),(85,319)],MINT,2.8)+line([(428,183),(428,319)],MINT,2.8)+arrow((248,251),(91,251),GOLD,5)+arrow((263,251),(421,251),GOLD,5)
    if key=='rotate-motion':
        return path('M117 323A151 151 0 1 1 389 317','none',INK,12)+path('M117 323A151 151 0 1 1 389 317','none',GOLD,6)+path('M374 302L387 332L409 303Z',GOLD,INK,3)+circ(119,325,7,MINT,INK,3)
    if key=='pivot-arm':
        return path('M104 373L258 158L408 367L393 379L257 200L119 384Z','url(#steel)',INK,5)+path('M120 362l-6 37 20 -22Z M390 371l26 27 -9 -37Z',DARK,INK,3)+circ(258,166,22,'url(#brass)',INK,4)+circ(258,166,8,TEAL,INK,2)+path('M165 303Q256 353 341 300','none',GOLD,6)+screws([(168,303),(341,300)])
    if key=='lightbox-window':
        frame='M55 73H458Q469 73 469 85V428H43V84Q43 73 55 73Z M78 107V380H434V107Z'
        return path(frame,'url(#steel)',INK,5,'fill-rule="evenodd"')+screws([(58,89),(452,89),(58,414),(452,414)])+rect(91,392,53,11,TEAL,INK,3,2)+circ(405,400,5,GOLD,INK,2)
    if key=='evidence-pointers':
        a=path('M72 128h91l68 62','none',INK,7)+path('M72 128h91l68 62','none',GOLD,3)+ring(234,193,13,GOLD)
        return a+path('M442 376h-75l-60 -65','none',INK,7)+path('M442 376h-75l-60 -65','none',MINT,3)+ring(304,307,13,MINT)
    if key=='slide-mount':
        face='M72 73H441V439H72Z M112 140V366H401V140Z'
        return path(face,'url(#paper)',INK,4.5,'fill-rule="evenodd"')+path('M83 85h24l-24 24Z',CORAL,INK,2)+line([(117,387),(215,387)],GREY,2.4)+line([(117,403),(182,403)],GREY,2)+line([(326,401),(395,401)],TEAL,3)
    raise KeyError(key)


CINEMA=[
    ('clapper','Hinged clapperboard','clapper slate film take sync director cinema filming sound'),
    ('film-can','Metal can for a film reel','film reel can archive storage cinema preservation container'),
    ('splicer','Physical film splicer','edit film splice cut repair cutting join archive cinema tool'),
    ('strip','Four frames of film','film strip perforations frames sequence cinema exposure reel archive'),
    ('viewer','Tabletop film viewer','film viewer reviewing inspect archive cinema screen edit'),
    ('projector','Twin-reel projector','projector projection cinema theatre film reels screening'),
    ('lens','Camera lens barrel','camera lens focus glass cinematography optical photography'),
    ('wave','Waveform monitor','video signal waveform monitor oscillogram broadcast production quality'),
    ('tape-recorder','Reel-to-reel tape recorder','audio tape reel recorder analogue sound recording playback archive'),
    ('microphone','Microphone on a desk stand','microphone narration voice dialogue recording studio announcer'),
    ('light-meter','Handheld light meter','light meter photometry exposure camera film photography measurement'),
    ('cue-sheet','Director’s cue sheet','cue sheet dialogue timing sound production shot direction edit list'),
]
ARCHIVE=[
    ('archive-box','Lidded archive box','archive box records collection accession storage paper history'),
    ('photo-corners','Photograph held by corner mounts','photo album corner mounts archival photograph document'),
    ('contact-sheet','Six-image contact sheet','contact sheet photographs compare stills negative print selection'),
    ('negative-sleeve','Sleeved photographic negatives','negative strips transparent sleeve archive film photo preservation'),
    ('card-index','Card index file','index cards catalogue research archive filing lookup'),
    ('ink-stamp','Ink stamp and handle','rubber stamp ink office archive authorisation document'),
    ('catalogue-tag','Tied catalogue tag','catalogue tag tied label museum collection identifier record'),
    ('wax-seal','Sealed envelope','envelope wax seal correspondence letter historical archive'),
    ('folded-letter','Folded manuscript letter','letter manuscript handwriting correspondence fold archive primary source'),
    ('name-pair','Paired identification records','two names identity evidence comparison historical records actor aliases'),
    ('ticket-roll','Perforated ticket roll','tickets entry pass roll admission paper cinema museum'),
    ('filing-drawer','Archive filing drawer','filing drawer index cabinet records office archive storage'),
]
OVERLAYS=[
    ('photo-mat','Open photographic mount','photo matte archive photograph frame blank transparent window overlay'),
    ('stereo-mount','Two-image comparison mount','two images comparison pair diptych stereo mount aperture overlay'),
    ('loupe','Inspection loupe','magnifying glass loupe circle close inspection detail overlay'),
    ('compare-divider','Movable comparison divider','before after wipe split comparison vertical divider transparent overlay'),
    ('crop-corners','Frame and crop guides','crop guides corner registration position framing camera overlay'),
    ('topographic-route','Route with three location pins','route path map pins journey positions geography overlay annotation'),
    ('dimension-span','Two-sided dimension arrow','measurement span width clearance dimension geometry diagram overlay'),
    ('rotate-motion','Direction-of-rotation arrow','rotation curved arrow rotational direction pivot move overlay'),
    ('pivot-arm','Hinged drawing dividers','drafting compass dividers span distance navigation paper map drawing tool'),
    ('lightbox-window','Inspection lightbox aperture','slide backlight lightbox photo negative viewing open aperture overlay'),
    ('evidence-pointers','Paired callout leaders','annotate compare location detail callout target pointers overlay'),
    ('slide-mount','Photographic slide mount','slide mount photo archive transparency projector transparent frame overlay'),
]


def assets():
    for draw, items in ((cinema,CINEMA), (editorial,ARCHIVE), (overlay,OVERLAYS)):
        for key,title,tags in items:
            yield {"id":"storytools-"+key,"title":title,"kind":"cutout",
                   "tags":list(dict.fromkeys(tags.lower().split())),"svg":document(draw(key))}
