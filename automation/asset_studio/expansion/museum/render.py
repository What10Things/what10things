"""Make a complete, credited portrait mount for each individually verified work."""
from argparse import ArgumentParser
from urllib.request import urlopen,Request
from urllib.parse import urlencode
from io import BytesIO
import hashlib,json,re,textwrap
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent

FONTS=Path('/usr/share/fonts/truetype/dejavu')
def font(size,serif=False,bold=False):
    family='DejaVuSerif' if serif else 'DejaVuSans'
    return ImageFont.truetype(str(FONTS/(family+('-Bold' if bold else '')+'.ttf')),size)
def wrap(draw,text,fn,width):
    words=text.split();lines=['']
    for word in words:
        if lines[-1] and draw.textlength(lines[-1]+' '+word,font=fn)>width:lines.append(word)
        else: lines[-1]=(lines[-1]+' '+word).strip()
    return lines
def lines_fit(draw,text,maxlines,width,start,limit,bold=False):
    for n in range(start,limit-1,-1):
        f=font(n,not bold,bold)
        lines=wrap(draw,text,f,width)
        if len(lines)<=maxlines and all(draw.textlength(x,font=f)<=width for x in lines):
            return lines,f,n
    raise ValueError(text)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fetch(row):
    urls = [row['source_image'], 'https://www.clevelandart.org/_next/image?'+urlencode({'url':row['source_image'],'w':1080,'q':75})]
    errors = []
    for url in urls:
        try:
            with urlopen(Request(url,headers={'User-Agent':'What10Things-asset-preparation/1.0'}),timeout=40) as reply:
                data = reply.read(18000001)
            if hashlib.sha256(data).hexdigest() == row['input_sha256']:
                return data
            errors.append('source digest changed')
        except OSError as exc:
            errors.append(str(exc))
    raise ValueError(row['id']+' '+', '.join(errors))

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--originals',type=Path,help='Directory of locally cached ID.jpg originals')
    a=parser.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    rows=json.loads((ROOT.parent/'inventory.json').read_text())['assets']
    for r in rows:
        if r['origin'] != 'museum-mount':
            continue
        image = (a.originals/(r['id']+'.jpg')).read_bytes() if a.originals else fetch(r)
        if hashlib.sha256(image).hexdigest()!=r['input_sha256']:
            raise ValueError('Unverified source '+r['id'])
        dst = a.out/Path(r['path']).name
        paint=Image.new('RGB',(900,1600),'#142b32');g=ImageDraw.Draw(paint)
        for y in range(1600):
            f=y/1600;g.line((0,y,900,y),fill=(round(23-8*f),round(50-15*f),round(55-12*f)))
        g.rectangle((57,113,131,119),fill='#d8a44d')
        g.text((154,97),'COLLECTION STUDY',font=font(23,bold=True),fill='#e5ba79')
        g.text((57,153),r['medium'].upper(),font=font(23),fill='#b3d0c7')
        with Image.open(BytesIO(image)) as source:
            work=source.convert('RGB')
            work.thumbnail((794,812),Image.Resampling.LANCZOS)
            # Smaller originals may occupy a narrower mount. Preserve the complete image.
            if max(work.size)<640:
                ratio=min(794/work.width,812/work.height,1.2);work=work.resize(tuple(round(x*ratio) for x in work.size),Image.Resampling.LANCZOS)
            x=(900-work.width)//2;y=635-work.height//2
            g.rectangle((x-9,y-9,x+work.width+8,y+work.height+8),fill='#dfceb0')
            paint.paste(work,(x,y))
        # The lower fifth remains available to the spoken captions.
        title,tf,ts=lines_fit(g,r['title'],3,777,39,23)
        ty=1055
        for ln in title:g.text((58,ty),ln,font=tf,fill='#fff0d5');ty+=int(ts*1.24)
        creator=r['artist'].split('  ')[0].strip()
        if len(creator)>110:
            creator=re.split(r';|\n|, (?:publisher|printer|engraver)\b',creator,maxsplit=1)[0]
            if len(creator)>110:creator=r['artist'].split(' (')[0]
        by,cf,cs=lines_fit(g,creator,3,773,23,15,True)
        for ln in by:g.text((59,ty+7),ln,font=cf,fill='#aad4c7');ty+=int(cs*1.19)
        g.text((59,ty+15),r['date']+'  ·  Cleveland Museum of Art  ·  CC0',font=font(20),fill='#d9c59e')
        assert ty+43<1315
        paint.save(dst,quality=88,method=4)

if __name__=='__main__':main()
