"""Generate the printable stock and the counter surface. Optional if using the supplied PNGs."""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=Path(__file__).resolve().parent
W,H=924,292
SEAM=576
rng=np.random.default_rng(12)

def noise(w,h,cell,amp):
    grid=rng.normal(128,amp,(max(2,h//cell+1),max(2,w//cell+1)))
    return np.asarray(Image.fromarray(grid.clip(0,255).astype('uint8')).resize((w,h),Image.Resampling.BICUBIC),float)-128

def font(name,size,index=0):
    bases=[Path('/System/Library/Fonts/Supplemental'),Path('/System/Library/Fonts'),Path('/usr/share/fonts/truetype/dejavu')]
    for n in (name,'DejaVuSerif.ttf' if 'Bodoni' in name else 'DejaVuSansCondensed-Bold.ttf','DejaVuSans.ttf'):
        for p in bases:
            if (p/n).exists():return ImageFont.truetype(str(p/n),size,index=index)
    raise RuntimeError('A serif and a condensed sans are required to regenerate the optional ticket print')

def word(d,center,y,s,f,sp=0):
    widths=[f.getlength(c) for c in s];x=center-(sum(widths)+max(0,len(widths)-1)*sp)/2
    for c,width in zip(s,widths):
        d.text((round(x),y),c,font=f,fill=255,stroke_width=0,anchor='la');x+=width+sp

def frame(d,x0,x1):
    for x,y,k,wid in [(x0+23,19,13,2),(x0+29,25,11,1)]:
        r=x1-(x-x0);b=H-y-1
        d.line([(x+k,y),(r-k,y),(r,y+k),(r,b-k),(r-k,b),(x+k,b),(x,b-k),(x,y+k),(x+k,y)],fill=255,width=wid,joint='curve')
    for xx in [x0+42,x1-42]:
        for yy in [39,H-40]:
            d.polygon([(xx,yy-3),(xx+3,yy),(xx,yy+3),(xx-3,yy)],fill=255)

def engraved(d,cx,cy):
    # Tiny engraved coat hanger. Its hook is the same gesture as the rack in the cartridge.
    d.arc((cx-5,cy-15,cx+6,cy-4),180,480,fill=255,width=2)
    d.line([(cx+1,cy-5),(cx+1,cy),(cx-22,cy+12),(cx+24,cy+12),(cx+1,cy)],fill=255,width=2)

def rule(d,l,r,y):
    d.line((l,y,r,y),fill=255,width=1)
    d.ellipse((l-1,y-1,l+1,y+1),fill=255);d.ellipse((r-1,y-1,r+1,y+1),fill=255)

masks=[Image.new('L',(W,H)) for _ in range(2)];ink,red=map(ImageDraw.Draw,masks)
frame(ink,0,SEAM-6);frame(ink,SEAM+7,W)
left=284;right=751
word(ink,left,25,'HERE, FOR NOW',font('Bodoni 72 Smallcaps Book.ttf',35),3)
rule(ink,57,118,52);rule(ink,452,511,52)
word(ink,left,70,'COAT CHECK',font('DIN Condensed Bold.ttf',67),7)
rule(ink,70,180,134);rule(ink,388,499,134)
word(red,left,118,'012',font('Bodoni 72.ttc',115),2)
word(ink,left,235,'RETAIN YOUR TICKET',font('DIN Condensed Bold.ttf',19),3)
for x,dr in [(76,1),(486,-1)]:
 for j in range(17):
    xx=x+dr*j*5; yy=178-7*math.sin(j*math.pi/16)
    ink.line((xx,177,xx,round(yy)-1),fill=255,width=1)
word(ink,right,33,'HERE, FOR NOW',font('Bodoni 72 Smallcaps Book.ttf',24),2)
word(ink,right,68,'COAT CHECK',font('DIN Condensed Bold.ttf',28),4)
rule(ink,627,694,110);rule(ink,806,873,110);engraved(ink,right,111)
word(red,right,119,'012',font('Bodoni 72.ttc',93),2)
word(ink,right,236,'COUNTERFOIL',font('DIN Condensed Bold.ttf',17),4)

# Inked cotton stock. The fibres and handling are fixed to the sheet so they move with it.
y,x=np.mgrid[0:H,0:W]; paper=np.empty((H,W,3),float)
field=noise(W,H,65,6)+noise(W,H,14,3)+noise(W,H,4,2)+rng.normal(0,2.2,(H,W))
edge=np.minimum.reduce([x,y,W-1-x,H-1-y]); edge_wear=np.exp(-edge/6)*8
for i,(base,amp) in enumerate([(218,1.0),(195,.94),(153,.81)]):paper[:,:,i]=base+field*amp-edge_wear*(.8+i*.2)
# A small rubbed area and a pencil-like stock fold fall between the two printing passes.
darkening=(.8*np.sin(x/51+y/83)+np.maximum(0,1-np.abs(x-(613+.095*y))/2.4)*3)
paper-=darkening[:,:,None];grain=noise(W,H,2,15)+rng.normal(0,16,(H,W));low=noise(W,H,26,10)
for mask,target in zip(masks,[(63,49,46),(140,61,62)]):
 a=np.asarray(mask,float)/255; rollers=.925+.035*np.sin(y/48)+.0011*low+grain*.0019
 drop=rng.random((H,W));slip=.20+(drop>.018)*.80; a=(a*rollers*slip).clip(0,1)[:,:,None];paper=paper*(1-a)+(np.asarray(target)+field[:,:,None]*.29)*a
stock=Image.fromarray(paper.clip(0,255).astype('uint8')).convert('RGBA');sd=ImageDraw.Draw(stock)
for n in range(1050):
 xx=int(rng.integers(W));yy=int(rng.integers(H));base=stock.getpixel((xx,yy)); du=int(rng.integers(-9,10));col=tuple(int(np.clip(v+du,0,255)) for v in base[:3])+(255,);sd.line((xx,yy,xx+int(rng.integers(1,5)),yy+int(rng.integers(0,2))),fill=col)
# Rounded clipped corners and two punch scallops at the outside edges.
mask=Image.new('L',(W,H));d=ImageDraw.Draw(mask);d.polygon([(9,1),(W-11,0),(W-1,9),(W-1,H-11),(W-12,H-1),(9,H-1),(0,H-10),(0,10)],fill=255)
for xx in [0,W-1]:
 for yy in [92,200]:d.ellipse((xx-8,yy-8,xx+8,yy+8),fill=0)
for yy in range(10,H,15): d.rounded_rectangle((SEAM-1,yy,SEAM+1,yy+7),radius=1,fill=0)
for i in range(190):
 xx=int(rng.integers(4,W-4));yy=0 if i%2 else H-1;d.line((xx,yy,xx+int(rng.integers(1,4)),yy),fill=0)
stock.putalpha(mask);stock.save(ROOT/'printed-stock.png')
# Dark worn counter in plum, lit in a wide pool with asynchronous, very fine texture.
cw,ch=1280,720;yy,xx=np.mgrid[0:ch,0:cw];lamp=np.exp(-((xx-465)/675)**2-((yy-278)/365)**2);grain=noise(cw,ch,48,1.6)+noise(cw,ch,7,1)+rng.normal(0,.83,(ch,cw));rgb=np.stack([18+16*lamp+grain,15+10*lamp+.8*grain,24+12*lamp+.9*grain],axis=2).clip(0,255).astype('uint8');bg=Image.fromarray(rgb);d=ImageDraw.Draw(bg)
for i in range(430):
 xx=int(rng.integers(cw));yy=int(rng.integers(ch));c=bg.getpixel((xx,yy));lev=int(rng.integers(-2,4));co=tuple(int(np.clip(v+lev,0,255)) for v in c);d.line((xx,yy,xx+int(rng.integers(3,25)),yy+int(rng.integers(-2,1))),fill=co)
bg.save(ROOT/'night-counter.png');print('Printed native trailer stock',stock.size)
