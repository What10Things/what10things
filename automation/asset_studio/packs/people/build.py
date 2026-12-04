"""Original people, expressions and crowds for the What10Things cut-paper set."""
from math import hypot, sin, cos, pi

INK = "#293e40"
LIGHT = "#f6e9cb"
PAPER = "#e5dac1"
CORAL = "#c86149"
JADE = "#648c78"
OCHRE = "#d5a14f"
NAVY = "#355661"
RUST = "#8e5141"
SKINS = [
    ("#e9b892", "#c99475", "#f5d0a6", "#9b664f"),
    ("#cc9877", "#aa755b", "#e4b999", "#875847"),
    ("#9c6854", "#7e5143", "#c18c6d", "#66463c"),
    ("#76513f", "#5f4136", "#9e7155", "#503b32"),
    ("#cfac87", "#b28c70", "#e9cba2", "#956c56"),
    ("#bd8566", "#99694e", "#dba182", "#805643"),
]
HAIR = ["#373f3a", "#493f36", "#5c4035", "#2d3835", "#a9a99a", "#a46547", "#b39361"]
FAB = dict(teal="#416b6a", moss="#6d8067", cream="#d9cfb2", rust="#b3624c",
           amber="#c99c52", blue="#5e8090", purple="#716873", night="#344e59")
DEFS = '''<defs><pattern id="grain" width="13" height="11" patternUnits="userSpaceOnUse"><path d="m1 2 1.5-.3m6 4.5 2-.5m-6 4 1.1-.2" stroke="#fff4d6" opacity=".2" stroke-width=".65"/><path d="m4 5 .8-.35m6 4 1-.3" stroke="#233d3c" opacity=".2" stroke-width=".65"/></pattern></defs>'''


def path(d, fill="none", stroke="none", sw=1, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def rect(x,y,w,h,c,r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'


def ell(x,y,rx,ry,c,stroke="none",sw=1):
    return f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>'


def group(elements, transform=""):
    return f'<g transform="{transform}">{"".join(elements)}</g>'


def textured(d, colour, outline=None, sw=1):
    return path(d,colour,outline or "none",sw)+path(d,"url(#grain)")


def stroke(d,c=INK,w=1.5):
    return path(d,"none",c,w)


def art(content, kind="cutout"):
    size="0 0 720 1280" if kind=="scene" else "0 0 512 512"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{size}">{DEFS}{content}</svg>'


def hair_back(style,c):
    if style in ("long","braid","bob"):
        d="M-40-23Q-40-66 0-68Q46-69 50-19L60 66Q45 82 12 72L-41 75Q-58 62-52 45Z"
        if style=="bob":d="M-40-26Q-39-64 1-65Q43-61 49-22L53 33Q45 47 29 43L-28 46Q-52 37-48 27Z"
        if style=="braid":
            return textured(d,c)+ "".join(ell(-37+3*sin(i),68+i*9,10-i*.55,9.3-i*.2,c) for i in range(8))
        return textured(d,c)
    if style=="bun":
        return ell(-31,-47,22,24,c)+ell(-36,-53,13,12,c)+stroke("M-49-48q10-19 24-14", "#a39472",.9)
    if style=="curl":
        out=[]
        for k in range(15):
            a=pi+pi*k/14
            out.append(ell(42*cos(a),-14+46*sin(a),12+2*sin(k),14,c))
        return "".join(out)
    return ""


def hair_front(style,c):
    edge="#ac9273" if c in HAIR[4:] else "#796a53"
    if style in ("bald","scarf","turban"): return ""
    profiles={
        "short":"M-43 3Q-46-28-32-48Q-18-66 10-63Q32-62 44-44L45-18L34-27L29-40Q9-32-16-39L-34-26L-36-1Z",
        "crop":"M-43-4L-40-38Q-27-61 3-61Q31-61 42-39L44-14L37-24L32-38Q3-45-30-32L-36-5Z",
        "curl":"M-43 3Q-49-14-40-38Q-42-49-30-48Q-24-64-14-54Q-3-67 8-57Q23-65 32-55Q46-57 44-43Q54-37 43-20L37-18L34-32Q22-30 12-39Q-2-30-12-39L-31-30L-36 0Z",
        "bob":"M-42 15Q-52-40-29-54Q7-77 38-46L47-15L46 12L34-1L29-31Q9-31-6-43Q-13-32-35-24L-36 13Z",
        "long":"M-42 8Q-52-37-29-56Q12-77 41-46Q49-28 45 6L34-5L25-39Q10-32-5-47Q-17-33-32-27L-36 15Z",
        "braid":"M-43 5Q-47-28-32-51Q0-74 30-52Q46-39 43-12L35-12L25-35Q13-37-3-48Q-18-32-32-23L-36 5Z",
        "bun":"M-42 5Q-49-28-30-50Q-3-72 29-52Q45-36 43-9L37-11L30-31Q9-35-13-49Q-22-35-36-26L-35 5Z",
    }
    d=profiles.get(style,profiles["short"])
    return textured(d,c)+stroke("M-31-38q15-17 31-17m8-1q15 0 24 11",edge,.95)


def face(style, expression="calm", hat="", glasses=False, beard=False):
    tone,hair,hairstyle,shape=style
    skin,shade,lit,deep=SKINS[tone]
    hair=HAIR[hair]
    chin=[48,55,46,50][shape%4]
    jaw=[34,30,38,33][shape%4]
    c=[hair_back(hairstyle,hair)]
    c.append(textured("M-17 33Q-15 57-24 67L-7 78L21 64Q14 54 18 31Z",skin))
    c.append(path("M-16 40Q-11 59 7 58L18 44L20 31Z",shade))
    # A drawn face in three-quarter light; cheeks meet the jaw rather than the neck.
    c.extend([ell(-39,4,8.1,12,skin),ell(39,4,7.4,11,shade),
              stroke("M-42 1q5-4 5 5m75-5q5-3 3 5",deep,1.3)])
    outline=f"M-38-32Q-33-54 0-55Q33-54 40-31Q44-12 36 16L{jaw-4} 30Q18 {chin-2} 4 {chin}Q-12 {chin+1}-{jaw} 27Q-42 10-40-9Z"
    c.append(textured(outline,skin))
    c.append(path(f"M28-38Q46-23 36 17L{jaw-4} 30Q18 {chin-2} 4 {chin}Q18 41 21 32Q35 26 32 12Q42 3 33-9Z",shade))
    c.append(path("M-29-18Q-19-28-7-20Q-15-21-25-13ZM-34 5Q-21-1-13 7Q-20 4-29 12Z",lit))
    c.append(hair_front(hairstyle,hair))
    eyebrows={
        "curious":(-17,-20,-25,-17), "surprise":(-22,-27,-27,-21),
        "delight":(-17,-22,-22,-17),"sceptic":(-14,-13,-25,-18),
        "worried":(-15,-24,-22,-12),"angry":(-22,-12,-12,-22),
        "tired":(-15,-15,-15,-15),"focus":(-20,-15,-16,-22),
        "sad":(-13,-24,-24,-12),"laugh":(-17,-22,-22,-17),
    }
    a,b,d,e=eyebrows.get(expression,(-18,-19,-19,-17))
    c.append(stroke(f"M-29 {a}Q-22 {b-3}-12 {b}M10 {d}Q19 {d-2} 28 {e}",hair,3.1))
    for ex in [-19,19]:
        if expression in ("laugh","delight"):
            c.append(stroke(f"M{ex-7} -6q7 -7 14 -.5",deep,2.4));continue
        high=6 if expression in ("surprise","worried") else 1.6 if expression=="tired" else 3.2
        low=4.8 if expression=="surprise" else 2.2
        c.append(path(f"M{ex-8} -6q7 {-high*2} 15 0q-7 {low*2}-15 0", "#f2e4c9"))
        off=3 if expression=="sceptic" else -2 if expression=="curious" else 0
        c.extend([ell(ex+off,-7,2.5,min(high+1,3.6),INK),
                  stroke(f"M{ex-8} -6q7 {-high*2} 15 0",deep,1.6)])
    c.append(path("M1-11Q1 1-4 10Q1 14 7 10Q3 9 4 7Z",shade))
    c.append(stroke("M-4 10q3 3 7 1",deep,1))
    mouths={
      "surprise":"M-5 25q1-8 7-7q7 0 7 8q-1 8-7 7q-7-1-7-8Z",
      "laugh":"M-16 18Q0 26 19 17Q16 37 3 37Q-10 34-16 18Z",
      "delight":"M-14 19Q1 25 17 17Q11 30 2 31Q-9 28-14 19Z",
      "worried":"M-12 27q14-9 25 0q-13-4-25 0Z","sad":"M-14 29q11-11 26-4q-14-3-26 4Z",
      "angry":"M-12 24q13-3 25-4l-1 4q-10-1-24 0Z","sceptic":"M-11 24q14 1 24-4q-8 7-24 4Z",
      "tired":"M-11 25q9-4 23-1q-9 2-23 1Z","focus":"M-12 23q11 1 24-1q-6 4-24 1Z",
    }
    c.append(path(mouths.get(expression,"M-12 22q12 5 25-1q-9 8-25 1Z"),deep))
    if expression in ("laugh","delight"):
        c.append(path("M-10 22q12 3 23-1q-8 8-20 4Z","#f6e9d0"))
    if beard:
        c.append(path(f"M-36 9Q-30 31-17 36Q-6 28 0 35Q9 29 17 33Q28 28 36 12L31 31Q18 {chin+3} 4 {chin+4}Q-22 48-31 29Z",hair))
        c.append(path("M-14 19q8-7 14-3q9-4 17 2l-3 3q-9-4-14-2q-7-4-14 1",hair))
    if glasses:
        for xx in [-19,19]:
            c.append(f'<rect x="{xx-13}" y="-16" width="26" height="17" rx="6.5" fill="#93afb01c" stroke="{INK}" stroke-width="2.3"/>')
        c.append(stroke("M-6-10q6-4 12 0m-38-2-7-2m72 2 6-2",INK,2.2))
    if hat=="hardhat":
        c+= [textured("M-43-25Q-43-64-13-70Q4-77 20-67Q39-61 43-35L47-30L42-24Q14-27-44-19L-49-21Z",OCHRE, "#826b42",1.2),
             stroke("M-10-66q-10 13-8 32m18-35q-6 17-3 32m12-28q8 8 10 21","#ecd08a",2.3),stroke("M-43-27q38-10 84-8","#a77c44",2.4)]
    elif hat=="cap":
        c+= [textured("M-42-28Q-34-60-5-63Q26-64 40-36L56-27Q38-26 21-30L-39-21Z",NAVY),stroke("M-33-31q35-8 67-7","#a1ad99",1.8)]
    elif hat=="wool":
        c+= [textured("M-43-28Q-43-56-21-66Q6-81 31-62Q46-49 44-28L-41-17Z",RUST),textured("M-44-31Q-3-42 45-35L45-25Q1-30-41-18Z","#b77a54"),
             "".join(stroke(f"M{n} -36l4 10","#8e6249",1.2) for n in range(-35,40,8))]
    elif hat=="scarf":
        c+= [textured("M-42-8Q-51-42-31-60Q-5-80 22-62Q52-47 48-2Q42 21 55 52L34 78L-16 85L-51 62L-44 31Q-46 10-42-8ZM-32-26Q-40 10-22 35Q4 66 27 32Q44 8 33-27Q18-29 5-44Q-12-32-32-26Z",JADE),
             stroke("M-40 26q12 40 51 47m-44-22q16 21 42 22","#a5b49a",1.5)]
    elif hat=="turban":
        c+= [textured("M-42-18Q-53-57-18-66Q-2-77 19-65Q49-60 46-24L29-30Q4-41-18-27Z","#ad8156"),stroke("M-37-37q30 2 60-24m-57 34q42-5 65-24m-67 7q19-1 33-10","#e2bf85",2)]
    elif hat=="visor":
        c+= [textured("M-40-33Q-6-40 33-38L57-31L37-25Q0-31-37-21Z",CORAL),stroke("M-33-29q35-7 68-4","#efbb85",1.5)]
    return "".join(c)

# (skin, hair colour, hairstyle, jaw)
CAST=[
 (0,2,"bun",0),(3,3,"curl",2),(1,1,"short",1),(4,0,"bob",0),
 (2,2,"braid",1),(0,4,"crop",3),(5,3,"crop",2),(3,0,"scarf",0),
 (0,5,"long",0),(2,3,"turban",1),(4,1,"short",2),(1,4,"bun",2),
 (3,3,"short",1),(1,6,"bob",3),(5,1,"curl",0),(0,4,"bald",1),
]
# Arm pairs (elbow,wrist), legs (knee,ankle). Coordinates are relative to the figure.
REST=((-42,132),(-40,175)),((41,132),(40,175))
STAND=((-19,266),(-22,332)),((21,266),(22,332))
STEP=((-32,251),(-59,326)),((40,255),(55,330))
SKIP=((-34,245),(-67,274)),((45,254),(43,328))
WIDE=((-41,258),(-53,330)),((44,257),(55,330))
POSES={
 "walking":(((-45,133),(-19,163)),((46,128),(68,151))),"running":(((-57,126),(-81,101)),((51,98),(39,66))),
 "pointing":(REST[0],((79,100),(131,87))),"waving":(REST[0],((62,68),(77,20))),
 "reading":(((-47,129),(-9,140)),((45,125),(21,131))),"writing":(((-38,132),(-8,139)),((42,118),(8,125))),
 "camera":(((-53,105),(-12,53)),((57,99),(20,51))),"binoculars":(((-54,93),(-14,51)),((52,94),(18,52))),
 "lantern":(((-51,127),(-65,160)),((39,128),(27,174))),"porter":(((-45,121),(-72,96)),((48,133),(32,177))),
 "sweep":(((-51,127),(-30,161)),((43,109),(6,112))),"gardener":(((-47,134),(-36,180)),((50,118),(22,127))),
 "medic":(((-47,123),(-17,138)),((51,121),(12,146))),"guard":(((-49,108),(-30,80)),((54,132),(60,173))),
 "music":(((-44,124),(-7,144)),((50,112),(76,96))),"cycling":(((-36,127),(5,149)),((57,119),(95,127))),
 "talking":(((-55,113),(-72,90)),((47,130),(30,143))),"listening":(((-43,133),(-19,156)),((49,99),(26,58))),
 "tablet":(((-46,122),(-16,132)),((43,121),(17,127))),"cheering":(((-64,71),(-89,28)),((66,68),(88,20))),
 "pushchair":(((-24,127),(23,145)),((69,122),(95,130))),"cook":(((-50,123),(-63,150)),((48,117),(75,115))),
 "umbrella":(((-42,132),(-38,176)),((51,112),(35,86))),"whistle":(((-51,117),(-20,76)),((54,101),(85,90))),
 "sit":(((-44,127),(-22,158)),((48,133),(45,163))),"wheelchair":(((-49,142),(-73,211)),((47,134),(57,157))),
 "carry":(((-47,129),(-19,149)),((45,121),(43,149))),"clap":(((-42,107),(-1,101)),((50,108),(15,98))),
 "dance":(((-77,99),(-112,64)),((49,53),(20,12))),"telescope":(((-40,113),(-5,91)),((51,98),(35,73))),
 "fold":(((-42,119),(14,130)),((46,125),(-14,116))),"salute":(REST[0],((65,79),(30,43))),
 "flag":(REST[0],((49,122),(58,103))),"ball":(((-60,119),(-62,89)),((49,131),(68,143))),
}
OUTFITS={
 "casual":("teal","night"),"runner":("rust","night"),"coat":("amber","night"),"jumper":("moss","night"),
 "journal":("blue","purple"),"work":("amber","blue"),"sail":("night","moss"),"gardener":("moss","rust"),
 "medic":("cream","teal"),"guard":("night","night"),"music":("rust","purple"),"smart":("teal","night"),
 "parent":("blue","moss"),"cook":("cream","night"),"dress":("rust","teal"),"fisher":("teal","night"),
 "student":("rust","blue"),"athlete":("amber","night"),"elder":("purple","night"),
}

def tube(a,b,c,w1,w2,w3,colour):
    """Tapered bent limb with a joined silhouette, then a top seam."""
    ax,ay=a;bx,by=b;cx,cy=c
    def normal(x1,y1,x2,y2):
        h=max(.01,hypot(x2-x1,y2-y1));return -(y2-y1)/h,(x2-x1)/h
    an=normal(ax,ay,bx,by);cn=normal(bx,by,cx,cy)
    xn,yn=an[0]+cn[0],an[1]+cn[1];ln=max(.01,hypot(xn,yn));bn=xn/ln,yn/ln
    sides=[]
    for sign in (-1,1):
        sides.append([(p[0]+sign*n[0]*w,p[1]+sign*n[1]*w) for p,n,w in zip((a,b,c),(an,bn,cn),(w1,w2,w3))])
    pts=sides[0]+sides[1][::-1]
    d="M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in pts)+" Z"
    return textured(d,colour)


def shoe(x,y,angle=0,mirror=1):
    return group([textured("M-9-3Q-5 0 5-4L9 1L13 5L27 8Q30 12 24 15L-8 15Q-13 13-10 5Z","#405050"),
                  stroke("M-9 13q18 2 37-2","#b8af94",1.65),
                  stroke("M7 3l7 3m-9-1 6 3","#a6a88e",1)],f"translate({x} {y}) rotate({angle}) scale({mirror} 1)")


def hand(x,y,mode,skin,shade,angle=0):
    palm="M-6-3q0-6 3-9q4-2 4 6l1-9q1-4 3-1l1 10 2-8q2-3 3 1l-1 11 2-3q4-2 3 3l-5 7q-7 9-13 2Z" if mode=="open" else "M-6-4q2-5 6-4l4 3 4 1q3 1 2 4l-3 7q-4 5-9 3l-5-5Z"
    if mode=="point":palm="M-6-5q4-3 8-2l17-2q5 0 2 3L7-2l5 2q3 7-5 11q-6 1-12-4Z"
    return group([path(palm,skin),stroke("M-1 7q4 2 7-2",shade,.9)],f"translate({x} {y}) rotate({angle})")


def ring(x,y,r):
    return ell(x,y,r,r,"none",INK,4)+ell(x,y,r-4,r-4,"none","#9dada0",1.4)+ "".join(
        stroke(f"M{x} {y}l{cos(i*pi/6)*(r-4):.2f} {sin(i*pi/6)*(r-4):.2f}","#889d98",.8) for i in range(12))


def props(pose,left,right,layer="above"):
    lx,ly=left;rx,ry=right
    if layer=="back":
        if pose=="umbrella":
            return stroke(f"M{rx} {ry+9}V-25",INK,2.4)+textured("M-57-14Q-34-45 10-47Q48-58 83-39Q111-28 125-11Q108-20 96-13Q83-24 68-17Q50-26 31-17Q12-23-5-14Q-32-24-57-14Z",CORAL)+stroke("M34-47Q13-38-5-15m39-32q24 13 33 29m-34-32v-4","#eba98b",1.3)
        if pose=="cycling":
            return ring(-53,286,44)+ring(99,286,44)+stroke("M-53 286L-13 235L17 281L72 221L99 286M-53 286L17 281L-18 226m90-6-2-42 25-15",CORAL,4.8)+stroke("M-28 226h23m88-87 14-7",INK,4)
        if pose=="wheelchair":
            return ring(-31,276,48)+ring(57,309,17)+stroke("M-66 190l15 62 77 6 23 49M-53 238l-6-48-12-12",NAVY,7)+stroke("M10 244h45m-106-42h35",INK,6)+path("M-54 191l11 51h55v-11l-45-6-7-33Z",CORAL)
        if pose=="pushchair":
            return ring(90,320,13)+ring(164,320,13)+stroke("M101 131l5 86 50 92m-49-87 63-7-74 90",INK,4.5)+textured("M104 202q26-3 65-29l16 32q-18 41-65 43Z",JADE)+textured("M140 190q-2-31 21-45q24-9 36 29l-14 26Z",OCHRE)+stroke("M160 148q12 15 17 39","#d7bc7e",2.4)
        if pose=="flag":
            return stroke(f"M{rx} {ry+53}V-32",INK,3)+textured(f"M{rx+2}-29q22-15 42-1t39 0v44q-23 11-40-1t-41-1Z",CORAL)
        if pose=="telescope":
            return stroke("M61 108l-35 127m35-127 46 126m-46-126 7 118",INK,3.3)
        return ""
    if pose in ("reading","writing","tablet"):
        if pose=="reading":
            return group([textured("M-30-15Q-14-19 0-9Q15-19 32-18L29 12Q13 10 0 17Q-12 12-30 9Z",LIGHT),
                          stroke("M0-9v25m-28-4q17 0 28 7q16-8 31-7",RUST,2),
                          stroke("M-22-9q8-1 16 3m-16 3q9 0 16 4m11-8 17-4m-16 11 15-4","#969781",1)],f"translate({(lx+rx)/2} {(ly+ry)/2-3})")
        if pose=="tablet":return group([rect(-23,-25,46,47,INK,3),rect(-20,-22,40,37,"#b4c3b0",2),ell(0,18,2,2,"#8d9f97")],f"translate({(lx+rx)/2} {(ly+ry)/2-1}) rotate(-5)")
        return group([textured("M-19-20h40v45h-40Z",OCHRE),rect(-15,-16,32,37,LIGHT),rect(-7,-23,15,6,NAVY,1),
                      stroke("M-10-6h15m-15 6h16m-15 6h10","#919682",.9),
                      stroke("M6-8l14-16",CORAL,2.2)],f"translate({lx+5} {ly-2}) rotate(9)")
    if pose in ("camera","binoculars"):
        if pose=="camera":
            return group([rect(-20,-13,41,24,INK,3),rect(-12,-18,13,6,INK,2),rect(12,-15,6,3,OCHRE),ell(0,0,9.5,9.5,"#8d9b8d"),ell(0,0,7,7,"#365a63"),ell(-2,-2,2,2,"#accbc5")],f"translate({(lx+rx)/2} {(ly+ry)/2-1})")
        return group([rect(-16,-8,31,10,INK,4),rect(-18,-9,11,19,NAVY,2),rect(8,-9,11,19,NAVY,2),
                      ell(-13,9,6.5,4.2,"#8da9a1",INK,1),ell(14,9,6.5,4.2,"#8da9a1",INK,1)],f"translate({(lx+rx)/2} {(ly+ry)/2})")
    if pose=="lantern":
        return group([stroke("M-7 14q-3-14 6-14t7 14",INK,2),rect(-10,13,20,4,INK,1),path("M-7 17h15l3 20h-21Z","#e4bb70",NAVY,2),ell(0,29,3,6,"#f9e7a9"),rect(-12,36,24,5,NAVY,1)],f"translate({lx} {ly+2})")
    if pose=="porter":
        return group([textured("M-42-55h77v55h-77Z","#b78b59"),path("M-7-55H7V0H-7Z","#d1b78b"),stroke("M-41-50h77m-75 46h73","#8e704e",1.3)],f"translate({lx+11} {ly+6})")
    if pose in ("sweep","gardener"):
        if pose=="sweep":return stroke("M20 82l-91 170","#957655",4)+textured("M-79 239l17 8-8 30-38-19Z","#d0aa66")+ "".join(stroke(f"M{-77+i*3} {246+i}l-13 18","#9c7d4e",1) for i in range(5))
        return stroke(f"M{rx-6} {ry-27}l9 151","#927751",4)+textured(f"M{rx-7} {ry+116}l23-2q4 23-7 32q-15-1-16-30Z","#788e88")
    if pose=="medic":
        return stroke("M-14 83q-8 48 3 49q16 6 21-46m-16 50q0 13 16 14",INK,2)+ell(13,148,4,4,"#9caa9d",INK,1)
    if pose=="guard":
        return group([rect(-7,-10,12,24,INK,2),stroke("M-4-9v-10",INK,2),rect(-4,-6,6,4,"#9bb0a2")],f"translate({lx} {ly})")
    if pose=="music":
        return group([textured("M-27-14Q-13-28-1-18Q9-12 14-18Q24-24 34-12Q43 2 28 13Q14 17 10 22Q1 38-17 34Q-46 29-42 9Q-41-3-27-14Z","#c79859"),
               path("M14-7l68-35 3 7-69 37Z","#85664a"),ell(1,3,8,7,"#4a5047"),stroke("M-18 15L84-37","#e1c995",1.1)],f"translate({lx-1} {ly-4})")
    if pose=="cook":
        return group([ell(4,4,23,7,"#536e6d"),path("M-18 4q3 15 26 13q16-2 18-13Z",INK),stroke("M24 4l24-3",INK,3.8)],f"translate({rx-45} {ry})")
    if pose=="carry":
        return group([textured("M-36-32h71v36h-71Z","#b88658"),rect(-6,-32,12,35,"#d6b88b"),stroke("M-32 0h64","#976747",1.3)],f"translate({(lx+rx)/2} {(ly+ry)/2-8})")
    if pose=="telescope":
        return group([textured("M-46-5h30v-3h70v17h-70V5h-30Z",OCHRE),rect(44,-11,13,23,NAVY,1),rect(-47,-7,6,14,INK,1)],"translate(64 75) rotate(-24)")
    if pose=="ball":
        return group([ell(0,0,18,18,"#e4b174",INK,1.5),stroke("M-18 0q17 3 35-1M0-18q-7 18 0 35m-12-30q13 7 24 0m-23 26q11-6 23-1",RUST,1.5)],f"translate({lx-1} {ly-13})")
    return ""

def person(index, pose="walking", costume="casual", face_mode="calm", hat="", turn=1, x=0, y=0, scale=1, specs=None):
    style=CAST[index%len(CAST)];skin,shade,_,deep=SKINS[style[0]]
    outer,lower=OUTFITS[costume];coat=FAB[outer];trousers=FAB[lower]
    if not hat and style[2] in ("scarf","turban"):hat=style[2]
    legs=STEP if pose in ("walking","pushchair","sweep","umbrella") else SKIP if pose in ("running","dance") else WIDE if pose in ("pointing","flag","cheering","ball") else STAND
    if pose in ("sit","wheelchair","cycling"):
        legs=(((-29,250),(3,309)),((41,247),(65,303))) if pose!="cycling" else (((-55,235),(-17,274)),((46,244),(18,285)))
    shoulders=[(-26,91),(26,92)]
    arms=POSES.get(pose,REST)
    c=[props(pose,arms[0][1],arms[1][1],"back")]
    for i,(knee,ankle) in enumerate(legs):
        hip=(-14+28*i,222 if pose in ("sit","wheelchair","cycling") else 188)
        c.append(tube(hip,knee,ankle,16,11.7,8,trousers))
        kx,ky=knee;ax,ay=ankle
        c.append(stroke(f"M{kx+4} {ky-7}l-8 10m{ax-5} {ay-5}l12-1","#a1a994",1))
        c.append(shoe(*ankle,mirror=-1 if i==0 and pose in ("cheering","dance","flag","ball") else 1))
    if pose in ("walking","running","cycling"):lean=4
    elif pose in ("reading","writing","sweep","telescope"):lean=-4
    else:lean=0
    body=[]
    for i,(elbow,wrist) in enumerate(arms):
        body.append(tube(shoulders[i],elbow,wrist,11.6,8.8,5.9,coat))
    long=costume in ("coat","dress","medic","elder")
    hem=215 if long else 188
    if costume=="dress":torso="M-25 82Q-8 75 18 82L32 96L19 147L45 220Q8 232-45 213L-23 150L-35 99Z"
    else:torso=f"M-26 83Q-15 77 1 79Q19 79 28 85L36 98L28 118L27 153L{34 if long else 31} {hem-2}Q5 {hem+5}-{36 if long else 29} {hem}L-24 149L-31 113L-34 98Z"
    body.append(textured(torso,coat))
    body.append(path(f"M16 86Q27 96 26 110L20 139L23 {hem-2}L34 {hem-2}L27 151L29 119L35 99L28 85Z","#243b3a30"))
    if costume in ("coat","smart","medic","guard","elder"):
        body+= [path("M-11 80l12 31 14-31-6-1H-6Z",LIGHT),path("M-15 80l-4 17 10 1-3 7 12 10-11-35ZM12 80l10 4 3 12-10 3 2 5-15 12Z",coat,INK,.65),
                stroke(f"M2 113l-1 {hem-116}",INK,.85),stroke(f"M-25 {hem-38}l15-3m18 2 16 3","#adac95",1.3)]
        for yy in [129,145,161]:body.append(ell(5,yy,1.45,1.45,INK))
    elif costume in ("gardener","cook","fisher"):
        body+= [path("M-17 83l6 26h23l7-26 4 2-6 27 6 66q-26 11-49 2l8-69-6-26Z",
                     "#6d806f" if costume=="cook" else "#a58c5f"),
                stroke("M-8 122h19v18q-9 6-19 0Z","#dfca98",1.2),stroke("M-20 174q18 5 35 1","#e1c697",1.3)]
    elif costume=="work":
        body+=[path("M-24 85l7-5 17 81 18-81 7 5-14 93h-23Z","#b5a765"),path("M-7 83h13v102h-13Z",coat),
               path("M-25 144h52v8h-52Zm-1 13h54v6h-54Z","#d4ddbd"),stroke("M-22 112l13 2m20 0 13-2",INK,1)]
    elif costume in ("runner","athlete"):
        body+= [path("M-25 85q23 12 48-1l7 8-9 9-20-6-19 4-10-5Z","#f1d39c"),path("M-30 118l8 4 1 44-5 7Z","#909a73")]
    elif costume=="sail":
        body+=[path("M-22 83l22 22 24-21-5-4-20 13-16-13Z",LIGHT),path("M-3 100l5 1 9 22-6 5Z",CORAL)]
    else:
        body += [stroke("M-12 81q11 16 25 0","#c5bd98",2),stroke("M-22 161q6 5 10 4m22-29 9-7","#334e4590",1.2)]
    body.append(stroke(f"M-21 {hem-4}q19 4 42 0","#c4b79b",.85))
    # The bent forearms overlap the garment. Hiding them behind it would
    # disconnect hands that cross the chest, use a camera or hold a notebook.
    for elbow,wrist in arms:
        ex,ey=elbow; wx,wy=wrist; dx,dy=wx-ex,wy-ey
        length=max(.01,hypot(dx,dy));nx,ny=-dy/length,dx/length
        p=lambda x,y: f"{x:.2f} {y:.2f}"
        a=p(ex+nx*8.8,ey+ny*8.8);b=p(wx+nx*5.3,wy+ny*5.3)
        c2=p(wx-nx*5.3,wy-ny*5.3);d=p(ex-nx*8.8,ey-ny*8.8)
        rounded=p(ex-dx*.20,ey-dy*.20)
        body.append(textured(f"M{a}L{b}L{c2}L{d}Q{rounded} {a}Z",coat))
        if length>20:
            body.append(stroke(f"M{p(ex-nx*5.3,ey-ny*5.3)}L{p(wx-nx*4.1,wy-ny*4.1)}","#2c484348",1.35))
    # Hands and the props they operate are foreground layers.
    for i,(elbow,wrist) in enumerate(arms):
        mode="open" if pose in ("waving","cheering","dance","talking","clap") else "point" if pose in ("pointing","whistle") and i==1 else "grip"
        wx,wy=wrist;ex,ey=elbow
        body.append(stroke(f"M{wx-4} {wy-3}l8 3","#b9b79a",2))
        body.append(hand(wx,wy,mode,skin,shade,10 if i==0 else -15))
    angle=-8 if pose in ("reading","writing") else -5 if pose=="listening" else 0
    body.append(group([face(style,face_mode,hat,specs if specs is not None else index%8==5,beard=index in (2,6,9))],f"translate(0 53) rotate({angle}) scale(.48)"))
    body.append(props(pose,arms[0][1],arms[1][1]))
    if pose=="whistle":body+= [stroke("M-8 83q3 15 15 2",INK,1.1),path("M-10 65q7-4 11 0l-2 6-9-1Z","#839693")]
    seated_shift=35 if pose in ("sit","wheelchair","cycling") else 0
    c.append(group(body,f"translate(0 {seated_shift}) rotate({lean} 0 172)"))
    return group(c,f"translate({x} {y}) scale({scale*turn:.4f} {scale:.4f})")


def portrait(index,emotion,hat="",specs=False,turn=1):
    style=CAST[index];outer=FAB[["teal","rust","moss","purple","blue","amber"][index%6]]
    if style[2] in ("scarf","turban") and not hat:hat=style[2]
    c=[textured("M-18 49Q-24 60-44 62Q-82 66-104 92L-121 135Q-77 154 0 154Q81 157 119 132L101 88Q85 67 49 61L21 50Z",outer),
       path("M-90 82q43-19 58-15q-23 13-35 27l-20 45-30-9Z","#e2d4af33"),
       stroke("M-60 90q-12 23-14 42m133-40q11 19 13 36","#283f404d",1.4),
       face(style,emotion,hat,specs,index in (2,6,9)),
       stroke("M-26 64q17 25 29 25q11-1 23-22","#d0bf9b",1.3)]
    return group(c,f"translate(256 177) scale({2.08*turn} 2.08)")


PEOPLE=[
 ("commuter-striding","Commuter striding",0,"walking","coat","calm","","pedestrian commuter walking station journey macintosh"),
 ("sprinter-driving-knee","Runner driving a knee",1,"running","runner","focus","","sprinter athlete running training track jog"),
 ("guide-indicating-route","Guide indicating a route",2,"pointing","smart","focus","","guide point explain usher wayfinding"),
 ("passenger-waving","Passenger waving goodbye",3,"waving","jumper","delight","","wave farewell greeting passenger"),
 ("reader-open-book","Reader holding an open book",4,"reading","jumper","calm","","book reading library literature page"),
 ("field-researcher-notes","Field researcher taking notes",5,"writing","journal","focus","","researcher scientist notes clipboard fieldwork survey"),
 ("press-photographer","Photographer at work",6,"camera","journal","focus","cap","photographer camera photojournalist shutter portrait"),
 ("birdwatcher-binoculars","Birdwatcher with binoculars",8,"binoculars","fisher","curious","","birder birdwatcher wildlife binoculars observation"),
 ("harbour-lantern-keeper","Harbour keeper with a lantern",15,"lantern","sail","focus","wool","harbour harbor seafarer lighthouse lantern night"),
 ("warehouse-porter","Porter shouldering a crate",12,"porter","work","focus","cap","porter warehouse parcel crate delivery freight"),
 ("street-sweeper","Street sweeper using a broom",10,"sweep","work","calm","cap","street sweeper broom cleaner pavement"),
 ("gardener-with-spade","Gardener planting with a spade",11,"gardener","gardener","calm","","gardener allotment horticulture spade planting"),
 ("clinician-stethoscope","Clinician with a stethoscope",7,"medic","medic","calm","","doctor clinician nurse health stethoscope care"),
 ("railway-guard-radio","Railway guard using a radio",2,"guard","guard","focus","cap","railway train guard conductor radio station"),
 ("busker-acoustic-guitar","Busker playing guitar",9,"music","music","delight","","musician busker guitar performance street music"),
 ("cyclist-cornering","Cyclist riding a bicycle",4,"cycling","runner","focus","visor","bicycle cyclist bike pedalling commuting"),
 ("speaker-explaining","Speaker explaining with a gesture",7,"talking","smart","curious","","discussion speaker teacher explain talking presentation"),
 ("listener-cupped-ear","Listener cupping an ear",13,"listening","elder","curious","","listen listening ear sound conversation hearing"),
 ("student-tablet","Student consulting a tablet",14,"tablet","student","focus","","student digital tablet computing research"),
 ("supporter-arms-up","Supporter raising both arms",1,"cheering","athlete","laugh","","fan football sport cheering celebrate victory"),
 ("parent-with-pram","Parent pushing a pram",13,"pushchair","parent","calm","","parent pram pushchair buggy stroller family"),
 ("cook-skillet","Cook lifting a skillet",3,"cook","cook","focus","","chef cook pan skillet kitchen catering"),
 ("walker-with-umbrella","Walker sheltering under an umbrella",8,"umbrella","coat","calm","","rain umbrella weather shelter walker wet"),
 ("referee-whistle","Referee blowing a whistle",12,"whistle","athlete","focus","","referee official whistle game sport football"),
 ("wheelchair-user-moving","Wheelchair user at the push rim",0,"wheelchair","jumper","calm","","wheelchair user mobility wheel push rim disability"),
 ("parcel-carrier","Courier carrying a parcel",6,"carry","work","calm","cap","courier delivery post parcel postal worker"),
 ("dancer-turning","Dancer reaching into a turn",4,"dance","dress","delight","","dancer ballet dance rehearsal turn stage"),
 ("astronomer-telescope","Astronomer adjusting a telescope",15,"telescope","elder","focus","","astronomer telescope stargazing observation science"),
 ("marshal-signal-flag","Marshal holding a signal flag",5,"flag","work","focus","hardhat","marshal signal flag steward construction"),
 ("player-holding-ball","Basketball player controlling a ball",14,"ball","athlete","focus","","basketball athlete ball game practice dribble"),
 ("engineer-folded-arms","Site engineer with folded arms",9,"fold","work","sceptic","hardhat","engineer construction site foreman inspection"),
 ("viewer-applause","Theatre viewer applauding",11,"clap","elder","delight","","audience applause clapping concert theatre theater"),
]

PORTRAITS=[
 ("portrait-quiet-curiosity","Curiosity",0,"curious", "",False,"question listener inquisitive curiosity"),
 ("portrait-open-laughter","Laughter",1,"laugh","",False,"joy laughter laugh comedy amused"),
 ("portrait-sceptical-brow","Scepticism",2,"sceptic","",False,"scepticism skepticism raised eyebrow doubt"),
 ("portrait-surprised","Surprise",3,"surprise","",False,"surprise unexpected reaction astonished"),
 ("portrait-focused-observer","Concentration",5,"focus","",True,"concentration glasses study focus thoughtful"),
 ("portrait-worried","Concern",7,"worried","",False,"concern worry worried reaction"),
 ("portrait-tired-commuter","Tiredness",15,"tired","wool",False,"fatigue tired weary commuter"),
 ("portrait-delighted-reader","Delight",11,"delight","",True,"smile delight happy delighted"),
 ("portrait-displeased","Displeasure",6,"angry","",False,"anger angry frustration brow frown"),
 ("portrait-reflective","Reflection",9,"calm","",False,"thoughtful reflection calm composed"),
 ("portrait-sadness","Sadness",8,"sad","",False,"sadness sad grief disappointment"),
]
INDEX={row[0]:row for row in PEOPLE}

def draw(key,x,y,s,turn=1):
    row=INDEX[key];return person(row[2],row[3],row[4],row[5],row[6],x=x,y=y,scale=s,turn=turn)


def asset(id_,title,kind,tags,svg):
    return dict(id=id_,title=title,kind=kind,tags=list(dict.fromkeys(tags.split())),svg=art(svg,kind))


def group_source(items,fixture=""):
    c=[]
    if fixture=="bench":
        c.extend([path("M25 298l432-18 12 13-444 22Z","#a17e56"),
                  path("M47 310v53h8l6-54m366-13v50h8l4-50Z",NAVY)])
    if fixture=="rail":
        c.extend([rect(46,319,420,5,"#99866c"),rect(45,292,5,100,NAVY),rect(455,292,5,102,NAVY)])
    if fixture=="microphone":
        c.extend([stroke("M273 247v124l-22 12m22-12 22 12",INK,3),stroke("M273 247l-21-22",INK,3),ell(250,224,5,9,NAVY)])
    for key,x,y,s,turn in items:c.append(draw(key,x,y,s,turn))
    return "".join(c)


GROUPS=[
 ("commuters-queue","Queue of arriving commuters","queue waiting commuters platform orderly line",
  [("commuter-striding",78,142,.78,1),("student-tablet",173,112,.86,1),("parcel-carrier",301,92,.92,1),("passenger-waving",405,84,.95,1)],"rail"),
 ("tour-guide-group","Guided group looking across a site","visitor group tour sightseeing guide pointing listeners",
  [("guide-indicating-route",175,86,1.04,-1),("student-tablet",285,92,.91,-1),("listener-cupped-ear",396,111,.85,-1)],""),
 ("friends-curbside-conversation","Three friends in conversation","discussion group conversation friends speaking listening",
  [("speaker-explaining",119,86,1,1),("listener-cupped-ear",261,108,.9,-1),("reader-open-book",379,98,.94,-1)],""),
 ("platform-sendoff","A family waving at a departing train","farewell reunion greeting station family platform passengers",
  [("passenger-waving",103,105,.89,-1),("parent-with-pram",226,86,1,1),("supporter-arms-up",328,181,.66,1)],""),
 ("sports-fan-section","A standing section of cheering supporters","crowd crowd football match fans support stadium celebration",
  [("supporter-arms-up",116,67,.65,1),("viewer-applause",225,85,.62,-1),("passenger-waving",338,63,.69,-1),
   ("supporter-arms-up",247,114,.96,-1),("viewer-applause",73,132,.88,1),("passenger-waving",420,116,.92,-1)],""),
 ("road-work-crew","A highway site briefing","crew construction highway roadworks workers marshal engineer briefing",
  [("engineer-folded-arms",137,95,.95,1),("field-researcher-notes",261,116,.85,-1),("marshal-signal-flag",374,82,1,-1)],""),
 ("press-scrum","Journalists gathered around a speaker","press photographers reporters journalist interview scrum news conference",
  [("speaker-explaining",266,77,.9,-1),("press-photographer",93,124,.95,1),("field-researcher-notes",402,133,.9,-1)],"microphone"),
 ("ensemble-rehearsal","A busker and dancing audience","busker musician acoustic group dance street performance",
  [("busker-acoustic-guitar",141,101,.98,1),("dancer-turning",331,96,1,1),("viewer-applause",421,145,.76,-1)],""),
 ("shared-pavement","Cyclist passing a family on the pavement","bicycle cycle pedestrian family public shared path",
  [("parent-with-pram",164,86,.85,1),("commuter-striding",355,100,.78,-1),("cyclist-cornering",144,164,.94,1)],""),
 ("couriers-handoff","Two workers handing over parcels","courier handover parcel logistics teamwork dispatch",
  [("warehouse-porter",156,86,1.04,-1),("parcel-carrier",355,91,1.02,-1)],""),
 ("wheelchair-conversation","Two people talking at the same level","conversation disability access friendship wheelchair mobility bench",
  [("wheelchair-user-moving",145,91,1.03,1)],"bench"),
 ("pavement-shelter","Pedestrians sharing cover in the rain","rain pedestrians shelter umbrella street weather group",
  [("walker-with-umbrella",174,118,.97,1),("listener-cupped-ear",253,134,.88,-1),("commuter-striding",380,112,.96,-1)],""),
]
# Add a seated friend specifically for the equal-eyeline conversation.
def transparent_group(slug,items,fixture):
    c=group_source(items,fixture)
    if slug=="wheelchair-conversation":c+=person(12,"sit","casual","curious",turn=-1,x=355,y=94,scale=1)
    return c


def sky(colour):
    return rect(0,0,720,1280,colour)+rect(0,0,720,1280,"url(#grain)")


def skyline(y,colour):
    out=[]
    for i in range(16):
        h=[45,72,49,91,31,61,54][i%7];x=i*51-23
        out.extend([rect(x,y-h,51,h,colour),path(f"M{x-3} {y-h}l24-14 33 14Z",colour)])
        for j in range(2):out.append(rect(x+11+j*19,y-h+17,6,10,"#c9bb962e"))
    return "".join(out)


def paving(y,colour):
    c=[path(f"M0 {y}H720V1280H0Z",colour),path(f"M0 {y}H720V1280H0Z","url(#grain)")]
    for x in [-320,-100,160,360,600,850,1100]:c.append(stroke(f"M350 {y-60}L{x} 1280","#4e676852",1.6))
    for off in [33,76,139,225,342,493]:c.append(stroke(f"M0 {y+off}h720","#4e676846",1.35))
    return "".join(c)


def crowd_row(n,y,scale,choices,offset=0):
    out=[]
    for i in range(n):
        key=choices[i%len(choices)];out.append(draw(key,offset+(i+.5)*720/n,y+(i%3)*5,scale*(1+.025*(i%3)),1 if i%3 else -1))
    return "".join(out)


def scene(scene_name):
    c=[]
    if scene_name=="station":
        c=[sky("#c0c8ae"),skyline(488,"#839891"),paving(556,"#b1a895")]
        # Iron station canopy with glazed bays, supported by branching steel columns.
        for j in range(6):
            x=j*158-110;c.append(path(f"M{x}-10h158l-92 245h-152Z","#b9d2c1",NAVY,4))
        for yy in [58,117,177]:c.append(stroke(f"M0 {yy}h720","#9eb5a6",3))
        c.extend([path("M0 212L720 166v24L0 252Z",NAVY),path("M0 245l720-65v9L0 252Z","#c4b998")])
        for x in [67,480,682]:
            c.append(stroke(f"M{x} 625V258q-2-36-58-40m58 45q8-38 48-54",NAVY,12))
            c.append(stroke(f"M{x+3} 604V267","#94a399",2))
        c.extend([path("M0 532l720-64v24L0 566Z","#e2c286"),path("M0 508l720-58v7L0 520Z","#776d5a")])
        c.append(crowd_row(8,426,.48,["commuter-striding","student-tablet","listener-cupped-ear","parcel-carrier"]))
        c.extend([draw("railway-guard-radio",165,466,1.32,1),draw("commuter-striding",393,540,1.14,1),draw("passenger-waving",597,495,1.11,-1)])
    elif scene_name=="stadium":
        c=[sky("#8aaea3"),path("M0 226Q328 113 720 185V361H0Z","#4d686a")]
        for i in range(7):
            yy=239+i*53;c.append(path(f"M0 {yy}Q380 {yy-39} 720 {yy-18}v53Q350 {yy+16} 0 {yy+53}Z",["#b89a6c","#96a28b"][i%2]))
            c.append(crowd_row(10,yy-58,.29,["supporter-arms-up","viewer-applause","passenger-waving","student-tablet"]))
        c.extend([path("M0 580Q350 535 720 559v159H0Z","#527965"),path("M0 722Q290 667 720 700v580H0Z","#365858"),
                  stroke("M0 690Q349 649 720 669","#d3be84",11)])
        c.extend([draw("supporter-arms-up",221,528,1.42,1),draw("viewer-applause",483,555,1.35,-1),draw("passenger-waving",679,600,1.13,-1)])
    elif scene_name=="gallery":
        c=[sky("#e0cfae"),paving(681,"#b4a68b")]
        for xx in [-60,190,440]:
            c.append(textured(f"M{xx} 650V177q113-188 226 0v473h-22V188q-91-141-183 0v462Z","#c2b38f"))
        for x,y,w,h in [(32,364,140,117),(258,294,171,160),(509,356,183,118)]:
            c.extend([rect(x+4,y+6,w,h,"#9d9278"),rect(x,y,w,h,"#8e7753"),rect(x+6,y+6,w-12,h-12,LIGHT),rect(x+16,y+16,w-32,h-32,"#92a49a"),
                      path(f"M{x+16} {y+h-18}l{(w-32)*.32} {-h*.32}l{w*.21} {h*.18}l{w*.17} {-h*.24}l{w*.12} {h*.11}v{h*.28}Z",NAVY)])
        c.extend([draw("guide-indicating-route",197,483,1.21,1),draw("reader-open-book",446,526,1.11,-1),draw("listener-cupped-ear",620,516,1.03,-1)])
    elif scene_name=="harbour":
        c=[sky("#c3c9ae"),skyline(489,"#8a9e93"),path("M0 489h720v215H0Z","#779d97")]
        for i in range(45):
            x=(i*89)%720;y=506+(i*43)%182;c.append(stroke(f"M{x} {y}q13-4 30-2","#b5c0a6",1.5))
        c.extend([path("M0 668L720 605v675H0Z","#ae9a7a"),path("M0 670l720-66v16L0 689Z","#e1bf89"),
                  path("M64 493V206l259-92 4 12-199 107v258Z","#596f70"),stroke("M82 196l189-67-141 81m-55 12 52 52-55 52 55 51-53 46", "#bfc2a6",5),stroke("M283 139v143q18 7 7 23",INK,2.8)])
        for x in [110,531]:c+= [ell(x,656-x*.07,22,7,INK),rect(x-11,636-x*.07,22,20,NAVY,3),ell(x,638-x*.07,17,5,INK)]
        c.extend([draw("harbour-lantern-keeper",154,493,1.26,1),draw("warehouse-porter",399,531,1.16,1),draw("parcel-carrier",628,494,1.11,-1)])
    elif scene_name=="market":
        c=[sky("#c9c4a7"),skyline(536,"#98a18d"),paving(639,"#b7a68a")]
        for sx,col,trim in [(-95,"#a86149","#e0b87e"),(300,"#608578","#e0ca9a")]:
            c.append(rect(sx+23,366,330,280,"#786e58"));c.append(rect(sx+38,410,304,178,"#afa384"))
            for i in range(8):
                xx=sx+i*51;c.append(path(f"M{xx+33} 265h43l-21 124q-25 26-52 3Z",col if i%2==0 else trim))
            c.append(stroke(f"M{sx+22} 398v261m347-263v259",INK,7))
            c.append(rect(sx+29,567,333,64,"#947b59"));c.append(rect(sx+22,560,350,11,"#c0a175"))
            for i in range(22):c.append(ell(sx+40+(i*17)%323,546+(i%3)*4,10,10,[CORAL,OCHRE,JADE][i%3]))
        c.extend([draw("cook-skillet",526,381,.67,-1),draw("parent-with-pram",123,573,1.11,1),draw("commuter-striding",464,517,1.25,-1),draw("parcel-carrier",674,589,.94,-1)])
    elif scene_name=="stargazing":
        c=[sky("#29454c")]
        for i in range(135):
            x=(i*167+13)%720;y=(i*i*7+43*i+31)%509;r=.7+(i%5)*.34;c.append(ell(x,y,r,r,"#d8d8b9"))
        c.extend([ell(525,218,42,42,"#e5cc97"),ell(542,204,42,42,"#29454c"),
                  path("M0 534Q113 469 228 515T460 468Q596 415 720 480v800H0Z","#536f6c"),
                  path("M0 620Q147 505 311 558T720 496v783H0Z","#45615a"),path("M0 671Q209 586 427 623T720 573v708H0Z","#334e4a")])
        c.extend([draw("astronomer-telescope",193,487,1.32,1),draw("birdwatcher-binoculars",442,536,1.08,1),draw("student-tablet",601,554,1,-1)])
    elif scene_name=="rain":
        c=[sky("#9bb0aa"),skyline(539,"#799393"),paving(567,"#92a6a1")]
        for xx in [53,578]:c.append(stroke(f"M{xx} 608V270q1-28 41-27",NAVY,6)+path(f"M{xx+30} 241q13-15 27 0l4 10h-37Z",INK))
        for i in range(125):
            x=(i*113)%720;y=(i*83)%560;c.append(stroke(f"M{x} {y}l-7 21","#d0d4ba",.9))
        for x,y in [(151,938),(431,829),(596,944)]:c+= [ell(x,y,69,6.5,"#b8c3b3"),stroke(f"M{x-43} {y}q41 3 78-1","#657f81",1)]
        c.extend([draw("walker-with-umbrella",221,491,1.34,1),draw("commuter-striding",445,532,1.15,-1),draw("walker-with-umbrella",601,516,.97,-1)])
    return "".join(c)


SCENES=[
 ("station","Railway station morning rush","railway train station platform crowd commuters passengers travel transport rush hour"),
 ("stadium","Supporters rise in the stands","football sport stadium terrace crowd supporters audience fans match cheering"),
 ("gallery","A guided gallery visit","gallery museum tour guide artwork crowd visitors audience public art"),
 ("harbour","Working harbour shift","port harbour harbor docks dockworkers longshore crew shipping freight waterfront"),
 ("market","A busy outdoor market","market shopping crowd street trader customers community outdoor family"),
 ("stargazing","A group watching the night sky","astronomy stargazing science observation telescope club night sky family"),
 ("rain","Pedestrians crossing in rain","rain weather street commuters pavement sidewalk crowd umbrellas town"),
]


def assets():
    """Yield self-contained, deterministic SVG assets with searchable tags."""
    for slug,title,i,pose,wardrobe,expr,hat,tags in PEOPLE:
        centre=223 if pose in ("pushchair","telescope","flag","pointing") else 243 if pose=="cycling" else 259
        # Keep antennae, umbrellas, props and raised hands within a transparent margin.
        scale=1.21 if pose in ("umbrella","flag") else 1.30
        y=73 if pose in ("umbrella","flag") else 41
        yield asset("people-"+slug,title,"cutout","people person full-body action figure "+tags,
                    person(i,pose,wardrobe,expr,hat,x=centre,y=y,scale=scale))
    for slug,title,i,expr,hat,specs,tags in PORTRAITS:
        yield asset("people-"+slug,title+" close-up","cutout","people person face expression portrait close-up reaction "+tags,
                    portrait(i,expr,hat,specs))
    for slug,title,tags,items,fixture in GROUPS:
        yield asset("people-"+slug,title,"cutout","people group crowd arrangement "+tags,transparent_group(slug,items,fixture))
    for slug,title,tags in SCENES:
        yield asset("people-scene-"+slug,title,"scene","people scene crowd environment portrait vertical "+tags,scene(slug))
