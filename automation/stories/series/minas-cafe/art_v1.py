from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, subprocess, wave, numpy as np, tempfile, re
from functools import lru_cache
W,H,FPS=540,960,24
ink='#29252c'
@lru_cache(None)
def font(size,bold=True):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def line(d,pts,col=ink,w=3):d.line(pts,fill=col,width=w,joint='curve')
def rect(d,box,fill,outline=ink,r=0,w=2): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
def oval(d,b,fill,outline=ink,w=2):d.ellipse(b,fill=fill,outline=outline,width=w)
def poly(d,p,c,w=2):d.polygon(p,fill=c);line(d,p+[p[0]],ink,w)
def bg(which):
    im=Image.new('RGB',(W,H),'#f3e7cd' if which=='cafe' else '#dfe7e6');d=ImageDraw.Draw(im)
    if which=='cafe':
        rect(d,(0,0,540,71),'#d1a37c',None)
        for x in range(0,580,42):rect(d,(x,0,x+17,71),'#b98360',None)
        rect(d,(-24,213,192,411),'#965b48',r=4,w=4)
        rect(d,(-16,222,183,402),'#30463b',r=3)
        for y,s,z in [(237,'TODAY',18),(272,'ESPRESSO',12),(300,'FLAT WHITE',12),(333,'CARROT CAKE',16)]:
            d.text((14,y),s,font=font(z),fill='#fff1c9')
        line(d,[(12,264),(143,264)],'#cfba8e',2)
        rect(d,(362,227,566,482),'#b48057',r=5)
        rect(d,(371,235,555,471),'#bbe0dc')
        for x in [394,457,516]:poly(d,[(x,400),(x+15,377),(x+35,402),(x+35,470),(x,470)],'#e6b6a3')
        line(d,[(460,235),(460,471)],'#b48057',7)
        rect(d,(0,495,540,678),'#eacbae',None)
        for y in range(501,677,27):
            line(d,[(0,y),(540,y)],'#c4aa8c',2)
            for x in range((y%2)*29,541,60):line(d,[(x,y),(x,y+26)],'#c4aa8c',2)
        rect(d,(0,678,540,960),'#c6afa3',None)
        for y in [715,780,874]: line(d,[(0,y),(540,y)],'#ad968b',2)
        for x in range(-250,801,86):line(d,[(270+(x-270)*.48,678),(x,960)],'#ad968b',2)
    else:
        for x in [-90,168,430]:
            rect(d,(x,202,x+243,696),'#c4d3d2','#899b9c',18,3)
            rect(d,(x+7,212,x+237,685),'#e0e8df','#aebdb9',13)
        oval(d,(5,267,185,446),'#839499',w=4);oval(d,(18,280,172,433),'#172b45',w=3)
        d.pieslice((22,367,166,426),180,360,fill='#5ebbbf')
        for x,y in [(55,320),(89,297),(135,339),(83,349),(114,312)]:oval(d,(x,y,x+3,y+3),'#fff9c9',None)
        rect(d,(259,298,348,557),'#5a8682',r=12,w=3)
        rect(d,(269,321,338,544),'#89b0a1',r=10)
        line(d,[(304,331),(304,532)],'#f8e5ac',3)
        line(d,[(246,335),(275,335)],ink,6)
        rect(d,(394,380,484,395),'#dda64e',r=6)
        rect(d,(0,695,540,960),'#a6b7bb',None)
        for y in [710,778,884]:line(d,[(0,y),(540,y)],'#839a9f',3)
    return im
def counter(d):
    rect(d,(-18,596,311,839),'#b67551',r=4,w=3)
    rect(d,(-20,591,321,610),'#825039',r=5,w=3)
    for x in [-42,121]:
        rect(d,(x,625,x+147,817),'#b67a55','#885a40',6,3)
        rect(d,(x+8,634,x+140,809),'#c18b65','#d8ab86',4)
    rect(d,(49,550,109,587),'#485755',r=5)
    rect(d,(55,556,102,575),'#a5c3ae',r=1)
    rect(d,(69,587,95,591),'#3b403d')
def person(d,x,y,side,who,theme,t,speaking,gesture,amp,progress=0):
    flip=1 if side==0 else -1
    def P(u,v):return (round(x+u*flip),round(y+v))
    def B(a,b,c,e):
        p,q=P(a,b),P(c,e)
        return(min(p[0],q[0]),min(p[1],q[1]),max(p[0],q[0]),max(p[1],q[1]))
    def arm(coords):line(d,[P(*pt) for pt in coords],ink,5)
    top=['#497b70','#966482'][side] if theme=='cafe' else ['#52768e','#b47549'][side]
    skin=['#efd4b9','#fff0db'][side]
    # Long narrow legs and small shoes stay readable in the wide shot.
    for a,dx in [(-13,-4),(16,6)]:
        arm([(a,139),(a+dx,222),(a+dx+1,236)])
        oval(d,B(a+dx-7,231,a+dx+15,242),ink)
    poly(d,[P(-22,47),P(17,45),P(33,147),P(-30,147)],top,3)
    if theme=='cafe' and side==0:
        poly(d,[P(-12,61),P(11,61),P(22,145),P(-22,145)],'#e1a866')
        line(d,[P(-15,111),P(16,111)],ink,2)
    elif theme=='orbit':
        rect(d,B(2,66,16,75),'#e8b953',r=2)
    if side == 1:
        # Joint rotations in actor-local space. Both bones keep their length in every frame.
        def ease(start, end):
            v = min(1, max(0, (progress-start)/(end-start)))
            return v*v*(3-2*v)
        point = 0
        phone = 0
        if gesture == 'point-till':
            point = ease(.22,.45) * (1-ease(.81,1))
        if gesture == 'draw-phone':
            phone = ease(.08,.36)
        elif gesture in ('hold-phone','unimpressed'):
            phone = 1
        shoulder = (18,62)
        upper = math.radians(100 - 88*point - 23*phone)
        lower = math.radians(64 - 61*point - 126*phone)
        elbow = (shoulder[0]+30*math.cos(upper), shoulder[1]+30*math.sin(upper))
        hand = (elbow[0]+29*math.cos(lower), elbow[1]+29*math.sin(lower))
        arm([(-16,62),(-24,91),(-20,119)])
        arm([shoulder,elbow,hand])
        u,v = hand
        if phone > .012:
            rect(d,B(u-5,v-18,u+7,v+3),'#303640',r=2)
            oval(d,B(u+2,v-16,u+5,v-13),'#abc0cd',None)
        oval(d,B(u-3,v-3,u+3,v+3),skin)
        if point > .4:
            length = 7*point
            line(d,[P(u,v),P(u+length*math.cos(lower),v+length*math.sin(lower))],skin,3)
    else:
        poses={'puzzled':((-27,99),(40,48)), 'indicate-till':((-64,90),(-12,118))}
        left,right=poses.get(gesture,((-18,120),(19,119)))
        for shoulder,elbow,hand in [((-16,62),(-36,93),left),((18,62),(40,87),right)]:
            arm([shoulder,elbow,hand])
            oval(d,B(hand[0]-4,hand[1]-4,hand[0]+4,hand[1]+4),skin)
    # Hair silhouette with a distinct profile on each performer.
    if side==0:oval(d,B(-62,-76,-23,-41),'#473f40',w=3)
    if side==1:oval(d,B(-61,-41,-22,3),'#593c36',w=3)
    oval(d,B(-50,-66,48,43),skin,w=3)
    if side==0:
        d.pieslice(B(-52,-72,48,3),180,355,fill='#473f40',outline=ink,width=3)
        poly(d,[P(-46,-31),P(-34,-43),P(-32,-7),P(-42,0)],'#473f40')
    else:
        poly(d,[P(-49,-29),P(-47,-47),P(-31,-64),P(-4,-71),P(20,-64),P(39,-50),P(47,-35),P(16,-43),P(-13,-31),P(-34,-13),P(-39,-1)],'#654439')
    blink=(t+side*.7)%3.7<.12
    for u in [-5,24]:
        if blink:arm([(u-5,-13),(u+6,-13)])
        else:
            oval(d,B(u-7,-24,u+7,-4),'#fffdf2',w=1)
            dx,dy={'look-wall':(3,-3),'look-till':(-5,4),'indicate-till':(-4,3),'unimpressed':(1,1)}.get(gesture,(0,0))
            oval(d,B(u-2+dx,-20+dy,u+4+dx,-8+dy),ink,None)
        lift=-7 if gesture=='puzzled' and u==24 else (-4 if gesture=='look-wall' else 0)
        line(d,[P(u-8,-29+lift),P(u+7,-25 if gesture=='unimpressed' else -31)],ink,3)
    if amp>.14 and speaking:
        oval(d,B(4,8,24,11+int(13*amp)), '#663f3d',w=2)
    else:line(d,[P(4,12),P(14,13),P(24,10 if gesture!='flat' else 13)],ink,3)

def titles(d,title,sub):
    for y,txt in [(105,title),(144,sub)]:
        size=25
        while font(size).getlength(txt)>465:size-=1
        f=font(size); w=f.getlength(txt)
        rect(d,(270-w/2-10,y-4,270+w/2+10,y+32),'#fffcf3',None,5)
        d.text((270,y+12),txt,font=f,fill=ink,anchor='mm')
@lru_cache(None)
def wordwidth(size,text):return font(size).getlength(text)

def caps(d,words,idx):
    f=font(27)
    groups=[];group=[]
    for i,w in enumerate(words):
        if group and wordwidth(27,' '.join(words[group[0]:i+1]))>421:groups.append(group);group=[]
        group.append(i)
    groups.append(group)
    group=next(g for g in groups if idx in g)
    x=(W-wordwidth(27,' '.join(words[i] for i in group)))/2
    for i in group:
        width=wordwidth(27,words[i])
        if i==idx:rect(d,(x-3,747,x+width+4,781),'#7a43b0',None,5)
        d.text((x,762),words[i],font=f,anchor='lm',fill='white',stroke_width=2,stroke_fill='#342938')
        x+=width+wordwidth(27,' ')
