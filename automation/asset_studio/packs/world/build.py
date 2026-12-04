"""Original layered landscape plates and transparent paper specimens for What10Things."""
from math import cos, pi, sin
from random import Random


def path(d, fill, stroke="none", width=0, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def line(d, colour, width=2, extra=""):
    return path(d, "none", colour, width, extra)


def circ(x, y, r, col, extra=""):
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{col}" {extra}/>'


def ellipse(x, y, rx, ry, col, angle=0):
    return f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" fill="{col}" transform="rotate({angle:.1f} {x:.2f} {y:.2f})"/>'


def rect(x, y, w, h, c, extra=""):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}" {extra}/>'


def group(items, transform="", extra=""):
    return f'<g transform="{transform}" {extra}>{"".join(items)}</g>'


def poly(points, col, extra=""):
    return path("M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in points)+" Z", col, extra=extra)


def grad(name, colours, x2=0, y2=1):
    stops="".join(f'<stop offset="{i/(len(colours)-1):.3f}" stop-color="{c}"/>' for i,c in enumerate(colours))
    return f'<linearGradient id="{name}" x2="{x2}" y2="{y2}">{stops}</linearGradient>'


def gradref(name):
    return f'url(#{name})'


def paper(id_, w, h, elements, defs=""):
    rng=Random(128)
    fibres="".join(line(f"M{x} {y} l{rng.choice([1,2,3,5])} {rng.choice([-1,0,1])}",rng.choice(["#fff9df","#29372d"]),rng.choice([.5,.7,1])) for x,y in [(rng.randrange(45),rng.randrange(49)) for _ in range(27)])
    pattern=f'<pattern id="fibre" width="45" height="49" patternUnits="userSpaceOnUse">{fibres}</pattern>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{pattern}{defs}</defs>{"".join(elements)}</svg>'


def landscape(items, sky, defs="", texture=True):
    a=[rect(0,0,720,1280,gradref("sky"))]+items
    if texture:
        a.append(rect(0,0,720,1280,gradref("fibre"),'opacity=".16"'))
    return paper("",720,1280,a,grad("sky",sky)+defs)


def ridge(d,c,edge=None):
    return path(d+" L760 1310 L-40 1310 Z",c)+(line(d,edge,2) if edge else "")


def waves(y, c, count=6, period=31, amp=7, seed=1, opacity=.6):
    r=Random(seed); items=[]
    for i in range(count):
        yy=y+i*34+r.randint(-5,5); pieces=[]
        for j in range(-1,18):
            xx=j*58+r.randrange(16)
            if r.random()>.21:
                pieces.append(f'M{xx} {yy+r.randrange(9)} q{period//2} {-amp} {period} 0')
        items.append(line(" ".join(pieces),c,2.2))
    return group(items,extra=f'opacity="{opacity}"')


def moon(x,y,r,c):
    return circ(x,y,r,c)


def stars(seed,n=90):
    rng=Random(seed); a=[]
    for _ in range(n):
        x,y=rng.randrange(720),rng.randrange(1250); r=rng.choice([.9,1.2,1.7,2.3])
        a.append(circ(x,y,r,rng.choice(["#f9ecbb","#afc6c6","#e0c9b8"])))
        if r>2 and rng.random()>.55:
            a.append(line(f"M{x-4} {y} h8 M{x} {y-4} v8","#e5cfac",.8))
    return "".join(a)


def grass(x,y,s,c,lean=1):
    return group([path("M0 0 Q-1 -26 -15 -43 Q-2 -33 2 -14 Q1 -41 9 -60 Q8 -36 7 -13 Q15 -35 26 -39 Q18 -26 12 -6 Q25 -13 33 -12 L14 0 Z",c)],f"translate({x} {y}) scale({s*lean:.3f} {s:.3f})")


def tuftbank(x0, x1, y, seed, c, count):
    r=Random(seed)
    return "".join(grass(r.randint(x0,x1),y+r.randint(-15,30),r.uniform(.32,1.4),r.choice(c),r.choice([-1,1])) for _ in range(count))


def treestrip(y, col, seed):
    r=Random(seed); pts=[(-9,y+17)]; x=-6
    while x<736:
        height=r.randrange(15,53); half=r.randrange(7,22)
        pts.extend([(x,y),(x+half*.6,y-height*.65),(x+half,y-height),(x+half*1.5,y-height*.38),(x+half*2,y)])
        x+=half*1.9
    pts.extend([(750,y+60),(-9,y+60)])
    return poly(pts,col)


def clouds(x,y,s,fill):
    return group([path("M0 38 Q8 22 26 24 Q33 8 53 14 Q63 -5 88 3 Q98 5 106 20 Q129 14 142 32 Q157 33 164 42 Q102 50 0 42 Z",fill)],f"translate({x} {y}) scale({s})")


def scenes():
    S=[]
    def add(id_,title,tags,sky,items,defs=""):
        S.append((id_,title,tags,landscape(items,sky,defs)))

    add("dune-sea","Crescent dunes at sunrise","sand desert dunes geology hot surface",["#899fa3","#f2c58e","#ebb283"],[
        moon(506,307,64,"#f7dcaa"), ridge("M-20 695 Q186 625 293 680 T740 640","#be8368"),
        ridge("M-20 762 Q121 688 244 746 T740 720","#ce916b"),
        ridge("M-20 953 Q156 870 319 769 Q431 692 577 731 Q353 777 262 887 Q161 972 -20 1025","#eaba82"),
        ridge("M-20 1091 Q130 1007 278 964 Q510 891 610 795 Q665 749 740 768","#ae725e","#f6cf91"),
        path("M181 1018 Q412 886 606 799 Q674 757 730 770 Q592 830 532 921 Q412 1042 181 1018Z","#d8976e"),
        *[line(f"M{-40+i*7} {1135+i*16} Q250 {1011+i*10} 420 {1040+i*13}","#dcaa80",1.6) for i in range(8)]])
    add("mesa-canyon","Eroded mesa and canyon floor","desert canyon rock mesa strata arid",["#759d9c","#efbe90","#e49f7d"],[
        clouds(60,260,1.45,"#e1c8ab"),ridge("M-20 743 L88 719 133 680 175 683 209 707 371 691 449 708 741 671","#ad8c7b"),
        ridge("M-20 870 L89 854 144 808 198 769 215 629 248 619 248 603 376 602 383 638 396 639 419 784 496 816 740 804","#b7795c"),
        poly([(248,603),(376,602),(383,638),(365,640),(361,698),(337,764),(396,802),(423,826),(253,810),(212,778),(239,717)],"#965e4b"),
        line("M220 654 L371 652 M217 674 L366 673 M213 711 L331 708","#d9a471",4),
        ridge("M-20 1020 Q173 909 341 920 T741 875","#cc9369"),ridge("M-20 1183 L90 1098 146 1105 188 1046 341 1039 428 1068 741 977","#855648"),
        tuftbank(-20,730,1148,2,["#725744","#8a6947"],20)])
    add("chalk-coast","White chalk headland","sea cliff chalk coast coastal geology",["#77a6b0","#d9d7bb","#9eb7ae"],[
        clouds(365,232,1.6,"#dfe0cb"),rect(0,702,720,578,"#45868a"),waves(745,"#afd1bd",13,37,4), 
        path("M-12 565 C158 545 200 632 326 632 Q412 628 480 685 L607 706 L650 754 L579 762 L547 847 L451 858 L396 929 L279 959 L213 1001 L-12 1031Z","#e0d6b0"),
        path("M-10 559 Q153 544 270 617 T522 682 L650 747 L576 742 L489 710 L411 713 L342 682 L273 689 L145 648 L-10 645Z","#6b855b"),
        path("M326 683 L347 684 L314 888 L277 958 L264 960 Z M480 715 L494 721 L472 828 L451 856 L445 861 Z M579 744 L603 755 L562 821 Z","#b6b6a0"),
        line("M-10 1033 Q155 1014 223 996 Q335 927 391 933 Q446 848 547 851 Q570 788 605 769","#f4eacb",5),
        ridge("M-20 1248 C98 1188 143 1156 211 1176 S343 1228 415 1223 S612 1247 740 1213","#375b4e"),tuftbank(-10,718,1260,3,["#5b6d4c","#747b52"],32)])
    add("estuary-tides","Braided tidal estuary","water mud coast estuary channels wildlife tide",["#859ea1","#d7c9a6","#bac3a2"],[
        ridge("M-20 624 Q134 580 259 612 T741 590","#889b80"),ridge("M-20 654 Q201 606 354 649 T741 623","#637f69"),
        rect(0,668,720,612,"#81aaa6"),path("M0 684 Q317 658 435 692 Q524 718 324 740 Q107 761 7 829Z","#9d9e79"),
        path("M720 704 Q491 731 488 763 T228 852 Q455 818 503 829 Q608 860 720 835Z","#a49c79"),
        path("M0 925 Q149 853 289 855 Q400 862 265 914 T0 1028Z","#8a916c"),
        path("M720 869 Q650 896 553 915 Q389 957 477 1011 Q532 1040 720 1019Z","#697f62"),
        path("M-5 1079 Q241 958 354 975 Q430 987 274 1060 Q143 1116 79 1196 L-5 1227Z","#677c64"),waves(714,"#d9d3ae",13,26,3,4,.36),
        ridge("M-20 1219 Q66 1161 151 1212 T453 1187 Q612 1140 744 1091","#486557"),tuftbank(-10,725,1210,5,["#526c57","#708265"],27)])
    add("open-ocean","Open sea and distant swell","sea ocean marine wave horizon",["#638b9d","#c5d2c4","#c1c7ab"],[
        clouds(-58,315,1.65,"#d3d8c8"),clouds(495,388,1.05,"#e1d9bd"),rect(0,636,720,644,gradref("sea")),
        *[path(f"M-10 {710+i*81} Q132 {690+i*79} 290 {718+i*80} T734 {705+i*78} L734 {718+i*81} Q487 {712+i*83} 279 {735+i*81} T-10 {738+i*83}Z",c) for i,c in enumerate(["#739c9c","#7ba09e","#669191","#5a8589","#507d83","#426f7b","#376675"])],
        waves(697,"#c5d1ba",15,37,5,12,.45)],grad("sea",["#91b4aa","#4c8488","#285767"]))
    add("glacier-basin","Ice field and glacier tongue","ice glacier arctic mountain climate cold",["#87acb8","#dce1cf","#b2c8c3"],[
        ridge("M-10 719 L106 605 178 653 298 512 341 554 397 499 479 615 548 571 730 714","#9cb7b4"),
        ridge("M-10 842 L122 677 193 690 241 642 274 674 347 612 423 676 485 622 582 747 690 701 732 738","#78979c"),
        poly([(124,676),(193,690),(242,643),(272,676),(346,613),(302,700),(235,722),(213,754),(190,724)],"#dbe2d4"),
        ridge("M-10 862 L130 801 203 839 325 758 396 764 439 717 500 741 590 687 732 754","#ced7c6"),
        path("M0 895 Q165 809 268 832 Q424 787 512 765 Q449 850 408 861 Q294 961 181 982 Q83 1000 0 1072Z","#a5c5c3"),
        path("M0 1067 L108 976 243 940 191 971 99 1010 30 1087 0 1104Z M257 915 L328 853 408 818 377 843Z","#759da6"),
        ridge("M-20 1193 Q162 1099 291 1120 Q433 1012 571 1057 L740 1030","#799696"),
        *[line(f"M{45+i*131} {1145-i*21} l22 -17 l24 6 l9 -12","#506f7a",2) for i in range(5)]])
    add("highland-loch","Highland loch in a glen","mountains lake loch valley scotland upland",["#919caa","#d4c5b4","#bac9b3"],[
        ridge("M-20 718 L84 650 150 651 272 532 338 583 387 563 489 650 544 613 733 688","#9eaaa2"),
        ridge("M-20 790 L88 681 169 695 243 628 340 674 397 661 511 744 609 666 735 684","#728982"),
        path("M-10 813 Q243 751 370 785 L726 744 L726 1230 L0 1230Z","#8ba5a1"),waves(819,"#d2cec0",10,28,4,4,.55),
        ridge("M-20 686 Q57 676 157 775 Q254 824 331 838 Q234 875 190 890 Q82 922 -20 987","#566d60"),
        ridge("M-20 1264 Q210 1159 357 1093 Q517 1064 588 972 Q660 926 740 915","#696e51"),tuftbank(15,720,1176,9,["#6b7254","#827a57"],27)])
    add("river-meander","River meander through farmland","river water agriculture grassland aerial floodplain",["#a3b18b","#8f9a70"],[
        *[poly(p,c) for p,c in [
            ([(0,0),(262,0),(184,301),(0,355)],"#a9af80"), ([(282,0),(720,0),(720,239),(479,217),(210,304)],"#829977"),
            ([(0,375),(194,323),(275,540),(0,612)],"#87996c"), ([(213,323),(477,244),(561,452),(301,527)],"#c2b079"),
            ([(492,239),(720,267),(720,433),(578,452)],"#9ba276"), ([(0,657),(270,558),(407,840),(0,879)],"#9fac74"),
            ([(290,557),(718,451),(720,769),(430,831)],"#a7a375"), ([(0,905),(360,876),(442,1280),(0,1280)],"#b2a878"),
            ([(396,872),(720,794),(720,1280),(474,1280)],"#809467")]],
        *[line(f"M{25+i*21} 626 l224 -73","#b6bd89",1.35) for i in range(6)],
        line("M463 -28 C270 99 651 190 474 338 C391 414 132 441 147 563 C166 716 624 672 565 856 C526 991 245 1001 283 1144 Q310 1210 196 1314","#4e7564",39),
        line("M463 -28 C270 99 651 190 474 338 C391 414 132 441 147 563 C166 716 624 672 565 856 C526 991 245 1001 283 1144 Q310 1210 196 1314","#93babc",27)])
    add("meadow-path","A path through a summer meadow","grass field meadow path flowers countryside",["#9cb9af","#efdbab","#c5c39c"],[
        clouds(62,300,2,"#e8dbc1"),ridge("M-20 732 Q135 653 325 709 T740 674","#96a278"),treestrip(712,"#748767",31),
        ridge("M-20 748 Q145 705 309 739 T741 715","#a6ad72"),
        path("M370 729 Q284 802 341 853 Q448 920 282 1017 Q138 1090 64 1280 H385 Q438 1120 514 1038 Q584 957 442 869 Q350 824 390 735Z","#c3b582"),
        tuftbank(0,195,1185,7,["#768a5b","#8a9a5b","#abb369"],46),tuftbank(482,742,1191,17,["#778958","#91a063","#a8ae65"],40),
        *[circ(45+(i*167)%668,1010+(i*37)%193,2+i%3,"#ebe3b8") for i in range(41)]])
    add("woodland-clearing","Beech woodland clearing","woodland forest trees green leaf litter walk",["#829d88","#ccd1a2","#a8ac76"],[
        treestrip(695,"#94ac82",3),ridge("M-10 799 Q268 713 457 735 T743 752","#9ca479"),
        path("M307 757 Q430 804 388 939 Q360 1107 498 1280 H147 Q214 1100 271 1027 Q376 878 302 764Z","#c1b781"),
        *[group([path("M-14 970 Q-2 759 -11 609 L-28 444 L-18 429 L2 577 L23 363 L30 356 L17 630 Q12 792 35 987Z",c)],f"translate({x} {y}) scale({s})") for x,y,s,c in [(135,215,.65,"#80947b"),(520,253,.63,"#81967d"),(602,200,.87,"#586e5b"),(20,74,1.11,"#4d6554"),(706,66,1.13,"#526753")]],
        *[ellipse(x,y,rx,ry,c) for x,y,rx,ry,c in [(4,557,190,94,"#658568"),(72,540,149,101,"#6f8c6c"),(580,560,140,71,"#769174"),(728,515,212,99,"#5d7d66"),(0,442,165,98,"#4c705b"),(716,406,130,94,"#55775e")]],
        tuftbank(-10,735,1140,14,["#758760","#5f795c"],31)])
    add("wheat-terraces","Terraced crop fields","agriculture harvest wheat terraces land cultivation",["#8eacad","#edd1a4","#cfbc91"],[
        ridge("M-20 710 Q113 649 264 689 T735 649","#9ba085"),
        *[ridge(f"M-22 {723+i*69} C145 {628+i*86} 332 {789+i*49} 519 {694+i*67} Q622 {644+i*70} 742 {703+i*64}",c,e) for i,(c,e) in enumerate([("#a0a16e","#d8c99a"),("#b7ac69","#dcd09b"),("#929464","#c3b875"),("#c0a662","#ded399"),("#7a8760","#b5ac78"),("#b89754","#d3b276"),("#8d875b","#b8a36b"),("#ad9059","#d2b478")])],
        *[line(f"M-20 {1029+i*10} Q197 {974+i*7} 347 {997+i*6}","#8d7d4f",1.3) for i in range(5)]])
    add("valley-road","Two-lane road into the valley","road asphalt driving travel transport surface tarmac",["#91abb2","#e3cba7","#b4c19c"],[
        ridge("M-20 704 L112 656 165 671 245 607 330 656 386 637 503 670 617 598 742 654","#8f9f90"),
        ridge("M-20 768 Q120 685 251 735 T743 683","#80926d"),ridge("M-20 857 Q139 756 312 759 T744 746","#a2a16c"),
        path("M392 741 Q467 766 385 792 Q294 826 351 857 Q470 916 699 1286 H69 Q237 1005 279 922 Q294 880 250 842 Q207 803 351 779 Q440 761 392 741Z","#c8bc91"),
        path("M392 742 Q453 763 379 787 Q268 817 319 853 Q477 973 665 1285 H114 Q310 968 314 918 Q319 877 275 842 Q232 810 358 781 Q434 766 392 742Z","#616769"),
        line("M417 1282 Q329 1090 328 1004","#ded4ac",5,'stroke-dasharray="36 30"'),line("M328 971 Q350 921 309 868","#ded4ac",3,'stroke-dasharray="14 16"'),
        *[rect(x,y,w,h,"#e1d9bd")+rect(x,y+3,w,h*.18,"#8b7659") for x,y,w,h in [(157,1043,7,38),(218,939,5,25),(259,886,3.5,17),(429,913,4,25),(510,1021,7,39)]],
        tuftbank(-15,737,1263,33,["#798857","#8e935e"],31)])
    def roofhouse(x,y,s,wall,roof):
        return group([rect(6,29,105,74,wall),poly([(0,32),(28,4),(96,4),(119,32)],roof),
            rect(78,-3,11,18,roof),rect(52,64,15,39,"#657571"),
            *[rect(a,b,17,21,"#708789")+line(f"M{a+8} {b} v21 M{a} {b+10} h17","#cbbd99",1.3) for a,b in [(15,43),(82,43)]],
            path("M6 100 L112 100 L112 104 L6 104 Z","#a79879")],f"translate({x} {y}) scale({s})")
    add("suburban-green","Houses around a village green","green housing village residential park neighbourhood",["#92aeb1","#e2d0af","#c9c2a3"],[
        clouds(434,294,1.53,"#e5dbc0"),treestrip(728,"#7f967c",72),
        *[roofhouse(x,y,s,w,r) for x,y,s,w,r in [(-12,705,1.23,"#d7bf99","#8b6158"),(129,725,.99,"#cfae91","#7d6661"),(266,738,.82,"#d5c9aa","#6c7773"),(411,714,1.08,"#d9bd98","#9a6a59"),(555,695,1.30,"#c1b9a0","#60716c")]],
        ridge("M-20 840 Q156 821 331 844 T740 824","#93a378"),path("M0 1101 Q326 917 717 854 L721 871 Q377 948 96 1139Z","#cfc39c"),
        group([rect(0,0,56,7,"#9b7752"),rect(0,-12,56,6,"#ad8960"),rect(5,6,4,15,"#56645a"),rect(47,6,4,15,"#56645a")],"translate(514 937)"),
        tuftbank(-20,740,1210,22,["#7c926b","#9bad79"],24)])
    add("city-canal","Canal through a brick neighbourhood","city brick houses canal quay urban street",["#839aa3","#d2c4ac","#b8baa1"],[
        *[rect(x,567+(x*13)%71,44+(x%19),224,"#9aa69a") for x in range(0,720,57)],
        *[roofhouse(x,688+(x*7)%31,1.12,c,r) for x,c,r in [(-18,"#bf876d","#706866"),(103,"#bca08a","#756b68"),(221,"#be937e","#6c6966"),(349,"#c9aa8b","#736a61"),(472,"#c38e72","#78675b"),(595,"#b9a895","#6f7770")]],
        rect(0,822,720,458,"#779798"),waves(865,"#c3ccc0",11,33,3,22,.64),
        path("M0 819 Q258 804 720 828 L720 846 Q257 819 0 858Z","#696961"),path("M0 944 L243 875 L326 871 L0 1017Z","#aa9c80"),
        path("M720 930 Q430 1029 287 1280 H509 Q575 1117 720 1020Z","#a8997c"),
        line("M720 928 Q430 1027 287 1280","#d3c6a4",6)])
    add("concrete-plaza","Cast-concrete civic plaza","concrete surface urban civic modern architecture paving",["#9cabb0","#ddd7c4","#c6cabb"],[
        rect(0,642,720,638,"#b5afa0"),poly([(0,507),(203,468),(203,794),(0,906)],"#a9a99e"),poly([(203,468),(296,527),(296,756),(203,794)],"#8a9793"),
        poly([(480,625),(720,533),(720,802),(480,775)],"#a3a9a0"),poly([(480,624),(433,650),(433,761),(480,776)],"#8e9891"),
        *[line(f"M0 {558+v*51} l203 {-41-v*13}","#c3c2b3",2) for v in range(5)],
        *[line(f"M{xx} 1280 L355 717","#949a91",2) for xx in [-400,-85,175,452,735,1014]],
        *[line(f"M0 {y} Q361 {y-12} 720 {y-6}","#9b9f94",2) for y in [832,916,1041,1205]],
        poly([(519,859),(646,833),(687,849),(560,878)],"#dad4be"),poly([(519,859),(560,878),(560,908),(519,886)],"#92998e"),poly([(560,878),(687,849),(687,873),(560,909)],"#a9ab9d")])
    add("rainy-street","Rain on an urban street","weather rain wet road street reflections city",["#637b88","#a4ada8","#899b96"],[
        *[rect(x,484+(x*7)%146,w,423,"#596e72") for x,w in [(0,53),(58,89),(158,55),(221,83),(323,59),(410,90),(513,73),(614,130)]],
        *[rect(14+((i*59)%680),641+((i*39)%80),8,13,"#d3b785") for i in range(24)],
        rect(0,811,720,469,"#627d80"),path("M0 803 L210 798 L86 986 L0 1009Z M481 810 L720 806 V882 L539 853Z","#9b9e92"),
        *[ellipse(x,y,rx,ry,col,deg) for x,y,rx,ry,col,deg in [(66,1009,86,10,"#9aa9a0",-4),(202,919,66,6,"#a7b6ac",3),(555,1154,123,13,"#9caca6",-2),(375,1065,88,7,"#c0ac87",0)]],
        *[line(f"M{x} {y} l-8 28","#c9d3c9",1.4,'opacity=".55"') for x,y in [(i*197%740,i*97%1190+30) for i in range(79)]]])
    add("storm-front","A shelf cloud over open land","weather storm thunder rain cloud meteorology sky",["#526976","#87958f","#d3c59d"],[
        *[path(f"M-10 {y} Q100 {y+51} 181 {y+9} Q255 {y+74} 345 {y+34} Q452 {y+85} 533 {y+11} Q628 {y+34} 738 {y-4} L738 0 H-10Z",c) for y,c in [(535,"#94a5a0"),(480,"#82969a"),(428,"#627a81"),(361,"#536973")]],
        *[line(f"M{x} {489+(x%52)} l-87 {201+(x%116)}","#9caeaa",2,'opacity=".5"') for x in range(51,731,15)],
        ridge("M-20 826 Q165 773 322 811 T740 790","#85927c"),ridge("M-20 888 Q200 835 364 877 T741 843","#6a7f68"),
        ridge("M-20 1021 Q164 923 300 964 T741 929","#506d5a"),tuftbank(-10,735,1119,43,["#4f6753","#738364"],30)])
    add("snow-pines","A snow-covered pine ridge","snow winter pine forest weather cold mountain",["#879bae","#c6d0cf","#becdc7"],[
        ridge("M-20 696 L89 635 161 657 257 561 344 641 425 594 526 680 618 623 741 677","#a0acaf"),
        ridge("M-20 796 Q160 677 324 756 T741 720","#b6c6c4"),treestrip(772,"#829c95",7),
        ridge("M-20 872 Q218 789 419 867 T741 812","#e1e6d8"),
        *[group([poly([(-17,0),(0,-76),(17,0)],"#58786f"),poly([(-16,-13),(0,-70),(8,-43),(2,-46)],"#baccc0"),rect(-2,0,4,10,"#6e7366")],f"translate({x} {y}) scale({s})") for x,y,s in [(88,850,1.15),(133,833,.77),(545,861,1.39),(597,870,1.09),(643,867,.76),(40,891,1.63)]],
        ridge("M-20 1058 Q194 986 343 1067 T741 1008","#d0ded6"),*[circ((i*131)%721,(i*107)%991,1.4+(i%3)*.7,"#e6ece0") for i in range(53)]])
    add("aurora","Aurora over a polar lake","aurora borealis lights night sky magnetic space arctic",["#203744","#3c5b64","#72948b"],[
        stars(42,116),
        *[path(d,c,extra='opacity=".67"') for d,c in [
            ("M-25 439 Q122 437 216 352 Q343 230 423 171 Q523 100 711 121 Q526 133 435 217 Q314 330 235 396 Q114 471 -25 484Z","#649c94"),
            ("M-25 468 Q127 445 226 365 Q363 230 462 189 Q545 159 740 178 Q544 162 470 209 Q390 256 246 395 Q128 477 -25 489Z","#8fb6a3"),
            ("M-20 516 Q141 500 252 413 Q425 278 532 284 Q641 287 740 325 Q601 302 549 308 Q446 294 273 433 Q119 543 -20 537Z","#8e9da3")]],
        ridge("M-20 870 L95 791 176 816 228 763 317 811 355 790 433 833 505 787 589 818 672 787 741 816","#445d62"),
        rect(0,864,720,416,"#43636a"),waves(906,"#7c9e92",9,49,4,21,.6),ridge("M-20 1190 Q98 1115 181 1146 T369 1165 Q561 1195 741 1121","#2c474b")])
    add("night-orbit","A planet seen from orbit","space orbital sky horizon planet atmosphere astronomy",["#172c40","#30485a","#49646b"],[
        stars(18,126),circ(555,271,38,"#e0c5a3"),
        path("M-70 1170 C97 820 365 685 780 737 L780 1300 H-70Z","#93c8bf"),
        path("M-70 1196 C115 831 385 696 780 752 L780 1300 H-70Z",gradref("ocean")),
        path("M-2 1110 Q101 953 192 907 L247 910 269 890 327 892 351 864 419 876 388 918 311 946 313 978 258 1002 236 1051 147 1059 98 1135Z","#789b85"),
        path("M420 788 Q511 757 593 769 L625 762 657 780 618 802 531 798Z","#aab4a0"),
        line("M3 1174 Q140 994 303 983 T589 871","#c3d0bd",8,'opacity=".61"'),line("M150 1188 Q351 978 546 998 T744 935","#a9c3bb",5,'opacity=".48"')],grad("ocean",["#608a94","#294f66"]))
    add("deep-reef","A reef beyond blue water","undersea coral reef marine fish ocean environment",["#78b1aa","#4e8e90","#214f63"],[
        *[poly([(x,-10),(x+50,-10),(x-97,696),(x-178,742)],"#c2d6b3",'opacity=".12"') for x in [135,367,625]],
        *[path(f"M{x} {y} q12 -8 25 0 q-14 6 -25 0 l-7 5 v-10Z","#5f9794") for x,y in [(502,494),(555,512),(511,531),(593,485),(562,462)]],
        ridge("M-20 1002 Q153 925 268 998 T740 940","#39736f"),ridge("M-20 1116 Q98 1030 217 1078 T473 1035 Q593 963 740 1012","#2d6263"),
        *[group([line("M0 0 Q3 -36 2 -81 M1 -24 Q-22 -34 -29 -57 M3 -40 Q25 -48 26 -78 M1 -60 L-12 -72 M20 -56 L39 -67",c,6)],f"translate({x} {y}) scale({s})") for x,y,s,c in [(22,1132,1.24,"#b4876f"),(85,1103,.76,"#bb997a"),(637,1100,.95,"#c0967a"),(695,1088,1.55,"#a58172")]],
        ridge("M-20 1221 Q115 1138 241 1197 T488 1176 Q614 1139 740 1171","#254f53")])
    add("lava-field","Basalt flow beneath a volcanic cone","volcano basalt rock volcanic lava geology land",["#96928f","#d4b898","#bc9f84"],[
        ridge("M-10 772 L175 734 297 668 375 657 444 591 468 602 503 601 565 668 742 753","#877673"),
        ridge("M-20 902 L129 798 224 812 335 753 459 780 591 727 744 753","#785f58"),
        path("M-5 977 Q188 885 359 918 Q464 934 503 895 Q550 861 729 884 V1285 H-5Z","#625751"),
        *[poly([(x,y),(x+63,y-18),(x+98,y+6),(x+67,y+19),(x+11,y+16)],c) for x,y,c in [(-14,1027,"#776962"),(91,1008,"#786a60"),(217,970,"#79695c"),(399,1037,"#706059"),(545,947,"#897666"),(622,1097,"#78665b"),(89,1168,"#80685d"),(269,1208,"#7a6558")]],
        line("M-12 1133 L82 1096 177 1110 241 1069 328 1061 389 1014 428 1009","#d08c5e",3)])
    add("reed-bed","A reed bed beside still water","wetlands reeds habitat freshwater pond bank",["#a0b4a4","#e5d3a4","#bdc2a1"],[
        clouds(368,306,1.45,"#dfd9bf"),treestrip(704,"#839779",33),rect(0,735,720,545,"#8eaba2"),waves(759,"#d2cfa8",12,27,3),
        ridge("M-20 870 Q76 801 203 818 Q258 829 284 853 Q153 875 111 924 L-20 949","#82956c"),
        *[group([line("M0 0 Q0 -60 6 -112","#6a795b",3),ellipse(6,-116,4,16,"#85694e",-5),path("M0 -11 Q-16 -54 -21 -63 Q-2 -51 2 -18Z","#7d8d64")],f"translate({x} {y}) scale({s})") for x,y,s in [(x,869+(x*7)%58,.6+(x%11)/19) for x in range(-8,200,10)]+[(x,1132+(x*5)%66,.8+(x%11)/14) for x in range(563,740,10)]],
        ridge("M-20 1248 Q146 1224 290 1255 T530 1203 Q645 1120 740 1128","#667d64")])
    add("rail-cutting","Railway cutting in perspective","rail transport tracks railway gravel infrastructure engineering",["#8eabb0","#d7c8a4","#bac3a4"],[
        treestrip(691,"#839883",11),ridge("M-12 728 Q193 676 331 714 T740 693","#899b7b"),
        poly([(0,719),(291,741),(130,1280),(0,1280)],"#82906c"),poly([(720,716),(415,740),(593,1280),(720,1280)],"#7b8969"),
        poly([(288,738),(420,738),(650,1280),(72,1280)],"#9c9481"),
        *[poly([(281-i*10,764+i**1.65*4),(424+i*9,764+i**1.65*4),(427+i*9,766+i**1.65*4+1+i*.6),(277-i*10,766+i**1.65*4+1+i*.6)],"#736f61") for i in range(19)],
        poly([(337,742),(340,742),(180,1280),(164,1280)],"#c1c4b1"),poly([(371,742),(374,742),(540,1280),(524,1280)],"#c6c6b1"),
        tuftbank(-15,120,1127,31,["#748263","#6e7e59"],15),tuftbank(625,730,1133,28,["#7b8964","#6d8057"],17)])
    add("floodplain-town","Floodplain town and floodbank","civic housing floodplain river geography flood bank",["#8ca9af","#d8c7ac","#bcc4a7"],[
        treestrip(732,"#7b9479",17),*[roofhouse(x,724+(i%2)*8,.67,w,r) for i,(x,w,r) in enumerate([(20,"#cfb794","#847267"),(127,"#d7bb99","#836a5f"),(282,"#cbc4a1","#72807a"),(442,"#caaa90","#8d7166"),(574,"#cfbd9e","#826f63")])],
        ridge("M-10 815 Q287 774 465 796 T740 775","#8e9b70"),
        path("M-10 887 C208 800 320 843 485 822 Q606 808 731 841 L731 1147 Q525 1011 324 1087 Q157 1155 -10 1091Z","#779d9b"),
        waves(856,"#b8c8b2",6,30,4,29,.48),
        ridge("M-10 1157 Q191 1044 361 1067 T733 1025","#86966e"),line("M-10 1146 Q233 1042 381 1068 T730 1028","#c4b58f",10)])
    add("broadcast-wave","Radio waves across a night city","broadcast sound communications radio technology spectral",["#263e53","#385e68","#506f6b"],[
        *[path(f"M{548-r} 864 A{r} {r} 0 0 1 {548+r} 864","none",c,2.0,extra='opacity=".68"') for r,c in [(96,"#deab72"),(157,"#c49d77"),(224,"#a39e82"),(302,"#8fa792"),(393,"#779a94")]],
        *[rect(x,924+(x*23)%83,36+x%40,370,"#375b62") for x in range(-5,720,49)],
        path("M533 992 L548 856 L566 992Z","none","#d4b894",3),line("M536 963 L562 963 M538 948 L559 948 M541 922 L555 922 M541 924 L560 958 L535 976","#ba9a76",2),circ(548,854,5,"#f0cc89"),
        ridge("M-10 1119 L103 1095 187 1110 234 1077 354 1102 415 1069 546 1091 641 1065 740 1072","#263f4d")])
    add("observatory","An observatory on the ridge","space sky astronomy telescope observatory night science",["#1e344a","#3c5669","#a89b88"],[
        stars(22,102),* [circ(197+i*34,329-i*12+(i%2)*14,1.8,"#f5dbac") for i in range(5)],
        ridge("M-20 865 L106 792 179 818 296 738 424 827 561 762 741 817","#657682"),ridge("M-20 954 Q145 871 281 911 T740 847","#445b63"),
        rect(465,825,109,70,"#8b9690"),path("M456 826 A66 66 0 0 1 587 826Z","#c4bca8"),path("M498 768 Q535 760 561 825 H539 Q534 792 498 768Z","#68797b"),
        rect(456,825,131,8,"#637274"),line("M470 842 H569 M470 867 H569","#abb0a3",2),
        ridge("M-10 931 Q167 991 355 916 Q466 874 579 888 L739 878","#344e53")])
    add("prism-light","Light refracted through a glass prism","geometry physics colour optical prism spectrum science",["#273e4f","#3f5664","#5b6869"],[
        path("M0 792 L295 699 L305 713 L0 820Z","#e9d9ae",extra='opacity=".86"'),
        *[poly([(419,681+i*4),(721,586+i*27),(721,612+i*27),(419,689+i*4)],c,extra='opacity=".77"') for i,c in enumerate(["#c4816f","#d09b70","#d4bc80","#9ab28b","#83a7ac","#9596b0"])],
        poly([(249,803),(357,564),(484,791)],"#95b8b5",'opacity=".43"'),poly([(249,803),(357,564),(375,588),(281,812)],"#b1cdc2",'opacity=".48"'),
        line("M249 803 L357 564 484 791 249 803 M375 588 L484 791","#c3d6c6",2.2),
        line("M84 913 Q348 888 649 923","#71868a",1.3)])
    add("technical-bench","Instrument drawing board","technical engineering paper geometry drafting dimensions blueprint",["#244753","#315760","#3d6768"],[
        path("M-40 302 L165 -22 L240 -22 L-40 435Z","#2e5862"),line("M-10 494 L299 -5","#6d8d89",1,'opacity=".55"'),
        *[path(f"M{80+i*15} 1207 A{315-i*15} {315-i*15} 0 0 1 {395} {892+i*15}","none","#98ada0",1.6) for i in range(5)],
        *[line(f"M{411+j*28} 1033 V{1030-(13 if j%3==0 else 5)}","#b5ba9b",2) for j in range(12)],
        line("M390 1034 H738 M476 928 V1190 M415 1126 H654","#91a69b",1.4),circ(476,1126,24,"none",'stroke="#adb99e" stroke-width="2"'),line("M623 1038 L671 934 L718 1038Z","#c1b399",2)])
    add("civic-map","City blocks around a river crossing","civic map streets city neighbourhood transport overhead urban planning",["#c2bc9d","#d3c6a3"],[
        *[group([rect(0,0,w,h,c),rect(7,6,w-14,h-12,c2),line(f"M{w*.6:.1f} 8 v{h-16}",c,2)],f"translate({x} {y}) rotate(-14)") for i,(x,y,w,h,c,c2) in enumerate([(-40,75,110,83,"#b4a58b","#c9b89c"),(85,48,182,87,"#b9ad90","#d1c0a1"),(288,9,117,89,"#a8ad8b","#b9bd95"),(447,38,173,103,"#ad9d85","#cbb39a"),(498,176,191,125,"#a9a58a","#b8b797"),(52,184,168,124,"#aca88d","#c1b89d"),(253,141,172,109,"#b5a68d","#ccb99a"),(15,351,120,88,"#b8a388","#cdb699"),(184,348,170,112,"#b4ac8c","#c6be99"),(389,339,162,103,"#ad9f85","#c4b197"),(548,374,165,100,"#a0a486","#b1b18c"),(357,910,167,110,"#afa68d","#c2b69b"),(523,857,166,135,"#a6a187","#c0b399"),(71,955,201,95,"#9caa84","#b1b994"),(13,1168,176,90,"#ac9a82","#c5ae93"),(204,1122,155,95,"#b2a389","#c2b396"),(453,1103,160,140,"#9fa989","#b7b99b")])],
        line("M-60 792 Q163 706 244 742 Q425 811 527 681 Q620 564 768 598","#8f9d85",97),
        line("M-60 792 Q163 706 244 742 Q425 811 527 681 Q620 564 768 598","#78a1a1",72),
        line("M-25 1036 L429 573 L748 469","#aaa087",22),line("M-25 1036 L429 573 L748 469","#e4ce9d",13),
        line("M270 730 L325 673","#867c69",20),line("M270 730 L325 673","#ddcfad",13)])
    add("cloud-layer","Cloud deck above the weather","weather altitude aviation clouds atmosphere atmospheric",["#718fa9","#abbeba","#e4cfaa"],[
        *[clouds(x,y,s,c) for x,y,s,c in [(-40,558,1.27,"#d7cdbc"),(153,610,.91,"#d7d3be"),(472,539,1.38,"#d4ccba"),(612,593,1.0,"#d9d4c1")]],
        ridge("M-20 838 Q18 751 91 765 Q152 681 231 765 Q331 729 396 789 Q446 750 499 764 Q564 698 632 738 Q687 707 740 745","#d4d2c0"),
        ridge("M-20 949 Q68 828 177 873 Q259 786 357 885 Q465 829 559 872 Q672 790 742 851","#bcc5bc"),
        ridge("M-20 1075 Q62 1020 130 1043 Q217 920 328 1006 Q402 980 454 1031 Q587 917 741 996","#a7b8b4"),
        ridge("M-20 1211 Q113 1083 238 1161 Q322 1087 429 1168 Q562 1073 741 1110","#c6ccc0")])
    add("sandstone-cut","Sandstone bedding and a buried channel","surface soil geology sandstone sediment layers stratigraphy",["#b3aaa1","#dcc6a1","#c6af85"],[
        ridge("M-20 642 Q131 564 272 615 T459 607 Q592 558 741 593","#9a9c79"),
        *[ridge(f"M-20 {y} Q132 {y-43} 283 {y+3} Q393 {y+44} 490 {y+8} Q607 {y-29} 741 {y-4}",c,h) for y,c,h in [(701,"#968260","#a5a07c"),(732,"#c6a272","#d9ba8a"),(797,"#b38968","#d4b28b"),(832,"#c7ad85","#e1c697"),(923,"#ac8066","#c7a383"),(966,"#b29575","#c9ab8b"),(1087,"#92775f","#ad977c"),(1185,"#a88863","#c0a780")]],
        path("M113 791 Q210 813 267 839 Q354 879 432 831 Q369 913 286 910 Q206 899 113 791Z","#887563"),
        *[ellipse((71+i*97)%700,803+(i*11)%52,8+i%7,3+i%3,"#a58769",8) for i in range(10)]])
    add("harbour-wall","Harbour breakwater and calm water","coast harbour concrete sea boats quay infrastructure",["#82a6b2","#d8cdb0","#b5c8b7"],[
        clouds(-30,345,1.5,"#d1d6c5"),ridge("M-20 738 Q123 643 229 693 L311 720 Q484 703 561 732 T742 714","#94a494"),
        rect(0,741,720,539,"#74a0a0"),waves(771,"#becfc0",13,40,3,27,.57),
        poly([(112,809),(647,753),(692,762),(155,826)],"#c2bca5"),poly([(155,826),(692,762),(692,780),(155,851)],"#82938b"),
        rect(605,706,12,52,"#b8b7a3"),rect(605,715,12,12,"#9b6859"),poly([(603,707),(611,698),(620,707)],"#7c675c"),
        path("M-20 1039 L381 948 L428 959 L-20 1113Z","#c5bba0"),path("M-20 1113 L428 959 L428 987 L-20 1166Z","#888b7a")])
    S.extend(feature_plates())
    return S


def branch(d, width=8, shadow="#6d5944", light="#ad9066"):
    return line(d,shadow,width)+line(d,light,max(1,width*.21))


def leaf(x,y,length,width,angle,col,vein="#a8ab71"):
    d=f"M0 0 Q{-width:.1f} {-length*.53:.1f} 0 {-length:.1f} Q{width:.1f} {-length*.48:.1f} 0 0Z"
    return group([path(d,col),line(f"M0 -2 Q{-width*.09:.1f} {-length*.53:.1f} 0 {-length*.90:.1f}",vein,max(1,length*.018))],f"translate({x:.1f} {y:.1f}) rotate({angle:.1f})")


def plantplate(items):
    # The paper pattern remains within painted silhouettes, preserving clean edges.
    art=''.join(items)
    return f'<g id="specimen">{art}</g><g opacity=".16"><rect width="512" height="512" fill="url(#fibre)" mask="url(#silhouette)"/></g>'


def pack_cut(items):
    return paper("",512,512,[plantplate(items)],'<mask id="silhouette" style="mask-type:alpha"><use href="#specimen" xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="#specimen"/></mask>')


def bristle(x,y,rad,n,c,seed):
    r=Random(seed); parts=[]
    for i in range(n):
        a=2*pi*i/n; rr=rad*r.uniform(.68,1.00); xx=x+cos(a)*rr; yy=y+sin(a)*rr
        parts.append(ellipse(xx,yy,rad*r.uniform(.28,.53),rad*r.uniform(.24,.43),c,r.randint(-36,36)))
    parts.append(ellipse(x,y,rad*.91,rad*.69,c))
    return ''.join(parts)


def trunk(d, width=19):
    return line(d,"#685b48",width)+line(d,"#a48f6e",width*.21)


def framed_branch(top):
    return [path("M238 461 Q254 427 250 357 Q246 303 234 268 L244 262 Q267 296 270 345 Q276 425 289 457 L273 456 L260 449 L249 462Z","#76624a"),
        line("M261 435 Q265 361 253 314","#b39972",3),*top]


def cutouts():
    out=[]
    def put(id_,title,tags,items):
        out.append((id_,title,tags,pack_cut(items)))
    crown=["#547b5e","#668967","#79946c","#8ca177"]
    a=framed_branch([trunk("M252 343 Q210 279 142 261",12),trunk("M259 318 Q271 257 345 215",14),trunk("M248 305 Q215 239 205 180",10)])
    for i,(x,y,r) in enumerate([(112,249,52),(165,201,54),(213,159,62),(281,150,62),(345,196,60),(396,245,48),(307,232,74),(202,233,66),(140,263,49)]):
        a.append(bristle(x,y,r,10,crown[(i*7)%4],80+i))
    for i,(x,y) in enumerate([(108,239),(175,193),(236,166),(286,141),(347,185),(394,234),(288,210),(176,244)]):
        a.append(path(f"M{x-18} {y+9} q9 -14 23 -7 q5 -9 18 -8","none","#a5b48a",1.6))
    put("english-oak","English oak","tree oak broadleaf canopy grassland park mature",a)
    a=[trunk("M252 463 Q233 361 245 277 Q250 219 259 158",18),trunk("M271 463 Q285 365 298 289 L324 207",12),trunk("M234 461 Q215 363 186 300 L170 248",9)]
    for i,(x,y,r) in enumerate([(156,238,45),(203,192,54),(245,129,54),(295,178,44),(337,215,40),(290,242,51),(198,245,47)]):
        a.append(bristle(x,y,r,11,["#9baa68","#b5b36c","#c6bf7b","#a7ad69"][i%4],22+i))
    for d,w in [("M252 463 Q236 361 244 281",12),("M271 462 Q282 373 295 305",7),("M234 460 Q219 374 194 323",5)]:
        a.append(line(d,"#e2d5b2",w))
    for i in range(14):
        y=285+i*12; x=243+(3 if i%3==0 else -2)+(y-370)**2/1800
        a.append(line(f"M{x-4:.1f} {y} l{3+i%6} -1","#756956",2.6))
    put("silver-birch","Silver birch copse","tree birch silver native deciduous woodland bark",a)
    a=[trunk("M247 460 L248 324 Q252 250 263 184",14)]
    for k,(y,w) in enumerate([(239,69),(207,74),(166,68),(127,46),(95,25)]):
        a.append(path(f"M256 {y-56} Q{255-w*.42} {y-11} {250-w} {y+51} Q{242-w*.55} {y+43} {244-w*.52} {y+53} Q248 {y+45} 260 {y+48} Q{266+w*.48} {y+46} {267+w} {y+32} Q{277+w*.41} {y-1} 256 {y-56}Z",["#48715b","#557a60","#658763","#74936a","#86a077"][k]))
    a.append(path("M181 327 Q225 303 268 306 L302 297 L265 316Z","#9dab79"))
    put("scots-pine-young","Young conifer","tree pine evergreen forest fir conifer",a)
    a=[trunk("M243 459 Q273 366 266 282 Q268 216 301 171",24),
       trunk("M263 316 Q215 270 155 283",11),trunk("M266 262 Q322 225 375 213",13),
       trunk("M273 239 Q246 192 213 180",10)]
    for i,(x,y,rx,ry) in enumerate([(146,267,74,24),(206,223,63,26),(212,173,76,24),(291,152,86,27),(346,170,69,22),(374,205,66,21),(297,205,84,22)]):
        a.append(ellipse(x,y,rx,ry,["#4c735b","#668666","#779574"][i%3],-5))
        a.append(line(f"M{x-rx*.79:.0f} {y:.0f} Q{x:.0f} {y-ry:.0f} {x+rx*.6:.0f} {y-ry*.45:.0f}","#96a480",2))
    put("windswept-pine","Windswept coastal pine","tree coastal pine umbrella wind headland",a)
    a=[trunk("M245 460 Q257 340 263 207",22),trunk("M254 356 Q206 289 157 256",11),trunk("M258 309 Q309 259 349 244",8)]
    for k in range(3):
        col=["#879b67","#9ba771","#b0b47c"][k]
        for i in range(21):
            x=113+i*14+(k*7%9); y=214-73*sin(pi*i/20)+k*2
            a.append(path(f"M{x} {y:.0f} q-24 27 -25 74 q-6 49 -10 63 q27 -30 35 -71 q12 -37 27 -52Z",col))
    for i in range(17):
        x=105+i*17; y=202-63*sin(pi*i/16)
        a.append(line(f"M{x} {y:.1f} q-9 15 -19 69 t-21 61","#c4c293",1.55))
    put("weeping-willow","Weeping willow","tree willow waterside hanging leaves wetland park",a)
    a=[trunk("M258 463 Q248 335 258 136",13)]
    for i in range(10):
        y=125+i*25; rx=(26+35*sin(i*pi/9))
        a.extend([ellipse(251,y,rx,38,crown[i%4],-9),ellipse(265,y-9,rx*.62,36,crown[(i+1)%4],18)])
    a.append(line("M257 382 Q249 286 260 196","#688465",3))
    put("lombardy-poplar","Lombardy poplar","tree poplar columnar windbreak countryside",a)
    a=[trunk("M252 459 Q270 372 252 305 Q235 229 193 191",23),trunk("M259 318 Q288 252 337 217",12)]
    for i,(x,y,r) in enumerate([(132,224,48),(178,176,53),(232,162,50),(287,174,60),(341,206,49),(369,243,41),(264,223,65),(194,230,57)]):
        a.append(bristle(x,y,r,9,["#bd8f88","#d5aca3","#e1bcb0","#c89992"][i%4],61+i))
    r=Random(19)
    for _ in range(80):
        x,y=r.uniform(110,386),r.uniform(145,252)
        if ((x-250)/145)**2+((y-209)/72)**2<.95:a.append(circ(x,y,r.uniform(1.7,4),"#efcebf"))
    put("cherry-blossom","Flowering cherry","tree cherry blossom spring flowering ornamental",a)
    a=[trunk("M252 462 Q226 343 246 252 Q250 208 278 170",19),trunk("M239 342 Q178 311 137 259",11),trunk("M243 298 Q306 250 350 218",10)]
    for i,(x,y,r) in enumerate([(116,273,52),(161,231,50),(191,185,48),(240,152,45),(298,154,55),(332,197,55),(376,228,47),(297,239,65),(209,243,58)]):
        a.append(bristle(x,y,r,8,["#9a6749","#b6824d","#c79a54","#b17b50","#d2ab65"][i%5],54+i))
    put("autumn-beech","Beech in autumn colour","tree beech copper autumn woodland canopy",a)
    a=[trunk("M248 456 Q219 336 250 216 Q259 174 280 136",18)]
    for i,(x,y,ang,length) in enumerate([(270,159,-73,123),(277,149,-40,107),(284,144,-7,103),(283,153,36,107),(280,158,68,144),(273,162,105,109),(270,165,-106,115)]):
        a.append(group([line(f"M0 0 Q{length*.03:.0f} {-length*.66:.0f} 14 {-length}","#637f61",3),
            *[path(f"M{j} {-j*8} q-9 -17 -19 -19 q11 23 17 27Z M{j} {-j*8} q12 -10 21 -11 q-7 15 -21 19Z",["#729375","#557967","#87a378"][i%3]) for j in range(1,12)]],f"translate({x} {y}) rotate({ang})"))
    put("date-palm","Date palm","tree tropical palm coast desert botanical foliage",a)
    a=[path("M196 459 Q176 366 182 321 Q183 300 196 300 Q211 305 205 332 L207 364 L219 371 L226 367 L224 225 Q223 194 239 194 Q254 197 254 220 L254 308 L268 312 L276 302 L275 257 Q275 238 285 235 Q299 234 300 255 L299 321 Q297 340 268 343 L254 340 L263 459Z","#698b70","#557761",3),
        line("M236 203 Q240 308 241 454 M282 249 V307 Q280 323 257 320 M195 312 Q190 391 220 387","#a5ac78",3)]
    for i in range(24):
        x=230+(i%3)*7;y=222+(i//3)*23
        a.append(line(f"M{x-3} {y-2} l3 2 l4 -3","#d5c795",1.2))
    put("saguaro","Columnar cactus","cactus saguaro desert arid succulent plant",a)
    a=[branch("M240 465 Q258 399 264 333 M263 362 Q310 324 333 278 M249 396 Q202 362 184 324",7)]
    for i,(x,y,r) in enumerate([(124,339,45),(154,304,42),(199,310,48),(263,288,57),(322,290,57),(372,323,45),(304,341,57),(209,355,59),(157,361,39)]):
        a.append(bristle(x,y,r,9,["#587859","#668563","#799266"][i%3],75+i))
    for i in range(36):
        x=120+(i*67)%265;y=295+(i*13)%67
        a.extend([circ(x,y,4.2,"#9e5c50"),circ(x-1,y-1,1,"#d99a78")])
    put("hawthorn-hedge","Hawthorn and haws","hedge bush shrub hawthorn berries wildlife red",a)
    a=[]
    for i in range(37):
        x=115+(i*71)%285;y=421-(i*17)%103
        a.append(line(f"M243 458 Q{x} 389 {x} {y-33}","#627452",2.6))
        for j in range(5):a.append(ellipse(x+(j%2*2-1)*3,y-j*9,3.4,7.7,["#9c7892","#a98ca3","#916c90"][i%3],(-1)**j*32))
    for i in range(7):a.append(grass(159+i*28,455,.7,"#78875e",(-1)**i))
    put("heather","Heather in flower","heather shrub moorland purple upland wildflower",a)
    a=[]
    for x,y,ang in [(252,443,-61),(252,443,-34),(252,443,-8),(252,443,17),(252,443,45),(252,443,67)]:
        seg=[line("M0 0 Q0 -105 7 -235","#738858",4)]
        for k in range(13):
            yy=-16-k*16;xx=3*(k/12); ln=48*sin((k+1)*pi/15)+10
            for sign in (-1,1): seg.append(leaf(xx,yy,ln,7.5,sign*(58-k),["#688b65","#88a075"][(k+(sign+1)//2)%2]))
        a.append(group(seg,f"translate({x} {y}) rotate({ang})"))
    put("bracken-fern","Bracken fronds","fern bracken woodland fern leaves frond",a)
    a=[]
    for x,y,ang,col in [(235,414,-46,"#597e66"),(255,420,-17,"#688b6a"),(229,427,29,"#78986d"),(271,424,49,"#73916d")]:
        a.append(leaf(x,y,215,41,ang,col))
    for i,(x,y) in enumerate([(192,190),(255,134),(305,217)]):
        a.append(branch(f"M251 441 Q{x+6} 319 {x} {y+10}",4,"#758757","#b0ae75"))
        for k in range(12):a.append(ellipse(x+cos(k*pi/6)*17,y+sin(k*pi/6)*17,7,19,"#e4debe",k*30+90))
        a.append(circ(x,y,13,"#d2aa54"));a.append(circ(x-2,y-2,7,"#e1bd62"))
    put("oxeye-daisy","Oxeye daisies","daisy flower white meadow wildflower petals",a)
    a=[leaf(252,439,153,21,-47,"#6d8b65"),leaf(254,441,125,20,42,"#718f65")]
    for x,y,ang in [(176,246,-12),(278,172,18),(347,272,13)]:
        a.append(line(f"M246 447 Q{x+18} 344 {x} {y+4}","#71865b",4))
        for i,(xx,yy,rx,ry) in enumerate([(-17,-6,29,21),(5,-19,27,21),(23,-3,25,21),(2,13,26,19)]):
            a.append(ellipse(x+xx,y+yy,rx,ry,["#c97662","#c96253","#d9826d","#cc715b"][i],ang+i*21))
        a.append(circ(x,y,9,"#504d47"));a.append(circ(x+1,y-1,4,"#8b7b56"))
    put("field-poppy","Field poppies","poppy field wildflower red petals agriculture",a)
    a=[leaf(252,442,225,34,-42,"#638769"),leaf(241,442,248,32,22,"#7a956f"),leaf(268,441,199,26,52,"#739271")]
    for x,y,ang in [(220,227,-12),(290,154,9)]:
        a.append(line(f"M248 445 Q{x} 330 {x} {y}","#71845b",4.3))
        for i in range(8):
            xx=x+sin(i*.8)*13; yy=y+i*10
            a.append(group([path("M0 0 Q19 -1 22 16 Q23 25 29 32 Q19 30 16 34 L10 30 L5 34 Q8 21 4 15 L-3 9Z",["#8885a4","#9c98b6","#777b9e"][i%3])],f"translate({xx:.1f} {yy}) rotate({ang+i%4*5})"))
    put("bluebells","English bluebells","bluebell blue wildflower spring woodland flower",a)
    a=[]
    for i in range(9):
        x=133+i*31;y=216+(i*37)%84
        a.append(line(f"M244 455 Q{x+8} 347 {x} {y}","#758258",4))
        a.append(ellipse(x,y-22,9,32,"#8c7053",i%3*5-5));a.append(line(f"M{x} {y-50} v-17","#8b8062",2))
    for x,ang in [(155,-28),(211,-14),(259,4),(294,20),(324,34)]:a.append(leaf(x,455,175,12,ang,"#819768"))
    put("reedmace","Reedmace stems","reedmace cattail reeds marsh pond wetland",a)
    a=[]
    for x,ang,h in [(201,-22,181),(223,-9,196),(245,7,218),(279,21,190),(308,32,165)]:
        z=[line(f"M0 0 V{-h}","#9d8a5c",3)]
        for k in range(9):
            for sign in [-1,1]:
                yy=-h+42-k*7
                z.append(ellipse(sign*6,yy,3.4,9.4,"#bda265",sign*34))
                z.append(line(f"M{sign*8} {yy-3} l{sign*10} -16","#cdb579",1.3))
        a.append(group(z,f"translate({x} 449) rotate({ang})"))
    put("ear-of-wheat","Wheat ears","wheat cereal grain farming harvest crop",a)
    stone=[poly([(61,367),(110,291),(182,252),(222,256),(302,198),(382,226),(454,319),(431,374),(282,401),(152,393)],"#89948c"),
        poly([(61,367),(110,291),(182,252),(222,256),(192,340),(152,393)],"#a1a99a"),poly([(192,340),(222,256),(302,198),(382,226),(300,323)],"#b4b9a6"),
        poly([(192,340),(300,323),(382,226),(454,319),(348,364)],"#8f9d92"),poly([(152,393),(192,340),(349,364),(454,319),(431,374),(281,400)],"#75877f"),
        line("M303 211 L286 270 L298 285 L271 323 M196 347 L217 354 L222 369","#747d73",2.1),
        *[ellipse(115+(i*57)%263,310+(i*13)%61,1+i%4,1+(i%2),"#bec4ae") for i in range(22)]]
    put("granite-boulder","Faceted granite boulder","stone boulder granite rock glacial geology ground",stone)
    def slab(top,side,front,depth,details):
        return [poly([(48,272),(265,184),(464,259),(240,359)],top),
            poly([(48,272),(240,359),(240,359+depth),(48,272+depth)],front),
            poly([(240,359),(464,259),(464,259+depth),(240,359+depth)],side),*details]
    a=slab("#93aa70","#94724f","#a77e52",58,[
        poly([(48,272),(240,359),(240,367),(48,280)],"#668254"),poly([(240,359),(464,259),(464,266),(240,366)],"#57764e"),
        *[line(f"M{67+i*15} {287+i*6.8:.0f} q5 9 3 16 l4 6","#d1af76",1.8) for i in range(11)],
        *[grass(x,y,s,"#7c9b62") for x,y,s in [(88,262,.25),(133,252,.23),(183,238,.3),(259,213,.21),(274,269,.23),(365,256,.2),(231,323,.22)]]])
    put("grass-soil-slice","Turf and root zone","ground grass turf soil roots cross section farming land",a)
    a=slab("#5b676c","#737b73","#858b78",51,[
        poly([(48,272),(240,359),(240,372),(48,285)],"#465558"),poly([(240,359),(464,259),(464,272),(240,372)],"#3d4c4f"),
        *[poly([(86+k*73,278-k*4),(112+k*73,266-k*4),(119+k*73,269-k*4),(93+k*73,281-k*4)],"#e1d3a7") for k in range(4)],
        *[circ(65+(i*19)%162,299+((i*19)%162)*.44+(i%11),1.6,"#b6b6a0") for i in range(29)]])
    put("asphalt-road-slice","Road pavement cross-section","road surface asphalt aggregate gravel tarmac highway",a)
    a=slab("#c4c4b4","#9b9e91","#aaad9d",44,[
        line("M175 221 L369 301 M142 314 L352 219","#999e93",2.8),line("M177 221 L371 301 M143 315 L354 219","#dad9c8",1.1),
        *[ellipse(83+(i*31)%141,299+((i*31)%141)*.45+(i%15),2.1+i%3,1.4,"#8f968a") for i in range(28)]])
    put("concrete-paving-slice","Concrete paving slab","concrete paving surface pavement street construction",a)
    a=[poly([(46,324),(122,277),(171,283),(237,245),(303,267),(345,247),(407,270),(464,307),(428,334),(355,349),(307,368),(255,361),(211,380),(137,355)],"#c4a173"),
        path("M46 324 Q120 285 169 294 Q210 271 241 259 Q274 260 302 276 Q335 249 345 256 Q362 263 379 274 Q330 261 311 287 Q284 281 248 281 Q176 301 140 322Z","#dabb86"),
        path("M137 355 Q187 338 222 308 Q263 285 308 290 Q266 301 243 327 Q218 349 211 380Z","#ae8764"),
        *[line(f"M{109+i*31} {322+i%2*7} q12 -7 24 -7","#dabc8d",1.6) for i in range(8)]]
    put("sand-ripple-drift","Wind-formed sand ripples","sand surface dunes desert aeolian geology ripples",a)
    a=[path("M42 315 Q108 306 130 285 Q186 245 253 284 Q302 310 357 283 Q423 248 469 279 Q423 272 386 309 Q325 360 253 329 Q189 302 144 337 Q88 375 42 357Z","#709d9f"),
        path("M42 315 Q108 306 130 285 Q186 245 253 284 Q298 305 355 282 Q411 251 462 277 Q407 268 366 293 Q305 335 246 303 Q188 270 139 300 Q89 341 42 328Z","#a5c5bc"),
        line("M54 316 Q106 308 139 281 Q190 251 241 278 M362 282 Q423 248 463 276","#dadec7",4),
        path("M105 353 Q182 323 207 335 Q254 353 287 353 Q207 378 167 359Z","#5a858d")]
    put("tidal-swell","Breaking tidal swell","sea water surface wave ocean swell crest",a)
    cloud_l=[clouds(28,219,2.65,"#bac6bf"),clouds(52,206,2.3,"#dae0cc"),clouds(88,203,1.73,"#ebe6ca"),
        line("M84 306 Q148 320 220 308 T406 301","#aab9b3",3)]
    put("fair-weather-cloud","Fair-weather cumulus","weather cloud cumulus sky condensation",cloud_l)
    a=[clouds(21,162,2.74,"#738b91"),clouds(55,158,2.25,"#93a5a5"),clouds(92,157,1.70,"#a5b4ae")]
    for i in range(11):
        x=111+i*28;y=282+(i%3)*12
        a.append(line(f"M{x} {y} l-17 52","#80aab0",4))
    put("rain-cloud","A shower beneath a rain cloud","weather cloud shower rain rainfall precipitation",a)
    a=[clouds(25,165,2.65,"#7a8b94"),clouds(54,155,2.17,"#9aabae"),clouds(98,153,1.57,"#b2bdba"),
        poly([(267,258),(307,256),(273,313),(307,310),(229,414),(248,336),(218,337)],"#e5bc71"),
        *[line(f"M{x} {y} l-12 37","#93afb3",3.5) for x,y in [(112,294),(145,318),(180,277),(321,295),(355,277),(380,308)]]]
    put("thunderhead","Thunderhead and lightning","storm lightning thunder rain cloud weather electricity",a)
    a=[]
    for i in range(5):
        y=251+i*24
        a.append(line(f"M{68+i*11} {y} Q{137+i*2} {y-29} {188+i*5} {y-6} T{296+i*7} {y-8} Q{353+i*3} {y-27} {397+i*5} {y-21}",["#a8bfbb","#8fa9a6","#ced3be","#92afad","#b0c0b4"][i],7-(i%3)))
    a+= [leaf(167,248,43,11,-73,"#91a36e"),leaf(320,249,38,12,48,"#a4ad77"),leaf(347,322,31,9,84,"#b29666")]
    put("wind-gust","Gust carrying leaves","wind weather air leaves gust autumn",a)
    a=[circ(251,267,90,"#d9ad66"),circ(245,260,79,"#e7bf78")]
    for i in range(19):
        ang=2*pi*i/19; r0=109;r1=135+(i%3)*8
        a.append(line(f"M{250+r0*cos(ang):.1f} {266+r0*sin(ang):.1f} L{250+r1*cos(ang):.1f} {266+r1*sin(ang):.1f}","#d2a66a",3))
    put("solar-disc","Sun and radial rays","weather sun solar energy daylight sky sunlight",a)
    a=[ellipse(261,298,128,30,"#6b9295"),ellipse(261,291,104,21,"#9eb7ad"),ellipse(257,288,78,13,"#bed0bd"),
        path("M237 267 Q233 250 249 222 Q258 203 259 190 Q267 217 280 237 Q294 264 274 277 Q253 286 237 267Z","#86afb0"),
        path("M246 257 Q249 240 259 232 Q254 243 252 259 Q249 266 246 257Z","#d4dccc"),line("M103 305 Q138 334 212 337 M311 337 Q375 329 411 304","#9db5ad",3.3)]
    put("drop-and-ripples","Raindrop and concentric ripples","rain water drop ripples pond rainfall impact",a)
    return out


def assets():
    for kind, entries in (("scene",scenes()), ("cutout",cutouts()+sky_cutouts())):
        for key,title,tags,svg in entries:
            yield {"id":"world-"+key,"title":title,"kind":kind,"tags":tags.split(),"svg":svg}


def feature_plates():
    """Illustrated feature backgrounds for episodes that need a vivid subject world."""
    result=[]
    def add(key,title,tags,sky,items,definitions=""):
        result.append((key,title,tags,landscape(items,sky,definitions)))
    # Oblique planetary rings pass behind the planet on the upper half and in
    # front on the lower half. A transparent aperture keeps the ring edges clean.
    ring=[]
    for r,col,w in [(318,"#ac837d",17),(299,"#dbb482",11),(278,"#e6c89d",19),(258,"#ac8177",5),(241,"#c79782",9),(226,"#d8af8b",3)]:
        ring.append(f'<ellipse cx="435" cy="771" rx="{r}" ry="{r*.29:.2f}" transform="rotate(-21 435 771)" fill="none" stroke="{col}" stroke-width="{w}"/>')
    disk=[circ(435,771,136,gradref("surface")),
          *[path(f"M276 {y} Q424 {y+36} 591 {y-9} V{y+th} Q423 {y+th+30} 277 {y+th}Z",c) for y,th,c in [(688,8,"#d5a568"),(718,17,"#be8567"),(756,10,"#ddaf7e"),(784,23,"#a8776a"),(833,9,"#d0a881")]],
          ellipse(469,789,20,7,"#b5846c",-12),line("M313 706 Q361 647 417 639","#f1cc9e",3)]
    add("ringed-planet","A ringed planet at dusk","space science planet rings orbital astronomy colourful night",["#211f43","#443957","#76526a"],[
        stars(184,156),circ(100,392,14,"#daa891"),*ring,group(disk,extra='clip-path="url(#planetdisc)"'),
        group(ring,extra='clip-path="url(#frontband)"'),circ(133,917,7,"#bcacad"),
        ridge("M-30 1222 L93 1171 194 1201 269 1160 364 1189 493 1137 626 1181 753 1147","#48394c"),
        ridge("M-15 1271 L78 1249 114 1258 186 1222 301 1252 419 1207 496 1220 617 1191 743 1217","#332e42")],
        grad("surface",["#ebc491","#d6a277","#98706c"],.3,1)+'<clipPath id="planetdisc"><circle cx="435" cy="771" r="136"/></clipPath><clipPath id="frontband"><path d="M60 916 L770 645 L784 1030 L73 1235Z"/></clipPath>')
    # Aquarium foreground borrows the branching growth habit of red gorgonians.
    rng=Random(82)
    fan=[]
    def branchfan(x,y,length,angle,thickness,depth):
        xx=x+cos(angle)*length; yy=y+sin(angle)*length
        fan.append(line(f"M{x:.1f} {y:.1f} Q{(x+xx)/2+3:.1f} {(y+yy)/2-2:.1f} {xx:.1f} {yy:.1f}",["#b45f58","#d67661","#e09570","#f0b392"][min(3,4-depth)],thickness))
        if depth:
            for bend in [rng.uniform(-.44,-.19),rng.uniform(.19,.46)]:
                branchfan(xx,yy,length*rng.uniform(.61,.80),angle+bend,max(1.4,thickness*.65),depth-1)
    for angle,size in [(-2.72,70),(-2.35,90),(-2.02,88),(-1.70,98),(-1.35,94),(-.99,93),(-.68,79),(-.39,65)]:
        branchfan(180,1155,size,angle,8.6,4)
    add("coral-fan-wall","Gorgonian fan on a reef wall","underwater coral sea fan reef marine habitat colourful tropical ocean",["#368e96","#28737a","#18485a"],[
        *[poly([(x,-8),(x+43,-8),(x-123,720),(x-245,800)],"#b5d4b2",'opacity=".09"') for x in [171,418,699]],
        *[circ((i*191)%740,177+(i*137)%889,1+i%3,"#abd0bb",extra='opacity=".44"') for i in range(76)],
        *[path(f"M{x} {y} q15 -12 38 -2 q-12 13 -36 3 l-12 7 v-17Z",c) for x,y,c in [(510,565,"#78aca2"),(568,535,"#6eaaa1"),(624,561,"#73ada3"),(543,595,"#77b1a5"),(606,608,"#67a59c")]],
        ridge("M-10 1150 Q94 1056 213 1103 Q321 1143 385 1072 T549 1090 Q611 1031 747 1006","#316860"),
        ridge("M-20 1200 Q128 1092 225 1138 T422 1180 Q545 1093 742 1128","#285a58"),
        *fan,*[path(f"M{x} {y} q-19 -51 3 -80 q7 -12 4 -29 q22 34 3 67 q-9 22 -5 42Z","#84ad85") for x,y in [(570,1176),(591,1184),(618,1166),(679,1154)]],
        ridge("M-20 1242 Q112 1189 245 1219 T449 1236 Q583 1179 739 1193","#244948")])
    meter=[]
    for j in range(3):
        x=48+j*54
        meter.append(rect(x,899,34,34,"#edca82"))
        meter.append(line(f"M{x+17} 927 l{6+j*2} -18","#7f5146",2.2))
        meter.append(path(f"M{x+4} 918 q11 -15 25 0","none","#bb8e5b",1.3))
    for i in range(8):
        x=251+i*39
        meter.extend([line(f"M{x} 901 v35","#6f7d7c",2.5),rect(x-7,911+(i*5)%15,14,6,"#d3b58d")])
    add("radio-control-room","Analogue radio control room","broadcast studio radio communications music sound recording mixing desk colourful",["#314d59","#495d68","#7d6c74"],[
        rect(-5,207,103,486,"#3d515e"),rect(115,207,603,358,"#49616a"),
        *[line(f"M{150+i*60} 209 V559","#536e73",2) for i in range(10)],
        *[line(f"M115 {255+i*62} H719","#577277",1.8) for i in range(5)],
        path("M116 430 L177 430 189 423 201 443 216 401 233 471 251 380 269 446 281 416 300 431 351 430 367 414 382 452 398 389 415 455 432 403 453 430 508 430 526 412 540 440 558 421 575 429 718 429","none","#91baa5",2.5),
        path("M0 798 L720 784 V1011 L0 1033Z","#283d4a"),path("M0 818 L720 805 V962 L0 984Z","#5b626a"),
        path("M0 850 L720 836 V858 L0 872Z","#42505a"),*meter,
        *[circle for i in range(7) for circle in [circ(53+i*93,960-i*2,6,"#313e4a"),circ(52+i*93,958-i*2,2.5,"#b8baac")]],
        path("M0 1027 L720 1004 V1024 L0 1048Z","#b58c70"),
        rect(0,1048,720,232,"#36444f"),*[line(f"M{20+i*72} 1058 l-49 215","#4e5458",2) for i in range(11)]])
    add("geometry-worktable","Solids on an indigo worktable","geometry maths polyhedra cube pyramid technical colourful education",["#353959","#505270","#776f7a"],[
        path("M0 827 Q272 789 720 837 V1280 H0Z","#595976"),
        *[line(f"M0 {900+i*68} L720 {852+i*71}","#706d86",1.4) for i in range(6)],
        *[line(f"M{120+i*144} 1279 L{319+i*32} 813","#706d86",1.4) for i in range(-3,7)],
        ellipse(159,1031,129,24,"#45475f",-7),poly([(72,903),(169,873),(241,923),(143,967)],"#cfad76"),poly([(72,903),(143,967),(142,1044),(72,991)],"#b08064"),poly([(143,967),(241,923),(242,997),(142,1044)],"#956e68"),
        ellipse(506,929,123,20,"#4f506a",-7),poly([(418,908),(523,720),(600,890)],"#ce9a87"),poly([(523,720),(600,890),(554,931)],"#a7757e"),poly([(418,908),(523,720),(554,931)],"#b68681"),
        circ(370,988,54,gradref("orb")),ellipse(369,1047,61,9,"#4b5366",-3),
        *[line(f"M{63+i*18} 1115 l8 7","#aaa18f",1.3) for i in range(9)]],
        '<radialGradient id="orb" cx=".34" cy=".27" r=".83"><stop stop-color="#b5c3aa"/><stop offset=".58" stop-color="#84a6a2"/><stop offset="1" stop-color="#607e8d"/></radialGradient>')
    add("rainbow-valley","Sunshower breaking over a valley","weather rainbow rain sunshine countryside optics rainbow sky",["#6c899d","#b8bab0","#e8cea1"],[
        *[path(f"M{-88+j*7} {823+j*5} C45 {277+j*8} 490 {151+j*7} 803 {536+j*7}","none",c,9,extra='opacity=".57"') for j,c in enumerate(["#d7938b","#d7a976","#d9c082","#a4b388","#83abb0","#9498ad"])],
        clouds(11,495,1.42,"#aeb8b6"),clouds(483,409,1.67,"#d9d1bd"),
        ridge("M-20 865 Q125 727 245 774 T482 779 Q595 690 741 737","#8a9b88"),
        ridge("M-15 929 Q148 819 269 855 Q413 907 549 790 Q628 758 741 796","#728974"),
        ridge("M-10 1030 Q135 977 226 992 Q385 1036 501 947 Q592 879 741 902","#91a178"),
        path("M460 939 Q410 966 421 983 Q436 1006 391 1037 Q344 1069 339 1110 Q358 1068 417 1040 Q473 1008 454 984 Q443 965 471 941Z","#bfbea0"),
        ridge("M-10 1209 Q151 1097 290 1147 T522 1106 Q631 1037 741 1079","#677e62"),tuftbank(-10,736,1232,66,["#6b825e","#8c9c71"],29)])
    return result


def sky_cutouts():
    result=[]
    def add(key,title,tags,items,defs=""):
        result.append((key,title,tags,paper("",512,512,items,defs)))
    def radial(name,stops,cx=".44",cy=".4"):
        return (f'<radialGradient id="{name}" cx="{cx}" cy="{cy}" r=".68">'
                +''.join(f'<stop offset="{loc}" stop-color="{colour}" stop-opacity="{alpha}"/>' for loc,colour,alpha in stops)
                +'</radialGradient>')
    def glow(name,c):
        return radial(name,[(0,c,.85),(.1,c,.55),(.28,c,.22),(.6,c,.06),(.74,c,0)],".5",".5")
    def raystar(x,y,r,fill="#f0e2b4",axis="#6a8190"):
        lc=poly([(x,y-r),(x+r*.11,y-r*.13),(x+r*.69,y),(x+r*.11,y+r*.12),(x,y+r),(x-r*.11,y+r*.13),(x-r*.69,y),(x-r*.11,y-r*.13)],fill,
                extra='opacity=".97"')
        return circ(x,y,r*.20,axis)+lc+circ(x,y,r*.12,"#fff5d7")
    rng=Random(414)
    field=[]
    for _ in range(183):
        x=rng.gauss(248,71);y=rng.gauss(267,51)+(x-248)*.24
        if 38<x<473 and 77<y<430:
            field.append(circ(x,y,rng.choices([1,1.5,2,3,4],[24,30,26,16,4])[0],rng.choice(["#9fb5c1","#cddcd7","#d4b88c","#e4d8b7","#839aa9"])))
    for x,y,r in [(120,203,15),(174,257,11),(224,237,20),(254,268,14),(268,199,10),(294,284,18),(338,245,14),(355,313,10),(399,325,8)]:
        field.extend([circ(x,y,r*1.7,gradref("glow")),raystar(x,y,r)])
    add("open-star-cluster","Open star cluster","stars star cluster starfield sky astronomy space many stars stellar magnitudes open cluster",field,glow("glow","#9abaca"))
    add("bright-star","Bright star with diffraction spikes","star stars bright stellar point light six rays diffraction sky astronomy isolated",
        [circ(256,255,144,gradref("halo")),
         group([poly([(-3,-9),(0,-149),(3,-9),(8,-4),(116,-67),(10,0),(13,5),(117,69),(5,9),(0,148),(-4,9),(-10,5),(-116,66),(-10,0),(-116,-67),(-7,-4)],"#99b6c6"),
                poly([(0,-119),(3,-6),(86,-49),(6,-1),(87,50),(3,5),(0,116),(-2,5),(-84,49),(-6,0),(-84,-50),(-3,-6)],"#f5e9bd"),
                circ(0,0,10,"#eee4bd"),circ(0,0,5,"#fffae1")],"translate(256 256)")],glow("halo","#8eafc0"))
    add("crescent-moon","Waxing crescent Moon","moon crescent lunar phase night sky astronomy moonlight waxing",[
        path("M268 81 A178 178 0 0 1 392 348 A178 178 0 0 1 166 403 Q257 424 319 350 Q386 265 353 171 Q329 104 268 81Z","#c6ba98","#8d9993",2.1),
        path("M276 86 Q380 122 401 228 Q422 338 322 399 Q246 443 173 406 Q258 424 322 368 Q401 297 375 187 Q355 113 276 86Z","#efe0af"),
        *[ellipse(x,y,rx,ry,"#c8c1a1",ang) for x,y,rx,ry,ang in [(379,267,5,7,15),(370,302,6,4,-30),(350,340,4,6,-20),(310,387,7,3,-18),(388,226,3,5,8)]]])
    discdefs=(radial("regolith",[(0,"#ddd9c1",1),(.43,"#d7d3bc",1),(.76,"#b9bcaa",1),(1,"#959f99",1)],".36",".34")
              +'<clipPath id="lunar"><circle cx="256" cy="255" r="174"/></clipPath>')
    relief=[circ(256,255,174,gradref("regolith"))]
    maria=[
        "M136 189 Q152 145 181 139 Q195 126 210 134 Q219 124 233 135 Q248 149 247 159 Q257 176 242 190 Q216 201 211 222 Q188 231 172 215 Q154 228 140 212Z",
        "M203 225 Q216 207 231 210 Q240 194 257 198 Q266 210 257 225 Q266 238 251 251 Q228 263 216 249 Q201 252 196 239Z",
        "M264 183 Q272 158 295 158 Q317 154 329 171 Q334 182 327 195 Q311 216 291 214 Q267 209 264 193Z",
        "M292 219 Q310 203 327 209 Q342 200 354 215 Q360 228 347 240 Q337 254 321 249 Q302 259 291 244 Q285 232 292 219Z",
        "M343 252 Q359 242 371 248 Q386 259 378 273 Q365 278 356 272 Q344 281 333 270Z",
        "M285 253 Q294 242 311 249 Q322 258 320 270 Q312 280 301 276 Q287 279 281 266Z",
        "M123 229 Q144 212 161 227 Q177 242 172 262 Q189 269 185 293 Q177 307 153 298 Q137 309 124 292 Q110 277 119 260Z",
        "M339 166 Q358 151 369 160 Q380 177 364 188 Q349 196 339 181Z"]
    relief += [path(d,c) for d,c in zip(maria,["#a8b0a6","#a7afa5","#a2ada4","#a8afa5","#acb3a7","#abb2a8","#b3b7aa","#aeb4a7"])]
    rng=Random(855)
    for _ in range(640):
        x,y=rng.uniform(81,431),rng.uniform(79,430)
        if (x-256)**2+(y-255)**2<171**2:
            relief.append(ellipse(x,y,rng.uniform(.5,3),rng.uniform(.5,2),rng.choice(["#bfc2af","#dcd9c5","#b6baaa","#c6c8b6"]),rng.randrange(180)))
    for x,y,r in [(205,334,12),(250,365,9),(155,290,8),(257,267,7),(195,240,6),(341,311,8),(333,121,5),(305,348,5),(189,167,6),(370,226,5),(228,358,4),(267,127,5),(133,254,5),(167,353,7)]:
        relief.extend([ellipse(x,y,r*1.23,r,"#d3d1b9",-15),ellipse(x,y+1,r,r*.66,"#a9b0a2",-15),
                       path(f"M{x-r} {y} q{r*.7:.1f} {-r:.1f} {r*1.85:.1f} {-r*.3:.1f}","none","#e1ddc5",1.5)])
    for i in range(13):
        theta=i*2*pi/13; x=205+cos(theta)*11;y=334+sin(theta)*10
        relief.append(line(f"M{x:.1f} {y:.1f} q{cos(theta+.15)*16:.1f} {sin(theta+.15)*16:.1f} {cos(theta)*(26+i%4*5):.1f} {sin(theta)*(26+i%4*5):.1f}","#dcd9c2",1.2,'opacity=".74"'))
    add("full-moon","Full Moon with lunar surface relief","moon full moon lunar night sky astronomy crater maria illustrated disk disc",
        [circ(256,255,175,"#869592"),group(relief,extra='clip-path="url(#lunar)"')],discdefs)
    add("meteor-trail","A streaking meteor","meteor shooting star trail meteoroid astronomy night sky space",[
        path("M71 80 Q170 201 352 340 Q391 364 420 394 Q373 377 335 348 Q138 187 71 80Z",gradref("trail")),
        path("M124 142 Q247 272 424 391 Q398 384 368 363 Q217 263 124 142Z","#c8b691"),
        path("M205 225 Q319 320 425 391 Q385 377 354 350Z","#ecd29c"),
        line("M179 188 Q288 297 386 359","#b9b2a0",1.7),
        circ(417,389,24,gradref("halo")),ellipse(417,388,13,5,"#efc887",36),ellipse(422,391,6,3,"#fff0bc",38)],
        grad("trail",["#9aa4ab","#bd9c86","#e2b483"],1,1)+glow("halo","#e5b780"))
    def starbody(x,y,r,base,light,dark,seed):
        rng=Random(seed); items=[circ(x,y,r,base)]
        for _ in range(95):
            angle=rng.random()*2*pi; rho=(rng.random()**.5)*r*.92
            xx=x+cos(angle)*rho;yy=y+sin(angle)*rho
            items.append(ellipse(xx,yy,rng.uniform(1,r*.065),rng.uniform(1,r*.032),rng.choice([light,dark]),rng.randint(-90,90)))
        return items
    add("red-giant-star","Red giant star","red giant star stars stellar astronomy sun space orange luminous photosphere illustration",
        [circ(255,257,182,gradref("corona")),
         *[path(f"M{255+cos(t)*105:.1f} {257+sin(t)*105:.1f} q{cos(t-.2)*32:.1f} {sin(t-.2)*32:.1f} {cos(t)*42:.1f} {sin(t)*42:.1f} q{cos(t+1.7)*11:.1f} {sin(t+1.7)*11:.1f} {-cos(t)*36:.1f} {-sin(t)*36:.1f}Z","#e7a165",extra='opacity=".47"') for t in [0.2,.5,1.1,1.6,2.1,2.3,3.1,3.7,4.3,4.7,5.7]],
         *starbody(255,257,110,gradref("red"),"#e29866","#bb725a",44)],
        glow("corona","#eb9e60")+radial("red",[(0,"#f2c184",1),(.47,"#e6a368",1),(.81,"#cf835b",1),(1,"#ad6151",1)],".40",".39"))
    add("binary-stars","An illustrative binary star pair","binary stars double star stellar pair star system astronomy sky space",[
        line("M90 331 C107 193 392 121 424 199 C451 269 240 390 116 360","#8299a1",1.9,'opacity=".77" stroke-dasharray="6 9"'),
        circ(148,304,72,gradref("warm")),circ(361,224,59,gradref("cool")),
        *starbody(148,304,32,gradref("orange"),"#e9b577","#cb8e69",23),
        *starbody(361,224,21,gradref("blue"),"#c5dee2","#8daebd",22)],
        glow("warm","#dcac79")+glow("cool","#96bacb")+radial("orange",[(0,"#f6d29b",1),(.7,"#e3ac77",1),(1,"#bb8668",1)])+
        radial("blue",[(0,"#e5e9dd",1),(.7,"#bdd4d5",1),(1,"#7e9fae",1)]))
    add("cirrus-wisps","High cirrus wisps","cloud clouds cirrus wisps high ice atmosphere weather sky wind",[
        path("M46 308 Q138 308 193 247 Q240 190 313 181 Q262 197 221 246 Q175 311 100 320Z","#adc1c4"),
        path("M74 303 Q151 297 210 235 Q261 180 349 176 Q274 187 222 241 Q159 309 74 310Z","#dce1d3"),
        path("M153 332 Q218 311 246 270 Q294 202 396 199 Q321 214 281 260 Q239 316 180 338Z","#c5d2cd"),
        path("M257 315 Q302 267 334 251 Q382 229 462 235 Q387 239 348 259 Q305 286 278 315Z","#a9bec3"),
        line("M66 297 Q151 282 203 224 T310 162","#d2dcd2",2.7),line("M218 318 Q259 294 292 250 T388 210","#c1cfce",2.4)])
    add("shelf-cloud-front","Leading edge of a shelf cloud","front cloud shelf cloud line thunderstorm atmosphere weather storm cloud front sky",[
        path("M33 290 Q52 258 91 259 Q102 231 139 232 Q158 201 199 206 Q234 177 264 196 Q289 177 319 195 Q354 176 378 200 Q420 192 436 220 Q461 220 475 247 Q379 245 307 264 T144 292 Q81 288 33 290Z","#8e9e9e"),
        path("M38 288 Q111 277 166 281 Q223 279 284 258 Q381 224 474 248 Q439 260 393 258 Q341 262 287 282 Q220 309 154 307 Q83 307 38 296Z","#738a8e"),
        path("M48 297 Q118 296 161 297 Q235 297 289 274 Q362 246 437 252 Q382 259 305 287 Q243 314 168 317 Q103 315 48 302Z","#a9b6af"),
        path("M57 306 Q132 317 184 311 Q237 311 291 292 Q255 319 192 327 Q120 333 57 309Z","#657c82"),
        *[line(f"M{x} {326+(x%7)} l-9 27","#95a6a7",1.3) for x in range(79,228,12)]])
    arco=[]
    for j,col in enumerate(["#ca8079","#d79b71","#deba7c","#94ab83","#79a3a9","#8d93aa","#a18d9e"]):
        r=194-j*7.6; arco.append(path(f"M{256-r:.1f} 348 A{r:.1f} {r:.1f} 0 0 1 {256+r:.1f} 348","none",col,8.6))
    add("rainbow-arc","Primary rainbow arc","rainbow arc weather sunshower sunlight colour spectrum optics coloured sky",arco)
    rng=Random(915); dust=[]
    for _ in range(160):
        x=rng.uniform(52,460);y=344-(x-76)*.44+rng.gauss(0,14+23*sin(x*pi/512))
        if 79<y<429:dust.append(ellipse(x,y,rng.uniform(8,26),rng.uniform(3,9),rng.choice(["#aaa3ba","#b29da8","#8d9faf","#c4aeaa"]),-26))
    add("stellar-dust-band","Star field with a band of dust","stars star field starfield galaxy dust night sky stellar space astronomy",
        [group(dust,extra='opacity=".28"'),
         *[circ(x,y,r,c) for x,y,r,c in [(rng.uniform(52,459),rng.uniform(110,417),rng.uniform(.7,1.85),rng.choice(["#889cac","#b9c7c4","#d9c19e"])) for _ in range(167)]],
         *[raystar(x,y,r) for x,y,r in [(106,324,9),(174,289,7),(301,234,12),(372,208,8)]]])
    f=[]
    for i in range(3):
        yy=i*19
        f.append(path(f"M44 {308+yy} Q135 {248+yy} 205 {266+yy} T335 {261+yy} Q409 {229+yy} 474 {261+yy} Q404 {245+yy} 349 {275+yy} Q266 {310+yy} 200 {284+yy} Q142 {263+yy} 44 {317+yy}Z",["#adc3c2","#c4d0c7","#94acb1"][i],extra=f'opacity="{.77-i*.09}"'))
    add("valley-mist","Low-lying ribbons of mist","mist fog cloud weather atmospheric haze water condensed condensation low fog valley",f)
    return result
