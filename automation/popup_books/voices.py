import json,wave,numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig
import sys
from pathlib import Path
episode, cache = map(Path, sys.argv[1:3])
voices=[PiperVoice.load(str(cache / (name+".onnx"))) for name in ("northern_english_male","alba")]
lines=json.loads(episode.read_text())["dialogue"]
sr=22050;audio=[np.zeros(int(.35*sr),dtype=float)];pos=len(audio[0]);cues=[];turns=[]
for i,phrases in enumerate(lines):
 start=pos/sr
 for line in phrases:
  with wave.open('take.wav','wb') as w:voices[i%2].synthesize_wav(line,w,syn_config=SynthesisConfig(length_scale=.97))
  with wave.open('take.wav','rb') as w:s=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)
  active=np.flatnonzero(np.abs(s)>65)
  if len(active):s=s[max(0,active[0]-700):min(len(s),active[-1]+2000)]
  cues.append([pos/sr,len(s)/sr,i%2,line]);audio.extend([s,np.zeros(int(.10*sr))]);pos+=len(s)+int(.10*sr)
 turns.append([start,pos/sr]);sil=int(.25*sr);audio.append(np.zeros(sil));pos+=sil
audio.append(np.zeros(int(.8*sr)));x=np.concatenate(audio);r=np.random.default_rng(43)
def fx(at,d,gain):
 n=int(d*sr);z=r.normal(0,1,n);z=np.convolve(z,np.ones(5)/5,'same');k=int(at*sr);x[k:k+n]+=gain*z*np.sin(np.linspace(0,np.pi,n))**2*(.8+.2*np.cos(np.arange(n)*.002))
for i in [0,4]:fx(turns[i][0]+.7,.9,1150)
for i in [1,3,5,7]:
 for j in range(10):fx(turns[i][0]+.12+j*.16,.14,390)
 fx(turns[i][0]+2.1,.32,800)
with wave.open('mix.wav','wb') as w:w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes(np.clip(x,-32768,32767).astype('<i2').tobytes())
json.dump(dict(turns=turns,cues=cues,duration=len(x)/sr),open('timing.json','w'));print(turns,len(x)/sr)
