"""Cut the illustrated theatrical trailer. The edit uses 24 fps timecode."""
import argparse
import json
import math
import random
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from picture import DURATION, SHOTS
from performance import animate

HERE = Path(__file__).resolve().parent
W, H = SIZE = (1280, 720)
FPS = 24
PAPER = (250, 228, 187)
LIGHT = (255, 245, 222)
GOLD = (248, 187, 111)
INK = (28, 22, 34)
MAC_FONTS = Path('/System/Library/Fonts/Supplemental')
RESAMPLE = Image.Resampling
EXTENT = Image.Transform.EXTENT


def ease(x):
    x = min(1., max(0., x))
    return x*x*(3-2*x)


@lru_cache
def font(name, pixels):
    faces = {'serif': ('Baskerville.ttc', 0, 'DejaVuSerif.ttf'),
             'italic': ('Baskerville.ttc', 2, 'DejaVuSerif-Italic.ttf'),
             'condensed': ('DIN Condensed Bold.ttf', 0, 'DejaVuSansCondensed-Bold.ttf')}
    filename, index, fallback = faces[name]
    for candidate, face in [(MAC_FONTS / filename, index), (fallback, 0)]:
        try:
            return ImageFont.truetype(str(candidate), pixels, index=face)
        except OSError:
            continue
    raise RuntimeError(f'Install {filename} or {fallback}.')


def spaced(draw, where, string, face, color, tracking=3, center=False):
    widths = [face.getlength(c) for c in string]
    width = sum(widths) + tracking*(len(string)-1)
    x, y = where
    if center:
        x -= width/2
    for c, advance in zip(string, widths):
        draw.text((round(x), y), c, font=face, fill=color, anchor='lt')
        x += advance + tracking
    return width


@lru_cache(maxsize=2)
def board(kind):
    return Image.open(HERE/'boards'/f'{kind}.png').convert('RGB')


def panel(kind, number):
    sheet = board(kind)
    w, h = sheet.size
    i = int(number)
    left, top = (i % 2)*w//2, (i//2)*h//2
    return sheet.crop((left+3, top+3, left+w//2-3, top+h//2-3))


def camera(source, lens, t, native=False):
    if native:
        # One film pixel moves on screen at a time. The interior of each console
        # pixel stays intact throughout an optical move.
        source = source.resize((source.width*4, source.height*4), RESAMPLE.NEAREST)
    s = ease(t)
    x, y, zoom = [a+(b-a)*s for a,b in zip(lens[:3], lens[3:])]
    sw, sh = source.size
    width = min(sw, sh*W/H)/zoom
    height = width*H/W
    left = max(0, min(sw-width, x*sw-width/2))
    top = max(0, min(sh-height, y*sh-height/2))
    return source.transform(SIZE, EXTENT, (left, top, left+width, top+height),
                            RESAMPLE.BILINEAR if native else RESAMPLE.BICUBIC)


def card_stock():
    # A single fixed print grain adheres to the ticket throughout the cut.
    rng = np.random.default_rng(83)
    y, x = np.mgrid[0:H,0:W]
    a = np.clip(1-np.hypot((x-500)/1040,(y-290)/820), 0, 1)
    texture = rng.normal(0,1.3,(H,W)) + .7*np.cos((x+y*.14)*.95)
    rgb = np.stack([15+17*a+texture,14+11*a+texture,25+15*a+texture],axis=-1)
    return Image.fromarray(np.uint8(np.clip(rgb,0,255)))


@lru_cache(maxsize=3)
def card_base(kind):
    img = card_stock()
    d = ImageDraw.Draw(img)
    if kind=='title':
        # A die-cut claim stub, with a separate numbered counterfoil.
        rect = (103,86,1177,635)
        d.rounded_rectangle(rect, radius=8, outline=(150,107,85), width=2)
        d.rounded_rectangle((114,97,1166,624), radius=5, outline=(75,57,62))
        for y in range(99,625,18):
            d.line((1014,y,1014,y+6), fill=(139,108,92),width=2)
        for x in (104,1177):
            for y in (205,516):
                d.ellipse((x-15,y-15,x+15,y+15),fill=(22,19,30),
                          outline=(112,82,75),width=1)
        # Number 83 belongs to Ren's real, final claim ticket.
        small = Image.new('RGBA',(432,105))
        ds = ImageDraw.Draw(small)
        spaced(ds,(215,50),'Nº  0 8 3',font('condensed',58),GOLD,3,True)
        small = small.rotate(90,expand=True)
        img.paste(small,(1045,143),small)
        spaced(d,(162,133),'HERE, FOR NOW',font('condensed',27),GOLD,4)
        spaced(d,(162,547),'RETAIN YOUR TICKET',font('condensed',26),PAPER,3)
        d.line((162,516,953,516),fill=(126,92,78),width=2)
    else:
        for y in range(-6,H,24):
            d.line((93,y,93,y+8), fill=(100,75,70), width=2)
        d.line((145,164,1090,164),fill=(128,91,79))
        d.line((145,544,1090,544),fill=(128,91,79))
    return img


def special_card(shot, kind, t, length):
    im = card_base(kind).copy()
    text_layer = Image.new('RGBA',SIZE)
    d = ImageDraw.Draw(text_layer)
    if kind == 'title':
        # Two lines give the title the proportions of the actual paper ticket.
        face = font('serif',105)
        d.text((154,230),'Nothing Left',font=face,fill=LIGHT,anchor='lt')
        d.text((157,342),'to Claim',font=font('italic',116),fill=LIGHT,anchor='lt')
        if t >= 1:
            spaced(d,(W//2,656),'A GAME FOR GAME BOY COLOR',font('condensed',25),
                   (*PAPER,round(255*ease((t-1)/.6))),3,True)
    else:
        spaced(d,(146,207),shot.credit,font('condensed',34),GOLD,3)
        for i,line in enumerate(shot.line.splitlines()):
            d.text((142,290+i*86),line,font=font('serif',78),fill=LIGHT,anchor='lt')
    alpha = ease((t+.06)/(.50 if kind=='title' else .27))
    if alpha<1:
        text_layer.putalpha(text_layer.getchannel('A').point(lambda v:round(v*alpha)))
    im.paste(text_layer,(0,0),text_layer)
    if kind=='title' and length-t<1.15:
        im = Image.blend(Image.new('RGB',SIZE),im,ease((length-t-.04)/1.10))
    return im


@lru_cache(maxsize=4)
def gradient(type_):
    y,x = np.mgrid[:H,:W]
    if type_=='credit':
        value = .67*np.clip(1-y/210,0,1)**1.6
    elif type_=='paper':
        value = .94*np.clip((y-300)/250,0,1)**1.1
        value *= .99-.34*(x/W)
    else:
        value = .89*np.clip((y-280)/350,0,1)**1.7
        value *= .94-.24*(x/W)
    return Image.fromarray(np.uint8(value*255))


@lru_cache(maxsize=12)
def caption_layer(shot):
    overlay = Image.new('RGBA',SIZE)
    d = ImageDraw.Draw(overlay)
    if shot.line:
        lines=shot.line.splitlines()
        face = font('serif',58)
        while max(d.textlength(s,font=face) for s in lines)>W-160:
            face = font('serif',face.size-1)
        bottom = 645
        start = bottom - (len(lines)-1)*66 - 52
        if shot.credit:
            spaced(d,(72,start-43),shot.credit,font('condensed',28),GOLD,3)
        for i,line in enumerate(lines):
            d.text((69,start+i*66),line,font=face,fill=LIGHT,anchor='lt',
                   stroke_width=1,stroke_fill=(37,24,33))
    elif shot.credit:
        if shot.treatment=='beat':
            spaced(d,(74,601),shot.credit,font('condensed',70),LIGHT,5)
        else:
            spaced(d,(72,58),shot.credit,font('condensed',35),LIGHT,3)
    return overlay


RNG = random.Random(83012)
DROPS = [(RNG.uniform(-100,W+100),RNG.uniform(-90,H+90),RNG.uniform(.55,1.4))
         for _ in range(62)]


def atmosphere(im, shot, t, index):
    kind = shot.treatment
    if kind in ('rain','glass','stage','stairs','travel','dawn'):
        # Plate grain is stationary on the paper. These incident lights and drops
        # move independently of the photographed surface.
        overlay=Image.new('RGBA',SIZE)
        d=ImageDraw.Draw(overlay)
        if kind in ('rain','glass','travel'):
            for j,(x,y,depth) in enumerate(DROPS):
                if kind=='glass' and j%3:
                    continue
                pos = (y+(t+index)*depth*(150 if kind!='glass' else 28))%(H+50)-20
                xx = (x-pos*(.09 if kind!='glass' else .005))%(W+20)-10
                length = (5 if kind=='glass' else 8)*depth
                d.line((xx,pos,xx-length*.13,pos+length),
                       fill=(202,211,219,round(depth*(31 if kind!='travel' else 22))),
                       width=2 if depth>1.18 else 1)
        if kind in ('stage','stairs','dawn'):
            # Soft practical light catches dust high in the shaft over the crowd.
            for j,(x,y,z) in enumerate(DROPS[::3]):
                xx = (x+math.sin(t*.58+j)*9+4*t) % W
                yy = (y-t*(2.6+z)) % H
                a = max(0,1-abs(xx/W-(.60 if kind=='stage' else .37))*2.4)
                a *= (.65+.35*math.sin(t*.95+j))*27
                d.ellipse((xx,yy,xx+1.4*z,yy+1.1*z),fill=(255,216,172,int(a)))
        im.paste(overlay,(0,0),overlay)
    return im


def caption(im, shot, t):
    if not (shot.line or shot.credit):
        return im
    a=ease((t-shot.text_at+.045)/(.12 if shot.treatment=='beat' else .27))
    if a<=0:
        return im
    layer=caption_layer(shot)
    gtype='quote' if shot.line or shot.treatment=='beat' else 'credit'
    mask=gradient('paper' if shot.treatment=='paper' else gtype)
    if a<1:
        mask=mask.point(lambda x:round(a*x))
        layer=layer.copy()
        layer.putalpha(layer.getchannel('A').point(lambda x:round(a*x)))
    im.paste((14,10,23),(0,0,W,H),mask)
    im.paste(layer,(0,0),layer)
    return im


def clip_frames(i):
    end=SHOTS[i+1].start if i+1<len(SHOTS) else DURATION
    return round(end*FPS)-round(SHOTS[i].start*FPS)


class Picture:
    def __init__(self,i,ffmpeg):
        self.i=i
        self.shot=SHOTS[i]
        self.kind,self.key=self.shot.source.split('.',1)
        self.frames=clip_frames(i)
        self.stream=None
        self.footage=HERE/'footage'
        self.entries=None
        if self.kind=='film':
            path=HERE/'motion'/f'{self.key}.mp4'
            self.stream=subprocess.Popen([ffmpeg,'-v','error','-threads','1','-i',str(path),
                    '-vf',f'scale={W}:{H}:flags=neighbor','-f','rawvideo','-pix_fmt','rgb24',
                    '-threads','1','pipe:1'],stdout=subprocess.PIPE)
        elif self.kind=='n':
            self.still=Image.open(self.footage/f'n.{self.key}.png').convert('RGB')
        elif self.kind=='live':
            self.take=self.footage/self.shot.source
            meta=json.loads((self.take/'take.json').read_text())
            if meta['fps']!=FPS or meta['frames']!=self.frames:
                raise ValueError(f'Footage timing mismatch for {self.key}.')
            self.entries=meta['changes']
            self.entries=[(int(f),Image.open(self.take/name).convert('RGB')) for f,name in self.entries]
        elif self.kind!='card':
            self.still=panel(self.kind,self.key)

    def frame(self,index):
        f=index/max(1,self.frames-1)
        t=index/FPS
        if self.kind=='card':
            return special_card(self.shot,self.key,t,self.frames/FPS)
        if self.stream:
            buf=self.stream.stdout.read(W*H*3)
            if len(buf)!=W*H*3:
                raise ValueError(f'{self.key} ended early at {index}.')
            return caption(Image.frombytes('RGB',SIZE,buf),self.shot,t)
        if self.entries:
            current=next(im for start,im in reversed(self.entries) if start<=index)
        else:
            current=self.still
        is_native=self.kind in ('n','live')
        if self.shot.treatment=='rack':
            im=Image.new('RGB',SIZE,current.getpixel((0,current.height-1)))
            ledger=current.resize((1120,616),RESAMPLE.NEAREST)
            im.paste(ledger,(80,52))
        else:
            current=animate(current,self.shot.source,t+self.shot.start)
            im=camera(current,self.shot.camera,f,is_native)
        if self.shot.edge=='opening' and t<.5:
            im=Image.blend(Image.new('RGB',SIZE,(8,6,13)),im,.10+.9*ease(t/.5))
        im=atmosphere(im,self.shot,t,self.i)
        return caption(im,self.shot,t)

    def close(self):
        if self.stream:
            self.stream.stdout.close()
            self.stream.wait()


def encode(args):
    index, directory, ffmpeg, overwrite = args
    target=directory/f'{index:02}.mp4'
    if target.exists() and not overwrite:
        return
    temporary=target.with_suffix('.building.mp4')
    picture=Picture(index,ffmpeg)
    proc=subprocess.Popen([ffmpeg,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
        '-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-vf',
        'scale=1920:1080:flags=lanczos:out_color_matrix=bt709,format=yuv420p',
        '-c:v','libx264','-preset','medium','-crf','17','-threads','2',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        str(temporary)],stdin=subprocess.PIPE)
    try:
        for frame in range(picture.frames):
            proc.stdin.write(picture.frame(frame).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(f'Encoder failed on shot {index}.')
        temporary.replace(target)
        print(f'{index:02} {SHOTS[index].source}',flush=True)
    finally:
        picture.close()
        if proc.poll() is None:
            proc.kill()
            proc.wait()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ffmpeg',default=shutil.which('ffmpeg') or 'ffmpeg')
    p.add_argument('--work',required=True,type=Path)
    p.add_argument('--score',type=Path)
    p.add_argument('--output',type=Path)
    p.add_argument('--jobs',type=int,default=6)
    p.add_argument('--only',type=int,nargs='*')
    p.add_argument('--overwrite',action='store_true')
    args=p.parse_args()
    work=args.work.resolve()
    work.mkdir(exist_ok=True,parents=True)
    indices=range(len(SHOTS)) if args.only is None else args.only
    with ProcessPoolExecutor(args.jobs) as workers:
        list(workers.map(encode,[(i,work,args.ffmpeg,args.overwrite) for i in indices]))
    if args.output:
        if not args.score:
            p.error('--output requires --score')
        output=args.output.resolve()
        output.parent.mkdir(exist_ok=True,parents=True)
        # Explicit frame durations avoid cumulative millisecond offsets between shots.
        lines=[]
        for i in range(len(SHOTS)):
            lines.extend([f"file '{i:02}.mp4'", f'duration {clip_frames(i)/FPS:.9f}'])
        playlist=work/'cuts.ffconcat'
        playlist.write_text('\n'.join(lines)+'\n')
        subprocess.run([args.ffmpeg,'-v','error','-y','-f','concat','-safe','0','-i',
            str(playlist),'-i',str(args.score),'-map','0:v:0','-map','1:a:0','-c:v','copy',
            '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-c:a','aac','-b:a','224k','-ar','48000','-movflags','+faststart',
            '-metadata','title=Nothing Left to Claim — Official Story Trailer',
            '-metadata','comment=Original cartridge footage, illustrations and stereo score.',
            str(output)],check=True)


if __name__=='__main__':
    main()
