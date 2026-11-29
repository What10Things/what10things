"""Render the directed opening using existing 24 kHz mono PCM speech takes."""
import argparse
import json
import math
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import ImageDraw
import art_v1 as art

ROOT = Path(__file__).resolve().parent

def render(audio_dir, output):
    scene = json.loads((ROOT / 'opening.json').read_text())
    assets = json.loads((ROOT / scene['set']).read_text())
    cast = assets['cast']
    background = art.bg(assets['backdrop'])
    timeline = []
    for beat in scene['beats']:
        with wave.open(str(audio_dir / (beat['id'] + '.wav'))) as take:
            if (take.getframerate(), take.getnchannels(), take.getsampwidth()) != (24000, 1, 2):
                raise ValueError('Expected mono PCM16 at 24 kHz')
            samples = np.frombuffer(take.readframes(take.getnframes()), dtype='<i2')
        pause = .35 if beat['id']=='till-03' else .16
        frames = math.ceil(len(samples)/1000 + pause*24)
        timeline.append((beat,samples,frames))
    with tempfile.TemporaryDirectory() as directory:
        mix = Path(directory)/'mix.wav'
        with wave.open(str(mix),'wb') as out:
            out.setparams((1,2,24000,0,'NONE','NONE'))
            for _,samples,frames in timeline:
                out.writeframes(samples.tobytes().ljust(frames*2000,b'\0'))
        cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r','24','-i','-','-i',str(mix),'-vf','scale=720:1280','-pix_fmt','yuv420p','-c:v','libx264','-threads','2','-c:a','aac','-movflags','+faststart',str(output)]
        elapsed=0
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            for beat,samples,frames in timeline:
                words=beat['text'].split()
                boundaries=np.cumsum([len(w)**.8 for w in words])
                for f in range(frames):
                    progress=min(.9999,f*1000/len(samples))
                    active=samples[f*1000:(f+1)*1000].astype(float)/32768
                    amplitude=float(np.sqrt(np.mean(active**2)))*6 if len(active) else 0
                    image=background.copy()
                    draw=ImageDraw.Draw(image)
                    for name in assets['layers']:
                        if name=='background': continue
                        if name=='counter_and_till':
                            art.counter(draw)
                            continue
                        actor=cast[name]
                        speaking=name==beat['speaker']
                        pose=beat['poses'][name]
                        if not speaking and progress>=beat['cue']: pose=beat['reaction']
                        art.person(draw,actor['x'],actor['y'],actor['side'],actor['side'],'cafe',(elapsed+f)/24,speaking,pose,amplitude,progress)
                    art.titles(draw,scene['title'],'Could you move the till?')
                    art.caps(draw,words,int(np.searchsorted(boundaries,progress*boundaries[-1])))
                    proc.stdin.write(image.tobytes())
                elapsed+=frames
            proc.stdin.close()
            if proc.wait(): raise RuntimeError('Video encoding failed')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('audio_dir',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    render(args.audio_dir,args.output)
