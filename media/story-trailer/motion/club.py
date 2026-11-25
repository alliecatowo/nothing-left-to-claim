"""The club entrance. Animate the original board and its adjoining stairwell."""
import argparse
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
W, H = 836, 470
FPS, COUNT = 24, 102
RESAMPLE = Image.Resampling.BICUBIC
TRAP = ((574.0, 191.0), (630.5, 201.0), (624.0, 369.0), (568.5, 352.8))
ROI = (562, 184, 636, 374)
PATRON = (197, 163, 350, 438)


def ease(x):
    x = max(0., min(1., x))
    return x*x*(3-2*x)


def mapping(dst, src):
    matrix, answer = [], []
    for (x,y), (u,v) in zip(dst, src):
        matrix.extend(((x,y,1,0,0,0,-u*x,-u*y), (0,0,0,x,y,1,-v*x,-v*y)))
        answer.extend((u,v))
    return np.linalg.solve(matrix, answer).tolist()


def warp(image, quad, source, size):
    return image.transform(size, Image.Transform.PERSPECTIVE, mapping(quad,source), RESAMPLE)


def mask(size, polygon):
    # A subpixel coverage edge keeps the painted line consistent as the leaf swings.
    coverage = Image.new('L', tuple(k*4 for k in size))
    ImageDraw.Draw(coverage).polygon([(round(x*4),round(y*4)) for x,y in polygon],fill=255)
    return coverage.resize(size, Image.Resampling.LANCZOS)


class Entrance:
    def __init__(self, board):
        sheet = Image.open(board).convert('RGB')
        w, h = sheet.size
        exterior = sheet.crop((0,h//2+1,w//2,h))
        interior = sheet.crop((w//2,h//2+1,w,h))
        self.exterior = exterior.resize((W,H),Image.Resampling.LANCZOS)
        # The same stairs, lamp and desk are seen again when the next shot cuts
        # inside. This crop excludes the waiting worker and the foreground hand.
        inside = interior.resize((W,H),Image.Resampling.LANCZOS).crop((249,52,389,427))
        warm = np.array(inside,dtype=np.float32)
        warm = warm*np.array([1.15,1.02,.93])+np.array([7.,4.,1.])
        inside = Image.fromarray(warm.clip(0,255).astype(np.uint8))
        self.original = self.exterior.crop(ROI)
        self.size = self.original.size
        self.source = [(x-ROI[0],y-ROI[1]) for x,y in TRAP]
        corners = [(0,0),(inside.width-1,0),(inside.width-1,inside.height-1),(0,inside.height-1)]
        self.interior = warp(inside, self.source, corners,self.size)
        self.door_mask = mask(self.size,self.source)
        self.patron = self.exterior.crop(PATRON)
        self.standing_mesh = self.mesh()
        rng = np.random.default_rng(217)
        self.rain = [(rng.uniform(0,W+130),rng.uniform(-200,H+100),rng.uniform(170,282),
                      rng.uniform(6,16),rng.uniform(55,113),rng.uniform(0,1)) for _ in range(178)]
        self.ripples = [(random_x,random_y,rng.uniform(0,4.8),rng.uniform(.48,.92))
                        for random_x,random_y in [(134,418),(154,402),(563,409),(590,431),
                        (547,395),(511,412),(433,388),(347,429),(158,372),(110,455),(635,420)]]
        gy,gx = np.mgrid[0:H,0:W]
        self.wet = (np.array(self.exterior).mean(axis=2)/120).clip(0,1)
        # Only illuminate wet highlights on the two treads and the landing.
        self.treads = np.array(mask((W,H),[(573,349),(625,365),(641,389),(633,419),
                                          (569,430),(500,404),(476,390)]))/255
        self.sheen_x, self.sheen_y = gx,gy

    def mesh(self):
        width,height = self.patron.size
        cells=[]
        xs = list(range(0,width,12))+[width]
        ys = list(range(0,height,16))+[height]
        for y,b in zip(ys,ys[1:]):
            for x,r in zip(xs,xs[1:]):
                points=[]
                for xx,yy in ((x,y),(x,b),(r,b),(r,y)):
                    fx = math.sin(math.pi*xx/width)**2
                    fy = math.sin(math.pi*yy/height)**.8 if 0<yy<height else 0
                    shoulder = math.exp(-((yy-67)/66)**2)
                    flap = math.exp(-((xx-111)/21)**2-((yy-184)/43)**2)
                    # A shoulder takes the weight and the loose edge of the coat responds.
                    points.extend((xx,yy,fx*fy*(2.4*shoulder-2.8*flap),fx*fy*shoulder))
                cells.append(((x,y,r,b),points))
        return cells

    def doorway(self, image, phase):
        # The right leaf pivots on its right jamb, with the far edge receding
        # slightly upwards at the sill. The left leaf and door frame stay planted.
        closed = self.source
        if phase < .001:
            return
        tl,tr,br,bl = closed
        tip = [(tl[0]+36.7*phase,tl[1]+4.9*phase),tr,br,
               (bl[0]+37.1*phase,bl[1]-13.7*phase)]
        panel = warp(self.original,tip,closed,self.size)
        panel_mask = mask(self.size,tip)
        lining = self.interior.copy()
        # As the retained glass turns away from the street its reflection darkens.
        glass = np.asarray(panel,dtype=np.float32)
        glass *= np.array([1-.12*phase,1-.17*phase,1-.21*phase])
        panel = Image.fromarray(glass.astype(np.uint8))
        lining.paste(panel,(0,0),panel_mask)
        pen = ImageDraw.Draw(lining)
        if phase>.05:
            pen.line([tip[0],tip[3]], fill=(55,43,47),width=1)
        original = self.original.copy()
        original.paste(lining,(0,0),self.door_mask)
        image.paste(original,ROI[:2])

    def weather(self,image,t,phase):
        gx,gy = self.sheen_x,self.sheen_y
        # When the door moves, the practical sweeps along individual painted
        # streaks in the paving. The luminance under each streak stays legible.
        ribbon = np.exp(-((gx-(573+11*phase+(gy-351)*.25))/25.)**2)
        breath = .88+.12*np.cos((gy-351)*.55+t*3.4)
        shine = phase*ribbon*self.treads*breath*self.wet
        color = np.array(image,dtype=np.float32)+shine[:,:,None]*np.array([31,18,6])
        image=Image.fromarray(color.clip(0,255).astype(np.uint8))
        drops = Image.new('RGBA',image.size)
        pen = ImageDraw.Draw(drops)
        for x,y,speed,length,alpha,layer in self.rain:
            travel=(y+t*speed)%(H+160)-80
            px=(x-(travel-y)*.16)%(W+24)-12
            # Keep the façade sheltered. The lamps render nearer rain in warm light.
            if px>365 and travel>133 and px<752 and travel<(332+(px-400)*.20):
                continue
            if 231<px<343 and 177<travel<431 and layer<.55:
                continue
            gas=math.exp(-((px-135)/69)**2-((travel-137)/122)**2)
            c=(112+round(91*gas),109+round(42*gas),131-round(30*gas),round(alpha*(.34+.45*gas)))
            pen.line((px,travel,px-2,travel+length),fill=c)
        for x,y,start,period in self.ripples:
            time=(t+start)%(period*2.9)
            if time>=period: continue
            pct=time/period; span=1.2+5.1*pct
            opacity=round(82*math.sin(math.pi*pct)*(1-pct*.4))
            pen.arc((x-span,y-pct*1.4,x+span,y+1.1+pct),7,168,fill=(201,169,134,opacity))
        return Image.alpha_composite(image.convert('RGBA'),drops).convert('RGB')

    def frame(self,index):
        t=index/FPS
        phase=ease((t-.35)/1.95)-.095*ease((t-2.84)/1.22)
        image=self.exterior.copy()
        self.doorway(image,phase)
        figure=.30*math.sin(t*1.8)+.7*ease((t-.36)/2.10)
        mesh=[]
        for rect,pts in self.standing_mesh:
            coords=[]
            for x,y,dx,dy in zip(pts[::4],pts[1::4],pts[2::4],pts[3::4]):
                coords.extend((x-dx*figure,y+dy*figure*.57))
            mesh.append((rect,coords))
        figure_img=self.patron.transform(self.patron.size,Image.Transform.MESH,mesh,RESAMPLE)
        image.paste(figure_img,PATRON[:2])
        image=self.weather(image,t,phase)
        # Ease a little nearer the threshold without slipping the painted edges.
        u=ease(index/(COUNT-1))
        width=816-55*u; height=width*9/16
        cx=423+21*u;cy=235+7*u
        return image.transform((1280,720),Image.Transform.EXTENT,
                               (cx-width/2,cy-height/2,cx+width/2,cy+height/2),RESAMPLE)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--board',type=Path,default=HERE.parent/'boards'/'arrival.png')
    parser.add_argument('--output',type=Path,default=HERE/'club.mp4')
    parser.add_argument('--ffmpeg',default='ffmpeg')
    args=parser.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    entrance=Entrance(args.board)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as directory:
        out=Path(directory)/'club.mp4'
        cmd=[args.ffmpeg,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720',
             '-framerate','24','-i','pipe:0','-an','-vf','scale=iw:ih:out_color_matrix=bt709:out_range=tv,format=yuv444p',
             '-c:v','libx264','-preset','slow','-crf','14','-g','24','-colorspace','bt709',
             '-movflags','+faststart',str(out)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
            for index in range(COUNT):
                encoder.stdin.write(entrance.frame(index).tobytes())
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("The club shot did not finish encoding")
        out.replace(args.output)


if __name__=='__main__':
    main()
