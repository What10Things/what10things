"""Prove the rendered lunar surface turns with the mark; reject a frozen texture."""
import math
import numpy as np
from PIL import Image
from studio import lunar, BLUE

def verify_orbit():
    for phase in np.arange(24)/24:
        frame=Image.new("RGB",(720,1280),BLUE)
        lunar(frame,float(phase))
        rgb=np.array(frame)
        angle=math.pi+2*math.pi*phase
        centre=np.array([336+149*math.cos(angle),610-149*math.sin(angle)])
        for colour,offset in [([250,130,36],[41,0]),([146,126,110],[-20,-31])]:
            y,x=np.where(np.all(rgb==colour,axis=2))
            rotation=angle-math.pi
            expected=centre+np.array([[math.cos(rotation),math.sin(rotation)],[-math.sin(rotation),math.cos(rotation)]])@offset
            if not len(x) or np.linalg.norm(np.array([x.mean(),y.mean()])-expected)>3:
                raise ValueError("Lunar surface or marker rotates incorrectly")
if __name__=="__main__":verify_orbit()
