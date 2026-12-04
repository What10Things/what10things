"""Original layered, side-elevation transport cutouts for the What10Things studio."""
from html import escape

INK = "#243a40"
SHADOW = "#1c3137"
DARK = "#375052"
PALE = "#f3e8c9"
CREAM = "#ded5b7"
GLASS = "#82b8bb"
SKY = "#c4d8cb"
GOLD = "#e8ad4f"
RUST = "#b7583f"
BLUE = "#426e8c"
GREEN = "#728963"
TEAL = "#458a84"
TYRE = "#2e3a40"
STEEL = "#a0a79b"
RED = "#c45a43"
WHITE = "#e8e6d3"


def path(d, fill=INK, stroke=INK, weight=3):
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{weight}" '
            'stroke-linejoin="round" stroke-linecap="round"/>')


def rect(x,y,w,h,fill,r=0,stroke=INK,weight=2):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{weight}"/>')


def circle(x,y,r,fill,stroke=INK,weight=2):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{weight}"/>'


def line(d,color=INK,n=2):
    return path(d,"none",color,n)


def pane(d):
    return path(d,GLASS,INK,3)


def wheel(x,y,r=26):
    s=circle(x,y,r,TYRE,INK,3)+circle(x,y,r*.72,DARK,"#70807b",1.7)+circle(x,y,r*.52,STEEL,INK,2)
    s+=circle(x,y,r*.24,PALE,INK,2)
    for dx,dy in [(-.3,-.15),(.12,-.3),(.29,.12),(-.13,.3)]:
        s+=circle(x+dx*r,y+dy*r,r*.055,DARK,DARK,1)
    return s+line(f"M{x-r*.74} {y-r*.26}q{r*.15} {-r*.44} {r*.52} {-r*.5}","#75817c",1.7)


def tyres(coords,y=337,r=26):
    return ''.join(wheel(x,y,r) for x in coords)


def windows(x,y,n,w,h,gap=5):
    return ''.join(rect(x+i*(w+gap),y,w,h,GLASS,2,INK,2.6)
                   +line(f"M{x+4+i*(w+gap)} {y+4}h{max(2,w-9)}",SKY,2) for i in range(n))


def panel(d,colour):
    return '<g transform="translate(0 3)">'+path(d,SHADOW,SHADOW,3)+'</g>'+path(d,colour,INK,3.2)+path(d,'url(#bodywash)','none',0)+path(d,'url(#paperprint)','none',0)


def headlights(x,y):
    return rect(x,y,13,6,"#edc572",2,INK,1.3)


def checks(x,y,n,w,h,c1,c2):
    return ''.join(rect(x+i*w,y+j*h,w,h,c1 if (i+j)%2==0 else c2,0,"none",0)
                   for i in range(n) for j in range(2))


def lightbar(x,y,width):
    return rect(x,y+6,width,4,DARK,1)+rect(x+3,y,width-6,6,"#499fbe",2)+line(f"M{x+7} {y+2}h{width-17}",SKY,1.4)


def car(kind):
    # One individually drawn roofline, glazing and door line per silhouette.
    specs = {
      "hatch": ("M63 307l13-35 36-8 24-39q8-12 24-13l83-3q16 0 26 9l58 48 43 9q29 5 46 25l6 22-10 14H72l-10-8z",
                "M116 263l26-39 44-4-1 43z|M195 219h47q9 0 16 6l44 37-108 1z","M190 268l-1 49M300 268l6 39", "#b65641",100,350),
      "saloon": ("M47 304l12-24 70-14 38-39q10-10 29-11l69-2q15 1 27 11l50 41 66 14 29 22 4 23-12 12H57l-12-9z",
                 "M145 265l33-36 35-6v41z|M223 223l40-1 17 7 43 36-99-1z","M216 271v46M326 271l8 33",BLUE,104,371),
      "estate": ("M45 304l12-70 10-14 182-4 20 4 61 48 65 12 36 23 5 25-13 9H54l-11-12z",
                 "M70 233l63-3-1 33-69 1z|M143 230l49-1v35h-51z|M202 228l46-1 16 5 42 33-104-1z","M137 269v41M197 270v46M308 270l7 37",GREEN,105,368),
      "coupe": ("M45 313l15-22 61-17 51-35q13-9 38-10 41-1 76 19l57 28 65 14 29 20 3 17-13 10H54l-10-12z",
                "M139 273l43-27 32-6 9 32z|M224 240q30 1 53 14l35 18h-79z","M318 275l-4 28-18 13H174",GOLD,103,373),
      "taxi": ("M45 306l10-29 24-8 12-32 26-24q13-11 40-12l76-1q26 0 38 19l26 44 59 8 20 10 26 1 25 26 3 18-15 12H54l-12-11z",
               "M89 265l18-32 16-15 23-5-1 52z|M155 212h43v54h-44z|M209 212h25l16 10 23 43h-63z","M150 270v45M204 269v47M282 267l5 39","#455457",108,367),
      "pickup": ("M43 273h136l5-46 13-19h69q14 1 21 12l32 45 65 7 43 23 14 12v19l-15 12H52l-10-12z",
                 "M193 264l7-42h26v42z|M235 221h25l13 7 24 36h-62z","M180 272v40M229 270v43M305 268l8 40",TEAL,106,374),
      "peoplecarrier": ("M45 298l11-43 24-39q6-14 27-16l138-1q26 1 44 18l58 52 37 10 37 20 11 28-10 11H55l-13-12z",
                       "M62 262l24-40 44-7-2 48z|M140 214h62v49h-64z|M212 213h30l33 14 42 36H212z","M135 266l-4 48M206 269v44M320 270l11 37","#807998",102,365),
      "roadster": ("M45 309l20-21 56-16 68 2 13-11 54 3 19-9 14 17 94 5 41 16 15 20-4 18-14 5H56l-14-11z",
                   "M234 266l-10-43 5-1 22 44z","M197 278l8 28 45 7 23-15",RED,105,373),
      "offroad": ("M56 309l9-42 21-6v-38l10-13 148-2 19 10 35 46 62 4 40 18 24 18v25l-19 8H65l-11-12z",
                  "M96 224h48v39H95z|M154 223h47v41h-47z|M211 222h31l15 12 20 30h-66z","M149 269v44M206 269v44M283 267l8 40","#8c8765"),
    }
    if kind=="police":
        s=car("estate")
        return s+checks(148,281,9,17,9,"#e6db4d","#3279a3")+lightbar(146,201,55)
    spec=specs[kind]
    d,glass,doors,colour=spec[:4]
    w1,w2=spec[4:] or (107,367)
    s=panel(d,colour)
    if kind=="roadster":
        s+=path("M137 274l-3-23q0-7 6-7h9q6 2 8 9l6 19z",DARK)
    s+=''.join(pane(g) for g in glass.split('|'))+line(doors,INK,2)
    s+=line(f"M{w1+26} 325h{w2-w1-53}",CREAM,2.5)+rect(w1+64,277,13,3,DARK,1,INK,1)
    if kind=='pickup':s+=line("M48 281h119M50 289h113","#b1bda6",2)
    if kind=='estate':s+=line("M79 216l8-7h149",DARK,4)
    if kind=='taxi':s+=rect(154,190,31,10,GOLD,3)+line("M158 195h21",INK,2)
    if kind=='offroad':s+=rect(48,263,14,48,TYRE,5)+line("M97 202h121",DARK,5)
    for x in (w1,w2):
        s+=line(f'M{x-29} 330q2-22 16-27 21-8 36 6l7 14',DARK,3)
    s+=line(f'M{w1+27} 316h{w2-w1-57}',PALE,1.1)
    s+=line(f'M{w2+31} 319h18',DARK,3)
    tail_x={'hatch':71,'roadster':64,'offroad':65}.get(kind,59)
    return s+tyres([w1,w2])+headlights(w2+33,299)+rect(tail_x,291,8,9,RED,1,INK,1.3)


def van_cab():
    return (panel('M267 222h55q14 0 22 12l30 48 35 10 17 16v22H261z',WHITE)
            +pane('M313 230h14l12 10 22 39h-46z')+line('M307 232v89M365 285l4 34',INK,2.4)
            +rect(324,287,11,4,DARK,1)+headlights(406,299))


def van(kind):
    if kind=="ambulance":
        s=panel('M50 218l8-11h213v13h45l16 11 27 48 51 12 18 18-2 24H52z',WHITE)
        s+=pane('M284 230h31l11 8 24 40h-67z')+rect(68,224,78,37,GLASS,4)
        s+=checks(61,279,12,21,10,'#d9d641','#4c896b')+line('M159 218v97M231 219v96M279 231v92',INK,2)
        return s+lightbar(295,211,40)+rect(59,212,29,6,'#3c92ac',2)+headlights(405,298)+tyres([104,365])
    if kind=="camper":
        s=panel('M48 277l5-53 15-13 19-22h146l24 18h49l38 63 47 8 32 25v29H50z', '#c6d2b4')
        s+=path('M66 219h195l-24-16H82z',CREAM)+windows(70,237,2,55,37)+pane('M249 220h44l34 51h-78z')
        s+=rect(197,227,43,95,CREAM,4)+rect(203,237,30,31,GLASS,2)+line('M55 287h133m62 0h106',RUST,7)
        return s+tyres([106,364])+headlights(399,300)
    if kind=="panel":
        s=panel('M53 246l6-15 17-9 202-2 30 2 28 19 29 37 43 12 24 18v22l-14 6H49z',GOLD)
        s+=pane('M281 231h24l21 14 22 32h-68z')+line('M92 239h142v64H87zM266 234v87M351 282l8 38',INK,2)
        return s+line('M69 314h169',PALE,3)+tyres([105,367])+headlights(405,300)
    raise KeyError(kind)


def truck_cab(colour=RUST):
    return (panel('M308 230l11-17h46l22 11 21 56 16 12 8 19-3 21h-35l-11-16h-74z',colour)
          +pane('M324 230h35l13 5 13 37h-61z')+line('M321 279v30m67-32 10 17',INK,2)
          +rect(329,282,11,4,DARK,1)+headlights(405,294)+rect(404,307,21,7,DARK,2))


def truck(kind):
    s=rect(45,307,363,18,DARK,4)+truck_cab()
    if kind=="box":
        s+=panel('M43 195h257v109H43z','#d6c39a')+rect(54,207,233,83,'#e3d4b4',1)
        s+=line('M63 285h214',RUST,7)+line('M59 216h210',PALE,2); ax=[88,143,371]
    elif kind=="tipper":
        s+=panel('M42 210l29-3 12 18h211l-29 68H70z','#bb8952')
        for x in [74,114,155,196,237]:s+=line(f'M{x} 234l10 47',CREAM,4)
        s+=path('M75 299l180-2-50 13H92z',STEEL);ax=[88,144,372]
    elif kind=="tanker":
        s+=path('M83 264h43l-5 38h-30zM222 262h42l-6 39h-29z',DARK)
        s+=panel('M74 274q-28-8-28-38t31-38h184q32 0 32 39t-32 38z','#b1bbb0')
        s+=line('M66 217q12-11 26-11h153',PALE,5)
        for x in [93,174,253]:s+=line(f'M{x} 201q-10 33 0 70',DARK,3)
        s+=rect(95,189,85,7,DARK,1)+line('M264 280v20M270 278v21',STEEL,3);ax=[90,145,370]
    elif kind=="mixer":
        s+=path('M61 288l37-15 177-8 10 34H65z',RUST)
        s+=panel('M81 237l29-25 100-33 49 18 21 58-28 24-113 6-45-20z',WHITE)
        s+=path('M143 201l34-10q42 39 24 87l-33 3q17-42-25-80z',TEAL)
        s+=path('M219 184l22 8q29 28 23 61l-19 19q10-51-26-88z',TEAL)
        s+=path('M70 224l26 9-14 25-32 40-8-3 26-46z',STEEL);ax=[91,145,371]
    elif kind=="refuse":
        s+=panel('M74 213h185l34 30v60H74l-22-14-6-33z',GREEN)
        s+=panel('M73 218h28l-7 45-22 34-26-8 2-29z','#aab294')
        s+=line('M116 232h131m-132 51h150',CREAM,3)+line('M136 237h88l19 21-27 20h-80z',DARK,2);ax=[98,149,370]
    elif kind=="flatbed":
        s+=panel('M39 292h252v14H39z',BLUE)+path('M269 283l-6-62 13-12 18 77z',GOLD)
        s+=line('M276 223l-40 51-15 8',INK,2)+rect(56,280,189,7,STEEL,1)
        ax=[98,371]
    elif kind=="artic":
        s+=panel('M31 197h271v99H31z',TEAL)+rect(39,205,255,9,PALE,1)
        for x in range(47,293,23):s+=line(f'M{x} 218l-3 65',DARK,2)
        s+=line('M33 286h266',GOLD,3);ax=[69,111,281,374]
    elif kind=="scissor":
        s+=path('M86 293l119-56m-118 0 119 56m-119-57 119-45m-118 0 119 45','none',GOLD,8)
        s+=panel('M53 145h194v45H53z',WHITE)+rect(65,154,144,23,'#beccbd',2)+rect(227,155,42,27,GLASS,2)
        ax=[93,369]
    else:raise KeyError(kind)
    return s+tyres(ax,330,24)


def bus(kind):
    if kind=="double":
        s=panel('M42 283l5-94q1-23 25-25h306q43 0 48 27l5 93 6 16-1 28H47z',RED)
        s+=windows(58,180,7,38,35,6)+pane('M370 178h11q29 2 34 19l1 19h-46z')
        s+=windows(57,239,5,42,38,6)+rect(306,236,45,87,GLASS,3)+line('M328 236v86',INK,2.5)
        s+=pane('M362 236h53l4 44h-58z')+line('M53 225h363',PALE,4)+rect(363,219,52,11,DARK,1)
    elif kind=="coach":
        s=panel('M36 297l9-62q3-23 27-27l245-5q59 0 80 22l35 49 7 43-4 13H43z','#e2cfab')
        s+=pane('M63 222l256-7q39 1 58 15l24 33H56z')
        for x in [103,151,201,251,300,349]:s+=line(f'M{x} 220l-4 41',INK,4)
        s+=path('M43 285q103 5 183-12 92-16 164 4-89-3-164 14-100 21-184 5z',TEAL,'none')
        s+=rect(356,269,42,52,DARK,2)+line('M378 272v48',GLASS,2)
    else:
        s=panel('M43 306l7-66q1-27 25-29h282q47 1 57 28l16 34 5 53H45z',TEAL)
        s+=windows(60,228,6,39,42,5)+pane('M342 226h17q31 0 39 17l9 27h-65z')
        s+=rect(296,234,38,88,GLASS,2)+line('M315 236v84',INK,2.4)+line('M53 281h235',PALE,4)
    return s+tyres([111,357],330,25)+headlights(415,294)


def bicycle_wheel(x,y,r):
    s=circle(x,y,r,"none",TYRE,7)+circle(x,y,r-5,"none",STEEL,2)
    for a,b in [(0,r-5),(.71*(r-5),.71*(r-5)),(r-5,0),(.71*(r-5),-.71*(r-5))]:
        s+=line(f'M{x-a} {y-b}l{2*a} {2*b}',STEEL,1.7)
    return s+circle(x,y,4,INK)


def cycle(kind):
    if kind=="cargo-cycle":
        s=bicycle_wheel(115,327,45)+bicycle_wheel(390,332,36)
        s+=line('M115 327l58-76 36 74-94 2m58-76-8-28m44 102 49-80 15 69 89-1 28 19-20-75',TEAL,8)
        s+=panel('M251 257l105 1-4 48h-85z','#b6895e')+line('M259 273h88m-84 13h78',CREAM,2)
        s+=line('M249 241l-2-21 20-7',INK,5)+rect(145,219,40,9,DARK,4)
    elif kind=="folding-cycle":
        s=bicycle_wheel(123,333,34)+bicycle_wheel(363,333,34)
        s+=line('M123 333l67-44 43 36 85-46 45 54m-240 0 110-8m-43-36-12-58m140 48-12-79 25-8',RUST,8)
        s+=rect(158,224,39,9,DARK,4)+circle(238,303,7,PALE)+line('M301 208l31-9',INK,5)
    elif kind=="kick-scooter":
        s=wheel(112,342,19)+wheel(347,342,19)
        s+=panel('M108 327h119l39-12h22l-29 22H113z',TEAL)+line('M287 320l49-113 12 135',STEEL,8)
        return s+line('M309 206h53',INK,8)+rect(308,202,16,8,DARK,3)+rect(350,202,17,8,DARK,3)
    else:
        s=bicycle_wheel(111,323,52)+bicycle_wheel(369,323,52)
        if kind=="step-through":
            s+=line('M111 323l70-71 41 70H111m70-71 42 52 89-45m-90 64 88-64 59 65',TEAL,8)
            s+=line('M104 261h70m-62 3-1 59',DARK,4)+panel('M312 211h60l-8 32h-46z','#bf9667')
            for xx in range(318,365,10):s+=line(f'M{xx} 215l1 22',CREAM,1.4)
        else:s+=line('M111 323l75-88 42 85-117 3m75-88 117-3-75 88m75-88 66 91',BLUE,8)
        s+=line('M183 249l-12-35m137 32-9-34 26-8',INK,5)+rect(149,210,49,9,DARK,4)
    crank={'cargo-cycle':209,'folding-cycle':233}.get(kind,222)
    return s+circle(crank,323,10,STEEL)+line(f'M{crank} 324l14 12h13',INK,4)


def motor(kind):
    if kind=='motor-scooter':
        s=tyres([118,363],328,35)+panel('M77 299q19-47 50-52 31-9 64 5 27 15 34 49h48l19-77-10-31 17-5 29 23 6 44q46 7 58 43l-10 10-26-12-29 1-41 23H158l-27-24z','#bd795d')
        s+=path('M108 253q18-13 47-11l32 4-2 10-77 6z',DARK)+line('M139 277h48m-49 7h45m94 18 31-81',PALE,3)
        return s+circle(306,201,10,GOLD)+line('M291 196l-17-16-14 1',INK,4)
    s=tyres([113,366],326,43)
    s+=line('M112 326l74-61 41 57-115 4m115-4 49-61 89 65m-57-99 57 99',STEEL,8)
    s+=panel('M165 263l27-15 53 6 29-29q27-14 49 5l-12 25-29 16-44 27-34-21z',BLUE if kind=="motorbike" else WHITE)
    s+=path('M114 246l64-1 25 10-10 10-72-7z',DARK)
    s+=path('M191 277l51-6 17 16-7 32-50-3z',STEEL)+line('M202 286h35m-33 8h29m-27 8h26',DARK,2)
    s+=line('M242 313l-36 21-92 3',STEEL,7)+line('M300 231l-11-24 23-5',INK,5)
    if kind=='police-bike':
        s+=panel('M75 255h61l10 31-7 10H82z',WHITE)+checks(82,261,4,12,6,'#d6d74b','#3d7fa3')
        s+=pane('M293 226l-2-37 18 6 17 36z')+rect(88,246,20,7,'#4c9bb5',2)
    return s+circle(326,229,10,PALE)+path('M324 302q40-42 78-1l-5 7q-37-31-68 1z',DARK)


def fire_engine():
    s=rect(42,305,367,20,DARK,3)+panel('M45 225h208l17-12h79l28 10 30 49 13 19v36H46z',RED)
    s+=windows(275,230,2,32,42)+pane('M355 228l15 6 24 38h-39z')
    for x in [54,121,189]:
        s+=rect(x,244,57,60,STEEL,1)
        for y in range(251,304,8):s+=line(f'M{x+3} {y}h50',DARK,1.4)
    s+=line('M58 219l291-18m-287 7 279-18',CREAM,5)
    for x in range(72,336,21):s+=line(f'M{x} {208-(x-72)*.065}l7 10',STEEL,2.5)
    return s+tyres([104,358],330,26)+lightbar(315,203,39)+headlights(402,294)


def rail(kind):
    base=rect(44,307,375,11,SHADOW,2)
    for x in (88,134,328,374):base+=wheel(x,329,17)
    base+=line('M78 329h65m176 0h64',STEEL,4)
    if kind=='tram':
        s=panel('M41 258l11-31 18-12h320l20 17 17 62-7 18H47z',TEAL)
        s+=windows(67,233,3,37,40)+windows(240,233,3,35,40)+pane('M375 231h14l12 11 10 28h-37z')
        s+=rect(197,230,34,74,GLASS,2)+line('M214 231v71',INK,2.5)
        s+=line('M53 284h135m53 0h171',PALE,5)+line('M177 211l34-23-33-16 33-14 32 20-23 32',INK,3)
    elif kind=='tube':
        s=panel('M37 287l12-49q5-22 34-25h275q34 1 48 27l21 45-2 26H40z',WHITE)
        s+=path('M43 290h381v17H41z',BLUE,'none')+path('M367 215q27 5 39 27l16 36 2 29h-55z',RED)
        s+=windows(67,233,2,38,35)+windows(213,233,3,38,35)+pane('M379 232q11 3 19 17l9 22h-29z')
        s+=rect(157,226,43,78,RED,2)+windows(161,233,2,15,35,4)+line('M178 229v72',INK,2)
    elif kind=='express':
        s=panel('M36 225q40-10 190-10l43 3q37 1 66 22l55 34 38 22q13 9 5 16H37z',WHITE)
        s+=path('M38 279h194q100 0 176 22l22 8H38z',BLUE,'none')+windows(53,235,5,32,24,5)
        s+=pane('M250 228l28 2q31 6 49 19l15 11h-69z')+line('M58 278h152q120 0 181 20',GOLD,3)
    elif kind=='diesel':
        s=panel('M40 286v-54l23-12h47l7-25h61l17 22h126l15 13h64l17 11v62H44z','#657f72')
        s+=pane('M129 207h40l13 24h-53z')+rect(55,236,35,29,GLASS,2)
        for x in range(208,319,15):s+=line(f'M{x} 235v38',DARK,3)
        s+=line('M44 288h355',GOLD,5)+line('M348 277v-29h49v30',STEEL,2)
    elif kind=='hopper':
        s=panel('M43 224h383l-9 23-43 8-30 39H128l-24-41-43-5z','#a37459')
        s+=rect(49,214,370,15,'#b68c6d',2)+line('M107 252h255M127 285h207',CREAM,2)
        for x in (111,166,222,278,335):s+=line(f'M{x} 231l14 51',DARK,4)
        s+=line('M380 251l9 49m5-49 9 48m-19-33h13m-10 14h13',STEEL,2)
    elif kind=='steam':
        base=''
        for x in (101,170,233,295):base+=wheel(x,323,29)
        base+=wheel(381,332,17)+line('M101 323l68 8 65-10 63 7',STEEL,6)
        s=panel('M46 234h17l5-32h79l9 27h141q36 1 44 28l8 30 49 7 19 15H50z',GREEN)
        s+=pane('M82 215h48v42H80z')+rect(163,235,173,46,GREEN,13)+rect(292,194,23,46,DARK,4)
        s+=path('M287 190h34l-5 12h-25z',DARK)+rect(207,221,25,16,GOLD,5)
        s+=line('M170 255h143m-246 39h317',GOLD,3)+line('M64 198h87',INK,7)
    else:raise KeyError(kind)
    return base+s


def water(kind):
    hulls={
      'tug':'M45 302l302 1 87-23-42 56q-22 15-77 17H98l-40-18z',
      'ferry':'M37 295h393l-29 39q-20 10-45 11H89l-39-17z',
      'container':'M31 282l297 3 109-25-30 60-25 14H71l-24-14z',
      'narrowboat':'M28 295l42 4 309 1 57-14-18 31-35 14H67l-28-13z',
      'rescue':'M43 303l251-1 65-9 62-32-28 55-49 22-245 3z',
      'sail':'M89 303l224-2 80-18-33 39-59 15H127z',
      'trawler':'M50 283l63 10h188l105-23-32 59-54 20-217-3-36-25z',
    }
    s=''
    if kind=='tug':
        s+=rect(100,266,197,32,CREAM,4)+panel('M167 265v-50h13v-19h81l22 19 10 51z',WHITE)
        s+=windows(185,211,3,24,23,4)+path('M134 260l2-46h21l8 46z',DARK)+rect(136,208,21,10,RUST,2)
        s+=line('M230 195v-37m-17 15h32',DARK,3)+rect(197,239,54,9,RUST,2)
    elif kind=='ferry':
        s+=panel('M65 291l24-35h25l13-37h178l40 17 39 28 17 27z',WHITE)
        s+=windows(132,232,6,23,16,4)+windows(97,264,10,23,18,4)
        s+=path('M174 218l6-26h24l-2 26z',RED)+line('M285 218v-33l14 13h-13',DARK,3)
    elif kind=='container':
        for x,y,col in [(56,251,RUST),(105,251,TEAL),(154,251,GOLD),(203,251,RUST),(252,251,GREEN),
                         (82,223,TEAL),(131,223,RUST),(180,223,GREEN),(229,223,BLUE)]:
            s+=rect(x,y,47,26,col,1)
            for xx in range(x+5,x+44,8):s+=line(f'M{xx} {y+4}v18',DARK,1)
        s+=panel('M306 277v-46h9v-30h47l15 14v49z',WHITE)+windows(319,208,3,12,9,4)
        s+=rect(326,183,17,17,DARK)
    elif kind=='narrowboat':
        s+=panel('M65 291l21-39 229-2 22 12 35 31z',GREEN)+line('M85 250l229-2',RUST,6)
        s+=windows(99,260,5,28,23,9)+rect(304,268,19,27,RUST,1)+rect(126,229,9,20,DARK)
        s+=line('M352 288v-17l14 3',GOLD,3)
    elif kind=='rescue':
        s+=panel('M121 291l11-24h62l13-34h42l20 15 16 37z',GOLD)+pane('M216 241h25l23 25h-53z')
        s+=line('M136 270v-54h43v27',STEEL,5)+rect(143,207,16,6,RED)
        s+=path('M39 293l20-9 22 7-5 29-29 5z',DARK)
    elif kind=='sail':
        s+=line('M226 299l-3-178',DARK,5)+panel('M215 138l-2 146-103-6z',PALE)+path('M228 151l83 125-75 6z',RUST)
        s+=line('M143 241l57-63m-19 101 32-48m24-31 40 55',CREAM,2)
    elif kind=='trawler':
        s+=panel('M92 286l19-46h66v-32h77l27 24 12 54z',WHITE)+windows(187,218,3,21,22,4)
        s+=line('M116 280l18-100 54-17m-53 17 47 97m-40-87 103 39',DARK,4)+line('M175 170v70m-25-59v71',STEEL,2)
        s+=rect(131,244,39,13,TEAL,3)+rect(216,194,12,14,DARK)
    col={'rescue':GOLD,'sail':TEAL,'trawler':BLUE,'ferry':BLUE,'tug':TEAL,'container':DARK,'narrowboat':'#89563e'}[kind]
    decks={'tug':'M99 291h201v16H94z','ferry':'M75 284h318l10 20H62z',
           'container':'M50 273h248v14H50zM307 261h52v22h-53z',
           'narrowboat':'M69 283l302 2 14 19H58z',
           'rescue':'M115 284h179l11 22H111z','trawler':'M89 278h208v19H86z'}
    if kind in decks:s+=path(decks[kind],col,INK,2)
    s+=panel(hulls[kind],col)
    if kind=='narrowboat':s+=line('M43 305q155 10 349 2',GOLD,4)
    else:s+=line('M93 321q121 15 262-4',RUST if kind!='rescue' else INK,4)
    if kind=='tug':
        for x in (110,154,198,327):s+=circle(x,308,11,TYRE,INK,2)+circle(x,308,5,col,STEEL,1.2)
    if kind=='ferry':
        for x in range(107,360,28):s+=circle(x,303,3.7,PALE)
    return s


def airfield(kind):
    if kind=='jet':
        s=path('M169 267l-64-53 19-4 111 44z',STEEL)+panel('M42 266l96-5 170-3 48-10 27 6q34 11 55 25-12 12-50 14l-214-1-92-8-30-7z',WHITE)
        s+=panel('M73 267l-18-55 21-5 55 54z',TEAL)+pane('M379 258l16 4 19 12-31-2z')
        s+=path('M214 279l-85 61 27 2 139-59z',STEEL)+path('M201 301l42-1 16 6-5 10-47-1-8-7z',TEAL)
        for x in range(147,368,13):s+=circle(x,271,3.1,BLUE,INK,1)
        return s+line('M100 280l90 3',GOLD,3)
    if kind=='turboprop':
        s=panel('M46 277l94-11 114-3 45-16 51 3 44 25 30 9-13 12-67 5-191-7-89-7z',WHITE)
        s+=path('M71 274l-12-60 17-3 48 55z',BLUE)+pane('M312 253l31 1 31 18-54-1z')
        s+=panel('M205 262l-64-36 19-2 122 38-45 5z',STEEL)+path('M210 269l-33 43 21 6 89-47z',CREAM)
        s+=panel('M210 286l35-7 50 8 3 10-43 7-43-3z',GOLD)+line('M299 255l1 70',DARK,4)+circle(299,291,5,STEEL)
        return s+windows(135,272,6,11,9,5)
    if kind=='tow-tractor':
        s=panel('M56 287l42-21h68l11-26h53l18 27h107l28 12 30 30v21H49z',GOLD)
        s+=pane('M181 251h40l11 15h-55z')+line('M67 289h82m107-7h80',CREAM,3)
        s+=rect(246,288,56,14,DARK,3)+line('M253 292h40m-40 5h40',STEEL,2)+headlights(388,302)
        return s+tyres([111,332],326,29)+rect(35,316,20,8,STEEL)
    if kind=='baggage':
        s=''
        for x in (43,150):
            s+=rect(x,279,82,15,STEEL,3)+rect(x+3,245,34,33,RUST,3)+rect(x+41,235,38,43,TEAL,4)
            s+=line(f'M{x+13} 250v21m37-31v31',PALE,2)+tyres([x+15,x+67],304,10)+line(f'M{x+81} 292h28',INK,4)
        s+=panel('M261 271h35l10-39h46l22 39 31 6 18 20v13H252z',GOLD)+pane('M313 240h34l14 29h-52z')
        return s+tyres([288,383],307,19)+headlights(400,282)
    if kind=='air-stairs':
        s=rect(62,300,321,16,STEEL,2)+line('M94 297l162-66m-92 66 121-96',DARK,6)
        s+=panel('M65 286l212-141h72v17h-65L91 305H66z',CREAM)
        for i in range(11):
            x,y=82+i*17,278-i*11
            s+=line(f'M{x} {y}h17v-10',INK,2)
        s+=line('M66 262l210-143h72v25m-280 118v24m78-77v20m74-69v20m54-56v17',DARK,4)
        s+=path('M312 297v-53h24l36 53z',GOLD)+pane('M320 249h12l21 33h-33z')
        return s+tyres([96,339],320,18)
    if kind=='belt-loader':
        s=rect(63,301,281,17,GOLD,3)+line('M112 303l130-73m14 72-56-48',STEEL,7)
        s+=panel('M52 276l296-126 14 22L62 295z',DARK)+line('M62 278l284-119',GOLD,4)
        for i in range(13):s+=line(f'M{72+i*21} {277-i*8.9}l6 7',STEEL,2)
        s+=path('M259 294v-49h15l9 21 43 4 9 25z',GOLD)+rect(263,236,10,24,DARK,2)
        return s+tyres([102,298],324,20)
    raise KeyError(kind)


def works(kind):
    if kind=='forklift':
        s=panel('M65 281l24-22h79l24 22h45v-36h47v79H66z',GOLD)+path('M138 257l9-67h87l19 79h-11l-15-67h-71l-7 55z',DARK)
        s+=path('M159 271v-32h12l7 20h29v12z',DARK)+line('M225 272l-11-35 13-8',INK,4)
        s+=path('M289 170h11l17 132h94v10H300z',STEEL)+line('M282 198l13 107',DARK,4)
        return s+tyres([109],325,22)+tyres([244],319,31)
    if kind=='excavator':
        s=panel('M65 284h175q30 0 30 21t-30 22H63q-24-4-24-22t26-21z',DARK)
        for x in (76,116,156,198,234):s+=wheel(x,306,16)
        s+=rect(81,261,131,23,STEEL,7)+panel('M56 245l12-25h77l12-40h66l17 67-14 13H63z',GOLD)
        s+=pane('M165 189h45l12 48h-63z')+rect(77,228,49,15,DARK,2)
        s+=panel('M221 238l31-63 89-57 13 11-80 70-36 56z',GOLD)+panel('M339 126l13-4 38 93-5 39-12-7-1-35z',GOLD)
        s+=line('M249 214l36-52m63-12 22 69',STEEL,5)+path('M377 238l17 7-1 14 26 14-24 16-31-16z',STEEL)
        return s
    if kind=='roller':
        s=panel('M66 265h42l9-16h94l21-37h63v48l38 7 22 43H89z',GOLD)+rect(156,188,113,9,DARK,3)
        s+=line('M171 197v54m77-54 10 51',DARK,5)+rect(185,240,36,12,DARK,3)
        s+=circle(327,307,38,STEEL,INK,4)+circle(327,307,29,CREAM,DARK,3)+circle(327,307,12,STEEL,INK,3)
        s+=line('M262 280l66 28',GOLD,10)+wheel(118,307,35)
        return s+line('M278 325h99',DARK,4)
    if kind=='tractor':
        s=panel('M75 269l16-24h63l15-65h73l29 73 62 3 32 29v26H148z',GREEN)
        s+=pane('M177 189h52l20 61h-79z')+line('M207 190v60',INK,3)+rect(162,174,78,9,PALE,3)
        s+=rect(307,216,8,42,DARK,2)+line('M278 270h55m-55 7h58m-56 8h53',DARK,3)
        return s+wheel(135,302,51)+wheel(341,322,31)+headlights(346,277)
    if kind=='sweeper':
        s=panel('M66 241h142l20 29h29l17-42h48l31 55 27 10 16 25H61z',TEAL)
        s+=pane('M280 236h35l22 37h-68z')+path('M76 251h106l26 36H73z',CREAM)
        for y in (257,265,273,281):s+=line(f'M88 {y}h76',DARK,2)
        s+=line('M304 310l42 14m-131-13 34 19',STEEL,6)
        for x,y in ((342,333),(248,340)):
            s+=path(f'M{x-25} {y+1}l8-8h34l9 8z',DARK)+line(f'M{x-21} {y+5}h43',DARK,3)
        return s+tyres([112,300],317,22)
    raise KeyError(kind)


def street(kind):
    if kind=='bus-shelter':
        s=path('M87 332h300l10 9H75z',STEEL)+rect(107,192,234,135,'#b7cbbe',2)
        s+=path('M113 198h81l-56 122h-23z','#cbdccb','none')+path('M211 199h56l-56 121h-54z','#adcbc6','none')
        s+=line('M110 191v139m113-140v138m114-137v141',DARK,7)
        return s+panel('M77 179l22-11h253l24 18-8 8H81z',TEAL)+rect(133,273,111,9,RUST,2)+line('M145 281v44m84-44v44',INK,4)+rect(281,208,40,65,PALE,1)+line('M287 219h28m-28 9h25m-25 8h26m-25 8h19',DARK,2)
    if kind=='cycle-rack':
        s=path('M67 342l269-33 53 14-269 36z',STEEL)
        for dx in (0,47,94,141):
            s+=line(f'M{102+dx} {341-dx*.095}v-64q0-20 15-25l33-10q17-4 18 15v76',DARK,9)
            s+=line(f'M{101+dx} {324-dx*.095}v-47q0-18 14-22l32-10',STEEL,2)
        return s
    raise KeyError(kind)


DESIGNS = [
    (car,'hatch','City hatchback','road car urban'),(car,'saloon','Four-door saloon','road car family'),
    (car,'estate','Long-roof estate','road car luggage'),(car,'coupe','Low sports coupé','road car sport'),
    (car,'taxi','London-style black cab','road car taxi city'),(car,'pickup','Open-bed pickup','road car freight'),
    (car,'peoplecarrier','Seven-seat people carrier','road car family'),(car,'roadster','Open-top roadster','road car classic'),
    (car,'offroad','Boxy off-road 4×4','road rural car'),(car,'police','British marked police estate','road car emergency police battenburg UK'),
    (van,'panel','Panel delivery van','road van cargo delivery'),(van,'camper','High-top campervan','road van holiday'),
    (van,'ambulance','British emergency ambulance','road ambulance emergency battenburg UK'),
    (truck,'box','Rigid box lorry','road lorry delivery'),(truck,'tipper','Tipper lorry','road construction bulk'),
    (truck,'tanker','Liquid tanker','road lorry freight liquid'),(truck,'mixer','Concrete mixer lorry','road construction drum'),
    (truck,'refuse','Rear-loading refuse lorry','road waste collection'),(truck,'flatbed','Recovery flatbed','road recovery transport'),
    (truck,'artic','Articulated curtain-side lorry','road freight trailer'),(truck,'scissor','Airport catering high-loader','airport aircraft catering lift'),
    (bus,'city','Single-deck city bus','road public bus'),(bus,'double','British double-decker bus','road public bus UK'),
    (bus,'coach','Touring coach','road public coach travel'),(cycle,'road-bike','Diamond-frame bicycle','road cycle bicycle'),
    (cycle,'step-through','Step-through basket bicycle','road cycle shopping bicycle'),(cycle,'cargo-cycle','Front-box cargo bicycle','road cargo bicycle'),
    (cycle,'folding-cycle','Small-wheel folding bicycle','road cycle commuter bicycle'),(cycle,'kick-scooter','Adult kick scooter','road personal scooter'),
    (motor,'motorbike','Road motorcycle','road two-wheeler motorcycle'),(motor,'motor-scooter','Step-through motor scooter','road two-wheeler scooter'),
    (motor,'police-bike','British marked police motorcycle','road police emergency motorbike UK'),
    (lambda _:fire_engine(),'fire-engine','British fire and rescue appliance','road fire emergency ladder UK'),
    (rail,'tram','Overhead-powered city tram','rail public urban electric'),(rail,'tube','Underground passenger train','rail public underground'),
    (rail,'express','Streamlined intercity train','rail passenger express'),(rail,'diesel','Diesel freight locomotive','rail freight engine'),
    (rail,'steam','Steam locomotive','rail heritage steam'),(rail,'hopper','Bulk freight hopper wagon','rail freight hopper'),
    (water,'tug','Harbour tugboat','water marine harbour tow'),(water,'ferry','Two-deck passenger ferry','water marine public ferry'),
    (water,'container','Container ship','water marine freight ship'),(water,'narrowboat','Canal narrowboat','water inland canal UK'),
    (water,'rescue','Rigid inflatable rescue boat','water rescue emergency boat'),(water,'sail','Sailing dinghy','water sail leisure'),
    (water,'trawler','Fishing trawler','water fishing maritime work'),(airfield,'jet','Narrow-body passenger jet','air flight passenger'),
    (airfield,'turboprop','Regional turboprop aircraft','air flight propeller'),(airfield,'tow-tractor','Airport pushback tractor','airport tug ground'),
    (airfield,'baggage','Baggage tractor and carts','airport luggage ground delivery'),(airfield,'air-stairs','Mobile aircraft stairs','airport boarding stairs'),
    (airfield,'belt-loader','Baggage belt loader','airport luggage conveyor'),(works,'forklift','Counterbalance forklift','warehouse logistics lift'),
    (works,'excavator','Tracked excavator','construction digger tracks'),(works,'roller','Single-drum road roller','road construction compactor'),
    (works,'tractor','Farm tractor','farm rural agriculture'),(works,'sweeper','Compact street sweeper','road municipal cleaning'),
    (street,'bus-shelter','Glass bus shelter and bench','street furniture public transport'),(street,'cycle-rack','Four Sheffield cycle stands','street furniture parking bicycle'),
]


def assets():
    for render,key,title,tags in DESIGNS:
        identifier='transport-'+key
        texture=identifier+'-paperprint'
        art=(render(key).replace('#paperprint', '#'+texture).replace('#bodywash','#'+identifier+'-body')
             .replace(f'fill="{GLASS}"',f'fill="url(#{identifier}-glass)"'))
        surface=(f'<defs><pattern id="{texture}" width="19" height="13" patternUnits="userSpaceOnUse">'
                 '<path d="M2 3l2-.5M11 10l2-1" fill="none" stroke="#fff4d8" stroke-width=".85" opacity=".34"/>'
                 '<path d="M7 6l1 .4M16 2h1" fill="none" stroke="#26393b" stroke-width=".8" opacity=".2"/>'
                 '</pattern>'
                 f'<linearGradient id="{identifier}-body" x1="0" x2=".1" y1="0" y2="1" gradientUnits="objectBoundingBox">'
                 '<stop stop-color="#fff6d8" stop-opacity=".21"/><stop offset=".45" stop-color="#fff6d8" stop-opacity="0"/>'
                 '<stop offset="1" stop-color="#243a40" stop-opacity=".17"/></linearGradient>'
                 f'<linearGradient id="{identifier}-glass" x1="0" y1="0" x2="1" y2=".65" gradientUnits="objectBoundingBox">'
                 '<stop stop-color="#91b8b7"/><stop offset=".22" stop-color="#a8ccc3"/><stop offset=".23" stop-color="#c1d9cb"/>'
                 '<stop offset=".33" stop-color="#c0d7c9"/><stop offset=".34" stop-color="#95bbba"/>'
                 '<stop offset="1" stop-color="#6a969b"/></linearGradient></defs>')
        svg=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">'
             f'<title>{escape(title)}</title>{surface}{art}</svg>')
        yield {'id':identifier,'title':title,'kind':'cutout','tags':['transport',*tags.split()],'svg':svg}
