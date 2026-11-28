from PIL import Image, ImageDraw,ImageFilter
from functools import lru_cache
@lru_cache(None)
def face(person,opening,blink):
 a=Image.new('RGBA',(154,184));g=ImageDraw.Draw(a)
 ink='#26323a';cream='#f2e8cf';skin=('#d89771','#bc876a')[person];coat=('#ba5137','#346572')[person];hair=('#4b332e','#a9a99c')[person]
 def poly(points,c):g.polygon(points,fill=c)
 def oval(box,c):g.ellipse(box,fill=c)
 # Half-length paper puppets, cut in overlapping pieces.
 if person==0:
  oval((16,29,93,128),hair);oval((12,14,54,58),hair)
 poly([(5,181),(12,146),(43,124),(63,117),(94,117),(126,135),(145,158),(148,181)],coat)
 poly([(59,97),(90,94),(93,127),(77,144),(55,127)],skin)
 poly([(46,121),(60,117),(76,140),(65,153)],cream)
 poly([(76,140),(92,117),(103,125),(88,151)],cream)
 oval((39,29,112,117),skin);oval((34,67,51,88),skin)
 poly([(100,66),(119,83),(107,88),(96,85)],skin)
 if not person:
  poly([(35,78),(31,52),(38,31),(50,21),(71,17),(95,23),(108,36),(111,46),(87,40),(72,37),(66,48),(52,55),(45,74)],hair)
  oval((39,81,47,90),'#dda345');g.arc((29,28,73,64),195,310,fill='#865849',width=3)
 else:
  poly([(38,69),(31,50),(36,36),(29,37),(44,23),(62,16),(94,19),(111,32),(112,43),(82,37),(54,42),(48,68)],hair)
  g.line([(43,37),(60,26),(86,24)],fill=cream,width=3)
  poly([(55,119),(74,133),(69,147),(56,141)],'#c79147')
  poly([(85,124),(74,133),(79,145),(93,139)],'#c79147')
 for x,y in [(70,66),(99,65)]:
  g.line((x-7,y-9,x+6,y-10+(0 if person else 2)),fill=ink,width=3)
  if blink:g.line((x-5,y,x+5,y),fill=ink,width=2)
  else:oval((x-3,y-3,x+2,y+3),ink)
 if person:
  for x in (69,99):g.ellipse((x-11,56,x+10,76),outline=ink,width=3)
  g.line((79,65,88,64),fill=ink,width=3);g.line((40,62,57,65),fill=ink,width=3)
 if opening:
  oval((82,93,99,95+opening*3),'#653e39')
 else:g.arc((81,85,101,96),15,149,fill=ink,width=2)
 for y in (153,167):oval((76,y,79,y+3),cream)
 alpha=a.getchannel('A');back=Image.new('RGBA',a.size);back.paste(cream,(0,0,154,184),alpha.filter(ImageFilter.MaxFilter(7)));back.alpha_composite(a)
 return back
