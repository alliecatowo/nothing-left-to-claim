"""An original six-second cutaway for the Vesper story trailer. Run with Pillow.

python3 ferry.py --out . --ffmpeg /path/to/ffmpeg

The camera's native drawing is 320 x 180; each pixel covers a 4 x 4 square
in the 1280 x 720 ProRes 4444 master. All pigments and paths are local.
"""
from argparse import ArgumentParser
from pathlib import Path
from math import cos, sin, pi
import random, subprocess
from PIL import Image, ImageDraw

W,H,FPS,N=320,180,24,144
TAU=2*pi

def mix(a,b,t):return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
def rgb(s):return tuple(bytes.fromhex(s.lstrip('#')))
INK=rgb('161825'); HULL=rgb('263247'); ENAMEL=rgb('87918b'); AMBER=rgb('e4ac73'); LIGHT=rgb('f8d89b')

def water_y(y):return mix(rgb('3c4359'),rgb('182637'),max(0,min(1,(y-82)/90)))

def make_harbor():
    im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
    # A bank of cloud drags the city glow towards the breakwater.
    for y in range(81):
        if y<38: c=mix(rgb('201e30'),rgb('383449'),y/38)
        else:c=mix(rgb('383449'),rgb('746171'),(y-38)/42)
        d.line((0,y,W,y),fill=c)
    d.polygon([(0,6),(20,8),(38,12),(57,13),(68,16),(98,16),(129,22),(146,23),(152,25),(131,27),(99,24),(72,24),(43,20),(18,20),(0,18)],fill='#373247')
    d.polygon([(0,16),(31,18),(58,23),(112,25),(128,28),(102,28),(72,26),(49,26),(31,23),(0,21)],fill='#40394d')
    d.polygon([(176,15),(199,13),(225,15),(250,13),(276,16),(302,13),(320,13),(320,22),(286,20),(249,22),(220,19),(191,20)],fill='#3b3549')
    # The same modest moon that hangs above the club, seen through a higher tide of cloud.
    d.ellipse((251,21,261,31), fill='#cfbaa1');d.line((253,22,258,22),fill='#e2c9a8');d.line((259,24,259,27),fill='#b2a29c')
    d.polygon([(229,28),(247,27),(258,28),(270,27),(277,27),(266,30),(246,30)],fill='#777080')
    d.line((253,29,258,29),fill='#ad9f98')
    for a,b in [((158,36),(190,36)),((165,37),(179,37)),((224,44),(246,44)),((48,38),(65,38)),((234,33),(241,33))]:d.line((*a,*b),fill='#544b60')
    # The chimneys and slate roofs are small enough to recede into the river mist.
    shore=[(0,66),(18,63),(28,64),(37,61),(57,62),(71,60),(86,63),(104,63),(124,65),(150,65),(166,67),(183,67),(201,65),(223,64),(240,65),(254,61),(275,60),(296,62),(311,60),(320,62),(320,83),(0,83)]
    d.polygon(shore,fill='#655969');rng=random.Random(18);x=-4
    while x<320:
        w=rng.randrange(4,14);top=rng.randrange(62,73);d.rectangle((x,top,x+w,77),fill='#5b5364');
        if rng.random()<.6:d.line((x+1,top-2,x+w-2,top-2),fill='#5b5364')
        x+=w+rng.randrange(0,3)
    # Opposite shore: a row of sheds, a pair of old needles and just a few lit panes.
    for x,y in [(36,51),(41,48),(205,59),(279,57)]:
        d.rectangle((x,y,x+1,74),fill='#514d61');d.line((x-1,y,x+2,y),fill='#574e61')
    d.polygon([(0,72),(5,72),(7,68),(22,68),(23,71),(49,72),(51,67),(64,67),(67,70),(79,70),(81,72),(104,73),(111,69),(129,69),(134,72),(167,74),(176,71),(189,71),(192,73),(219,71),(225,69),(234,70),(241,72),(254,70),(264,71),(269,68),(284,68),(287,71),(320,70),(320,80),(0,80)],fill='#49485c')
    d.line((0,77,319,77),fill='#656070');d.line((0,80,319,80),fill='#8b7784')
    for x,y,n in [(9,72,3),(53,70,2),(68,73,2),(112,72,4),(178,73,2),(226,72,1),(269,71,3)]:
        for i in range(n):d.point((x+i*3,y),fill=['#ac9387','#877e85','#bc9c87'][i%3])
    # One jib crane, with negative space between the lattice diagonals.
    c='#404154';d.line((13,70,13,48,35,37),fill=c);d.line((11,49,36,37),fill=c);d.line((13,48,7,43,4,46),fill=c);d.line((13,51,13,71),fill=c,width=2)
    d.line((15,55,16,70),fill=c);d.line((13,47,14,41,17,44),fill=c);d.line((18,46,34,38),fill='#585064');d.line((31,40,31,53),fill='#605668');d.point((30,53),fill='#605668')
    for y in range(81,H):d.line((0,y,W,y),fill=water_y(y))
    # The low stone arm and its piles at right keep the boat visibly moving past land.
    d.polygon([(235,79),(258,77),(287,77),(320,75),(320,80),(257,80),(235,81)],fill='#484557');d.line((241,79,274,77,319,76),fill='#77616c')
    for x in (248,259,273,285,304,316):d.line((x,79,x,82+(x%2)),fill='#373b4f')
    d.line((291,75,292,64),fill='#574d57',width=2);d.rectangle((290,63,293,65),fill='#433f50');d.point((292,63),fill='#dd9473');d.line((290,66,294,66),fill='#6c5b63')
    return im


def vessel():
    im=Image.new('RGBA',(134,54));d=ImageDraw.Draw(im)
    # Mast, stay, funnel and a little open aft deck.
    d.line((55,17,54,10,49,11,50,18),fill='#232633',width=2);d.polygon([(48,11),(55,9),(56,16),(50,18)],fill='#764c50');d.line((48,11,54,9),fill='#b0806d');d.line((49,11,55,10),fill='#302b39');d.line((51,16,55,15),fill='#475260')
    d.line((82,17,81,3),fill='#2b3040');d.line((82,4,84,12,91,18),fill='#4c4a54');d.line((81,6,71,16),fill='#626071');d.line((78,8,86,7),fill='#525966');d.point((81,2),fill='#d1bf9d')
    # Lower hull; the stern is square, the bow rises and sweeps back to the waterline.
    d.polygon([(3,32),(17,32),(19,31),(90,31),(99,30),(109,29),(129,25),(127,31),(125,34),(123,37),(117,41),(109,43),(26,43),(15,41),(7,37)],fill=INK)
    d.polygon([(5,33),(20,34),(62,34),(96,33),(115,29),(128,26),(125,32),(119,36),(109,39),(20,39),(11,37)],fill=HULL)
    d.polygon([(12,37),(26,39),(101,38),(119,34),(123,32),(120,36),(111,40),(29,42),(20,40)],fill='#344252')
    d.line((5,33,26,35,76,35,103,32,128,26),fill='#8d8e85'); d.line((16,40,29,42,110,41,119,37),fill='#70565c');d.line((31,43,108,42),fill='#302e3d')
    for x in (34,41,58,65,102,108):d.line((x,37-(x>100),x+1,37-(x>100)),fill='#151e2b')
    d.line((108,35,115,33),fill='#5e6671');d.point((118,30),fill='#d6b081')
    # A cream saloon, dark pillars dividing the lit interior and one unoccupied bench.
    d.polygon([(19,31),(20,22),(25,18),(80,17),(92,18),(101,22),(108,28),(108,30),(95,32),(21,33)],fill='#393f49')
    d.polygon([(21,31),(22,23),(26,20),(78,19),(92,20),(99,23),(105,28),(105,30),(94,31),(24,32)],fill='#92948a')
    d.polygon([(24,22),(83,21),(90,22),(94,28),(23,30)],fill='#353940')
    for i in range(10):
        x=25+i*6;y=23-(i>=5)
        col=('#c99261','#e0b178','#b98d6a','#edbf82','#e7ba7f','#d3a371','#a78e75','#f1c98a','#ce9b64','#b18c70')[i]
        d.rectangle((x,y,x+3,y+4),fill=col);d.line((x,y,x+3,y),fill='#9e7965');d.line((x,y+4,x+3,y+4),fill='#856d61');
        if i in (0,4,7):d.line((x+1,y+3,x+2,y+3),fill='#86675b')
    d.line((25,30,83,29),fill='#b0a795');d.line((22,32,90,31),fill='#556774');d.line((23,18,78,17,93,18),fill='#4b5866',width=2);d.line((24,17,80,16,94,17),fill='#aa9c92');
    # Raised wheelhouse, front windows angled into the wind. A cabin light, not a search beam.
    d.polygon([(69,18),(71,12),(83,10),(91,10),(97,16),(94,19)],fill='#39454e');d.polygon([(72,16),(73,13),(88,12),(90,12),(94,16),(88,17)],fill='#ceaa7d')
    d.line((80,12,81,16),fill='#495460');d.line((87,12,89,16),fill='#495460');d.line((91,13,92,15),fill='#6b635e');d.line((69,12,83,9,91,9),fill='#a39a8d');d.line((68,13,74,12),fill='#4b5560')
    d.polygon([(86,22),(92,22),(97,27),(87,27)],fill='#5c6d73');d.line((88,23,91,23),fill='#b39d7f');d.line((96,28,99,27),fill='#b5a185')
    # A bit of rail, capstan and safety ring at the stern; each reads at ship scale.
    d.line((5,29,18,29),fill='#82878b');d.line((6,28,6,32),fill='#717c81');d.line((13,29,13,32),fill='#717c81');d.point((4,28),fill='#deb174');d.ellipse((17,25,21,29),outline='#b27160');d.point((19,25),fill='#e5c3a2');d.point((19,29),fill='#cec1a5');d.line((113,27,124,24),fill='#747f80');d.line((115,27,115,30),fill='#787d7c');d.line((122,25,122,27),fill='#7c8283');d.line((126,25,126,22),fill='#69787c');d.point((126,21),fill='#b8c9ac')
    return im

BASE=make_harbor();BOAT=vessel()
rng=random.Random(201);waves=[(rng.uniform(-20,325),rng.uniform(82,179),rng.uniform(0,TAU),rng.choice([0,0,1,-1]),rng.uniform(.2,1.05)) for _ in range(170)]

def paint(frame):
    im=BASE.copy();d=ImageDraw.Draw(im);t=frame/FPS;u=frame/(N-1)
    for x,y,phase,side,size in waves:
        depth=(y-81)/100; then=phase+t*(.63+depth*.78);shift=sin(then);dx=round(x+side*shift*(.6+2.8*depth));rag=round(y+.55*cos(then*.72));length=max(1,round((2+17*depth)*size*(.66+shift*.22))); bright=.10+.08*(1+shift)*.5
        if side==0:c=mix(water_y(rag),rgb('a697a6'),bright*.85)
        else:c=mix(water_y(rag),rgb('0c1726'),.19+bright)
        d.line((dx,rag,dx+length,rag),fill=c)
    # Moon, navigation marker and distant windows break into separate lines of water.
    for ctr,sz,color,phase in [(255,12,'#a69699',1.4),(291,5,'#b78375',.2),(116,3,'#ae8584',2)]:
        for k in range(sz):
            y=82+int(k**1.3*1.7);sw=1+k*.42;fx=round(ctr+sin(k*7.37+t*.9+phase)*(.7+.50*k));width=max(1,round(sw*(.9+.48*sin(t*1.4+k*2.1))));d.line((fx-width,y,fx+width,y),fill=mix(water_y(y),rgb(color),(.56 if k<3 else .35)*(1-k/(sz+3))))
    cx=76+int(round(21*u)); cy=65+int(1.4*sin(t*.97)>.87)
    # The shadow gets longer into the water as it nears the camera. Never mirror a whole boat intact.
    for k in range(13):
        yy=cy+42+round(k**1.37*.90); wig=round(sin(k*2+t*1.8)*(1+k*.24)); start=cx+11+k*2+wig; end=cx+120-k*2+wig
        d.line((start,yy,end,yy),fill=mix(water_y(yy),rgb('181f2d'),max(0,.62-k*.038)))
    for k in range(18):
        yy=cy+45+int(k**1.28*1.24); fall=max(0,.82-k*.041)
        for i in range(9):
            z=sin(i*9.7+k*3.14+t*.77);w=max(1,round((.9+1.1*(1+sin(k*.96+t+i*2)))*(1+k*.05)));dx=round(cx+29+i*6+z*(1+k*.38)+k*.16);strip=fall*(.49+.35*(.5+.5*sin(k*4.1+i*3.2+t*1.5)))
            if strip>.10:d.line((dx-w,yy,dx+w,yy),fill=mix(water_y(yy),rgb('#ddb881'),strip))
    for k in range(13):
        x=round(cx+7-k*3.5+sin(t*2+k*.9)*2);y=round(cy+41+k*.51+sin(t+k*.73)*.8);w=max(1,round(6-k*.28));d.line((x-w,y,x+w,y),fill=mix(water_y(y),rgb('849197'),.47-k*.028))
    # Faint exhaust streams aft. The upper edge breaks in the wind.
    for k in range(16):
        x=round(cx+50-k*2.0);y=round(cy+10-k*.52+sin(k*.40+t*.8)*1.25);w=1+k//6;c=mix(im.getpixel((x,y)),rgb('6b6172'),.30*(1-k/18)); d.line((x-w,y,x+w,y),fill=c)
    im.paste(BOAT,(cx,cy),BOAT);d=ImageDraw.Draw(im)
    # Swell kissing the bow, slight exposed foam at the point of the cutwater.
    d.line((cx+111,cy+43,cx+122,cy+39,cx+127,cy+37),fill='#79878e');d.line((cx+121,cy+40,cx+126,cy+40),fill='#566777');d.point((cx+128,cy+38),fill='#96a2a1')
    # Foreground: rain-wet end of a landing and a blunt mooring post. No labels or type.
    d.polygon([(0,157),(29,162),(42,168),(56,180),(0,180)],fill='#1d212e');d.line((0,156,29,161,42,167),fill='#4e4c5b');d.line((1,159,25,163),fill='#333747');d.line((19,165,28,167),fill='#404250')
    d.polygon([(5,157),(7,154),(6,145),(4,144),(3,142),(5,140),(11,139),(16,140),(17,142),(15,144),(14,155),(17,158),(16,159),(8,158)],fill='#151a27');d.line((5,140,11,139,15,140),fill='#5d5964');d.line((6,142,11,141),fill='#454754');d.line((13,146,13,152),fill='#343a4a');d.line((0,148,7,151),fill='#171d2a',width=2);d.point((3,149),fill='#484751')
    return im

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,default=Path('.'));p.add_argument('--ffmpeg');args=p.parse_args();args.out.mkdir(exist_ok=True,parents=True)
    for f in (0,48,96,143):paint(f).save(args.out/f'frame-{f:03d}.png')
    paint(72).resize((960,540),Image.Resampling.NEAREST).save(args.out/'ferry-preview.png')
    if args.ffmpeg:
        proc=subprocess.Popen([args.ffmpeg,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','320x180','-r',str(FPS),'-i','pipe:0','-vf','scale=1280:720:flags=neighbor','-c:v','prores_ks','-profile:v','4','-pix_fmt','yuv444p10le','-vendor','apl0',str(args.out/'ferry-night.mov')],stdin=subprocess.PIPE)
        for f in range(N):proc.stdin.write(paint(f).tobytes())
        proc.stdin.close();assert proc.wait()==0
