"""Original, deterministic science illustrations. All distances and time traces are schematic."""
from html import escape
from math import asin, atan2, cos, pi, sin, sqrt
from random import Random

INK="#20383e"; MILK="#f4edcf"; BRASS="#f4be73"; AQUA="#9ddace"; BLUE="#74b7d0"
CORAL="#ee987f"; SHALE="#8a7866"; MUTED="#9db5ac"; GOLD="#e2bb72"
PALETTES={
    "ocean":("#1c464e","#35616a","#173744"),
    "weather":("#314d61","#526b76","#2b4456"),
    "earth":("#474741","#726459","#3c423d"),
    "space":("#202944","#39405c","#1d2b40"),
    "sleep":("#36374c","#51546a","#30394b"),
}
def p(d,c="none",stroke="none",w=0,attr=""):
    return f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {attr}/>'
def l(d,c,w=2,attr=""):return p(d,"none",c,w,attr)
def c(x,y,r,col,attr=""):return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{col}" {attr}/>'
def e(x,y,rx,ry,col,attr=""):return f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{col}" {attr}/>'
def b(x,y,w,h,col,rad=0,attr=""):return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rad}" fill="{col}" {attr}/>'
def group(children,transform="",attr=""):
    return f'<g transform="{transform}" {attr}>{"".join(children)}</g>'
def label(x,y,s,size=22,col=MILK,anchor="start",serif=False,weight=500):
    face="Georgia, serif" if serif else "DejaVu Sans, sans-serif"
    return f'<text x="{x}" y="{y}" fill="{col}" text-anchor="{anchor}" font-family="{face}" font-size="{size}" font-weight="{weight}">{escape(s)}</text>'
def leader(x,y,txt,side="start"):
    return l(f"M{x} {y+4} h{40 if side=='start' else -40}",BRASS,1.6)+label(x,y-5,txt,17,MILK,side)
def arrow(points,col,w=5,head=13):
    q="M"+" L".join(f"{x:.2f} {y:.2f}" for x,y in points)
    x,y=points[-1]; px,py=points[-2]; a=atan2(y-py,x-px)
    xs=x-head*cos(a);ys=y-head*sin(a)
    return l(q,col,w)+p(f"M{x:.2f} {y:.2f} L{xs+head*.44*sin(a):.2f} {ys-head*.44*cos(a):.2f} L{xs-head*.44*sin(a):.2f} {ys+head*.44*cos(a):.2f}Z",col)
def smooth(d,end,col,w=6):
    # The arrowhead follows the tangent of the final segment.
    x,y,a=end; dx=12*cos(a);dy=12*sin(a)
    return l(d,col,w)+arrow([(x-dx,y-dy),(x,y)],col,w,15)
def dots(seed,n,box,col,rmin=.5,rmax=2):
    rng=Random(seed);x,y,w,h=box
    return ''.join(c(x+rng.random()*w,y+rng.random()*h,rng.uniform(rmin,rmax),col) for _ in range(n))
def gradient(name,stops,horiz=False):
    attr='x2="1" y2="0"' if horiz else 'x2="0" y2="1"'
    return f'<linearGradient id="{name}" {attr}>'+''.join(f'<stop offset="{i/(len(stops)-1):.3f}" stop-color="{col}"/>' for i,col in enumerate(stops))+'</linearGradient>'
def svg(w,h,els,defs=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{defs}</defs>{"".join(els)}</svg>'
def cloud(x,y,s=1,col="#bdcfbf"):
    return group([p("M-56 13 Q-51 -4 -31 -6 Q-22 -28 -3 -23 Q11 -45 31 -27 Q42 -20 42 -10 Q60 -12 72 9 Q20 19 -56 13Z",col)],f"translate({x} {y}) scale({s})")
def land(d,col,stroke=None):
    return p(d+" L626 625 L-16 625 Z",col)+(l(d,stroke,2) if stroke else "")
def wave(y=155,col="#bdcdc0"):
    return l(f"M-8 {y} Q38 {y-9} 82 {y} T166 {y} T250 {y} T334 {y} T418 {y} T502 {y} T586 {y} T640 {y}",col,2.4)
def sea(y=156):
    return b(-10,y,630,625-y,"url(#sea)")+wave(y)+group([l(f"M{28+(i*47)%510} {y+24+(i*41)%max(1,565-y)} q19 -3 36 0", "#9bbfb7",1.2) for i in range(33)],attr='opacity=".35"')
def topwater():
    return b(-10,28,635,132,"url(#air)")+cloud(91,99,.49,"#adbfba")+cloud(487,80,.65,"#bac7bf")
def frame(family,panel,title,sub,items):
    pa=PALETTES[family]; rng=Random(24); fibers=[]
    for _ in range(25):
        x,y=rng.randint(0,47),rng.randint(0,47)
        fibers.append(l(f"M{x} {y} l{rng.randint(1,5)} {rng.choice([-1,0,1])}",rng.choice(["#fff5d4","#0d2635"]),.65))
    defs=(gradient("bg",list(pa))+gradient("sea",["#6eaaa7","#487e91","#30536a"])+gradient("air",["#84a6b1","#bbcaac"])+
          gradient("strata",["#d6a16f","#9e715d","#685960"])+gradient("rock",["#bc9273","#9b7969","#817469"])+
          gradient("spectrum",["#8b80ab","#748fc6","#77b8bb","#acbe83","#e2c471","#d98c68","#bf695e"],True)+
          '<clipPath id="window"><rect x="-4" y="20" width="625" height="600" rx="12"/></clipPath><pattern id="fiber" width="48" height="48" patternUnits="userSpaceOnUse">'+''.join(fibers)+'</pattern>')
    header=label(48,113,panel.upper(),20,MUTED,weight=700)+l("M48 137 H192",BRASS,2.5)
    for idx,row in enumerate(title.split("|")):header+=label(48,201+idx*53,row,51,MILK,serif=True,weight=700)
    subject=group([group(items,attr='clip-path="url(#window)"')],"translate(52 266)")
    return svg(720,1280,[b(0,0,720,1280,"url(#bg)"),header,subject,
        l("M49 902 H92",BRASS,2.3),label(52,939,sub,22,MILK),b(0,0,720,1280,"url(#fiber)",attr='opacity=".14"')],defs)
def background_stars():
    return dots(3,135,(16,45,583,527),"#b2b9b9",.5,1.8)
def circle_ring(x,y,r,col,w=2,dash=""):
    return c(x,y,r,"none",f'stroke="{col}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else ''))
def grainbox(x,y,w,h,n,seed,cols):
    rng=Random(seed);return ''.join(e(x+rng.random()*w,y+rng.random()*h,rng.uniform(1,4),rng.uniform(.6,2.3),rng.choice(cols)) for _ in range(n))
def starsymbol(x,y,r=10,col=MILK):
    return p(f"M{x} {y-r} l{r*.14} {r*.86} l{r*.72} {r*.14} l{-r*.72} {r*.14} l{-r*.14} {r*.86} l{-r*.14} {-r*.86} l{-r*.72} {-r*.14} l{r*.72} {-r*.14}Z",col)+c(x,y,r*.21,col)
def buoy(x,y,s=1):
    return group([p("M-14 -42 Q-14 -52 -3 -53 H10 Q22 -52 22 -42 V39 Q22 50 11 54 L-6 54 Q-14 51 -14 40Z","#d5a165",INK,2),b(-12,-27,32,8,"#697d73"),
                  b(-10,-51,27,7,"#697d73",2),l("M1 -54 V-73 M6 -54 L12 -66",MILK,2),b(-7,51,23,12,"#769294",4),
                  l("M-7 -11 V31","#eed0a1",2),c(5,4,5,"#566965")],f"translate({x} {y}) scale({s})")
def ship(x,y,s=1):
    return group([p("M-56 -2 L56 -2 L39 17 L-38 17Z","#42576a"),b(-22,-21,41,19,"#d6c9a6"),b(-4,-31,18,11,"#b08972"),b(-13,-16,10,6,"#647e82"),b(2,-16,10,6,"#647e82"),l("M-20 -20 V-40 M-20 -37 H-7",MILK,2)],f"translate({x} {y}) scale({s})")
def render_ocean(key,i):
    if key=="amoc":
        a=[topwater(),sea(143),land("M-9 476 Q57 487 125 515 T249 531 L288 514 320 523 Q452 564 521 446 L584 371 631 351","#7b8272","#b6b198"),
           label(9,117,"South",20,INK),label(600,117,"North",20,INK,"end"), ship(127,138,.58)]
        if i in (0,2):a.extend([smooth("M61 216 Q250 173 471 202",(471,202,.09),CORAL,12),label(117,264,"Warm upper waters",21,MILK)])
        if i>=1:a.extend([smooth("M480 200 C541 208 567 238 541 298 Q520 340 483 378",(483,378,2.38),AQUA,10),dots(6,22,(480,242,42,71),"#c1d7cd",1,2.6)])
        if i==2:a.extend([smooth("M486 400 Q303 460 85 421",(85,421,3.32),BLUE,12),label(149,498,"Cooler deep return",20,MILK)])
        return a
    if key in ("upwelling","salt-wedge"):
        a=[topwater(),sea(170)]
        if key=="upwelling":
            a+= [land("M-9 130 L67 134 104 146 124 210 189 277 241 426 331 497 619 533","#9c896c","#d6c89c"),
                 l("M-5 127 Q50 115 106 146","#8da270",7)]
            if i>=1:a.extend([arrow([(178,207),(270,199),(416,187)],CORAL,9),label(284,155,"Surface flow",18,INK)])
            if i==2:a.extend([smooth("M427 435 Q317 437 262 355 Q229 300 208 244",(208,244,-1.94),AQUA,10),
                              dots(71,46,(216,254,72,76),"#d8c98c",1.4,3.2)])
            return a
        a+= [p("M-7 450 Q144 432 282 388 Q414 362 618 344 L620 620 H-7Z","#8c8c77"),wave(170),label(11,125,"Sea",19,INK),label(594,125,"River",19,INK,"end")]
        if i>=1:
            a+= [p("M0 254 Q134 263 274 320 Q376 354 444 355 L279 387 Q140 435 0 447Z","#527a89"),l("M0 254 Q134 263 274 320 Q376 354 444 355",AQUA,2.6),
                 arrow([(55,344),(170,341),(277,350)],BLUE,6),label(27,400,"Salt water",17,MILK)]
        if i==2:a+= [arrow([(560,225),(382,220),(174,207)],MILK,7),label(367,261,"Fresh water",19,MILK)]
        return a
    if key=="thermocline":
        a=[b(11,67,235,491,"url(#sea)",6),b(11,67,235,73,"#9abca3",5),p("M11 140 H246 V266 Q146 289 11 266Z","#6c9ca0"),l("M12 73 Q55 66 98 73 T183 73 T245 72","#c2d4bc",2.4),label(288,89,"Temperature",19),l("M298 131 V550 M298 549 H588",MUTED,2),
           label(327,583,"Cool",16,MUTED),label(558,583,"Warm",16,MUTED),label(15,55,"Surface",16,MUTED),label(15,590,"Deep water",16,MUTED)]
        if i>=0:a.extend([l("M552 141 L552 208",CORAL,6),label(21,116,"Mixed layer",19,INK)])
        if i>=1:a.extend([l("M552 208 C537 247 436 253 366 315",BRASS,6),label(20,223,"Thermocline",18)])
        if i==2:a+= [l("M366 315 Q341 358 332 528",AQUA,6),c(332,528,7,AQUA),label(23,444,"Deeper water",17)]
        return a
    if key=="argo":
        a=[topwater(),sea(158),land("M-8 564 Q96 539 213 570 T418 558 Q535 513 631 526","#707f78"),ship(90,153,.52)]
        if i==0:a+=[buoy(296,390,1.1),smooth("M152 392 Q177 382 237 391",(237,391,.11),AQUA,5)]
        if i==1:a+=[l("M298 487 Q305 372 301 265",MILK,1.8,'stroke-dasharray="4 6"'),buoy(300,316,1.04),arrow([(362,390),(362,284)],AQUA,6),*[c(301,407+k*17,3,BRASS) for k in range(5)]]
        if i==2:a+=[buoy(304,174,.89),*[p(f"M{320+j*8} {112-j*9} q{16+j*8} -2 {21+j*8} -13","none",BRASS,2.5) for j in range(3)],
                     p("M434 65 L458 51 470 73 446 85Z","#c0bea4"),p("M424 70 L430 80 410 95 401 82Z M472 47 L493 31 501 43 480 59Z","#819cb1")]
        return a
    raise ValueError(key)
def rock_specimen(key,i):
    rng=Random(491)
    sample="M76 177 L188 111 364 105 512 155 549 280 521 408 407 450 210 461 85 390 62 272Z"
    inside=[]
    if key=="igneous":
        base=["#bd7657","#ab715a","#ab9d89"][i]
        inside.append(b(49,95,512,398,base))
        if i<2:
            for k in range(12):
                y=108+k*32
                inside.append(l(f"M44 {y} Q160 {y+39} 250 {y+6} T444 {y-7} T568 {y+9}",["#d99564","#cb875e","#b07361"][k%3],2+(k%4)))
        # Interlocking crystals are drawn as adjoining Voronoi cells. During
        # nucleation each grain is scaled about its seed, leaving melt between.
        seeds=[(60+x*48+rng.uniform(-17,17),97+y*42+rng.uniform(-15,15)) for x in range(12) for y in range(10)]
        if i>0:
            cols=["#ccb9a2","#d7b69c","#ddd1b8","#c09a83","#887f73","#988e83","#b8afa1","#65706c"]
            for j,(xx,yy) in enumerate(seeds):
                if i==1 and j%5!=0: continue
                vertices=[(35,71),(584,71),(584,493),(35,493)]
                for ax,ay in seeds:
                    if ax==xx and ay==yy: continue
                    dx,dy=ax-xx,ay-yy
                    lim=(ax*ax+ay*ay-xx*xx-yy*yy)/2
                    clipped=[]
                    for v,w in zip(vertices,vertices[1:]+vertices[:1]):
                        dv=dx*v[0]+dy*v[1]-lim;dw=dx*w[0]+dy*w[1]-lim
                        if dv<=0:clipped.append(v)
                        if (dv<=0)!=(dw<=0):
                            t=dv/(dv-dw);clipped.append((v[0]+t*(w[0]-v[0]),v[1]+t*(w[1]-v[1])))
                    vertices=clipped
                    if not vertices:break
                if len(vertices)<3:continue
                scale=.35+(.1*(j%3)) if i==1 else 1
                pts=[(xx+(vx-xx)*scale, yy+(vy-yy)*scale) for vx,vy in vertices]
                outline="M"+" L".join(f"{vx:.2f} {vy:.2f}" for vx,vy in pts)+"Z"
                col=cols[(j*13+j//9)%len(cols)]
                inside.append(p(outline,col,"#8a7e71",1.1 if i==2 else .9))
                if i==2 and j%3!=0:
                    inside.append(l(f"M{pts[0][0]:.1f} {pts[0][1]:.1f} L{pts[1][0]:.1f} {pts[1][1]:.1f}","#d5c3a5",1.1))
        text=["Molten material","Crystal nuclei","Cooled intrusive rock"][i]
    else:
        inside.append(b(49,95,512,398,["#878778","#929080","#a49882"][i]))
        if i==2:
            for k in range(11):
                y=112+k*32
                inside.append(p(f"M48 {y} Q184 {y-15} 286 {y+3} T566 {y-3} V{y+6} Q443 {y+19} 287 {y+9} T48 {y+9}Z",["#746f64","#b6ad90","#817767"][k%3]))
        for j in range(168):
            x=rng.uniform(60,550);y=rng.uniform(102,460);size=rng.uniform(5,17)
            angle=rng.uniform(-85,85)*(1-.46*i)
            inside.append(e(x,y,size,2+size*.12,["#c0ba9a","#6a7368","#a99d86","#6d695c"][j%4],
                            f'transform="rotate({angle:.2f} {x:.2f} {y:.2f})"'))
        text=["Original grain fabric","Pressure from above and below","Foliated solid rock"][i]
    a=['<defs><clipPath id="mineral"><path d="'+sample+'"/></clipPath></defs>',p(sample,"#776a59",INK,3),
       group(inside,attr='clip-path="url(#mineral)"'),l(sample,"#cab899",2)]
    if key=="metamorphic" and i>=1:
        for xx in [190,308,419]:
            a.extend([arrow([(xx,38),(xx,87)],BRASS,4,11),arrow([(xx,524),(xx,477)],BRASS,4,11)])
    a.append(label(307,576,text,21,MILK,"middle"))
    return a


def render_earth(key,i):
    if key in ("igneous","metamorphic"):
        return rock_specimen(key,i)
    if key=="headland":
        a=[b(-5,25,630,595,"url(#air)"),cloud(448,129,.76),sea(329)]
        wall=["M-8 213 Q102 190 180 212 L249 185 386 195 438 246 434 338 381 372 296 397 149 435 -8 463Z",
              "M-8 213 Q104 190 180 212 L248 185 384 195 435 247 430 338 384 362 L355 374 Q357 291 321 286 Q266 284 262 399 L143 432 -8 463Z",
              "M-8 213 Q106 189 179 211 L244 190 257 228 249 386 148 430 -8 463Z M356 257 L385 225 421 243 435 274 428 337 376 364 349 355Z"][i]
        a+= [p(wall,"url(#rock)",SHALE,2),l("M-8 209 Q102 186 180 208 L244 186","#8b9975",8),l("M6 279 L91 262 163 273 M15 334 L87 320 150 324 M98 379 L178 348 228 347","#cdb390",2)]
        if i==0:a+=[p("M249 378 Q273 310 304 317 Q319 327 308 365Z","#665f57"),smooth("M472 410 Q425 384 361 370",(361,370,3.37),MILK,4)]
        if i==1:a+=[l("M261 398 Q270 288 320 286 Q360 289 355 372","#d7b58d",3),l("M274 363 Q292 356 322 360",MILK,3)]
        if i==2:a+=[e(382,366,57,8,"#a9bdad"),p("M292 391 l20 -14 28 11 -9 9Z","#a69c82"),leader(334,217,"Sea stack")]
        return a
    if key=="meander":
        a=[b(-5,23,632,597,"#a6ae82"),*[p(d,k) for d,k in [("M0 30 H200 L159 142 0 175Z","#c3bc8a"),("M233 30 H585 L566 127 183 142Z","#b4ad7b"),("M0 464 L192 431 301 619 H0Z","#95a578"),("M455 428 L620 404 V620 H520Z","#bdad79")]],
           l("M70 20 C52 178 420 123 432 256 C456 411 184 352 184 476 Q174 565 291 623","#809372",91),
           l("M70 20 C52 178 420 123 432 256 C456 411 184 352 184 476 Q174 565 291 623","#63949f",76)]
        if i>=1:a+= [l("M454 220 Q502 308 424 355","#ba795e",10),arrow([(534,234),(519,269),(485,284)],MILK,4),label(497,202,"Cut bank",18,INK)]
        if i==2:a+= [p("M398 226 Q434 278 394 313 Q373 334 320 341 Q403 300 398 226Z","#dfbf85"),l("M394 277 Q395 308 363 319","#bb9f6e",2),leader(223,292,"Point bar"),arrow([(318,294),(350,295),(380,295)],BRASS,3)]
        return a
    if key=="aquifer":
        a=[b(-6,20,632,590,"url(#air)"),land("M-8 221 Q125 167 221 191 Q353 234 432 226 T624 206","#b39c73","#8a9a6b"),
           land("M-8 389 Q135 343 262 365 T604 351 L631 361","#739d96"),land("M-8 503 Q149 455 281 482 T626 468","#817c72"),
           grainbox(12,256,580,91,149,97,["#b8ad83","#9c906e"]),grainbox(15,401,582,53,88,32,["#8aa59d","#698e8a"]),l("M-4 388 Q139 340 262 365 T604 351",AQUA,3)]
        if i in (0,1):a+=[cloud(183,122,.99),*[l(f"M{x} 139 l-8 27","#75a5ab",3.2) for x in range(137,236,16)]]
        if i>=1:a+=[arrow([(163,203),(170,253),(160,307)],AQUA,5),arrow([(223,216),(215,274),(226,337)],AQUA,5)]
        if i==2:a+=[p("M457 210 H470 V419 H457Z","#e2dcc2",INK,1.7),b(460,365,7,53,"#70afbd"),l("M459 354 V379",BLUE,2.3),leader(358,317,"Water table"),smooth("M358 414 Q413 411 451 405",(451,405,-.16),AQUA,5)]
        return a
    if key=="sedimentary":
        a=[b(-6,24,632,595,"url(#sea)"),wave(91),land("M-8 501 Q145 484 294 496 T624 484","#957761")]
        if i==0:
            a+=[grainbox(60,236,493,245,85,9,["#d4b18b","#a88873","#d5bf94"]),arrow([(310,252),(310,365)],BRASS,5),label(22,64,"Suspended grains",19)]
        else:
            for k,col in enumerate(["#caab83","#aa886e","#d5b590","#a68976","#c99d78"]):
                y=477-k*(23 if i==1 else 16)
                a+=[p(f"M-7 {y} Q150 {y-11} 278 {y+1} T627 {y-7} V{y+17} Q445 {y+26} 285 {y+21} T-7 {y+21}Z",col),grainbox(7,y+1,590,11,27,k+18,["#725e55","#d8bc94"])]
            if i==1:a+=[grainbox(95,237,431,112,38,12,["#ceb18c","#bb9d81"]),label(21,73,"Layers accumulate",19)]
            else:a+=[arrow([(183,268),(183,351)],BRASS,6),arrow([(420,252),(420,355)],BRASS,6),p("M127 475 L329 474 351 481 173 486Z","#8f7666"),label(22,73,"Burial and cementation",19)]
        return a
    if key=="subduction":
        a=[topwater(),sea(161),land("M-8 268 Q107 267 184 277 L239 303 276 270 329 223 383 215 406 197 447 151 463 143 501 198 588 210 626 225","url(#strata)"),
           p("M-6 270 Q160 267 222 293 Q271 312 314 382 L468 585 L435 600 L286 415 Q247 346 204 330 L-6 317Z","#7c9391"),
           p("M-7 265 Q160 261 223 287 Q277 315 319 382 L475 584 L465 589 L310 388 Q264 317 217 300 L-5 279Z","#779fac"),
           l("M272 272 L329 220 384 212 406 195 446 149 462 141 501 195 587 208 627 223","#a7a678",4)]
        if i>=0:a+=[arrow([(50,228),(154,232)],AQUA,7),arrow([(368,272),(300,282)],MILK,6)]
        if i>=1:a+=[arrow([(300,398),(343,457),(395,525)],BLUE,7),c(269,345,5,BRASS),c(295,383,5,BRASS),c(321,418,5,BRASS)]
        if i==2:a+=[p("M387 421 Q400 380 430 360 Q445 345 443 323 Q472 355 448 391 Q432 407 426 432Z","#cf8b66"),smooth("M422 388 Q452 315 455 201",(455,201,-1.54),CORAL,6)]
        return a
    if key=="wave-motion":
        a=[b(10,60,595,490,"#546979",12)]
        if i<2:
            for jj in range(6):
                for k in range(24):
                    x=49+k*23; y=194+jj*34
                    if i==1:x+=15*sin((k-5)*.56)
                    a.append(c(x,y,3.7,AQUA if k!=12 else BRASS))
            a += [arrow([(101,438),(492,438)],MILK,5),label(295,481,"Wave travel",19,MILK,"middle")]
            if i==1:a += [arrow([(257,137),(295,137)],CORAL,4),arrow([(344,137),(307,137)],CORAL,4)]
        else:
            for jj in range(5):
                for k in range(24):a.append(c(49+k*23,194+jj*34+26*sin(k*.45),3.7,AQUA if k!=12 else BRASS))
            a+= [arrow([(101,448),(492,448)],MILK,5),arrow([(327,155),(327,112)],BRASS,4),arrow([(327,158),(327,195)],BRASS,4),label(297,490,"Wave travel",19,MILK,"middle")]
        return a
    raise ValueError(key)


def render_weather(key,i):
    if key=="orographic":
        a=[b(-6,23,632,597,"url(#air)"),land("M-5 502 Q119 457 174 353 L257 218 296 91 336 132 388 243 443 312 522 392 625 415","#7d8980"),
           p("M171 360 L259 217 296 92 313 114 288 215 250 275 222 338Z","#b1b3a0"),
           land("M-6 535 Q67 481 164 436 T281 387","#849d79"),land("M344 405 Q448 352 519 402 T624 390","#a69c75")]
        if i>=0:a+=[smooth("M31 428 Q133 415 216 256",(216,256,-1.09),AQUA,7)]
        if i>=1:a+=[cloud(205,216,.96,"#d4dcce"),cloud(245,193,.72,"#c7d2c7"),*[l(f"M{x} {251+(x%11)} l-9 28","#5e8e9c",3.2) for x in range(143,227,13)]]
        if i==2:a+=[smooth("M357 198 Q415 332 538 373",(538,373,.31),CORAL,7),label(441,467,"Lee side",19,INK)]
        return a
    if key=="sea-breeze":
        a=[b(-5,22,631,598,"url(#air)"),sea(375),land("M287 402 L343 354 408 330 554 317 625 309","#a6a575"),
           c(478,123,43,"#e7ca8a"),label(45,502,"Sea",20),label(472,477,"Land",20,INK)]
        if i>=0:a+=[arrow([(465,305),(464,263),(464,215)],CORAL,7)]
        if i>=1:a+=[smooth("M75 342 Q207 365 368 327",(368,327,-.23),BLUE,9)]
        if i==2:a+=[smooth("M443 183 Q345 109 168 192",(168,192,2.72),MILK,6),cloud(415,189,.66,"#d8dacc")]
        return a
    if key=="inversion":
        a=[b(-5,21,630,599,"#354d60"),dots(22,39,(1,27,617,129),"#b8c9c7",.7,1.7),
           land("M-8 262 L112 335 197 441 302 506 406 467 538 346 625 294","#8c9180","#c2bfa1")]
        if i>=1:a+=[p("M135 363 Q305 377 511 366 L401 466 302 505 201 439Z","#819ea5"),arrow([(119,324),(160,378),(210,421)],AQUA,5),arrow([(530,335),(473,394),(424,431)],AQUA,5)]
        if i==2:
            a+=[p("M162 397 Q227 369 279 388 Q334 368 401 385 Q452 360 489 383 Q446 410 402 433 Q306 452 231 426Z","#b9c7be"),
                l("M127 346 Q305 355 526 347",CORAL,3,'stroke-dasharray="8 7"'),label(178,308,"Warmer air above",22,MILK)]
        return a
    if key=="cold-front":
        a=[b(-4,21,629,599,"url(#air)"),land("M-5 482 Q159 443 314 472 T627 461","#899779")]
        s=[135,304,448][i]
        a += [p(f"M-4 203 Q{s-72} 280 {s} 460 L-5 478Z","#83afbb","none"),l(f"M-4 203 Q{s-72} 280 {s} 460","#558a9c",3),arrow([(s-112,405),(s-26,420)],BLUE,7)]
        if i>=1:a+=[smooth(f"M{s+113} 402 Q{s+27} 381 {s-20} 276",(s-20,276,-2),CORAL,7),cloud(s-14,244,.76,"#9eafb0"),cloud(s-26,219,.49,"#cad2bd")]
        if i==2:a+=[l(f"M{s-13} 286 l-14 41 M{s+6} 286 l-12 38 M{s-32} 282 l-11 36",BLUE,4),label(26,497,"Cool air follows",19,INK)]
        return a
    if key=="rainbow-ray":
        a=[b(-3,26,625,590,PALETTES["weather"][0]),c(323,292,139,"#558495"),circle_ring(323,292,139,"#afd7d1",4),p("M217 248 Q236 183 299 170","none","#95bdc0",5)]
        # Intersect rays with a spherical water drop and use Snell's law at both
        # interfaces. A primary rainbow has one internal reflection.
        impact=.86
        incidence=asin(impact)
        first=(-sqrt(1-impact**2),-impact)
        def drop_path(index):
            angle=incidence-asin(impact/index)
            vx,vy=cos(angle),sin(angle)
            t=-2*(first[0]*vx+first[1]*vy)
            back=(first[0]+t*vx,first[1]+t*vy)
            dot=vx*back[0]+vy*back[1]
            rx,ry=vx-2*dot*back[0],vy-2*dot*back[1]
            t=-2*(back[0]*rx+back[1]*ry)
            exit_at=(back[0]+t*rx,back[1]+t*ry)
            tangent=(-exit_at[1],exit_at[0])
            signed_sine=index*(rx*tangent[0]+ry*tangent[1])
            normal=sqrt(1-signed_sine**2)
            ox=normal*exit_at[0]+signed_sine*tangent[0]
            oy=normal*exit_at[1]+signed_sine*tangent[1]
            screen=lambda xy:(323+139*xy[0],292+139*xy[1])
            ex,ey=screen(exit_at)
            return screen(first),screen(back),(ex,ey),(ex+174*ox,ey+174*oy)
        entry,back,exit_,_=drop_path(1.334)
        a += [arrow([(36,entry[1]),entry],BRASS,5)]
        if i>=1:a+=[arrow([entry,back],MILK,4),arrow([back,exit_],MILK,4)]
        if i==2:
            for index,col in [(1.332,CORAL),(1.334,BRASS),(1.343,BLUE)]:
                _,_,outward,target=drop_path(index)
                a.append(arrow([outward,target],col,2.6,8))
        return a
    if key=="balloon":
        yy=[445,310,178][i]; xx=[188,281,380][i]
        a=[b(-8,23,638,597,"url(#air)"),cloud(116,300,.70,"#bac9c2"),cloud(554,247,.79,"#c1cec6"),
           land("M-10 523 Q111 450 219 495 T420 488 Q531 440 626 466","#7b937e"),
           l("M143 519 Q195 415 250 345 T396 166","#e6dcc3",2,'stroke-dasharray="4 7"')]
        a += [e(xx,yy-30,20+i*5,25+i*6,"#e8d8af"),p(f"M{xx-5} {yy-9} l5 9 l5 -9Z","#ccba96"),l(f"M{xx} {yy} v31","#536873",1.5),b(xx-6,yy+31,13,13,"#b88862",2)]
        if i>=1:a+= [arrow([(xx+48,yy+17),(xx+75,yy+6)],MILK,4)]
        if i==2:a+= [p(f"M{xx+17} {yy+29} q15 -2 15 -16 M{xx+21} {yy+37} q24 -3 26 -27","none",BRASS,2.5)]
        return a
    raise ValueError(key)

def globe(x,y,r):
    return group([c(0,0,r,"#5a949b"),p(f"M{-r*.9} {-r*.18} q{r*.14} {-r*.74} {r*.71} {-r*.68} l{r*.17} {r*.18} l{-r*.14} {r*.18} l{r*.18} {r*.15} l{-r*.32} {r*.17} l{-r*.17} {r*.3}Z","#a0ac81"),
                  p(f"M{r*.14} {r*.03} q{r*.4} {-r*.2} {r*.52} {r*.13} l{-r*.20} {r*.39} l{-r*.34} {r*.13}Z","#adc097"),circle_ring(0,0,r,"#aac6bb",1.5)],f"translate({x} {y})")
def starface(x,y,r):
    rng=Random(32);a=[c(x,y,r,"#e8b977"),circle_ring(x,y,r,"#f5d795",2)]
    for _ in range(105):
        angle=rng.random()*pi*2;rr=(rng.random()**.5)*r*.92
        a.append(e(x+cos(angle)*rr,y+sin(angle)*rr,1+rng.random()*r*.029,.6+rng.random()*2,rng.choice(["#dba773","#e9c686"])))
    return ''.join(a)
def orbit_path(cx,cy,rx,ry,col=MUTED,dash=False):
    return e(cx,cy,rx,ry,"none",f'stroke="{col}" stroke-width="2"'+(' stroke-dasharray="6 6"' if dash else ''))
def scope(x,y,s=1):
    return group([l("M-49 75 L-2 2 53 72 M-2 3 V74","#b59b79",7),c(-2,1,12,"#718b89"),p("M-58 -13 L78 -75 94 -43 -42 18Z","#718e92",INK,2),
        p("M71 -72 L83 -77 98 -45 87 -40Z","#c2c7ac"),p("M-61 -17 L-41 21 -51 26 -73 -12Z","#9daaaa"),
        l("M-30 -20 L54 -59","#b9c6bb",3)],f"translate({x} {y}) scale({s})")
def render_space(key,i):
    a=[background_stars()]
    if key=="tidal-lock":
        x,y=[(478,293),(309,128),(139,293)][i]; angle=atan2(294-y,309-x);r=32
        a += [circle_ring(309,294,169,MUTED,2,"5 6"),globe(309,294,58),
              c(x,y,r,"#bebda9"),e(x-3,y+5,11,7,"#a3ac9f"),
              c(x+cos(angle)*22,y+sin(angle)*22,6,CORAL),l(f"M{x+cos(angle)*38:.1f} {y+sin(angle)*38:.1f} L{309-cos(angle)*75:.1f} {294-sin(angle)*75:.1f}",CORAL,1.8,'stroke-dasharray="5 7"'),
              c(121,548,5.5,CORAL),label(137,554,"Marked lunar face",19)]
        return a
    if key in ("solar-eclipse","lunar-eclipse"):
        if key=="solar-eclipse":
            a += [starface(33,276,85),globe(512,276,55)]
            my=[172,241,276][i];mx=339
            # Sun and Moon radii determine the converging umbral cone and its footprint.
            a += [p(f"M{mx} {my-29} L{mx+154} {my+((my-276)*.51)-1} L{mx} {my+29}Z","#232e47",attr='opacity=".9"'),
                  l(f"M88 213 L{mx} {my-29} M88 338 L{mx} {my+29}","#9a9e96",1.5),
                  c(mx,my,29,"#9ba9a8"),e(mx-9,my-4,7,5,"#788c92"),
                  label(33,422,"Sun",19),label(311,422,"Moon",19),label(484,422,"Earth",19)]
            if i==2:a += [c(458,276,6,INK),leader(380,510,"Shadow on Earth")]
        else:
            a += [starface(22,280,66),p("M267 235 L617 259 L617 301 L267 326Z","#202a43"),l("M269 235 L617 259 M268 326 L617 301","#8796a0",1.5),globe(270,280,45)]
            my=[176,243,280][i];cx=478
            a += [c(cx,my,23,"#d6d2b6"),e(cx-6,my+4,5,4,"#b4bbaa"),
                  ('<defs><clipPath id="umbra"><path d="M267 235 L617 259 L617 301 L267 326Z"/></clipPath></defs>'+c(cx,my,23,"#af806d",'clip-path="url(#umbra)"')),
                  label(259,414,"Earth",19),label(452,414,"Moon",19),label(351,340,"Earth’s shadow",17,MUTED)]
        return a
    if key=="transit":
        a += [starface(310,217,106)]
        px=[141,299,477][i];a += [c(px,213,16,"#182a3b"),circle_ring(px,213,16,"#8c938b",1.2),
            label(28,385,"Relative light",18),l("M53 404 V532 H566",MUTED,1.7),label(570,562,"Time",17,MUTED,"end")]
        trace=["M62 436 H161","M62 436 H173 Q188 436 196 461 T216 476 H313","M62 436 H173 Q188 436 196 461 T216 476 H362 Q386 477 397 448 Q405 436 424 436 H549"][i]
        a += [l(trace,BRASS,4),c([161,313,549][i],[436,476,436][i],5,BRASS)]
        return a
    if key=="parallax":
        a += [b(48,44,523,203,"#26394d",8),dots(951,94,(58,55,503,176),MUTED,.7,1.9)]
        for x,y,r in [(101,119,6),(198,192,6),(301,133,4),(433,103,7),(486,182,4)]:a+=[starsymbol(x,y,r)]
        a += [starsymbol([350,258,258][i],155,12,BRASS)]
        if i==2:a += [circle_ring(350,155,8,AQUA,2.5,"3 3"),arrow([(339,155),(274,155)],CORAL,3)]
        a += [orbit_path(305,450,145,47),starface(305,450,20)]
        earthx=[160,450,450][i];a += [globe(earthx,451,18),
            l(f"M{earthx} 426 L304 317 L{[350,258,258][i]} 271",BRASS,2,'stroke-dasharray="5 5"'),starsymbol(304,317,8,BRASS)]
        if i==2:a += [circle_ring(160,451,17,MUTED,2,"3 3"),l("M160 427 L304 317 L352 269",AQUA,1.8,'stroke-dasharray="5 5"')]
        return a
    if key=="blink-plates":
        # The plate contains a moving demonstration target, never a Planet Nine detection.
        a += [b(57,69,497,384,"#87958e",8),b(68,81,475,356,"#263747",6),dots(91,139,(84,95,442,328),"#b9c6c0",.8,2.7)]
        for x,y,r in [(135,153,7),(167,348,6),(269,179,8),(382,274,6),(467,133,6),(424,378,7)]:a+=[starsymbol(x,y,r)]
        x=[251,285,285][i];a += [c(x,278,4,BRASS),c(74,426,2,MILK),c(535,87,2,MILK)]
        if i==2:a += [circle_ring(251,278,13,AQUA,2,"4 5"),circle_ring(285,278,13,BRASS,2),arrow([(248,314),(287,314)],CORAL,3)]
        a += [label(68,508,["First exposure","Later exposure","Compare positions"][i],23,MILK)]
        return a
    if key=="planet-x":
        # Schematic dwarf-body tracks and model only; avoid presenting a model planet as observed.
        a += [starface(224,317,17),circle_ring(224,317,32,"#78929c",1),circle_ring(224,317,48,"#78929c",1)]
        for j in range(3):
            rx=116+j*19; ecc=.54+j*.05; cx=224+rx*ecc;ry=rx*sqrt(1-ecc*ecc);cy=317; theta=(-9+j*7)
            a+= [group([orbit_path(cx,cy,rx,ry,["#87a6ad","#a1b59f","#adac94"][j]),c(cx+rx*cos(1+j*.63),cy+ry*sin(1+j*.63),4,AQUA)],f"rotate({theta} 224 317)")]
        if i>=1:a += [group([orbit_path(361,317,190,132,CORAL,True)],"rotate(-28 224 317)"),label(78,535,"Hypothetical orbit",21,CORAL)]
        if i==2:a += [p("M467 121 H567 V209 H541 M467 121 V154 M467 209 H494", "none",BRASS,3),scope(117,468,.60)]
        return a
    if key=="ccd":
        a += [b(89,94,390,357,"#a8ac95",12),b(109,115,351,315,"#324855",6)]
        for row in range(7):
            for col in range(8):
                intensity=0
                if i>=1:
                    cx=3.3; cy=2.8
                    dist=(row-cy)**2+(col-cx)**2
                    intensity=max(0,int(5.1-dist))
                if i==2: intensity=0 if row<3 else max(0,int(4.1-((row-5)**2+(col-3.3)**2)))
                a.append(b(117+col*42,125+row*42,38,38,["#4d6979","#668893","#8baaa9","#b9c2a4","#dac996","#f3d590"][intensity],2))
        if i==0:a += [arrow([(163,42),(222,106)],BRASS,4),arrow([(267,35),(298,105)],BRASS,4)]
        if i==2:a+= [arrow([(505,222),(505,369)],BRASS,6),b(117,450,333,19,"#5a7882",3),arrow([(425,488),(510,488)],CORAL,4)]
        return a
    if key=="spectroscope":
        a += [p("M47 244 L198 242 L202 252 L47 252Z","#c8c9a9"),b(186,144,11,98,"#95a2a1"),b(186,254,11,100,"#95a2a1"),
            b(301,185,20,128,"#82999c",3),*[l(f"M303 {190+k*6} l15 -5",MILK,1) for k in range(20)]]
        if i>=1:
            for j,col in enumerate(["#907cac","#8597c5","#80b6c1","#a3bc96","#ddc27c","#d8906d"]):
                a += [l(f"M321 247 L543 {178+j*23}",col,3)]
        if i==2:
            a += [b(74,412,462,50,"url(#spectrum)",4),*[b(x,412,w,50,"#354251") for x,w in [(136,5),(217,3),(229,4),(364,6),(432,4)]],label(74,505,"Example absorption lines",19)]
        return a
    raise ValueError(key)


def trace(seed,n,x,y,w,amplitude,style):
    rng=Random(seed); pts=[]
    for k in range(n):
        t=k/(n-1)
        if style=="slow":v=.73*sin(t*5*pi)+.21*sin(t*10*pi)+rng.uniform(-.09,.09)
        elif style=="eye":v=(.75 if .22<t<.26 or .49<t<.53 else -.58 if .26<t<.29 or .53<t<.56 else .06*sin(t*28))
        elif style=="heart":v=[0,0,.04,-.13,.9,-.32,.06,.10,.02,0][k%10]
        else:v=.24*sin(t*70)+.15*sin(t*139)+rng.uniform(-.36,.36)
        pts.append(f"{x+t*w:.2f} {y+amplitude*v:.2f}")
    return l("M"+" L".join(pts),AQUA if style not in ("heart","eye") else BRASS,2.6)
def render_sleep(key,i):
    if key=="sleep-traces":
        a=[b(14,68,592,398,"#283a47",12)]
        for x in range(32,592,30):a.append(l(f"M{x} 85 V446","#405661",.8))
        for y in range(86,447,30):a.append(l(f"M24 {y} H596","#405661",.8))
        a += [label(36,130,"Brain activity",18),trace(3,169,39,207,535,48,["active","slow","active"][i]),label(36,300,"Eye movement",18),
              trace(8,175,39,366,535,45,"eye") if i==2 else l("M38 369 Q128 367 210 369 T382 369 T574 369",BRASS,2.4)]
        return a
    if key=="sleep-lab":
        a=[b(14,46,591,438,"#434c61",10),b(41,329,371,44,"#9eaaa5",10),b(39,365,382,26,"#6b827f",6),
           b(59,389,11,66,"#6a7d7a"),b(381,389,11,66,"#6a7d7a"),e(116,317,62,16,"#c3c2ad"),
           p("M136 301 Q148 286 173 290 Q216 270 257 287 L341 311 Q373 311 384 328 H140Z","#859ba0"),
           e(111,301,28,26,"#c7a68d"),p("M85 308 Q71 284 93 273 Q112 263 126 275 L136 286 Q113 278 105 289Z","#6b665d"),
           b(443,202,126,90,"#263b43",5),b(450,210,113,72,"#324b53",3),l("M505 294 V326 H473 M505 326 H544",MUTED,4)]
        if i>=1: a+= [*[c(x,y,3.7,BRASS) for x,y in [(100,278),(117,279),(130,287)]],l("M101 278 Q130 226 183 242 Q244 262 299 228 L443 229",BRASS,1.8)]
        if i==2:a += [trace(34,88,458,243,98,16,"active"),c(133,301,3.3,AQUA),l("M134 301 Q172 272 227 275 T345 252 L441 249",AQUA,1.6)]
        return a
    if key=="circadian":
        a=[b(23,69,566,417,"#756f78",7),b(42,88,235,237,"#b5bca9",4),b(51,99,215,211,["#b7bfa7","#6f8895","#354961"][i]),
           l("M159 102 V308 M53 200 H264","#88928d",5),b(42,321,237,9,"#d1bea1"),b(23,369,566,117,"#5e605d"),
           p("M384 405 Q372 366 370 327 Q372 307 357 297 Q344 291 353 284 L368 266 Q373 222 420 216 Q463 214 478 251 Q495 294 471 326 Q459 352 475 400Z","#ad9382"),
           p("M369 266 Q365 221 409 206 Q460 196 478 226 Q498 255 479 280 Q470 244 452 240 Q420 229 397 251Z","#5a5660"),l("M370 272 q7 -2 14 1",INK,2.5)]
        if i==0:a+= [c(96,148,22,"#e5cf93"),*[arrow([(225,198+k*11),(286,217+k*10),(344,242+k*8)],BRASS,2.5) for k in range(3)]]
        if i==1:a+= [p("M52 278 Q98 219 153 243 Q217 255 265 206 V308 H53Z","#84998f"),c(217,206,14,"#d8ba8e")]
        if i==2:a+= [dots(5,21,(65,112,184,164),"#d4d8bf",.8,1.8),p("M218 125 Q236 152 208 163 Q245 166 243 136Z","#c8c9af")]
        return a
    raise ValueError(key)

# Each row is a distinct directed state with an action a narrator can point to.
# The attribution note maps every family to the source for its mechanism.
SERIES=[
("ocean","amoc","Atlantic|overturning","Atlantic section","AMOC Atlantic meridional overturning circulation currents mass transport oceanography",[
("upper-branch","Warm water travels north"),("northern-descent","Water descends at northern latitudes"),("deep-return","Deep flow carries cooler water south")]),
("ocean","upwelling","Coastal upwelling","Across the shelf","coast current Ekman wind offshore upwelling deep nutrients continental shelf",[
("shelf","An underwater shelf meets the coast"),("offshore","Surface water moves offshore"),("replacement","Deeper water rises to replace it")]),
("ocean","salt-wedge","An estuary in|section","River meets ocean","salt wedge salinity estuary fresh river water stratification density",[
("mouth","A river opens into the sea"),("intrusion","Salt water extends inland below"),("outflow","Fresh water flows over the wedge")]),
("ocean","thermocline","Inside the water|column","Temperature profile","thermocline depth temperature profile mixed layer thermal stratification ocean",[
("mixed","The shallow mixed layer"),("gradient","A steep temperature change below"),("deep","The colder, deeper water")]),
("ocean","argo","Following an|Argo float","Ocean observations","Argo profiling float buoyancy conductivity temperature salinity pressure profile ocean",[
("drift","The float drifts at depth"),("profile","Sensors profile the water on ascent"),("transmit","The float surfaces to transmit")]),
("earth","headland","A headland|wears away","Rock coast","coast coastal erosion cave arch sea stack wave erosion geomorphology",[
("cave","Waves exploit a weakness"),("arch","An opening cuts through the rock"),("stack","Collapse leaves an offshore stack")]),
("earth","meander","Around the|river bend","Plan view","fluvial stream river meander erosion deposition sediment cut bank point bar",[
("channel","Follow the channel round the bend"),("cut-bank","Erosion at the outer bank"),("point-bar","Sediment builds on the inside")]),
("earth","aquifer","Beneath the|water table","Groundwater section","aquifer infiltration groundwater recharge water table well porous soil rock hydrology",[
("rain","Rain reaches permeable ground"),("recharge","Water infiltrates the layers"),("well","A well intersects saturated material")]),
("earth","sedimentary","Grains become|rock","Sedimentary pathway","rock cycle sedimentary rock compaction cementation burial strata sediment geology",[
("settling","Grains settle from suspension"),("beds","New beds cover older sediment"),("burial","Burial and cementation bind grains")]),
("earth","igneous","Inside an|intrusion","Illustrative mineral texture","igneous rocks intrusive granite rock cycle crystallisation crystallization minerals magma slow cooling grains crystal feldspar quartz",
 [("melt","Melt cools beneath the surface"),("nuclei","Crystals start to grow"),("interlocking","The solid contains interlocking grains")]),
("earth","metamorphic","A change|in the fabric","Illustrative rock specimen","rock cycle metamorphic heat pressure foliation mica recrystallisation solid metamorphism mineral alignment",
 [("original","A rock with platy mineral grains"),("compression","Directional pressure acts on the rock"),("foliation","A preferred mineral alignment develops")]),
("earth","subduction","One plate|dives below","Tectonic section","geoscience subduction lithosphere mantle wedge magma slab tectonic plate convergence volcanism",[
("converge","Two tectonic plates converge"),("slab","The oceanic slab descends"),("wedge","Magma can rise from the mantle wedge")]),
("earth","wave-motion","How the|ground shakes","Particle model","seismic wave earthquake P wave S wave compression shear propagation particle motion",[
("rest","A line of particles at rest"),("compression","P waves compress along their path"),("shear","S waves move particles across the path")]),
("weather","orographic","Air over|a mountain","A mountain crossing","weather orographic lifting precipitation rain shadow mountain condensation air uplift",[
("uplift","Moist air is forced uphill"),("condense","Cooling can produce cloud and rain"),("lee","Air descends on the lee side")]),
("weather","sea-breeze","The sea|breeze","A coastal day","sea breeze daytime coast land heating wind air circulation thermal circulation",[
("land-heats","Air rises over warmer land"),("onshore","Cooler air flows in from the sea"),("return","The circulation closes aloft")]),
("weather","inversion","Cold air in|a valley","A clear night","weather valley temperature inversion nocturnal radiation cooling cold pool mist fog",[
("radiation","A clear night over the valley"),("pool","Cool air collects near the ground"),("fog","Moist air may form a layer of fog")]),
("weather","cold-front","At the|cold front","Air masses","weather cold front cold air undercuts warm air rising condensation frontal cloud rain",[
("approach","A colder air mass approaches"),("lift","Cold air pushes beneath warmer air"),("passage","A band of showers can pass")]),
("weather","rainbow-ray","Light inside|a raindrop","Ray diagram","atmospheric optics rainbow internal reflection droplet light refraction dispersion sunlight",[
("entry","Sunlight enters the water drop"),("reflect","Refracted light reflects inside"),("exit","The colours leave at different angles")]),
("weather","balloon","A balloon|sounding","Upper-air observation","weather balloon radiosonde instrument altitude winds temperature pressure humidity sounding",[
("launch","Instrument package and balloon rise"),("drift","Winds carry the balloon downwind"),("radio","The radiosonde sends its observations")]),
("space","tidal-lock","One face|towards Earth","Looking down on the orbit","Moon lunar orbit tidal locking rotation synchronous marked face astronomy orbital motion",[
("start","Mark one point on the lunar surface"),("quarter","The Moon rotates as it orbits"),("half","The same side still faces Earth")]),
("space","solar-eclipse","A shadow|on Earth","Solar eclipse geometry","solar eclipse Sun Earth Moon umbra shadow alignment lunar orbit solar",[
("miss","A new Moon can pass out of line"),("approach","The lunar shadow approaches Earth"),("alignment","The Moon’s shadow reaches Earth")]),
("space","lunar-eclipse","Earth’s|shadow","Lunar eclipse geometry","lunar eclipse Moon Earth Sun alignment Earth's shadow umbra astronomy",[
("clear","The Moon approaches Earth’s shadow"),("partial","Part of the lunar surface enters"),("inside","The entire Moon is in the umbra")]),
("space","transit","A dip in|starlight","Synthetic light curve","exoplanet transit photometry brightness time light curve star planet detection",[
("before","Before the planet crosses the star"),("during","The planet blocks some starlight"),("after","Brightness returns after the transit")]),
("space","parallax","A change of|viewpoint","Stellar parallax","parallax Earth orbit measurement apparent position distant background stars nearby star baseline astronomy",[
("first","Observe from one side of the orbit"),("second","Observe from the other side"),("compare","Compare against the distant stars")]),
("space","blink-plates","Blink the|star field","Illustrative survey plates","astronomy observations star field sky survey blink comparator apparent motion minor planet Planet X Planet Nine archival astronomy",[
("first","Record an illustrative field"),("later","Revisit the same star field"),("difference","Find the point that moved")]),
("space","planet-x","A possible|Planet Nine","Hypothesis illustration","Planet X Planet Nine hypothetical planet orbital model evidence outer Solar System trans-Neptunian objects test observation unconfirmed",[
("tracers","Small bodies are the starting evidence"),("model","Test a hypothetical orbit"),("search","Search the sky for a prediction")]),
("space","ccd","What a|detector sees","CCD observation","CCD photon charge pixel exposure readout digital astronomy detector instrument telescope",[
("arrive","Light reaches the pixel array"),("integrate","The exposure accumulates charge"),("readout","Charge is transferred for readout")]),
("space","spectroscope","Light spread|by wavelength","Optical instrument","diffraction grating spectrum slit light dispersive spectroscopy wavelengths telescope absorption lines",[
("slit","A narrow slit admits the light"),("disperse","The grating separates wavelengths"),("lines","Dark gaps in an example spectrum")]),
("sleep","sleep-traces","Patterns|during sleep","Illustrative sleep signals","sleep science stages slow wave NREM deep sleep REM eye movement EEG sleep study synthetic traces",[
("lighter","Example of lighter non-REM sleep"),("slow-wave","Deep sleep shows slower, larger waves"),("rem","Brief bursts of rapid eye movement")]),
("sleep","sleep-lab","Inside a|sleep study","Polysomnography","sleep study polysomnography sleep science measurement brain activity EEG eyes eye movement recording non diagnostic",[
("preparation","The sleep study takes place overnight"),("sensor","Scalp sensors measure brain activity"),("record","The study records several signals")]),
("sleep","circadian","Light and the|body clock","A room through the day","sleep circadian rhythm daylight light dark wake cycle biological clock time of day",[
("daylight","Daylight reaches the eyes"),("dusk","The daylight signal fades"),("night","The room is dark during the night")]),
]

def instrument(key):
    a=[]
    metal="#9fada7";dark="#4e7075"; cream="#e6d2a3"; gold="#c59868"
    if key=="argo-probe":
        a=[buoy(245,272,2.8),l("M196 373 q-19 24 -8 39 M303 373 q18 18 11 34","#71a0a2",3)]
    elif key=="ctd-rosette":
        for x,y,col in [(154,165,"#657d7f"),(197,146,"#78908d"),(244,137,"#7a908a"),(288,147,"#697e80"),(332,165,"#77908a"),(178,192,"#92a293"),(225,199,"#a8b09b"),(271,198,"#97a89b"),(307,185,"#91a097")]:
            a += [b(x,y,33,146,col,11),b(x,y+10,33,6,dark),b(x,y+120,33,6,dark),l(f"M{x+7} {y+24} v80",cream,2.3)]
        for y in [165,334]:a += [e(258,y,125,37,"none",f'stroke="{dark}" stroke-width="6"')]
        a += [l("M135 166 V338 M383 166 V338 M257 359 V196 M149 150 L251 89 L375 150",metal,6),circle_ring(251,84,9,dark,4)]
    elif key=="niskin":
        a=[b(210,113,89,231,"#83968f",26),b(207,125,96,12,dark,4),b(205,320,99,12,dark,4),
           l("M224 140 V306","#c0c3a3",5),l("M204 133 L171 174 V282 L207 324",gold,5),l("M304 134 L326 126 321 116",dark,6),b(255,336,16,20,dark,4),l("M270 350 h21 v12",gold,4)]
    elif key=="temp-string":
        a=[l("M257 83 C201 162 294 189 251 266 Q225 308 255 403",dark,5),c(257,79,13,gold)]
        for x,y in [(233,145),(254,211),(243,280),(244,341)]:a+=[b(x-10,y-14,19,31,"#ae8865",4),b(x-12,y+1,23,5,dark,2),l(f"M{x-5} {y-7} v9",cream,2)]
        a+=[p("M245 401 H266 L277 428 H232Z","#738682")]
    elif key=="seismograph":
        a=[b(96,356,322,18,dark,3),l("M122 351 V146 H290",metal,9),l("M276 148 l-8 11 15 10 -15 10 15 10 -15 10 15 10 -8 12",gold,4),
           b(246,235,57,37,dark,8),l("M271 270 l53 25",INK,4),b(283,296,104,51,"#c0b99f",5),e(283,321,11,28,"#d9cfb2"),
           e(386,321,11,27,"#a4ad98"),l("M295 316 l8 2 7 -5 5 8 6 -15 7 19 4 -12 5 4 9 -1",dark,2),l("M299 346 V356 M375 346 V356",dark,5)]
    elif key=="rock-core":
        a=[b(133,149,242,202,"#92785e",6),b(145,160,219,177,"#584f49",4)]
        for j,cols in enumerate([["#ab8b69","#bda27e","#92796b","#c6a682"],["#998674","#b0a08a","#b49c7e","#86756a"],["#b4ab91","#a69585","#b79e80","#9e8772"]]):
            yy=178+j*52
            for k,col in enumerate(cols):a += [b(156+k*51,yy,49,33,col,5),l(f"M{161+k*51} {yy+6} h35",cream,1.7),
                 l(f"M{178+k*51} {yy+2} l-5 9 8 8 -4 10","#80796a",1.5)]
        a+=[l("M139 203 H369 M139 256 H369 M139 307 H369","#c1ad89",3)]
    elif key=="groundwater-well":
        a=[b(204,111,92,32,"#6d827c",4),b(219,143,60,238,metal,2),b(235,146,27,228,"#e3d9b8"),
           b(237,256,23,117,"#73a1aa"),b(221,357,56,26,dark,3),*[l(f"M221 {286+j*8} h10 M266 {286+j*8} h11",dark,2.7) for j in range(9)],l("M245 250 H254",MILK,2)]
    elif key=="radiosonde":
        a=[l("M255 75 q-14 78 3 103","#a9b8ad",3),p("M192 204 L242 175 315 193 317 300 271 328 193 300Z","#9ead9d",dark,2.5),
           p("M193 204 L243 178 314 193 268 219Z","#c9c9ac"),p("M269 219 L316 193 V300 L269 327Z","#748f8d"),
           b(206,229,47,44,"#bac4b0",3),l("M217 239 H246 M217 249 H246 M217 259 H246",dark,2),l("M276 323 L291 410",dark,3),l("M311 219 l24 -40 l12 8",gold,3)]
    elif key=="anemometer":
        a=[l("M251 349 V233",dark,17),e(251,355,53,12,metal),l("M252 225 L159 192 M250 227 L359 195 M251 226 L242 315",metal,8),c(250,226,12,dark)]
        for x,y,rot in [(151,190,-13),(367,193,13),(240,313,65)]:
            a+= [group([p("M-29 -5 Q-22 34 7 27 Q31 21 34 -4Z","#739092",dark,2),e(2,-4,31,9,"#bcc3ae")],f"rotate({rot} {x} {y}) translate({x} {y})")]
    elif key=="rain-gauge":
        a=[p("M197 138 H314 L275 193 V346 H234 V193Z","#a7bab0",dark,4),e(255,137,60,14,"#cad1bb"),
           e(255,137,44,8,"#789698"),b(242,251,26,87,"#76a9ab"),l("M235 346 H275",dark,4),
           *[l(f"M267 {204+j*12} h{14 if j%2==0 else 8}",dark,2.2) for j in range(11)]]
    elif key=="reflector":
        a=[scope(253,278,1.56),l("M224 370 H280",gold,5)]
    elif key=="ccd-chip":
        a=[b(131,132,248,251,dark,19),b(151,151,208,210,"#d9bf8e",10),b(162,162,186,187,"#284654",6)]
        for row in range(9):
            for col in range(9):a.append(b(168+col*19,168+row*19,17,17,["#687f92","#819c9f","#64828f"][(col+row)%3],1))
        for j in range(12):
            x=148+j*19;a += [l(f"M{x} 130 v-17 M{x} 382 v19",gold,4),l(f"M129 {x} h-16 M379 {x} h16",gold,4)]
    elif key=="optical-grating":
        a=[p("M146 173 L296 129 365 324 212 372Z","#647d85",dark,4),p("M160 181 L291 143 348 314 219 349Z","#86a4a6")]
        for j in range(18):a.append(l(f"M{165+j*6.8} {183-j*1.95} l54 155",["#bfc4a3","#94aeb4","#c7b397"][j%3],2))
    elif key=="eeg-electrodes":
        for j,(x,y,col) in enumerate([(169,200,gold),(262,149,metal),(355,221,"#bc8e83")]):
            a+=[l(f"M{x} {y+13} Q{x+40} {y+86} 239 330 T255 407",col,3.5),e(x,y,26,12,dark),
                p(f"M{x-23} {y} Q{x-13} {y-27} {x+2} {y-26} Q{x+19} {y-25} {x+23} {y}Z",col),e(x,y-3,10,4,"#cdccb5")]
    elif key=="photographic-plate":
        a=[b(125,137,260,241,"#b4ad97",6),b(135,148,239,217,"#344858",4),dots(104,81,(145,157,218,196),"#c0cbc5",.7,2)]
        for x,y,r in [(176,209,5),(230,281,6),(317,218,5),(293,336,4)]:a+=[starsymbol(x,y,r)]
        a+=[p("M339 147 L373 147 L373 180Z","#d1ccae")]
    else:raise ValueError(key)
    return svg(512,512,a)

TOOLS=[
("argo-probe","An ocean profiling float","Argo float oceanography profiler drifting buoy instrument CTD"),
("ctd-rosette","Rosette water sampler and CTD","research vessel CTD conductivity temperature pressure depth ocean oceanography rosette water sampler Niskin bottles"),
("niskin","A water-sampling bottle","Niskin bottle ocean water sample instrument science oceanography rosette"),
("temp-string","Moored temperature sensor chain","thermistor temperature chain mooring water column stratification profiler sensor ocean"),
("seismograph","Mechanical seismograph","earthquake seismic seismometer seismograph recording pen drum instrument motion"),
("rock-core","A tray of geological core samples","rock core sample strata borehole bed sediment layers geology field geologist"),
("groundwater-well","Screened groundwater well","well water aquifer water table sampling screen groundwater instrument cross section"),
("radiosonde","Radiosonde payload and antenna","meteorology weather upper air radiosonde payload sensor weather balloon radio"),
("anemometer","Three-cup anemometer","wind speed cups weather station anemometer meteorology instrument rotation"),
("rain-gauge","Funnel rain gauge","rainfall rain gauge precipitation collection depth weather observation instrument"),
("reflector","Telescope on an observing mount","optical telescope observing night sky astrophysics astronomy tripod instrument Planet Nine Planet X"),
("ccd-chip","An imaging detector package","CCD pixel chip photon exposure astronomy readout telescope image instrument"),
("optical-grating","A ruled diffraction grating","optical optics instrument diffraction grating spectrum wavelength light spectroscopy"),
("eeg-electrodes","Cup electrodes and leads","electroencephalography EEG electric electrodes sensors sleep stages polysomnography measurement"),
("photographic-plate","Glass astronomical plate","star field photographic plate sky archive observatory comparison blink comparator astronomy"),
]
def assets():
    renderers={"ocean":render_ocean,"earth":render_earth,"weather":render_weather,"space":render_space,"sleep":render_sleep}
    for family,key,heading,panel,tags,states in SERIES:
        for i,(state,caption) in enumerate(states):
            artwork=frame(family,panel,heading,caption,renderers[family](key,i))
            yield {"id":f"earthlab-{key}-{state}","title":heading.replace("|"," ")+" · "+caption,
                   "kind":"scene","tags":list(dict.fromkeys((family+" "+tags+" "+state.replace("-"," ")).lower().split())),
                   "sequence":"earthlab-"+key,"state":state,"svg":artwork}
    for key,title,tags in TOOLS:
        yield {"id":"earthlab-"+key,"title":title,"kind":"cutout","tags":list(dict.fromkeys(tags.lower().split())),"svg":instrument(key)}
