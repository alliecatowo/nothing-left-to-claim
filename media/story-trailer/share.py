"""Make the small screening copy and a standalone cover for sharing the film."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw

from render import GOLD, LIGHT, SIZE, font, panel, spaced


def cover(target):
    image=panel('electrician',1).resize(SIZE,Image.Resampling.LANCZOS)
    width,height=SIZE
    x=np.linspace(0,1,width)
    shade=np.interp(x,[0,.35,.52,.68,1],[.50,.50,.25,.01,0])
    mask=Image.fromarray(np.tile(np.uint8(shade*255),(height,1)))
    image.paste((15,12,24),(0,0,width,height),mask)
    d=ImageDraw.Draw(image)
    spaced(d,(69,110),'OFFICIAL STORY TRAILER',font('condensed',34),GOLD,3)
    d.text((63,212),'Nothing Left',font=font('serif',110),fill=LIGHT,anchor='lt')
    d.text((63,326),'to Claim',font=font('italic',119),fill=LIGHT,anchor='lt')
    d.line((70,535,373,535),fill=(177,134,109),width=2)
    spaced(d,(69,558),'GAME BOY COLOR',font('condensed',28),LIGHT,3)
    image.save(target,quality=93,subsampling=0,optimize=True)


def small_copy(master,target,ffmpeg):
    # Two passes reserve enough of an attachment-size budget for the quiet stereo mix.
    with TemporaryDirectory() as work:
        base=[ffmpeg,'-v','error','-y','-i',str(master),'-map','0:v:0','-vf',
              'scale=960:540:flags=lanczos,setsar=1','-c:v','libx264','-preset','slow',
              '-threads','5','-b:v','870k','-pix_fmt','yuv420p','-colorspace','bt709',
              '-color_primaries','bt709','-color_trc','bt709','-passlogfile',str(Path(work)/'share')]
        subprocess.run([*base,'-pass','1','-an','-f','null','-'],check=True)
        subprocess.run([*base,'-pass','2','-map','0:a:0','-c:a','aac','-b:a','128k',
                        '-movflags','+faststart',str(target)],check=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('master',type=Path)
    p.add_argument('--small',type=Path)
    p.add_argument('--cover',type=Path)
    p.add_argument('--ffmpeg',default='ffmpeg')
    args=p.parse_args()
    if args.small:
        small_copy(args.master,args.small,args.ffmpeg)
    if args.cover:
        cover(args.cover)
