import math,random,subprocess,json,functools,sys
from pathlib import Path
import numpy as np
from portrait import face
import wave
with wave.open("speech.wav") as audio:
 signal=np.frombuffer(audio.readframes(audio.getnframes()),"<i2").astype(float)/32768
def mouth(t):
 block=signal[int(t*24000):int(t*24000)+700];return min(3,int(np.sqrt(np.mean(block**2))*22)) if len(block) else 0
from PIL import Image as I,ImageDraw as D,ImageFont as F,ImageOps as O,ImageFilter,ImageChops as C,ImageColor
W,H=720,1280
iv='#f0e7cf'; black='#1c2731'; red='#c64e32'; blue='#305f6d'; gold='#eda746'; mint='#9bb9af'
rng=np.random.default_rng(564)
tl=json.loads(Path('time.json').read_text());starts=[k[2] for k in tl]+[float(Path('duration').read_text())]
def ease(v):return .5-.5*math.cos(math.pi*np.clip(v,0,1))
def coord(x):return round(x)
def torn(w,h,seed=0):
 r=random.Random(seed);return [(0,4)]+[(x,r.randrange(1,8)) for x in range(5,w,9)]+[(w-1,5),(w-1,h-6)]+[(x,h-r.randrange(1,8)) for x in range(w-3,0,-8)]+[(0,h-4)]
def grain(w,h,col,seed):
 r=np.random.default_rng(seed);base=np.array(ImageColor.getrgb(col));n=r.normal(0,3,(h,w))+np.array(I.fromarray(r.integers(100,155,(max(3,h//28),max(3,w//28)),dtype='uint8')).resize((w,h),I.Resampling.BICUBIC),dtype=float)*.12-15
 return I.fromarray((base+n[:,:,None]).clip(0,255).astype('uint8'))
@functools.lru_cache(80)
def sheet(w,h,col,seed=0):
 im=grain(w,h,col,seed).convert('RGBA');alpha=I.new('L',(w,h));D.Draw(alpha).polygon(torn(w,h,seed),fill=255);im.putalpha(alpha);return im
@functools.lru_cache(200)
def font(s,style):
 name={'B':'/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf','I':'/usr/share/fonts/opentype/urw-base35/P052-Italic.otf','M':'/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf','C':'/usr/share/fonts/truetype/open-sans/OpenSans-Semibold.ttf'}[style]
 try:return F.truetype(name,s)
 except OSError:
  if style=="M":return F.truetype("DejaVuSansMono.ttf",s)
  from studio import font as fallback
  return fallback(s,{"B":"display","C":"caption","I":"italic"}[style])
def write(pos,text,s,col=black,style='B',anchor='la'):d.text(pos,text,font=font(s,style),fill=col,anchor=anchor)
def paste(a,x,y):
 im.paste(a,(round(x),round(y)),a)
def lay(a,x,y,depth=5):
 if depth:
  im.paste('#695f50',(round(x+depth),round(y+depth)),a.getchannel('A').point(lambda v:int(v*.40)))
 paste(a,x,y)
def txtstrip(x,y,text,col=gold,angle=0):
 a=label(text,col,angle);lay(a,x,y,3)
@functools.lru_cache(100)
def label(text,col,angle):
 f=font(23,'M');w=round(f.getlength(text))+30;a=sheet(w,48,col,23).copy();D.Draw(a).text((15,11),text,font=f,fill=black if col!=blue else iv);return a.rotate(angle,I.Resampling.BICUBIC,expand=True)
def printphoto(path,dark,light):
 gray=O.autocontrast(I.open(path).convert('L'),cutoff=.8)
 gray.thumbnail((840,840));v=np.array(gray).astype(float);yy,xx=np.indices(v.shape)
 v=np.clip(v+(np.sin((xx*.88+yy*.40))*np.cos((yy*.88-xx*.40)))*18,0,255).astype('uint8')
 return O.colorize(I.fromarray(v),dark,light)
def disk(path,dark,light):
 p=printphoto(path,dark,light);a=np.array(I.open(path).convert('L'));ys,xs=np.where(a>40);sz=I.open(path).size
 box=(int(xs.min()/sz[0]*p.width),int(ys.min()/sz[1]*p.height),round((xs.max()+1)/sz[0]*p.width),round((ys.max()+1)/sz[1]*p.height))
 p=p.crop(box).resize((570,570)).convert('RGBA');back=I.new('RGBA',(592,592));g=D.Draw(back);g.ellipse((4,4,587,587),fill=iv);mask=I.new('L',p.size);D.Draw(mask).ellipse((1,1,568,568),fill=255);back.paste(p,(11,11),mask);return back
moon=disk('near.jpg','#343b40','#e7dec5');earth=disk('as17-148-22727.jpg','#12383e','#e0d4a8')
photo=printphoto('as11-44-6550.jpg','#1d323b','#f1dfb9')
ast=printphoto('astro.jpg','#26323b','#f1e2c1').resize((420,410));am=I.new('L',ast.size);D.Draw(am).polygon([(178,4),(199,0),(237,0),(248,5),(250,49),(263,57),(277,81),(281,96),(276,107),(258,113),(259,140),(267,158),(276,201),(280,224),(262,232),(251,222),(241,194),(231,166),(222,168),(214,211),(211,231),(190,233),(187,222),(192,211),(189,184),(187,163),(178,166),(166,163),(167,140),(168,116),(171,91),(177,64)],fill=255)
ast=ast.convert('RGBA');ast.putalpha(am);ast=ast.crop((158,0,287,238));astro=I.new('RGBA',(ast.width+10,ast.height+10));astmask=I.new('L',astro.size);astmask.paste(ast.getchannel('A'),(5,5));astro.paste(iv,(0,0,*astro.size),astmask.filter(ImageFilter.MaxFilter(9)));astro.paste(ast,(5,5),ast)
@functools.lru_cache(280)
def obj(name,w):
 a={'moon':moon,'earth':earth,'astro':astro}[name];return a.resize((w,round(w*a.height/a.width)),I.Resampling.LANCZOS)
def globe(x,y,r,name='moon'):
 w=round(r*2);lay(obj(name,w),x-r,y-r,6)
def circle(x,y,r,c=None,edge=None,width=2):d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=edge,width=width)
def ln(xy,c,w=2):d.line(xy,fill=c,width=w)
def star(x,y,r,c):
 d.polygon([(x,y-r),(x+2,y-2),(x+r,y),(x+2,y+2),(x,y+r),(x-2,y+2),(x-r,y),(x-2,y-2)],fill=c)
def card(x,y,w,h,col,seed=1):lay(sheet(w,h,col,seed),x,y,5)
def ridge(points,col,seed):
 r=random.Random(seed);v=[]
 for (x,y),(xx,yy) in zip(points,points[1:]):
  for i in range(0,max(1,int((xx-x)/8))):
   u=i/max(1,int((xx-x)/8));v.append((x+u*(xx-x),y+(yy-y)*u+r.uniform(-3,3)))
 d.polygon(v+[points[-1],(750,880),(-10,880)],fill=col)
back=grain(W,H,iv,842);bd=D.Draw(back)
for q in range(64,1200,34):bd.line((0,q,W,q),fill='#e2d8c2')
for q in range(26,W,34):bd.line((q,65,q,1195),fill='#e9dfc8')
titles=[('The Moon','is leaving.'),('A laser','round trip.'),('Same face.','Every orbit.'),('Sunrise on','the far side.'),('Two lunar','clocks.'),('Where the','crescent comes from.'),('Seas made','of stone.'),('Ice in','the shadows.'),('One drop.','Two worlds.'),('The Moon','can shake.')]
bgcols=[blue,black,blue,red,blue,black,red,blue,black,blue]
def render(t,transition=True):
 global im,d
 k=max(i for i in range(10) if starts[i]<=t);st=starts[k];p=(t-st)/(starts[k+1]-st);dt=t-st;im=back.copy();d=D.Draw(im)
 # stage lies under the header; foreground subjects can cross its cut edge.
 card(-14,353,750,536,bgcols[k],k+4)
 for i in range(30):
  x=(43+i*89+round(p*7))%720;y=380+((i*127)%460)
  if i%7==0:star(x,y,6,'#c0b998')
  else:circle(x,y,1,'#c0b998')
 if k==0:
  globe(75-15*p,760,147,'earth');globe(434+24*p,560,164+8*p)
  # A physical ruler unspools under the print.
  w=round(160+265*ease(p*2));card(126,770,w,70,gold)
  for n in range(12,w-6,12):ln((126+n,782,126+n,805 if n%48==0 else 796),black,2)
  if p>.3:write((153,809),'3.8 cm per year',24,black,'M')
 elif k==1:
  globe(88,777,124,'earth');globe(521,496,97)
  a=np.array((163,691));b=np.array((448,558));u=(p*2)%1;u=1-abs(2*u-1);ln([tuple(a),tuple(b)],gold,3);px,py=a+(b-a)*u;star(px,py,17,'#fff5ca')
  txtstrip(70,408,'01  SEND',iv,-3);txtstrip(343,743,'02  RETURN',gold,3)
 elif k==2:
  cx,cy=322,605;r=185;circle(cx,cy,r,None,'#bcc7ad',2);globe(cx,cy,63,'earth')
  phase=ease((p-.06)/.88)
  a=-math.pi-2*math.pi*phase
  x=cx+r*math.cos(a);y=cy+r*math.sin(a)
  # Rigid sprite: the actual surface, locator ring and dot share one transform.
  sprite=obj('moon',144).copy()
  pen=D.Draw(sprite);pen.ellipse((113,63,131,81),fill='#ff841d',outline=black,width=2)
  oriented=sprite.rotate(-math.degrees(a+math.pi),I.Resampling.BICUBIC)
  lay(oriented,x-72,y-72,6)
  write((50,320),'1 TURN = 1 ORBIT',20,blue,'M')
 elif k==3:
  # Far-side sunrise, viewed from the ground; layered ridges occlude the sun.
  y=700-196*ease(p*1.3);x=430+24*p
  for i in range(14):
   a=i*math.pi/7;ln((x+84*math.cos(a),y+84*math.sin(a),x+124*math.cos(a),y+124*math.sin(a)),gold,4)
  circle(x,y,69,gold);ridge([(-10,719),(154,634),(317,668),(442,604),(568,648),(735,586)],'#b39d88',7);ridge([(-10,770),(160,738),(302,754),(509,663),(732,743)],'#635b56',8);ridge([(-10,817),(186,793),(341,818),(533,747),(735,804)],black,9);txtstrip(67,415,'FAR-SIDE HORIZON',iv,-3)
 elif k==4:
  for j,(v,l,col) in enumerate([(27.3,'ONE ORBIT',mint),(29.5,'FULL TO FULL',gold)]):
   x=49+j*295;y=458+j*48;card(x,y,280,254,iv,8+j);card(x,y,280,61,col);write((x+17,y+18),l,24,black,'M');write((x+18,y+77),str(v),79);write((x+21,y+167),'Earth days',32,blue,'I')
   for n in range(0,min(round(v),round(32*ease(p*2))),1):d.rectangle((x+20+n*8,y+218,x+25+n*8,y+230),fill=red)
  txtstrip(91,801,'ORBIT  /  PHASE CYCLE',gold,-2)
 elif k==5:
  r=157;cx,cy=340,609;globe(cx,cy,r);n=2*r;yy,xx=np.mgrid[-1:1:n*1j,-1:1:n*1j];z=np.sqrt(np.maximum(0,1-xx*xx-yy*yy));ang=2.55-.35*p
  m=I.fromarray(np.where(xx*xx+yy*yy<.94,np.clip(-(xx*math.sin(ang)+z*math.cos(ang))*22,0,1)*234,0).astype('uint8'));im.paste(black,(cx-r,cy-r,cx+r,cy+r),m);txtstrip(87,772,'SUNLIT EDGE',gold,-3);ln((286,777,478,673),gold,2)
  if t>=tl[k][3]:
   card(40,436,575,332,iv);write((62,461),'Lunar eclipse',40,black,'I')
   circle(79,611,31,gold);ln((117,611,539,611),'#bd9c6a',2)
   d.polygon([(258,572),(556,605),(556,618),(258,651)],fill='#747477');globe(246,612,48,'earth')
   yy=round(535+70*ease((t-tl[k][3])/max(.01,starts[k+1]-tl[k][3])));globe(467,yy,27)
   write((208,690),'EARTH',20,black,'M');write((396,690),'SHADOW',20,black,'M')
   card(47,768,480,84,black);txtstrip(67,779,'EARTH CASTS A SHADOW',gold,-1)
 elif k==6:
  globe(375+25*p,630,223+13*p);circle(391+25*p,588,48,None,gold,5);ln((350+25*p,607,177,720,88,720),gold,4);txtstrip(53,724,'LAVA PLAIN',iv,-2)
 elif k==7:
  circle(100,444,60,gold)
  for i in range(4):ln((86+i*42,485,181+i*41,552),gold,2)
  ridge([(-10,650),(170,565),(222,535),(310,708),(392,745),(452,735),(568,558),(735,645)],'#b4a388',3)
  ridge([(-10,701),(160,601),(219,560),(300,713),(388,750),(456,741),(575,574),(735,683)],'#645f58',4)
  for i in range(9):star(351+i*11,739+int(9*math.sin(i/3)),5+int(2*math.sin(p*7+i)),mint)
  txtstrip(58,788,'WATER ICE',iv,-2);ln((219,808,377,747),mint,3)
 elif k==8:
  for j,(l,col) in enumerate([('EARTH',mint),('MOON',gold)]):
   x=66+j*298;card(x,432,248,372,iv,j+3);txtstrip(x+26,453,l,col,-2);u=min(1,p*1.4);y=535+215*min(1,6*u*u/(6 if j else 1))
   for n in range(535,int(y)-10,14):circle(x+123,n,2,'#8b8d80')
   circle(x+123,y,20,red,black);ln((x+26,774,x+225,774),black,4)
 elif k==9:
  # Archive print, detached astronaut and a strip of seismograph paper.
  card(48,404,589,384,iv)
  a=photo.resize((565,round(565*photo.height/photo.width)));off=round(12*p);im.paste(a.crop((0,91+off,565,444+off)),(60,416))
  aw=142+round(9*ease(p*2));lay(obj('astro',aw),394-15*p,488,8)
  card(39,756,605,98,'#e9cca1');pts=[(58+j,805+int(26*math.sin(j*.26+t*5)*math.sin(j*.07)*math.exp(-((j-(150+p*200))/100)**2))) for j in range(559)];ln(pts,red,3);txtstrip(64,434,'APOLLO COLLAGE',gold,-3)
 # Stable type hierarchy and short closed captions outside the illustration.
 write((48,71),'What10Things',35,black,'I');write((610,78),f'LUNAR FIELD NOTES   {k+1:02}/10',17,blue,'M','ra');ln((49,121,620,121),black,2)
 main,sub=titles[k];write((48,145),main,77,black,'B')
 sz=82
 while font(sz,'I').getlength(sub)>563:sz-=1
 write((48,218),sub,sz,red,'I')
 who=int(t>=tl[k][3])
 portrait=face(who,mouth(t),t%3.37<.10)
 lay(portrait,20,906,4)
 pcap=tl[k][1][who]
 for fs in range(32,23,-1):
  rows=['']
  for word in pcap.split():
   phrase=(rows[-1]+' '+word).strip()
   if rows[-1] and font(fs,'C').getlength(phrase)>443:rows.append(word)
   else:rows[-1]=phrase
  if len(rows)<=4:break
 top=979-(len(rows)-1)*(fs+7)/2
 for j,row in enumerate(rows):write((184,top+j*(fs+7)),row,fs,black,'C')
 for i in range(10):d.rectangle((52+i*55,1100,97+i*55,1105),fill=red if i<=k else '#c9c0ad')
 if k==9:write((51,1122),'Imagery: NASA / JPL / USGS',17,blue,'M')
 # Torn page crossing the stage on the cut.
 if transition and k and dt<.32:
  fresh=im;old=render(st-1/24,False);im=fresh;d=D.Draw(im)
  lead=round(-22+770*ease(dt/.32));v=[(lead+int(8*math.sin(i*.9)),i*12) for i in range(110)]
  mask=I.new('L',(W,H));D.Draw(mask).polygon(v+[(W+10,H+10),(W+10,-10)],fill=255);im.paste(old,(0,0),mask)
  ln(v,gold,8)
 return im
