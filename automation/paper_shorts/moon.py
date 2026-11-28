"""Reproduce the art direction of the approved pilot and verify its rigid marker."""
import hashlib, importlib, json, math, os, subprocess
from pathlib import Path
import numpy as np
DATA=json.loads(Path(__file__).with_name("moon.json").read_text())

def script():
    return {"slug":"lunar-field-notes","subject":"The Moon","hook":"Why do we always see the same side of the Moon?",
            "scenes":[dict(title=title,question=pair[0],answer=pair[1],source=source,evidence=pair[1],
                           kind="lunar-orbit" if i==2 else "lunar-illustration",value=title)
                      for i,(title,pair,source) in enumerate(DATA["beats"])]}

def prepare(plan,folder,duration):
    for name,(url,digest) in DATA["assets"].items():
        dest=folder/name
        if not dest.exists():
            subprocess.run(["curl","-fsSL","--retry","2","--max-time","60",url,"-o",str(dest)],check=True)
        if hashlib.sha256(dest.read_bytes()).hexdigest()!=digest:
            dest.unlink();raise ValueError("NASA image changed; verify the crop before use")
    timeline=[[s["title"],[s["question"],s["answer"]],s["question_start"],s["answer_start"]] for s in plan["scenes"]]
    (folder/"time.json").write_text(json.dumps(timeline));(folder/"duration").write_text(str(duration))
    cwd=Path.cwd()
    try:
        os.chdir(folder)
        stage=importlib.import_module("moon_stage")
    finally:os.chdir(cwd)
    return stage.render

def check_orbit(pic,p):
    phase=(1-math.cos(math.pi*max(0,min(1,(p-.06)/.88))))/2
    a=-math.pi-2*math.pi*phase
    y,x=np.where(np.max(abs(pic[355:880]-[255,132,29]),axis=2)<29)
    if not len(x) or np.linalg.norm(np.array([x.mean(),y.mean()+355])-
                                    [322+135*math.cos(a),605+135*math.sin(a)])>12:
        raise ValueError("Encoded Moon marker does not face Earth")

    from PIL import Image
    cx=round(322+185*math.cos(a));cy=round(605+185*math.sin(a))
    sprite=Image.fromarray(pic[cy-72:cy+72,cx-72:cx+72].astype("uint8")).convert("L")
    normal=np.array(sprite.rotate(math.degrees(a+math.pi),Image.Resampling.BICUBIC))
    yy,xx=np.ogrid[-72:72,-72:72]
    return normal[(xx**2+yy**2<60**2)&((xx-50)**2+yy**2>17**2)]
