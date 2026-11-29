"""Local two-voice synthesis. Insert punctuation rests without stretching speech."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import wave
import numpy as np
from kokoro_onnx import Kokoro
import onnxruntime as ort

RATE=24000
MODELS={
 "kokoro-v1.0.int8.onnx":"6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb",
 "voices-v1.0.bin":"bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}

def narrator(cache):
    cache.mkdir(parents=True,exist_ok=True)
    for file,digest in MODELS.items():
        dest=cache/file
        if not dest.exists():
            tmp=dest.with_suffix(".part")
            subprocess.run(["curl","-fLsS","--retry","3","--max-time","300",
                            "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"+file,"-o",str(tmp)],check=True)
            if hashlib.sha256(tmp.read_bytes()).hexdigest()!=digest:
                raise ValueError("Model checksum mismatch")
            os.replace(tmp,dest)
        if hashlib.sha256(dest.read_bytes()).hexdigest()!=digest:
            raise ValueError("Cached model failed verification")
    options=ort.SessionOptions();options.intra_op_num_threads=2;options.inter_op_num_threads=1
    session=ort.InferenceSession(str(cache/next(iter(MODELS))),sess_options=options,providers=["CPUExecutionProvider"])
    return Kokoro.from_session(session,str(cache/"voices-v1.0.bin"))

def record(plan, folder, cache):
    model=narrator(cache);chunks=[];clock=0
    for index, scene in enumerate(plan["scenes"]):
        turns = [(0, "question"), (1, "answer")]
        if index == len(plan["scenes"]) - 1 and (plan.get("trends") or plan.get("closing_question")):
            scene["closing_question"] = plan.get("closing_question") or "What would you like us to explain next?"
            turns.append((0, "closing_question"))
        for person, key in turns:
            scene[key+"_start"]=clock/RATE
            line=scene[key].replace("’","'")
            options=dict(voice=("af_heart","bm_george")[person],lang=("en-us","en-gb")[person],speed=(1.03,1.01)[person])
            def speak(text):
                audio,sr=model.create(text,**options)
                active=np.flatnonzero(abs(audio)>.004)
                if sr!=RATE or not len(active):raise ValueError("Empty voice")
                return audio[max(0,active[0]-180):active[-1]+400].copy()
            audio=speak(line)
            # Keep the original continuous take. Reference readings only locate pauses.
            phrases=re.split(r'(?<=\.)\s+(?=[A-Z“‘])',line)
            if len(phrases)>1:
                weights=np.array([len(speak(phrase)) for phrase in phrases])
                estimates=np.cumsum(weights)[:-1]/sum(weights)*len(audio)/RATE
                block=RATE//100
                bins=audio[:len(audio)//block*block].reshape(-1,block)
                quiet=np.sqrt(np.mean(bins**2,axis=1))<.009
                edges=np.diff(np.r_[False,quiet,False].astype(int))
                pauses=[(lo,hi) for lo,hi in zip(np.where(edges==1)[0],np.where(edges==-1)[0]) if hi-lo>=5]
                insertions=[];previous=0
                for phrase,guess in zip(phrases,estimates):
                    candidates=[(lo,hi) for lo,hi in pauses if lo>previous and abs((hi+lo)/200-guess)<.7]
                    if not candidates:raise ValueError("Could not confidently locate a full stop")
                    lo,hi=min(candidates,key=lambda pair:abs(sum(pair)/200-guess)-min(.3,(pair[1]-pair[0])/100))
                    previous=hi
                    gap=.44 if len(phrase.split())<=2 else .50
                    insertions.append(((hi+lo)//2*block,max(0,round(gap*RATE)-(hi-lo)*block)))
                for where,extra in reversed(insertions):
                    audio=np.concatenate((audio[:where],np.zeros(extra,dtype=audio.dtype),audio[where:]))
            quiet=np.zeros(round(RATE*((.52 if person==0 else .60) if line.endswith(".") else (.18 if person==0 else .36))),dtype=np.float32)
            chunks.extend((audio,quiet));clock+=len(audio)+len(quiet)
        scene["end"]=clock/RATE
    all_audio=np.concatenate(chunks)
    if not 60<len(all_audio)/RATE<=180:raise ValueError("Episode outside 60–180 second release range")
    samples=np.clip(all_audio*1.28,-.98,.98)
    with wave.open(str(folder/"speech.wav"),"wb") as w:
        w.setparams((1,2,RATE,0,"NONE",""));w.writeframes((samples*32767).astype("<i2").tobytes())
