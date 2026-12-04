"""Original people-free What10Things location sets, drawn in layered cut paper."""
import hashlib
import math
import random
from html import escape

# Sky, distant architecture, walls, foreground, shadow, highlight and accent.
PALETTES = {
    "lake": ("#b9dce0", "#86aeb1", "#d2e2d6", "#70a6a2", "#244951", "#f8edc9", "#e79557"),
    "brick": ("#ccdedc", "#a4b3ba", "#daab89", "#be7865", "#4e4147", "#fff0ce", "#597b81"),
    "linen": ("#ece3cc", "#c7bcaa", "#d8c5a2", "#ab987b", "#504a4c", "#fff2d4", "#507e80"),
    "night": ("#526780", "#435871", "#748297", "#53697e", "#253947", "#f7d99f", "#e48665"),
    "leaf": ("#cfdfc8", "#a4bb98", "#c5cbaa", "#81977f", "#314e4d", "#fcf0c9", "#bf795c"),
    "steel": ("#c9e1ea", "#93b2c1", "#b5c5cf", "#8298a6", "#344857", "#f9e8bc", "#e39552"),
    "plum": ("#c6bed0", "#a393ac", "#c6aab8", "#a78495", "#453b51", "#fbe5ba", "#62a7a2"),
    "coast": ("#b7dce1", "#94b9be", "#bed8c5", "#57959b", "#254b59", "#fff1cb", "#dc8059"),
}
INK = "#263e43"
CREAM = "#f5e9cc"
GLASS = "#88b8bc"
TEAL = "#478480"
GOLD = "#e4b768"
RUST = "#bd6951"


class Drawing:
    def __init__(self, name, palette):
        self.name = name
        self.palette = palette
        self.sky, self.far, self.wall, self.floor, self.dark, self.light, self.accent = PALETTES[palette]
        self.items = []
        self.rng = random.Random(int.from_bytes(hashlib.sha256(name.encode()).digest()[:4],"big"))

    def rect(self,x,y,w,h,c,rx=0):
        self.items.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{c}"/>')

    def oval(self,x,y,rx,ry,c):
        self.items.append(f'<ellipse cx="{x:g}" cy="{y:g}" rx="{rx:g}" ry="{ry:g}" fill="{c}"/>')

    def p(self,points,c):
        xy=" ".join(f"{x:g},{y:g}" for x,y in points)
        self.items.append(f'<polygon points="{xy}" fill="{c}"/>')

    def path(self,d,c="none",stroke="none",width=1):
        self.items.append(f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{width:g}" stroke-linecap="round" stroke-linejoin="round"/>')

    def line(self,x,y,X,Y,c,w=3):
        self.path(f"M{x:g},{y:g}L{X:g},{Y:g}","none",c,w)

    def start(self,x=0,y=0,s=1,sy=None):
        self.items.append(f'<g transform="translate({x:g} {y:g}) scale({s:g} {s if sy is None else sy:g})">')

    def end(self):
        self.items.append("</g>")

    def svg(self,title):
        fibers=[]
        for i in range(1050):
            x=self.rng.randrange(720); y=self.rng.randrange(1280)
            fibers.append(f"M{x},{y}l{self.rng.randrange(1,6)},-1")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="1280" viewBox="0 0 720 1280"><title>{escape(title)}</title>'
                f'<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{self.sky}"/><stop offset="1" stop-color="{self.light}"/></linearGradient>'
                f'<linearGradient id="floor" x2=".3" y2="1"><stop stop-color="{self.floor}"/><stop offset="1" stop-color="{self.wall}"/></linearGradient>'
                '<pattern id="grain" width="41" height="29" patternUnits="userSpaceOnUse"><path d="M2 7l4-1m16 13l2-1m10-15h2M11 26l2-1" stroke="#fff" opacity=".17"/>'
                '<circle cx="18" cy="4" r=".75" fill="#263e43" opacity=".15"/></pattern></defs>'
                + "".join(self.items) + '<rect width="720" height="1280" fill="url(#grain)" pointer-events="none"/>'
                + f'<path d="{" ".join(fibers)}" stroke="#fff9e5" opacity=".14" fill="none"/></svg>')

    def room(self,window_on=True):
        self.rect(0,0,720,1280,self.wall)
        self.p([(0,0),(720,0),(608,175),(126,175)],self.light)
        self.p([(0,0),(126,175),(126,524),(0,675)],self.far)
        self.p([(608,175),(720,0),(720,660),(608,524)],self.floor)
        self.p([(0,675),(126,524),(608,524),(720,660),(720,1280),(0,1280)],"url(#floor)")
        for x in range(-800,1550,168):
            self.line(382+(x-382)*.12,525,x,1280,self.wall,2)
        for y in (564,623,701,812,971,1187): self.line(0,y,720,y,self.wall,2)
        self.rect(126,519,482,5,self.floor);self.rect(126,514,482,4,self.light)
        self.line(0,669,126,517,self.light,3);self.line(608,517,720,655,self.light,3)
        self.p([(601,175),(608,175),(608,517),(600,518)],self.floor)
        if self.name in {"clinic","ward","airport-hall","theatre-medical","laboratory","office","newsroom","pharmacy"}:
            for x in (145,355,565): self.line(x,12,345+(x-345)*.58,172,self.wall,2)
            for yy in (61,111,148):self.line(yy*.73,yy,720-yy*.64,yy,self.wall,2)
            for x in (238,485):
                self.p([(x,84),(x+61,84),(x+56,94),(x+5,94)],self.floor)
                self.p([(x+3,85),(x+58,85),(x+54,91),(x+6,91)],"#fff7db")
        else:
            self.p([(0,0),(21,0),(142,170),(127,174)],self.wall)
            self.p([(720,0),(700,0),(598,170),(608,175)],self.wall)
        if self.name in {"ward","clinic","theatre-medical"}:
            self.p([(0,461),(126,421),(126,428),(0,470)],TEAL)
            self.rect(126,421,482,6,TEAL)
        if self.name in {"museum","library","bookshop","sitting-room","bedroom","cafe"}:
            self.p([(0,478),(126,423),(126,517),(0,669)],self.floor)
            self.p([(0,475),(126,421),(126,429),(0,485)],self.light)
            for x in (26,74,102):
                self.line(x,479-x*.44,x,661-x*1.19,self.wall,3)
        if window_on:self.window(150,239,238,237)
        if window_on:
            self.items.append('<g opacity=".27">')
            self.p([(126,525),(260,525),(523,811),(401,823)],self.light)
            for i in range(3):
                self.p([(153+i*31,526),(157+i*31,526),(440+i*29,818),(435+i*29,820)],self.floor)
            self.end()

    def window(self,x,y,w,h):
        self.rect(x+5,y+6,w,h,self.floor);self.rect(x,y,w,h,self.dark);self.rect(x+8,y+8,w-16,h-16,GLASS)
        self.p([(x+8,y+h*.64),(x+w*.69,y+8),(x+w*.91,y+8),(x+8,y+h*.81)],"#b7d3cb")
        for i in range(1,4):self.rect(x+w*i/4-2,y+8,4,h-16,self.light)
        self.rect(x,y+h*.59,w,5,self.dark);self.rect(x-5,y+h,w+10,7,self.light)

    def box(self,x,y,w,h,depth,face,side=None,top=None):
        self.rect(x,y,w,h,face);self.p([(x,y),(x+depth,y-depth*.55),(x+w+depth,y-depth*.55),(x+w,y)],top or self.light)
        self.p([(x+w,y),(x+w+depth,y-depth*.55),(x+w+depth,y+h-depth*.55),(x+w,y+h)],side or self.dark)

    def outside(self,land=True):
        self.rect(0,0,720,1280,"url(#sky)")
        sx=self.rng.choice([119,174,511,562,603]);sy=self.rng.randrange(170,284)
        self.oval(sx,sy,57,57,self.light)
        if self.name=="observatory":
            for _ in range(42):
                x=self.rng.randrange(720);y=self.rng.randrange(36,327)
                self.oval(x,y,self.rng.choice([1,1.4,1.8]),1.2,self.light)
        self.items.append(f'<g transform="translate({self.rng.randrange(-46,25)} {self.rng.randrange(-31,30)})">')
        for x,y,s in [(-24,229,1),(288,164,.66),(613,325,.74)]:
            self.start(x,y,s);self.path("M0 29C23 28 26 8 52 12C77-18 109 4 115 14C142 4 157 21 176 29Z",self.light);self.end()
        self.end()
        if land:
            self.path("M0 519Q113 447 204 510T408 502T720 471V1280H0Z",self.far)
            self.path("M0 579Q127 515 254 565T510 546T720 530V1280H0Z",self.floor)
            self.path("M0 775Q181 713 335 758T720 733V1280H0Z",self.wall)
            if self.name in {"stadium","hospital","tram","fire-station","terrace","warehouse","container-yard","harbour","railway-platform"}:
                self.items.append('<g opacity=".72">')
                for x in range(-25,749,36):
                    y=self.rng.randint(449,493);h=524-y;self.rect(x,y,40,h,self.far)
                    for yy in range(y+8,510,12):
                        for dx in (4,14,24):self.rect(x+dx,yy,4,4,self.sky)
                self.end()
            elif self.name in {"lighthouse","bridge","dam","dry-dock"}:
                self.path("M0 548q107-24 192-12t176-10 242-18l110 7v39H0Z",self.far)
            else:
                for x in range(-10,748,29):
                    y=520+11*math.sin(x/67);sz=self.rng.randint(9,15)
                    self.p([(x-sz,y+6),(x,y-sz*1.7),(x+sz,y+7)],self.far)

    def water(self,y=669):
        self.path(f"M0 {y}Q170 {y-18} 340 {y+2}T720 {y-9}V1280H0Z","#6098a2")
        for i in range(31):
            x=self.rng.randrange(-12,710); yy=self.rng.randrange(y+17,1240)
            self.path(f"M{x} {yy}q14 -4 29 0t24 0","none","#9fc0b8",2)

    def tree(self,x,y,s=1):
        self.start(x,y,s);self.oval(5,4,40,8,self.floor);self.rect(-4,-78,8,79,self.dark)
        self.path("M-3 -62Q-50 -63 -43 -91Q-57 -119 -29 -130Q-22 -171 9 -149Q42 -146 37 -119Q68 -88 32 -72Z",TEAL)
        self.path("M-6 -70L-19 -109M0 -80L15 -116","none",self.dark,3);self.end()

    def plant(self,x,y,s=1):
        self.start(x,y,s)
        for i in range(7):
            dx=(i-3)*10;h=68-abs(i-3)*9
            self.path(f"M0 0Q{dx-30} {-h} {dx} {-h}Q{dx+8} {-h+26} 0 0",TEAL if i%2 else "#749983")
        self.p([(-20,-6),(21,-6),(14,25),(-12,25)],RUST);self.rect(-23,-8,47,7,GOLD);self.end()

    def shelf(self,x,y,w,h,mode="books"):
        self.box(x,y,w,h,11,self.dark);self.rect(x+6,y+6,w-12,h-12,self.floor)
        for r in range(3):
            baseline=y+int((r+1)*(h-10)/3)
            if mode=="books":
                xx=x+10
                while xx<x+w-15:
                    bw=self.rng.randint(6,14);bh=self.rng.randint(int(h*.12),int(h*.24))
                    col=self.rng.choice([CREAM,RUST,GOLD,TEAL,self.wall])
                    self.rect(xx,baseline-bh,bw,bh,col);self.rect(xx+1,baseline-bh+4,bw-2,2,self.dark);xx+=bw+2
            else:
                for i in range(max(2,int(w/28))):
                    xx=x+14+i*27
                    col=[GOLD,TEAL,RUST,CREAM][(i//2+r)%4]
                    if mode=="jars":
                        self.rect(xx,baseline-24,15,23,col,3);self.rect(xx+2,baseline-29,12,5,self.dark);self.rect(xx+2,baseline-17,11,7,CREAM)
                    else:
                        self.oval(xx+4,baseline-8,10,9,col);self.path(f"M{xx+4} {baseline-16}l2 -6","none",TEAL,2)
            self.rect(x+3,baseline,w-6,5,self.light)

    def table(self,x,y,w,h=76,d=18,c=None):
        for lx in [x+6,x+w-11]:
            self.rect(lx,y+4,8,h,self.dark);self.rect(lx+d,y-d*.5,6,h-5,self.floor)
        self.box(x,y,w,10,d,c or self.accent,top=self.light)

    def bench(self,x,y,s=1):
        self.start(x,y,s);self.rect(4,0,8,43,self.dark);self.rect(104,0,8,43,self.dark)
        self.rect(0,-38,119,13,self.accent,2);self.rect(0,-20,119,12,self.accent,2)
        self.line(8,-36,8,0,self.dark,4);self.line(108,-36,108,0,self.dark,4);self.box(-2,0,122,7,7,self.accent);self.end()

    def overhead(self,x,y,s=1):
        self.line(x,100,x,y,self.dark,2);self.p([(x-26*s,y+13*s),(x-9*s,y),(x+9*s,y),(x+26*s,y+13*s)],self.dark)
        self.oval(x,y+13*s,26*s,4*s,self.light)

    def monitor(self,x,y,w=60):
        h=w*.62;self.rect(x,y,w,h,self.dark,4);self.rect(x+4,y+4,w-8,h-9,GLASS);self.rect(x+w*.45,y+h,5,12,self.dark);self.rect(x+w*.28,y+h+10,w*.46,4,self.dark)

    def bed(self,x,y,w=168,clinical=True):
        self.start(x,y,w/168)
        self.oval(108,112,111,15,self.floor)
        self.p([(0,48),(78,-21),(214,23),(131,108)],self.dark)
        for xx,yy in [(3,44),(132,99),(207,23)]:
            self.rect(xx,yy,5,37,self.dark);self.oval(xx+2,yy+38,6,5,self.dark)
        self.p([(1,35),(79,-30),(216,13),(132,92)],CREAM)
        self.p([(1,35),(132,92),(132,102),(1,47)],"#b8bdaf")
        self.p([(132,92),(216,13),(216,22),(132,103)],self.floor)
        self.p([(38,49),(117,-18),(204,11),(129,84)],GLASS if clinical else self.accent)
        self.p([(38,49),(129,84),(129,95),(38,61)],TEAL if clinical else self.floor)
        self.p([(16,31),(66,-12),(92,-5),(43,39)],"#fff6e6")
        self.path("M19 31l24 8 46-40","none",self.wall,2)
        for xx,yy in [(0,35),(132,92)]:
            self.line(xx,yy,xx,yy-22,self.dark,4)
        self.line(0,13,132,70,self.dark,4);self.end()

    def rail(self,x,y,s=1):
        self.start(x,y,s)
        for xx in range(0,201,40): self.rect(xx,-29,3,36,self.dark)
        self.line(0,-26,201,-26,self.dark,4);self.line(0,-13,201,-13,self.dark,2);self.end()

def interiors(g,kind):
    g.room(kind in {"ward","office","classroom","kitchen","bedroom","sitting-room","cafe","workshop","studio","laboratory"})
    if kind=="ward":
        g.rect(391,255,182,10,g.dark)
        for i in range(6):
            g.rect(406+i*24,266,24,230,GLASS if i%2 else "#a4cac5")
        for x,y,s in [(137,528,.77),(270,669,1.23)]:
            g.start(x,y,s);g.bed(0,0,196);g.line(188,-100,188,68,g.dark,3);g.line(177,-98,198,-98,g.dark,3)
            g.rect(177,-88,17,26,"#c9e4d8",3);g.path("M184 -62q-10 17 0 32","none",GLASS,2);g.end()
        g.box(73,688,75,75,10,CREAM);g.monitor(84,642,56)
    elif kind=="theatre-medical":
        g.window(174,231,396,160)
        g.rect(355,174,12,67,g.dark);g.path("M362 232l-39 43 27 47","none",g.dark,9)
        g.oval(357,338,68,42,TEAL)
        for a in range(6):
            angle=a*math.tau/6;g.oval(357+40*math.cos(angle),338+21*math.sin(angle),12,7,CREAM)
        g.bed(230,650,215);g.box(97,590,86,122,11,TEAL);g.monitor(112,519,73)
        g.table(533,692,80,75);g.oval(560,681,24,7,GLASS)
    elif kind=="pharmacy":
        for x in (146,349):g.shelf(x,223,177,285,"jars")
        g.box(91,604,432,104,43,TEAL,top=CREAM)
        for x in range(105,505,42):g.rect(x,613,2,91,GLASS)
        g.monitor(419,546,67);g.rect(176,523,51,72,CREAM,4)
        g.path("M143 566q18 37 49 0Z",g.accent);g.line(164,565,186,536,g.dark,6)
    elif kind=="clinic":
        g.window(330,242,240,225);g.rect(173,264,116,254,TEAL);g.rect(184,285,91,120,GLASS);g.oval(270,422,4,4,GOLD)
        for i in range(3):
            x=117+i*120;g.rect(x,552,97,64,GLASS,10);g.box(x,616,96,11,10,TEAL)
            for dx in (9,82):g.rect(x+dx,627,6,45,g.dark)
        g.plant(545,691,1.4);g.oval(390,204,28,28,g.dark);g.oval(390,204,24,24,CREAM);g.path("M390 185v19l14 8","none",g.dark,2)
    elif kind=="office":
        g.window(396,235,188,238)
        for x,y,s in [(156,545,.7),(366,587,.8),(109,723,1.2)]:
            g.start(x,y,s);g.table(0,0,192);g.monitor(53,-58,73);g.rect(26,-6,21,7,g.dark)
            g.rect(80,12,55,56,TEAL,10);g.oval(106,64,34,8,TEAL);g.line(106,68,106,100,g.dark,4);g.line(86,101,125,101,g.dark,4);g.end()
        g.plant(574,676,1.15)
    elif kind=="newsroom":
        g.box(142,233,437,207,7,g.dark)
        for rr in range(2):
            for cc in range(4):
                xx=151+cc*106;yy=242+rr*97
                g.rect(xx,yy,100,88,["#54828b","#8fa5aa","#aa877b","#74918b"][(rr+cc)%4])
                g.path(f"M{xx+6} {yy+65}q24 -27 49 -13t39 -32","none",CREAM,2)
        g.box(203,648,291,87,42,TEAL,top=CREAM)
        g.line(430,643,435,618,g.dark,3);g.rect(427,608,9,19,g.dark,4);g.monitor(136,562,77)
        g.rect(157,611,9,70,g.dark);g.oval(162,683,38,5,g.dark)
    elif kind in ("classroom","laboratory"):
        if kind=="classroom":
            g.rect(287,242,286,167,g.dark);g.rect(295,250,270,148,"#39665e");g.rect(286,410,290,9,CREAM)
            for x,y,s in [(171,540,.75),(369,542,.75),(121,693,1.13),(396,718,1.1)]:
                g.start(x,y,s);g.table(0,0,129);g.bench(22,90,.62);g.end()
            g.oval(244,484,29,29,GLASS);g.path("M224 463q29 -10 21 13t13 18q-20 19 -28 -10Z",TEAL);g.line(246,508,252,524,g.dark,4)
        else:
            g.shelf(405,250,160,160,"jars");g.box(125,616,401,99,34,TEAL,top=CREAM)
            for x in range(140,455,81):g.rect(x,635,64,53,g.wall);g.rect(x+12,641,32,3,g.dark)
            for x,col in [(205,RUST),(250,GLASS),(312,TEAL)]:
                g.path(f"M{x} 533v27l-19 24q-3 5 7 5h36q7 -2 2 -8l-16 -21v-27Z",CREAM,g.dark,2)
                g.path(f"M{x-7} 574l-8 11h38l-8 -11Z",col)
            g.path("M419 589v-42q0-21 19-22h7v14","none",g.dark,5)
    elif kind in ("library","bookshop"):
        if kind=="library":
            for x in (147,294,442):g.shelf(x,224,134,298)
            g.table(201,682,231,86);g.bench(167,756,.83);g.bench(402,755,.72)
            g.oval(322,661,42,7,CREAM);g.rect(321,654,2,10,g.dark);g.overhead(367,317,.85)
        else:
            g.shelf(140,227,165,254);g.window(332,222,242,242)
            g.box(120,601,208,101,24,RUST);g.box(364,680,168,84,24,TEAL)
            for xx,yy in [(139,586),(180,576),(229,583),(401,653),(441,649)]:
                g.box(xx,yy,36,10,6,g.accent);g.box(xx+3,yy-9,32,8,5,CREAM)
            g.oval(514,512,31,31,g.dark);g.oval(514,512,20,20,CREAM);g.rect(500,543,31,7,GOLD)
    elif kind=="grocer":
        g.shelf(146,252,204,187,"jars");g.shelf(370,252,188,187,"jars")
        for x,y,s in [(106,557,1),(350,597,1.05),(193,733,1.13)]:
            g.start(x,y,s);g.box(0,0,150,57,17,RUST)
            for rr in range(2):
                for i in range(6):
                    xx=14+i*21+rr*5;yy=-6-rr*11
                    g.oval(xx,yy,11,10,[GOLD,TEAL,RUST][int(x)%3]);g.line(xx,yy-8,xx+3,yy-13,g.dark,2)
            for yy in (11,24,38):g.line(3,yy,146,yy,g.light,2)
            g.end()
    elif kind=="museum":
        g.rect(177,232,197,182,g.dark);g.rect(184,239,183,168,GOLD);g.rect(194,249,163,147,GLASS)
        g.path("M194 353l46-51 34 39 27-32 56 55v32H194Z",TEAL)
        g.box(411,440,93,73,19,CREAM);g.path("M431 420q28 -7 15 -35q-8 -22 9 -41q15 -14 27 3q14 19 1 37q-10 16 7 27l8 14h-64Z",g.floor)
        g.box(159,641,310,78,28,g.dark);g.rect(165,503,291,125,"#a7c4c1")
        g.path("M247 600q29 -26 63 -27l40 -28 13 4 -26 37 -32 6 -10 19 -5 -19 -34 11Z",CREAM)
        for xx in (161,455):g.rect(xx,499,5,140,g.dark)
    elif kind=="cafe":
        g.shelf(421,248,147,133,"jars");g.box(385,564,176,71,22,TEAL)
        g.rect(439,516,68,43,g.dark,5);g.rect(445,522,57,10,GLASS);g.oval(478,549,10,5,CREAM)
        for x,y in [(169,600),(319,721)]:
            g.oval(x,y,75,23,g.light);g.rect(x-4,y+7,8,63,g.dark);g.oval(x,y+73,34,8,g.dark)
            g.rect(x-6,y-15,20,15,CREAM,4);g.oval(x+14,y-9,5,4,g.light)
            g.bench(x-80,y+50,.54)
        g.overhead(252,289);g.overhead(491,306)
    elif kind=="kitchen":
        g.window(390,235,186,202)
        g.box(140,541,429,118,17,TEAL,top=CREAM)
        for x in (151,232,313,394,475):
            g.rect(x,549,72,99,g.wall);g.rect(x+49,558,14,3,g.dark)
        g.rect(285,550,92,99,g.dark);g.rect(293,581,76,52,GLASS)
        for x in (298,318,338,358):g.oval(x,563,4,4,GOLD)
        g.path("M469 529v-38q2-20 22-17v14","none",g.dark,5)
        g.box(79,718,267,96,39,g.accent);g.oval(195,698,39,10,TEAL);g.oval(189,692,10,8,RUST);g.oval(205,690,10,8,GOLD)
    elif kind=="bedroom":
        g.rect(140,510,228,104,TEAL,8);g.bed(155,596,299,False)
        g.box(494,638,79,63,14,g.accent);g.rect(527,604,5,27,g.dark);g.p([(509,603),(517,572),(542,572),(551,603)],CREAM)
        g.rect(446,244,104,142,g.dark);g.rect(451,249,94,132,CREAM);g.path("M456 355q33 -63 68 -54l17 67h-83Z",GLASS)
        g.oval(345,861,175,32,g.floor)
    elif kind=="sitting-room":
        g.rect(217,549,266,110,TEAL,21);g.rect(206,583,29,87,GLASS,11);g.rect(468,582,29,88,GLASS,11)
        g.rect(229,614,238,41,GLASS,10);g.rect(245,656,7,16,g.dark);g.rect(459,656,7,16,g.dark)
        g.p([(248,600),(256,558),(303,568),(297,607)],GOLD);g.p([(407,604),(397,563),(438,551),(450,594)],g.accent)
        g.oval(356,764,175,37,g.light);g.table(270,711,127,40,14)
        g.line(551,657,551,502,g.dark,5);g.oval(551,659,28,6,g.dark);g.p([(517,501),(532,458),(570,458),(583,501)],CREAM)
    elif kind=="workshop":
        g.rect(368,229,195,191,g.dark);g.rect(377,239,177,171,g.floor)
        for x in range(393,540,19):
            for y in range(253,401,20):g.oval(x,y,1.7,1.7,g.dark)
        g.path("M410 282l38 37m-33 -42l-16 16","none",CREAM,8);g.path("M480 327l18-43m-3 -5q13 8 22-7","none",TEAL,8)
        g.table(113,643,410,108,26);g.box(137,623,58,30,10,TEAL);g.rect(405,572,56,55,g.accent,8)
        g.shelf(462,669,99,75)
    elif kind=="studio":
        for xx in (167,453):
            g.box(xx,420,60,101,8,g.dark);g.oval(xx+30,473,20,20,g.floor);g.oval(xx+30,473,12,12,g.dark);g.oval(xx+30,440,8,8,CREAM)
        g.box(133,649,387,81,30,g.dark,top=GLASS)
        for xx in range(171,409,17):
            g.line(xx,635,xx+7,621,g.dark,2);g.rect(xx,627,6,4,GOLD)
        g.monitor(315,523,89);g.path("M516 623l-2 -91 -66 -31","none",g.dark,5);g.rect(430,492,28,11,CREAM,4)
        for x in range(414,553,16):g.line(x,248,x,376,g.floor,7)
    elif kind=="auditorium":
        g.rect(138,228,443,239,g.dark)
        g.path("M141 229h98q-9 121-98 185ZM580 229h-98q9 121 98 185Z",RUST)
        g.p([(116,480),(603,480),(660,523),(62,523)],g.accent)
        for rr in range(4):
            spacing=50+rr*9
            for cc in range(8):
                xx=360+(cc-3.5)*spacing;yy=566+rr*69
                g.rect(xx-20-rr*3,yy,41+rr*6,29+rr*3,g.dark,8);g.rect(xx-18-rr*3,yy,37+rr*6,23+rr*3,RUST,7)
    elif kind=="swimming-pool":
        g.window(142,214,442,204)
        g.p([(195,505),(528,505),(723,963),(-5,963)],CREAM);g.p([(202,516),(518,516),(693,939),(20,939)],GLASS)
        for i in range(1,5):
            x=202+i*63;xx=20+i*135;g.line(x,518,xx,936,CREAM,5);g.line(x,533,xx-1,930,TEAL,1)
        for xx in [489,511]:g.path(f"M{xx} 543v-70q8 -23 18 0v38","none",g.dark,4)
    elif kind=="airport-hall":
        g.window(139,226,446,267)
        g.path("M197 384l88 10 82 -21 21 2 -48 26 50 9 24-8 6 2 -23 18 -107 -12 -79 -7Z",g.far)
        g.rect(144,494,433,9,g.dark)
        for i in range(3):g.bench(117+i*142,618,.92)
        g.box(373,722,78,90,12,g.accent);g.path("M389 716v-26h28v26","none",g.dark,5);g.oval(386,818,6,6,g.dark);g.oval(439,818,6,6,g.dark)
        g.oval(501,212,24,24,g.dark);g.oval(501,212,20,20,CREAM);g.path("M501 198v14l10 6","none",g.dark,3)
    elif kind=="bakery":
        g.shelf(155,260,245,172,"produce")
        g.path("M418 441V323q71-107 143 0v118Z",RUST);g.path("M441 431v-91q49-72 96 0v91Z",g.dark)
        g.box(126,620,385,102,26,TEAL);g.rect(132,502,370,108,GLASS)
        for x in range(169,481,55):
            g.oval(x,588,23,11,GOLD)
            for off in (-6,1,9):g.line(x+off,582,x+off-4,590,CREAM,2)
        g.rect(131,495,374,7,g.dark);g.rect(132,505,5,110,g.dark);g.rect(493,505,5,109,g.dark)

def block_windows(g,x,y,cols,rows,w=37,h=31,gap=14):
    for rr in range(rows):
        for cc in range(cols):
            xx=x+cc*(w+gap);yy=y+rr*(h+gap)
            g.rect(xx+2,yy+3,w,h,g.dark);g.rect(xx,yy,w,h,GLASS)
            g.p([(xx,yy+h*.7),(xx+w*.63,yy),(xx+w*.81,yy),(xx,yy+h*.9)],"#b7d1c7")
            g.rect(xx+w*.62,yy,2,h,g.dark)


def track(g):
    for x,xx in [(343,29),(388,342),(423,447),(457,702)]:g.line(x,521,xx,1091,g.dark,5)
    for y in (566,597,634,680,735,804,895,1006):
        b=(y-521)/570;g.line(344-314*b,y,388-46*b,y+1,g.accent,7*b+1)
        g.line(423+24*b,y,457+245*b,y+1,g.accent,7*b+1)


def train(g,x,y,s=1):
    g.start(x,y,s);g.path("M0 15Q6 -8 32 -14L183 -43Q225 -50 243 -23L259 16V58L183 75 0 95Z",CREAM)
    g.p([(2,55),(183,33),(259,16),(259,37),(183,56),(0,77)],TEAL)
    for i in range(7):
        xx=10+i*23; yy=7-i*3
        g.p([(xx,yy),(xx+16,yy-2),(xx+16,yy+23),(xx,yy+25)],g.dark)
    g.p([(187,-23),(232,-26),(245,4),(185,10)],GLASS)
    g.oval(200,46,6,4,GOLD);g.oval(244,34,6,4,GOLD)
    for xx in (33,83,136,191):g.oval(xx,90-xx*.135,7,10,g.dark)
    g.end()


def jet(g,x,y,s):
    g.start(x,y,s)
    g.oval(3,70,174,10,g.floor)
    g.path("M-190 21Q-184 9-169 8L-72 0 -2 -87 24 -92 0 -2 100 -11 134 -54 148 -57 143 -7Q175 -1 190 13Q185 25 149 29L13 37 -49 88 -74 90 -43 34 -164 34Q-187 34 -190 21Z",CREAM)
    g.path("M-186 25Q-104 37 10 26L186 11Q186 27 151 30L5 39 -164 36Z",g.far)
    g.path("M-13 1L8 -70 23 -88 1 -1Z",GLASS)
    for xx in range(-130,127,14):g.oval(xx,16-xx*.08,3.4,3.4,g.dark)
    g.path("M137 0q16 1 24 9l-16 1Z",g.dark)
    for xx,yy in [(4,-25),(-55,60)]:g.oval(xx,yy,21,7,g.floor);g.oval(xx+13,yy,6,7,g.dark)
    g.end()


def truck(g,x,y,s=1,medical=False):
    g.start(x,y,s);g.box(0,0,86,42,10,CREAM);g.path("M87 12h27l19 23v13H87Z",g.accent)
    g.path("M91 16h19l13 16H91Z",GLASS)
    if medical:
        g.path("M8 23h17l6-11 9 23 9-15h25","none",TEAL,3);g.rect(14,-7,16,4,GLASS)
    for xx in [19,105]:g.oval(xx,46,12,12,g.dark);g.oval(xx,46,5,5,g.floor)
    g.end()


def outdoor(g,kind):
    g.outside()
    if kind=="stadium":
        g.oval(369,683,334,74,g.floor)
        g.path("M33 514Q66 358 319 341Q563 315 677 436L644 627Q575 730 334 748Q126 735 62 657Z",g.dark)
        for i in range(20):
            xx=66+i*29;yy=595+52*math.sin(i*math.pi/19)
            g.p([(xx,yy),(xx+15,yy+3),(xx+8,yy+68),(xx+2,yy+69)],g.far)
        g.oval(353,500,320,161,CREAM);g.oval(352,504,288,134,g.far)
        for rr in range(7):g.oval(352,505,277-rr*8,124-rr*8,["#7898a0","#c1ab8e","#486a78"][rr%3])
        g.p([(191,489),(423,449),(539,512),(282,567)],"#76a381")
        for rr in range(6):
            l=rr/6;r=(rr+.5)/6
            g.p([(191+232*l,489-40*l),(191+232*r,489-40*r),(282+257*r,567-55*r),(282+257*l,567-55*l)],"#8cb18b")
        g.path("M204 489l217-36 102 58-241 50Z M312 471l91 63","none",CREAM,2);g.oval(355,501,18,8,CREAM);g.oval(355,501,16,6,"#76a381")
        for x,y in [(60,428),(626,391),(202,360)]:
            g.line(x,y,x-8,y-77,g.dark,4);g.rect(x-29,y-84,42,8,g.dark)
            for xx in range(4):g.oval(x-24+xx*10,y-81,3,2,CREAM)
    elif kind in {"hospital","school","fire-station","terrace","warehouse"}:
        g.path("M0 761L720 700v180L0 982Z",g.floor);g.path("M0 775l720-61","none",CREAM,3)
        if kind=="hospital":
            g.box(86,357,355,247,65,CREAM,top=g.light);g.box(394,443,172,170,49,g.wall)
            block_windows(g,104,378,6,3,35,31,18);block_windows(g,417,465,3,2,31,28,16)
            g.box(188,581,239,24,45,TEAL)
            for x in [199,407]:g.rect(x,601,7,68,g.dark)
            g.rect(239,613,104,47,GLASS);g.rect(290,613,3,47,g.dark);truck(g,366,672,1.1,True)
            g.tree(83,692,.73)
        elif kind=="school":
            g.box(107,454,440,177,45,"#bf816c");g.p([(86,454),(179,375),(550,375),(588,429),(550,454)],g.dark)
            g.p([(257,451),(335,367),(414,451)],CREAM);g.p([(269,447),(335,376),(402,447)],g.accent)
            block_windows(g,120,484,3,2,31,35,14);block_windows(g,389,484,3,2,31,35,14)
            g.rect(302,519,65,112,g.dark);g.oval(335,434,21,21,g.light);g.path("M335 421v13l9 6","none",g.dark,2)
            g.tree(589,685,.88);g.line(89,712,287,689,g.dark,3)
            for i in range(18):g.rect(92+i*11,683-i*1.2,3,38,g.dark)
        elif kind=="fire-station":
            g.box(97,417,413,208,56,RUST);g.box(514,323,63,287,24,g.wall);block_windows(g,526,355,1,3,31,35)
            for i in range(3):
                x=122+i*129;g.rect(x,471,108,153,g.dark,4);g.rect(x+5,477,98,145,CREAM)
                for yy in range(486,612,15):g.line(x+6,yy,x+101,yy,g.floor,2)
                for cc in range(3):g.rect(x+12+cc*29,498,22,15,GLASS)
            g.box(106,399,404,15,54,g.dark);truck(g,287,675,.87)
        elif kind=="terrace":
            for i in range(5):
                x=36+i*130;y=475-i*8
                g.rect(x,y,130,164,[RUST,"#d7bb93","#ab8680"][i%3]);g.p([(x-8,y),(x+29,y-58),(x+142,y-58),(x+130,y)],g.dark)
                g.rect(x+32,y-82,13,40,RUST);g.rect(x+30,y-85,17,7,g.dark)
                block_windows(g,x+14,y+16,2,1,34,34,26);g.rect(x+19,y+81,41,81,TEAL);g.rect(x+25,y+89,28,28,GLASS);g.rect(x+80,y+83,32,41,GLASS)
                g.rect(x+10,y+160,60,7,CREAM)
            for x in (124,398,613):g.tree(x,716,.55)
        else:
            for i in range(3):
                xx=78+177*i
                g.p([(xx,463),(xx,414),(xx+53,370),(xx+170,413),(xx+170,463)],g.dark)
                g.p([(xx+7,411),(xx+50,378),(xx+50,411)],GLASS)
                g.rect(xx,429,176,171,g.wall);g.rect(xx+14,456,141,142,g.far)
                for k in range(8):g.rect(xx+16,464+k*15,137,2,g.dark)
            g.box(63,600,563,29,20,g.dark);truck(g,174,660,1.1)
            for x in (376,428,488):g.box(x,669,43,35,15,g.accent)
    elif kind in {"railway-platform","railway-cutting","tram"}:
        track(g)
        if kind=="railway-platform":
            g.p([(0,406),(292,451),(383,505),(0,516)],g.dark);g.p([(0,405),(291,443),(310,453),(0,419)],CREAM)
            for x,h in [(72,261),(251,117),(319,59)]:
                y=719-(x*.45);g.rect(x,y-h,7,h,g.dark);g.path(f"M{x} {y-h+27}l-24 -29m25 27l26 -23","none",g.dark,4)
            g.p([(0,668),(331,518),(350,527),(119,836),(0,897)],g.wall);train(g,375,535,.93);g.bench(44,655,.72)
        elif kind=="tram":
            g.path("M0 628l314-124 83 15L0 777Z",g.wall)
            for i in range(4):
                xx=33+i*89;g.box(xx,395+i*12,64,141-i*13,11,[RUST,CREAM,GLASS][i%3]);block_windows(g,xx+6,411+i*12,2,2,15,20,10)
            train(g,220,644,1.28);g.path("M286 611l31-45 39 17-19 27M0 418l720 143","none",g.dark,3)
        else:
            g.p([(0,397),(217,433),(348,515),(89,876),(0,918)],TEAL)
            g.p([(720,399),(529,450),(450,524),(651,825),(720,910)],g.accent)
            for i in range(5):g.path(f"M{585+i*26} {481+i*39}l80 -34","none",g.wall,4)
            g.path("M301 528v-53q57 -67 124 1v52Z",g.dark);train(g,243,592,1.09)
    elif kind=="airport-apron":
        g.p([(0,644),(720,532),(720,1280),(0,1280)],g.far)
        g.path("M0 936q352-219 720-249","none",GOLD,9)
        g.box(54,463,263,85,29,CREAM);block_windows(g,71,475,6,1,29,25,10)
        g.p([(450,514),(463,384),(496,384),(508,507)],CREAM);g.p([(449,382),(440,347),(518,340),(509,380)],g.dark);g.rect(451,350,54,16,GLASS)
        jet(g,373,682,1.5)
    elif kind in {"harbour","container-yard","dry-dock"}:
        if kind!="container-yard":g.water(562)
        g.p([(0,658),(525,547),(720,585),(155,769),(0,785)],g.wall)
        def crane(x,y,s):
            g.start(x,y,s);g.path("M0 0l10-183h16l17 183M5 -162l35 148M21 -173l-17 139","none",g.dark,6)
            g.p([(0,-183),(118,-211),(124,-203),(22,-165)],g.accent);g.line(105,-203,104,-112,g.dark,2);g.path("M104 -111q-2 11 7 6","none",g.dark,3);g.end()
        crane(120,586,.96);crane(506,521,.75)
        if kind=="harbour":
            g.path("M80 720l28 64q166 37 291-53l36-55-72 32Z",g.dark);g.p([(125,708),(157,641),(229,636),(250,695)],CREAM)
            g.rect(179,609,24,34,g.accent);g.path("M242 685l63-14 17 15 -80 19Z",RUST)
        elif kind=="container-yard":
            for rr in range(3):
                for cc in range(3):
                    xx=83+cc*174+rr*20;yy=459+rr*82-cc*13
                    color=[RUST,TEAL,"#c29a69"][(rr+cc)%3];g.box(xx,yy,139,57,26,color)
                    for j in range(10):g.rect(xx+9+j*13,yy+5,3,48,g.dark)
        else:
            for i in range(4):g.path(f"M0 {711+i*25}l326 -97 383 21","none",g.light,11)
            g.path("M211 610L577 549 527 676 325 764Z",g.dark);g.p([(211,610),(327,751),(313,674)],RUST)
            g.p([(264,609),(340,554),(502,533),(561,552)],CREAM);g.box(351,522,83,47,16,g.wall);g.rect(392,488,15,37,g.accent)
    elif kind=="lighthouse":
        g.water(551);g.path("M0 774l138-118 116 9 78-58 128 8 84-67 86 24 90-38v226L0 920Z",g.dark)
        g.path("M349 643l36-236h38l34 219Z",CREAM);g.p([(362,563),(372,501),(436,497),(445,554)],RUST)
        g.rect(381,372,46,35,GLASS);g.rect(376,368,57,8,g.dark);g.p([(374,368),(404,337),(435,368)],g.dark);g.rect(377,406,55,11,g.dark)
        for x in (385,398,412,425):g.rect(x,376,3,27,g.dark)
        g.rect(392,588,18,42,g.dark);g.path("M28 799q101-31 179-24t148 -19","none",CREAM,5)
    elif kind=="canal-lock":
        g.water(509)
        g.p([(0,600),(234,469),(291,479),(95,975),(0,1023)],g.wall);g.p([(720,583),(506,467),(461,488),(633,982),(720,1047)],g.wall)
        for i in range(8):
            y=602+i*32;g.line(26,y,203-i*10,y-48,g.floor,4);g.line(547+i*10,y-47,697,y,g.floor,4)
        g.p([(151,641),(356,675),(356,772),(150,712)],g.dark);g.p([(356,675),(555,609),(555,682),(356,772)],g.dark)
        g.path("M157 645l197 112m3-74l193-65","none",g.accent,8);g.rail(152,634,.9);g.rail(367,629,.83)
    elif kind=="bridge":
        g.water(577)
        for xx,yy,s in [(460,572,.73),(129,707,1.15)]:
            g.start(xx,yy,s);g.p([(0,0),(8,-212),(27,-217),(28,0)],g.dark);g.p([(79,-9),(82,-226),(99,-228),(109,-13)],g.dark)
            g.path("M15-164l76-18 M17-122l73-18 M18-39l74-18","none",g.far,8);g.end()
        g.path("M-38 765L714 548","none",g.dark,20);g.path("M-39 754l754-216","none",CREAM,7)
        g.path("M-40 666Q64 637 150 457Q255 665 479 413Q563 517 719 433","none",g.dark,5)
        for x in range(25,701,25):
            y=741-(x*.288);height=65+53*abs(math.sin(x*.011))
            g.line(x,y-height,x,y,g.far,2)
    elif kind=="dam":
        g.water(508)
        g.path("M0 608q346 -19 720 -108v54Q411 807 0 787Z",g.wall)
        for i in range(7):
            xx=60+i*91;yy=606-i*10
            g.p([(xx,yy),(xx+52,yy-6),(xx+60,yy+96),(xx+24,yy+142)],g.dark)
            g.path(f"M{xx+10} {yy+24}q9 62 -24 133l54 -10q28-69 2-130Z",CREAM)
        g.path("M0 602q360 -18 720-107","none",g.dark,6);g.rail(151,577,1.2)
    elif kind=="wind-farm":
        for x,y,s in [(116,583,.5),(543,577,.72),(310,726,1.35)]:
            g.start(x,y,s);g.p([(-8,0),(-2,-145),(4,-145),(9,0)],CREAM)
            for angle in (0,120,240):
                g.items.append(f'<g transform="translate(0 -146) rotate({angle})">')
                g.p([(0,0),(-7,-21),(1,-111),(6,-33),(5,-3)],CREAM);g.end()
            g.oval(0,-146,7,7,g.dark);g.end()
        g.path("M0 896q244-146 482-103t238-38","none",g.light,9)
    elif kind=="solar-farm":
        for row in range(4):
            for i in range(4):
                x=34+i*153+row*10;y=456+row*88-i*5;w=115+row*7
                g.rect(x+22,y+48,4,24,g.dark);g.rect(x+w-8,y+45,4,22,g.dark)
                g.p([(x+16,y),(x+w+16,y-7),(x+w,y+51),(x,y+58)],g.dark)
                for c in range(5):g.line(x+17+c*w/5,y-c*1.4,x+1+c*w/5,y+57-c*1.4,GLASS,2)
                for r in (18,36):g.line(x+16-r*.27,y+r,x+w+16-r*.27,y+r-7,GLASS,2)
    elif kind=="water-tower":
        for xx in (242,369):g.path(f"M{xx} 692l23-245m38 248l-20-248","none",g.dark,8)
        g.path("M250 655l145-160m-147 2l147 151","none",g.far,6)
        g.path("M227 371q89-41 187-13v95q-96 64-187-6Z",CREAM);g.oval(320,365,94,25,g.dark)
        g.oval(320,361,93,22,g.accent);g.path("M230 404q87 34 181 3","none",g.floor,4)
        g.tree(533,711,.95);g.tree(130,684,.56)
    elif kind=="observatory":
        g.box(181,494,279,128,35,g.wall)
        g.path("M159 498q7-164 164-164q150 0 160 164Z",g.dark);g.path("M173 491q39-134 147-150q-66 42-62 150Z",g.far)
        g.path("M325 342q81 41 79 149","none",g.floor,4);g.path("M348 353l22-3 52 131-24 6Z",CREAM)
        g.box(159,494,323,16,22,CREAM);g.rect(287,548,63,75,g.dark);g.tree(568,693,.71)
    elif kind=="excavation":
        for rr in range(4):
            pts=[(47+rr*58,648-rr*21),(313,504+rr*15),(658-rr*49,574+rr*12),(424,798-rr*43)]
            g.p(pts,[g.wall,g.accent,"#b08769","#96725e"][rr])
        g.path("M71 648l268-125 279 59","none",CREAM,6)
        for xx,yy in [(158,609),(294,553),(454,562),(552,593),(426,702)]:
            g.rect(xx,yy-24,3,32,g.dark);g.p([(xx+3,yy-25),(xx+21,yy-19),(xx+3,yy-12)],GOLD)
        g.path("M251 735l81-96m-65 106l81-96m-76 80l18 8m-6-24l17 8m-4-24l17 8","none",g.dark,5)
    elif kind=="greenhouse":
        g.box(130,579,419,62,47,g.wall)
        g.p([(130,579),(130,425),(230,346),(583,358),(592,555),(549,593)],GLASS)
        g.path("M130 579V425l100-79 319 39v197M130 425l419 23 39-85 M230 346l-2 237M549 448l-73-86","none",CREAM,6)
        for i in range(1,8):g.line(131+i*52,422+i*3,131+i*52,583,CREAM,4)
        g.rect(299,476,78,114,TEAL);g.rect(305,482,66,76,GLASS)
        for i in range(6):g.plant(113+i*91,663+i%2*18,.65)
    elif kind=="substation":
        for x in (88,265,478):
            g.rect(x,379,8,276,g.dark);g.rect(x+91,379,8,270,g.dark);g.rect(x-6,379,111,8,g.dark)
            for dx in (10,45,80):
                for i in range(4):g.oval(x+dx,402+i*7,8,3,CREAM)
                g.line(x+dx,385,x+dx,423,g.dark,2)
        g.path("M98 437q85 72 176-3t216-9","none",g.dark,2)
        for x in (139,370):
            g.box(x,579,109,64,20,g.far)
            for i in range(7):g.rect(x+6+i*14,586,4,49,g.dark)
            for dx in (20,70):g.rect(x+dx,548,7,29,g.dark);g.oval(x+dx+3,551,9,4,CREAM)
    else:raise ValueError(kind)


def foreground(g, kind):
    """Add material and scale cues along the edges of the clear performer area."""
    if kind in {"hospital","school","fire-station","terrace","warehouse"}:
        g.path("M0 979l720-107v12L0 997Z",g.light)
        g.path("M0 995l720-111","none",g.floor,3)
        for x in (31,246,493,665):g.line(x,996-x*.151,x-42,1048-x*.151,g.floor,2)
        if kind=="hospital":
            for i in range(6):
                x=46+i*78
                g.p([(x,839-x*.139),(x+35,834-x*.139),(x+6,874-x*.139),(x-31,880-x*.139)],g.light)
        elif kind=="warehouse":
            for i in range(7):
                x=82+i*61
                g.p([(x,726),(x+16,724),(x-1,751),(x-19,753)],GOLD)
        elif kind=="fire-station":
            for x in (34,612):
                g.p([(x,788),(x+24,781),(x+18,741),(x+9,744)],RUST)
                g.p([(x+8,759),(x+20,757),(x+22,765),(x+5,768)],CREAM)
                g.p([(x-6,790),(x+24,783),(x+30,789),(x-2,796)],g.dark)
        else:
            g.p([(58,978),(121,968),(144,972),(79,984)],g.dark)
            for i in range(6):g.line(68+i*10,977-i*1.4,79+i*10,980-i*1.5,g.floor,2)
    elif kind in {"harbour","dry-dock","container-yard","canal-lock"}:
        g.p([(-80,1023),(116,923),(187,936),(-17,1051)],g.floor)
        g.p([(0,1017),(126,951),(138,960),(0,1042)],g.dark)
        g.oval(40,999,21,9,g.dark);g.rect(27,970,22,27,g.dark);g.oval(38,970,19,7,g.light)
        g.path("M20 974q23 12 36 0q16 43 57 40","none",GOLD,3)
    elif kind in {"solar-farm","wind-farm","water-tower","observatory","greenhouse","excavation"}:
        for base in [24,61,622,664,701]:
            y=g.rng.randrange(888,944)
            for i in range(7):
                xx=base+i*3;h=g.rng.randrange(9,29)
                g.path(f"M{xx} {y}q-1 {-h*.5} {g.rng.randrange(-11,12)} {-h}","none",g.floor,2.2)
        if kind=="observatory":
            g.path("M0 832q195-54 331-39t389-109","none",g.far,5)
    elif kind in {"railway-platform","railway-cutting","tram"}:
        for i in range(30):
            xx=g.rng.choice([g.rng.randrange(25,73),g.rng.randrange(635,696)]);yy=g.rng.randrange(833,1003)
            g.p([(xx,yy),(xx+5,yy-3),(xx+14,yy),(xx+8,yy+3)],g.floor)
        if kind=="railway-platform":
            for i in range(12):
                xx=18+i*13;yy=800-i*15
                g.oval(xx,yy,3,2,GOLD)
    elif kind=="airport-apron":
        g.path("M530 902l190-58m-152 97l152-46","none",g.light,4)
        g.p([(32,877),(115,850),(134,852),(50,879)],g.dark)
    elif kind=="stadium":
        for xc in (80,597):
            g.tree(xc,798,.46)
        g.path("M0 863q189-112 379-85t341-57","none",g.light,5)
    elif kind=="bridge":
        g.path("M0 954q86-78 194-94l-65 47 -129 71Z",g.floor)
    elif kind=="lighthouse":
        for x,y,s in [(108,806,1),(182,780,.56),(475,750,.89)]:
            g.start(x,y,s);g.path("M0 0q14 -9 27-5l18 -9 11 8-29 12Z",CREAM);g.end()
    elif kind in {"office","newsroom","studio"}:
        g.path("M484 720q39 43 8 68t35 37","none",g.floor,3)
    elif kind=="museum":
        for x,y in [(119,743),(417,774),(559,723)]:
            g.line(x,y-66,x,y,g.dark,4);g.oval(x,y-67,5,5,GOLD);g.oval(x,y,14,4,g.dark)
        g.path("M119 680q144 77 298 30q75 18 142 -49","none",RUST,4)
    elif kind=="bakery":
        g.start(86,761,.85);g.box(0,0,53,85,10,RUST);g.rect(6,6,41,62,g.dark)
        for i in range(3):
            g.path(f"M13 {22+i*16}q8 -11 24 -4q-5 10-24 4Z",GOLD)
        g.end()


INDOORS = [
    ("ward","Hospital ward","lake","hospital,ward,health,beds,care"),
    ("theatre-medical","Operating theatre","steel","hospital,surgery,operating theatre,health"),
    ("pharmacy","Community pharmacy","leaf","pharmacy,chemist,shop,medicine"),
    ("clinic","Clinic waiting room","lake","clinic,waiting room,hospital,health"),
    ("office","Shared office","linen","office,desk,work,business"),
    ("newsroom","Television newsroom","night","broadcast,studio,newsroom,media"),
    ("classroom","School classroom","leaf","school,classroom,teaching,education"),
    ("laboratory","School science laboratory","steel","school,laboratory,science,chemistry"),
    ("library","Public reading room","linen","library,books,reading,education"),
    ("bookshop","Neighbourhood bookshop","brick","shop,bookshop,books,retail"),
    ("grocer","Greengrocer","leaf","shop,grocer,produce,market,food"),
    ("museum","Museum gallery","linen","museum,gallery,art,exhibit"),
    ("cafe","Corner café","brick","cafe,food,restaurant,coffee"),
    ("kitchen","Domestic kitchen","lake","home,house,kitchen,cooking"),
    ("bedroom","Domestic bedroom","plum","home,house,bedroom,sleep"),
    ("sitting-room","Domestic sitting room","linen","home,house,living room,sofa"),
    ("workshop","Repair workshop","steel","workshop,tools,craft,industry"),
    ("studio","Sound recording studio","night","studio,music,recording,audio"),
    ("auditorium","Theatre auditorium","plum","theatre,theater,stage,auditorium"),
    ("swimming-pool","Indoor swimming pool","lake","swimming pool,sport,leisure,water"),
    ("airport-hall","Airport departure concourse","steel","airport,concourse,terminal,air travel"),
    ("bakery","High street bakery","brick","shop,bakery,bread,food"),
]
OUTDOORS = [
    ("stadium","Football stadium bowl","steel","football,stadium,arena,pitch,sport"),
    ("hospital","Hospital entrance and ambulance bay","lake","hospital,ambulance,health,exterior"),
    ("school","School courtyard","brick","school,education,courtyard,exterior"),
    ("fire-station","Fire station appliance bays","brick","fire station,emergency service,building"),
    ("terrace","Terraced residential street","brick","terrace,home,street,housing"),
    ("warehouse","Warehouse loading dock","steel","warehouse,loading dock,industry,logistics"),
    ("railway-platform","Railway station platform","lake","railway,station,train,platform,transport"),
    ("railway-cutting","Rail cutting and tunnel","leaf","railway,train,tunnel,cutting,infrastructure"),
    ("tram","Street tram stop","brick","tram,railway,street,transport"),
    ("airport-apron","Airport apron and control tower","steel","airport,apron,aircraft,plane,runway,aviation"),
    ("harbour","Working harbour","coast","port,harbour,harbor,ship,crane"),
    ("container-yard","Container terminal","steel","container,port,crane,shipping,logistics"),
    ("dry-dock","Shipyard dry dock","coast","dock,shipyard,ship,repair"),
    ("lighthouse","Lighthouse and breakwater","coast","lighthouse,sea,coast,breakwater,navigation"),
    ("canal-lock","Canal lock gates","leaf","canal,lock,gate,waterway,infrastructure"),
    ("bridge","Suspension bridge","steel","bridge,river,transport,infrastructure"),
    ("dam","Hydroelectric spillway","lake","dam,spillway,hydropower,reservoir,energy"),
    ("wind-farm","Onshore wind farm","leaf","wind farm,wind turbine,renewable energy,landscape"),
    ("solar-farm","Solar panel field","leaf","solar farm,solar panel,renewable energy,landscape"),
    ("water-tower","Water tower","brick","water tower,tank,water,infrastructure"),
    ("observatory","Hilltop observatory","night","observatory,astronomy,telescope,science"),
    ("excavation","Excavation trench","linen","archaeology,dig,excavation,ground"),
    ("greenhouse","Glasshouse and nursery","leaf","garden,plants,greenhouse,agriculture"),
    ("substation","Electricity substation","steel","electricity,substation,grid,power,infrastructure"),
]


def assets():
    for draw, records in ((interiors, INDOORS), (outdoor, OUTDOORS)):
        for name,title,palette,tags in records:
            g = Drawing(name, palette)
            draw(g, name)
            foreground(g, name)
            yield {"id":"place-"+name, "title":title, "kind":"scene",
                   "tags":tags.split(","), "svg":g.svg(title)}
