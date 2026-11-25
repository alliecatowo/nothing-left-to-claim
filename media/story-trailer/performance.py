"""Local performance warps for three illustrated shots, in plate coordinates.

The rack, musicians' microphones and fixtures stay fixed. The shared beat is
carried by a couple's weight shift, a fiddle stroke and the Electrician's shrug.
"""
from functools import lru_cache
from math import pi, sin
import numpy as np
from PIL import Image


# (center x/y, radii x/y, horizontal/vertical excursion, tempo, phase).
# Excursion is expressed as a fraction of the painting's width and height.
MOVES = {
    'hands.3': [
        (.515,.570,.200,.430,.011,-.002, .36,.1),
        (.485,.389,.082,.129,-.003,.004, .36,.7),
        (.586,.468,.089,.144,.003,.004, .36,1.1),
        (.625,.853,.089,.192,-.004,.002, .36,.1),
        (.766,.444,.097,.125,.003,.004,.72,1.4),
    ],
    'inside.1': [
        (.240,.370,.096,.170,.002,.006,.82,.3),
        (.287,.429,.120,.192,.010,-.013,1.29,.2),
        (.477,.358,.087,.192,.005,-.007,.55,.3),
        (.626,.386,.067,.105,.005,-.011,.55,1.3),
        (.800,.397,.099,.181,.003,-.006,.82,.4),
        (.872,.303,.040,.104,-.002,.007,.82,1.3),
        (.511,.778,.094,.199,.004,.008,.82,.2),
        (.164,.772,.105,.206,.005,.008,.82,1.5),
    ],
    'electrician.0': [
        (.666,.272,.135,.225,.005,-.006,.47,.4),
        (.502,.419,.128,.176,-.006,-.010,.47,.2),
        (.805,.480,.093,.171,.005,-.010,.47,.7),
    ],
}


@lru_cache(maxsize=3)
def mesh_basis(source, width, height):
    xs = np.unique(np.linspace(0,width,41,dtype=int))
    ys = np.unique(np.linspace(0,height,27,dtype=int))
    x,y = np.meshgrid(xs,ys)
    fields=[]
    for cx,cy,rx,ry,dx,dy,hz,phase in MOVES[source]:
        radius=((x/width-cx)/rx)**2+((y/height-cy)/ry)**2
        weight=np.maximum(0,1-radius)**2
        fields.append((weight*dx*width,weight*dy*height,hz,phase))
    return x,y,fields


def animate(plate, source, time):
    if source not in MOVES:
        return plate
    x,y,fields=mesh_basis(source,*plate.size)
    fx=x.astype(float)
    fy=y.astype(float)
    for dx,dy,hz,phase in fields:
        progress=sin(2*pi*hz*time+phase)
        fx+=dx*progress
        fy+=dy*progress
    corners=np.stack((fx,fy),axis=-1)
    quads=np.concatenate((corners[:-1,:-1],corners[1:,:-1],corners[1:,1:],
                          corners[:-1,1:]),axis=-1).reshape(-1,8).tolist()
    boxes=np.stack((x[:-1,:-1],y[:-1,:-1],x[1:,1:],y[1:,1:]),axis=-1).reshape(-1,4).tolist()
    return plate.transform(plate.size,Image.Transform.MESH,list(zip(boxes,quads)),Image.Resampling.BICUBIC)
