"""Render a directed story manifest using Pillow and FFmpeg with libflite."""
import json
import math
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 540, 960, 24
INK, PAPER, GOLD, TEAL = '#17283b', '#fff4de', '#ffbf58', '#65dbc6'
FONTS = '/usr/share/fonts/truetype/dejavu/'
def font(n, serif=False):
    return ImageFont.truetype(FONTS + ('DejaVuSerif-Bold.ttf' if serif else 'DejaVuSans-Bold.ttf'), n)
SMALL, TITLE, CAP, LABEL = font(18), font(39, True), font(30), font(15)

def person(d, x, y, color, barista=False, gesture=0, sleep=False):
    def line(points, width=8):
        d.line([(x+a,y+b) for a,b in points], fill=color, width=width, joint='curve')
    line([(0,24),(0,100),(-22,150)])
    line([(0,98),(25,146)])
    line([(0,45),(-25,70),(-38,62)])
    line([(0,43),(26,61),(43,50+gesture)])
    d.ellipse((x-26,y-28,x+26,y+25),fill=PAPER,outline=color,width=5)
    if barista:
        d.pieslice((x-28,y-39,x+28,y+8),180,360,fill='#de7949')
        d.polygon([(x-13,y+40),(x+13,y+40),(x+21,y+98),(x-19,y+98)],fill='#de7949')
    for dx in (-8,9):
        if sleep: line([(dx-3,0),(dx+2,0)],3)
        else: d.ellipse((x+dx-2,y-3,x+dx+2,y+1),fill=INK)

def set_orbit(d, shot, progress, t):
    d.rounded_rectangle((25,245,515,616),34,fill='#354a62',outline='#8aa0aa',width=7)
    d.ellipse((48,277,228,457),fill='#101e35',outline='#b2bfc5',width=9)
    for k in range(21):
        a,b=78+k*37%111,311+k*29%87
        d.ellipse((a,b,a+2,b+2),fill=PAPER)
    d.pieslice((67,374,204,450),180,360,fill='#64bdcf')
    d.rounded_rectangle((333,328,468,575),22,fill='#17283b',outline='#a2b2ba',width=4)
    d.line((323,390,352,390),fill=GOLD,width=11)
    inside=shot=='sleep'
    x,y=(398,367) if inside else (120+int(progress*140) if shot=='drift' else 251,405+9*math.sin(t))
    person(d,x,y,'#dbe6e2',gesture=-19, sleep=inside)
    d.rounded_rectangle((349,399,448,558),22,fill='#31877d',outline=TEAL,width=5)
    d.line((398,409,398,538),fill='#abd7bb',width=3)
    if shot=='clip':
        d.ellipse((304,367,358,413),outline=GOLD,width=4)
    if inside: d.text((430,303),'z Z',font=SMALL,fill=GOLD)

def set_cafe(d, shot, p, t, speaker):
    d.rounded_rectangle((21,246,519,621),20,fill='#edcc9e',outline=INK,width=5)
    for x in range(31,500,43):
        d.rectangle((x,250,x+19,282),fill='#b75a42')
    d.rounded_rectangle((150,302,390,346),9,fill='#264944')
    d.text((270,324),'THE LITERAL CAFÉ',font=SMALL,fill=PAPER,anchor='mm')
    for x,role in [(123,'customer'),(399,'barista')]:
        dy=round(3*math.sin(t*9)) if role==speaker else 0
        person(d,x,409+dy,INK,role=='barista',gesture=18*math.sin(t*5) if speaker==role else 0)
    d.rectangle((25,535,515,605),fill='#98573f',outline=INK,width=4)
    if shot in ('order','measure','press'):
        h=round(37*(1-p)) + 4 if shot=='press' else 40
        d.rectangle((243,532-h,293,532),fill=PAPER,outline=INK,width=3)
        d.arc((282,533-h,311,530),260,100,fill=INK,width=4)
        if shot=='press':
            d.rounded_rectangle((226,519-h,309,532-h),4,fill=INK)
    if shot in ('reveal','exit','tape'):
        d.rectangle((210,489,310,532),fill=PAPER,outline=INK,width=3)
        d.line([(210,490),(260,518),(310,490)],fill=INK,width=2)
        d.rectangle((291,493,304,505),fill='#bc5540')
    if shot in ('measure','tape'):
        end=202+int(139*p)
        d.rectangle((185,462,end,475),fill=GOLD,outline=INK)
        for i in range(190,end,10): d.line((i,463,i,469),fill=INK,width=2)

def lines(text, width):
    result=['']
    for word in text.split():
        trial=(result[-1]+' '+word).strip()
        if CAP.getlength(trial)>width and result[-1]: result.append(word)
        else: result[-1]=trial
    return result

def frame(ep, beat, p, t):
    role,shot,words=beat
    orbit=ep['set']=='orbit'
    bg,fg=(INK,PAPER) if orbit else (PAPER,INK)
    im=Image.new('RGB',(W,H),bg)
    d=ImageDraw.Draw(im)
    d.text((37,98),ep['series'],font=SMALL,fill=TEAL if orbit else '#86503e')
    d.text((34,138),ep['title'],font=TITLE,fill=fg)
    if orbit: set_orbit(d,shot,p,t)
    else: set_cafe(d,shot,p,t,role)
    d.text((38,650),role.upper(),font=LABEL,fill=TEAL if orbit else '#86503e')
    for i,row in enumerate(lines(words,425)): d.text((37,683+i*40),row,font=CAP,fill=fg)
    return im

def run(ep, target):
    voices={'narrator':'slt','barista':'awb','customer':'rms'}
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        audio=tmp/'sound.wav'
        timeline=[]
        with wave.open(str(audio),'wb') as out:
            out.setparams((1,2,16000,0,'NONE','not compressed'))
            for role,shot,words in ep['beats']:
                (tmp/'line.txt').write_text(words)
                subprocess.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i',
                                f'flite=textfile=line.txt:voice={voices[role]}','-ar','16000','line.wav'],cwd=tmp,check=True)
                with wave.open(str(tmp/'line.wav'),'rb') as w: data=w.readframes(w.getnframes())
                frames=math.ceil((len(data)/32000+(0.55 if shot in ('press','reveal','tape') else 0.23))*FPS)
                timeline.append(frames)
                out.writeframes(data.ljust(round(frames*16000/FPS)*2,b'\x00'))
        args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(audio),'-vf','scale=720:1280','-c:v','libx264','-threads','2','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(target)]
        proc=subprocess.Popen(args,stdin=subprocess.PIPE)
        for beat,n in zip(ep['beats'],timeline):
            for i in range(n): proc.stdin.write(frame(ep,beat,i/max(1,n-1),i/FPS).tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError('Video encoding failed')

if __name__=='__main__':
    output=Path(sys.argv[2])
    output.mkdir(parents=True,exist_ok=True)
    for episode in json.loads(Path(sys.argv[1]).read_text()):
        run(episode,output/(episode['slug']+'.mp4'))
