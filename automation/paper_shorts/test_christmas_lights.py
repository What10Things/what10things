"""Render one Christmas-lights episode using the production voices and checks."""
import fcntl
import json
import math
import os
from pathlib import Path
import subprocess
from PIL import ImageDraw
import studio
from evidence import retain
from release import save, submit
from sound import record
from trend_batch import identities, repeated

base_draw = studio.draw
colours = ("#dd5551", "#fbf0c6", "#6086ce")

def draw(plan, i, t, audio, folder):
    frame = base_draw(plan, i, t, audio, folder)
    d = ImageDraw.Draw(frame)
    s = plan["scenes"][i]
    progress = (t-s["question_start"])/(s["end"]-s["question_start"])
    if i in (1, 2):
        # A passing carriage and the laboratory windows.
        for x in range(100, 600, 68):
            d.rectangle((x, 741, x+42, 778), fill="#463e3c")
            d.rectangle((x+5, 746, x+37, 773), fill="#f9d96d")
        if i == 2:
            x = round(-95+745*progress)
            d.rounded_rectangle((x,775,x+120,812),radius=5,fill="#566e74")
            for j in range(3):
                d.rectangle((x+8+j*35,780,x+29+j*35,792),fill="#f9de9c")
            for j in (23,95):
                d.ellipse((x+j-8,805,x+j+8,821),fill="#29292d")
    elif i in (0,3,4,5,9):
        for x in (155,340,520):
            d.rectangle((x-4,792,x+4,825),fill="#aa7a47")
            for y,half in ((744,23),(755,33),(768,44)):
                d.polygon([(x,y-16),(x-half,y+36),(x+half,y+36)],fill="#517c60")
            for k in range(6):
                y=760+k*7
                phase=k*2.4+(progress*math.tau if i==5 else 0)
                if math.cos(phase)<0 and i==5:continue
                bx=x+int((12+3*k)*math.sin(phase))
                if i==0:
                    d.rectangle((bx-2,y-6,bx+2,y+3),fill="#f7e9d0")
                    d.ellipse((bx-2,y-10,bx+2,y-6),fill="#ffb955")
                else:d.ellipse((bx-4,y-4,bx+4,y+4),fill=colours[k%3])
    else:
        wire=[(x,755+int(17*math.sin((x-80)*math.pi/170))) for x in range(80,607,4)]
        d.line(wire,fill="#e2c89c",width=3)
        for k in range(10):
            x,y=wire[5+13*k]
            d.rectangle((x-3,y,x+3,y+8),fill="#353331")
            d.ellipse((x-7,y+7,x+7,y+25),fill=colours[k%3])
    return frame

studio.draw = draw
root = Path(os.environ["STATE"])
plan=json.loads(Path("tests_on_demand/electric-christmas-tree-lights.json").read_text())
channel=os.environ["BUFFER_TIKTOK_CHANNEL_ID"]
assert channel=="6b0b52da8541f09ecbda429f"
folder=root/"jobs"/plan["slug"]
with (root/"worker.lock").open("a") as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    if (folder/"buffer.json").exists():
        print("Existing receipt", (folder/"buffer.json").read_text())
    else:
        for prior in (root/"jobs").glob("*/script.json"):
            if prior.parent!=folder and repeated(identities(plan),identities(json.loads(prior.read_text()))):
                raise RuntimeError("Equivalent topic already exists")
        folder.mkdir(parents=True,exist_ok=True)
        retain(plan)
        save(folder/"script.json",plan)
        record(plan,folder,root/"models")
        save(folder/"timed.json",plan)
        seconds=plan["scenes"][-1]["end"]
        print("Speech seconds",seconds,flush=True)
        if not 65<=seconds<=100:raise ValueError("Duration outside editorial range")
        studio.render(plan,folder)
        checks=studio.check(plan,folder)
        save(folder/"checks.json",checks)
        print("Validated scenes",len(checks),flush=True)
        print("Publication receipt",submit(folder,plan,channel),flush=True)
