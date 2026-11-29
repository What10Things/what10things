"""Paper artwork, shot direction, and frame-level verification of the final encode."""
import functools, json, math, os, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image,ImageColor,ImageDraw,ImageFont
from portrait import face

W,H,FPS=720,1280,24
CREAM="#f2e6cd";INK="#20303a";ORANGE="#d25b39";BLUE="#315f70";WATER="#68afa9"
FONTS={
 "display":["NimbusSansNarrow-Bold.otf","DejaVuSansCondensed-Bold.ttf"],
 "caption":["OpenSans-Semibold.ttf","DejaVuSans.ttf"],
 "italic":["P052-Italic.otf","DejaVuSerif-Italic.ttf"],
}
@functools.lru_cache(120)
def font(size,style):
    for name in FONTS[style]:
        try:return ImageFont.truetype(name,size)
        except OSError:pass
    raise RuntimeError(f"Missing font for {style}")

@functools.lru_cache(24)
def stock(w,h,colour):
    rand=np.random.default_rng(138+w+h)
    rgb=np.asarray(ImageColor.getrgb(colour))
    texture=np.clip(rgb+rand.normal(0,2.5,(h,w,1)),0,255).astype('uint8')
    paper=Image.fromarray(texture).convert('RGBA')
    edge=Image.new('L',(w,h));g=ImageDraw.Draw(edge)
    top=[(x,int(rand.integers(1,7))) for x in range(0,w+10,8)]
    bottom=[(x,h-int(rand.integers(1,7))) for x in range(w,-10,-8)]
    g.polygon(top+bottom,fill=255);paper.putalpha(edge)
    return paper

def wrap(text,f,width):
    rows=[""]
    for w in text.split():
        proposed=(rows[-1]+" "+w).strip()
        if rows[-1] and f.getlength(proposed)>width:rows.append(w)
        else:rows[-1]=proposed
    return rows

def words(g,box,text,style,size,colour):
    x,y,w,h=box
    while size>=18:
        f=font(size,style);rows=wrap(text,f,w);step=round(size*1.2)
        if len(rows)*step<=h and all(f.getlength(row)<=w for row in rows):break
        size-=1
    else:raise ValueError("Text exceeds caption area")
    for i,row in enumerate(rows):g.text((x,y+i*step),row,font=f,fill=colour,anchor="lt")

def paper(frame,x,y,w,h,colour):
    piece=stock(w,h,colour)
    frame.paste("#867761",(x+4,y+5),piece.getchannel('A'));frame.paste(piece,(x,y),piece)

# Independent checker reads the rendered hull marker and the actual water pixels.
STAGES={"low":(0,0),"enter":(0,0),"close":(0,0),"start":(0,.14),
        "rise":(.14,.72),"finish":(.72,1),"open":(1,1),"down":(1,0)}
def lock(frame,stage,p):
    g=ImageDraw.Draw(frame);u=(1-math.cos(math.pi*p))/2
    start,end=STAGES[stage];y=round(723-139*(start+(end-start)*u))
    g.rectangle((0,584,163,809),fill=WATER);g.rectangle((164,y,514,809),fill=WATER);g.rectangle((515,723,719,809),fill=WATER)
    for x in (163,515):
        open_gate=(stage=="enter" and x==515) or (stage=="open" and x==163)
        if not open_gate:g.rectangle((x-5,560,x+5,812),fill="#875839")
    x=round(586-251*u) if stage=="enter" else round(335-237*u) if stage=="open" else (586 if stage=="low" else 335)
    # On the return leg the boat enters from upstream before descending.
    if stage=="down":x=335
    g.polygon([(x-61,y-17),(x+62,y-17),(x+45,y+4),(x-43,y+4)],fill=INK)
    g.rectangle((x-36,y-43,x+32,y-18),fill=CREAM)
    g.rectangle((x-10,y-14,x+10,y-6),fill="#fa8224")
    for xx in (x-28,x-5,x+17):g.rectangle((xx,y-38,xx+10,y-24),fill=BLUE)
    g.text((55,453),"Upper canal",font=font(26,"italic"),fill=CREAM)
    g.text((519,680),"Lower canal",font=font(24,"italic"),fill=CREAM)

def lunar(frame,p):
    a=math.pi+2*math.pi*p;cx,cy=336,610;r=149
    x=cx+r*math.cos(a);y=cy-r*math.sin(a)
    g=ImageDraw.Draw(frame);g.ellipse((cx-r,cy-r,cx+r,cy+r),outline=CREAM,width=2)
    g.ellipse((cx-40,cy-40,cx+40,cy+40),fill=WATER)
    sprite=Image.new('RGBA',(114,114));pen=ImageDraw.Draw(sprite)
    pen.ellipse((2,2,111,111),fill=CREAM,outline=INK,width=2)
    pen.ellipse((27,16,46,35),fill="#927e6e");pen.ellipse((61,66,87,90),fill="#ab9885")
    pen.ellipse((92,51,104,63),fill="#fa8224")
    sprite=sprite.rotate(math.degrees(a-math.pi),Image.Resampling.BICUBIC)
    frame.paste(sprite,(round(x-57),round(y-57)),sprite)

@functools.lru_cache(10)
def photo(path):
    with Image.open(path) as source:return source.convert("RGB")

def draw(plan,i,t,audio,folder):
    s=plan["scenes"][i];p=min(1,max(0,(t-s["question_start"])/(s["end"]-s["question_start"])))
    frame=stock(W,H,CREAM).convert("RGB");g=ImageDraw.Draw(frame)
    g.text((48,68),"What10Things",font=font(36,"italic"),fill=INK)
    g.text((603,80),f'{i+1:02} / 10',font=font(24,"display"),fill=BLUE,anchor="rt")
    g.line((49,128,621,128),fill=INK,width=2)
    heading = s["title"]
    if i == 0 and plan.get("opening_treatment") == "question-card" and t < s["answer_start"]:
        heading = s["question"]
        elapsed = max(0, t - s["question_start"])
        width = round(36 + 144 * min(1, elapsed / 0.40))
        g.rectangle((50, 314, 50 + width, 319), fill=ORANGE)
    words(g,(50,152,570,148),heading,"display",62,INK)
    paper(frame,-8,341,736,502,[BLUE,INK,"#98553a"][i%3])
    if s["kind"]=="lock":lock(frame,s["value"],p)
    elif s["kind"]=="orbit":lunar(frame,p)
    elif s["kind"]=="transit":
        # Illustrative geometry; the light aperture samples the actual visible stellar disc.
        g.ellipse((241,441,435,635),fill="#f6cc6c")
        x=round(168+340*p);g.ellipse((x-25,513,x+25,563),fill=INK)
        disc=np.array(frame.crop((238,438,438,638)))
        lit=np.sum(np.max(abs(disc.astype(int)-[246,204,108]),axis=2)<8)
        fraction=min(1,lit/29820)
        g.rectangle((91,715,590,748),fill=CREAM)
        g.rectangle((91,715,91+round(499*fraction),748),fill=WATER)
        g.text((90,763),"Received starlight   /   illustration",font=font(24,"italic"),fill=CREAM)
    elif s["kind"]=="radius":
        g.ellipse((240,499,442,701),fill=CREAM)
        g.line((341,600,442,600),fill=ORANGE,width=7)
        if p>.5:g.line((240,600,341,600),fill=ORANGE,width=7)
        g.text((90,760),"Centre to edge",font=font(29,"italic"),fill=CREAM)
    elif s["kind"]=="parallel":
        for y in [499,662]:
            g.rectangle((65,y,617,y+53),fill=CREAM)
            for x in range(87,601,42):g.line((x,y+26,x+22,y+26),fill=INK,width=3)
        g.text((82,761),"Parallel runways",font=font(32,"italic"),fill=CREAM)
    elif s.get("photo"):
        x=65+round(20*(1-p)**3);paper(frame,x,410,550,329,CREAM)
        frame.paste(photo(folder/s["photo"]["file"]),(x+15,428))
        words(g,(x+19,669,498,56),plan["subject"],"italic",34,INK)
    else:
        offset=round(36*(1-min(1,p*4))**2)
        paper(frame,61+offset,430,557,294,"#ead8ab")
        if s["kind"] in ("year","metric"):
            words(g,(89+offset,480,486,150),s["value"],"display",118,INK)
            g.line((90,665,round(90+450*min(1,p*2)),665),fill=ORANGE,width=5)
        else:
            words(g,(88+offset,467,481,215),s["value"],"italic",51,INK)
    person=int(t>=s["answer_start"]);line=s["answer"] if person else s["question"]
    begin=s["answer_start"] if person else s["question_start"]
    end=s.get("closing_question_start", s["end"]) if person else s["answer_start"]
    if "closing_question_start" in s and t >= s["closing_question_start"]:
        person, line = 0, s["closing_question"]
        begin, end = s["closing_question_start"], s["end"]
    pos=int(t*24000);sample=audio[pos:pos+700]
    level=np.sqrt(np.mean(sample**2)) if len(sample) else 0
    puppet=face(person,min(3,int(level*22)),t%3.37<.10)
    frame.paste(puppet,(20,913),puppet)
    # Paginate longer excerpts so spoken captions stay legible.
    rows=wrap(line,font(32,"caption"),437);pages=[rows[j:j+4] for j in range(0,len(rows),4)]
    page=min(len(pages)-1,int(max(0,t-begin)/(end-begin)*len(pages)))
    words(g,(185,925,441,165)," ".join(pages[page]),"caption",32,INK)
    for j in range(10):g.rectangle((50+j*55,1128,96+j*55,1132),fill=ORANGE if j<=i else "#c8beab")
    return frame

def render(plan,folder):
    with wave.open(str(folder/"speech.wav")) as w:
        audio=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('float32')/32768
    moon_stage=None
    if plan["slug"]=="lunar-field-notes":
        from moon import prepare
        moon_stage=prepare(plan,folder,len(audio)/24000)
    count=math.ceil(len(audio)/24000*FPS);tmp=folder/"render.tmp.mp4"
    cmd=["ffmpeg","-nostdin","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","720x1280","-r",str(FPS),"-i","-",
         "-i",str(folder/"speech.wav"),"-c:v","libx264","-threads","2","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",
         "-ac","2","-ar","48000","-c:a","aac","-b:a","160k","-movflags","+faststart",str(tmp)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        i=0
        for n in range(count):
            t=n/FPS
            if i<9 and t>=plan["scenes"][i]["end"]:i+=1
            frame=moon_stage(t) if moon_stage else draw(plan,i,t,audio,folder)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError("FFmpeg render failed")
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
    os.replace(tmp,folder/"episode.mp4")

def check(plan,folder):
    video=folder/"episode.mp4";report=[]
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(video)]))
    if not 60<float(probe["format"]["duration"])<=181 or not any(s["codec_name"]=="aac" and s["channels"]==2 for s in probe["streams"]):
        raise ValueError("Invalid audio or duration")
    audible=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(video),"-map","0:a:0","-ac","1","-ar","8000","-f","f32le","-"]),dtype="<f4")
    for scene in plan["scenes"]:
        boundaries = [scene["question_start"], scene["answer_start"]]
        if "closing_question_start" in scene:
            boundaries.append(scene["closing_question_start"])
        boundaries.append(scene["end"])
        for a, b in zip(boundaries, boundaries[1:]):
            signal=audible[round(a*8000):round(b*8000)]
            if not len(signal) or np.sqrt(np.mean(signal**2))<.008:raise ValueError("Silent speaker turn")
        kind=scene["kind"];positions=[];lunar_patterns=[]
        if scene["answer"] not in scene["evidence"] or not scene["source"].startswith("https://"):
            raise ValueError("Untraceable answer")
        if kind=="year" and scene["value"] not in scene["answer"]:raise ValueError("Date mismatch")
        if kind=="paper" and scene["value"]!=scene["title"] and not (plan.get("measurements") and scene["value"] in plan["measurements"].values()):raise ValueError("Incorrect fact card")
        for p in (.15,.5,.85):
            t=scene["question_start"]+(scene["end"]-scene["question_start"])*p
            raw=subprocess.check_output(["ffmpeg","-v","error","-ss",str(t),"-i",str(video),"-frames:v","1","-pix_fmt","rgb24","-f","rawvideo","-"])
            pic=np.frombuffer(raw,np.uint8).reshape(H,W,3).astype(int)
            if kind=="lock":
                y,x=np.where(np.max(abs(pic[510:790]-[250,130,36]),axis=2)<32)
                if not len(x):raise ValueError("Hull marker missing")
                wy=np.where(np.max(abs(pic[510:810,438]-[104,175,169]),axis=1)<26)[0]
                if not len(wy):raise ValueError("Waterline missing")
                if abs(wy.min()-y.mean()-10)>5:raise ValueError("Boat is not floating on the water")
                positions.append(float(wy.min()))
            elif kind=="lunar-orbit":
                from moon import check_orbit
                actual_p=(math.ceil(t*FPS)/FPS-scene["question_start"])/(scene["end"]-scene["question_start"])
                lunar_patterns.append(check_orbit(pic,actual_p))
            elif kind=="orbit":
                y,x=np.where(np.max(abs(pic[352:825]-[250,130,36]),axis=2)<32)
                if not len(x):raise ValueError("Lunar marker missing")
                angle=math.pi+2*math.pi*p
                expected=[336+108*math.cos(angle),610-108*math.sin(angle)]
                if np.linalg.norm(np.array([x.mean(),y.mean()+352])-expected)>9:raise ValueError("Lunar face detached from orbit")
            elif kind=="parallel":
                boundaries=[]
                for column in (78,300,603):
                    mask=np.max(abs(pic[400:770,column]-ImageColor.getrgb(CREAM)),axis=1)<28
                    # Sample only the uninterrupted top edge of each paper runway.
                    hits=[y for y in (99,262) if mask[y+4] and not mask[y-5]]
                    boundaries.append(hits)
                if boundaries!=[[99,262]]*3:raise ValueError("Runway edges are missing or not parallel")
            elif kind=="radius":
                right=pic[600,412];left=pic[600,270]
                orange=np.array(ImageColor.getrgb(ORANGE))
                if max(abs(right-orange))>35 or (p!=.5 and (max(abs(left-orange))<35)!=(p>.5)):
                    raise ValueError("Radius/diameter diagram has the wrong span")
            elif kind=="transit":
                lit=np.sum(np.max(abs(pic[438:638,238:438]-[246,204,108]),axis=2)<25)
                positions.append(int(lit))
            elif kind in ("year","metric","paper"):
                # Read independent evidence against the finished artwork. A frozen or
                # misassigned frame cannot pass merely because its storyboard was correct.
                if kind=="paper" and scene.get("photo"):
                    offset=65+round(20*(1-p)**3)
                    actual=pic[438:647,offset+25:offset+524].mean(axis=2)
                    expected=np.array(photo(folder/scene["photo"]["file"]))[10:219,10:509].mean(axis=2)
                    if np.corrcoef(actual.ravel(),expected.ravel())[0,1]<.82:raise ValueError("Wrong archive photograph")
                else:
                    # At the last two samples the card is stationary. Compare the
                    # visible printed ink against a fresh layout of the supported claim.
                    if p<.4:continue
                    reference=Image.new("RGB",(W,H),"white")
                    expected=scene["value"]
                    if kind in ("year","metric"):words(ImageDraw.Draw(reference),(89,480,486,150),expected,"display",118,INK)
                    else:words(ImageDraw.Draw(reference),(88,467,481,215),expected,"italic",51,INK)
                    ink=np.array(reference)[450:680,85:580,0]<75
                    actual=pic[450:680,85:580,0]<100
                    if not np.any(ink) or np.count_nonzero(ink&actual)/np.count_nonzero(ink|actual)<.76:
                        raise ValueError("Encoded fact label differs from the supported claim")
        if kind=="transit" and not (positions[1]+700<min(positions[0],positions[2])):raise ValueError("Transit fails to dim the star")
        if kind=="lunar-orbit" and min(np.corrcoef(lunar_patterns)[0,1:])<.77:
            raise ValueError("Lunar texture is rotating independently of its marker")
        if kind=="lock":
            direction={"start":-1,"rise":-1,"finish":-1,"down":1}.get(scene["value"],0)
            if direction and min(np.diff(positions)*direction)<2:raise ValueError("Wrong lock motion")
        report.append({"scene":scene["title"],"kind":kind,"source":scene["source"],"decoded_samples":3})
    return report
