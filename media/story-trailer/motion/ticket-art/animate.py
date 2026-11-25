"""Render a four-second split of ticket 012, with its original printed artwork.

Python 3, Pillow, NumPy and ffmpeg are required. No system fonts are needed when
using the printed-stock.png and night-counter.png included alongside this file.
"""
from pathlib import Path
import argparse,math,shutil,subprocess
import numpy as np
from PIL import Image,ImageChops,ImageDraw,ImageFilter

SRC=Path(__file__).resolve().parent
W,H=924,292; CW,CH=1280,720; SEAM=576; PAD=95; LINE=24

def ease(v):
    v=max(0,min(1,v));return v*v*(3-2*v)

def tear_pass(t):
    u=ease((t-.51)/1.22)
    # A few papery skips at the unpunched bridges, all monotonic.
    return min(1,max(0,u-.009*math.sin(u*7*math.tau)))

def affine(image,scale,angle,tx,ty,pivot,extra):
    global_a=math.radians(angle);turn=math.radians(extra)
    def rot(v,a):return np.array([v[0]*math.cos(a)-v[1]*math.sin(a),v[0]*math.sin(a)+v[1]*math.cos(a)])
    # First rotate around each piece's own pivot, then swing both on the counter.
    a=global_a+turn
    tr=np.array([CW/2,CH/2])+scale*rot(np.array(pivot)-np.array([W/2,H/2])+np.array([tx,ty])-rot(np.array(pivot)+np.array([PAD,PAD]),turn),global_a)
    co=math.cos(a)/scale;si=math.sin(a)/scale
    return image.transform((CW,CH),Image.Transform.AFFINE,(co,si,-co*tr[0]-si*tr[1],-si,co,si*tr[0]-co*tr[1]),Image.Resampling.BICUBIC)

stock=np.asarray(Image.open(SRC/'printed-stock.png').convert('RGBA'));bg=Image.open(SRC/'night-counter.png').convert('RGB')
y,x=np.mgrid[:H,:W];rng=np.random.default_rng(83012);ys=np.arange(H)
phase=(ys-10)%15;bridge=np.where(phase<8,0,np.sin(math.pi*(phase-7)/8))
fibre_walk=np.interp(ys,np.arange(0,H+4,3),rng.normal(0,2.1,len(np.arange(0,H+4,3))))
edge=SEAM+np.rint(bridge*(2.5*np.sin(ys*.24)+fibre_walk)).astype(int)
left=x<edge[:,None];edge_dist=np.abs(x-edge[:,None]+.25)

# A few minute pulp flecks fall clear of individual perforations.
specks=[(int(z),float(rng.uniform(.45,1)),float(rng.uniform(-1,1)),int(rng.integers(2,5))) for z in [29,52,85,121,158,186,205,250,274]]

def frame(index):
    t=index/24; front=tear_pass(t)*H
    release=ease((t-1.73)/.62);settle=ease((t-2.20)/1.02)
    dz=max(t-1.73,0);ring=math.exp(-3.9*dz)*math.sin(19*dz) if dz>0 else 0.
    strain=ease((t-.06)/.48)*(1-release)
    scale=1.045+.019*ease(t/3.6)
    angle=-7.2-.55*strain+.43*release
    split=np.maximum(0,(front-ys)/H)**.86
    flex=split*(1-.91*release);open_y=np.clip((front-ys+1)/5,0,1)[:,None]
    glow=(np.exp(-edge_dist/1.35)*open_y*29-np.exp(-((edge_dist-9)/9)**2)*open_y*2.5)
    updated=stock.copy();updated[:,:,:3]=np.clip(stock[:,:,:3].astype(float)+glow[:,:,None]*np.array([.85,.96,1.05]),0,255).astype('uint8')
    parts=[]
    for side in (0,1):
        mat=updated.copy();mat[:,:,3]*=(left if side==0 else ~left).astype('uint8');base=Image.fromarray(mat);expanded=Image.new('RGBA',(W+2*PAD,H+2*PAD))
        displacement=flex*(-15 if side==0 else 43)
        for iy,offset in enumerate(displacement):
            expanded.paste(base.crop((0,iy,W,iy+1)),(PAD+round(offset),PAD+iy))
        if side==0:
            tx,ty=-27*release-3.5*ring,2.6*release+ring; pivot=(320,146);tilt=-1.85*release-.45*ring
        else:
            tx,ty=65*release+9*ring,19*release-4*ring; pivot=(748,144);tilt=6.7*release+1.8*ring
        # A little lift from the first tug. Both parts still share precisely the same base transform.
        parts.append(affine(expanded,scale,angle,tx,ty,pivot,tilt))
    pa,pb=[p.getchannel('A') for p in parts];union=ImageChops.lighter(pa,pb)
    wide=ImageChops.offset(union,6,14+round(5*(1-settle))).filter(ImageFilter.GaussianBlur(13));small=ImageChops.offset(union,1,3+round(2*(1-settle))).filter(ImageFilter.GaussianBlur(2.4))
    composite=Image.composite(Image.new('RGB',(CW,CH),(8,6,11)),bg,wide.point(lambda q:round(q*.69)))
    composite=Image.composite(Image.new('RGB',(CW,CH),(10,7,11)),composite,small.point(lambda q:round(q*.57)))
    for layer in parts:composite.paste(layer,mask=layer.getchannel('A'))
    pen=ImageDraw.Draw(composite)
    for sy,weight,jitter,length in specks:
        # Detach from the edge just as the travelling tear crosses this bridge.
        hits=np.flatnonzero(POSITIONS>sy)
        if not len(hits):continue
        st=t-hits[0]/24
        if not 0<st<.40:continue
        dx=SEAM-W/2+14*st+9*jitter*st;dy=sy-H/2-14*st+84*st*st
        a=math.radians(angle);cx=CW/2+scale*(dx*math.cos(a)-dy*math.sin(a));cy=CH/2+scale*(dx*math.sin(a)+dy*math.cos(a));fade=max(0,math.sin(st/.40*math.pi))*.7*weight
        c=np.array([26,21,30])*(1-fade)+np.array([215,194,160])*fade
        pen.line((round(cx),round(cy),round(cx+length),round(cy+2*jitter)),fill=tuple(c.astype(int)),width=1)
    return composite

POSITIONS=np.array([tear_pass(i/24)*H for i in range(96)])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);p.add_argument('--ffmpeg',default=shutil.which('ffmpeg'));p.add_argument('--proof',type=Path);args=p.parse_args()
    if not args.ffmpeg:p.error('ffmpeg executable required')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    if args.proof:args.proof.mkdir(parents=True,exist_ok=True)
    cmd=[args.ffmpeg,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-s',f'{CW}x{CH}','-pix_fmt','rgb24','-r','24','-i','pipe:0','-an','-c:v','libx264rgb','-preset','fast','-crf','0','-movflags','+faststart',str(args.output)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for i in range(96):
            im=frame(i)
            if args.proof and i in [0,21,33,43,54,88,95]:im.save(args.proof/f'{i:03}.png')
            enc.stdin.write(im.tobytes())
        enc.stdin.close();assert enc.wait()==0
