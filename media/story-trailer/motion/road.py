"""The bus yields to a fox on the wet harbor road. All painted figures come from inside.png.

Render with python road.py --output road.mp4, optionally selecting --ffmpeg.
The movement is at 24 fps and the full shot lasts 78 frames.
"""
import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
BOARD = Image.open(HERE.parent / 'boards' / 'inside.png').convert('RGB')
w, h = BOARD.size
ROAD = BOARD.crop((3, h//2 + 3, w//2 - 3, h//2 + h//2 - 3))
WIDTH, HEIGHT = ROAD.size
Y, X = np.mgrid[:HEIGHT, :WIDTH]
RNG = np.random.default_rng(257)
FOX = (407, 193, 577, 275)
fx, fy, fr, fb = FOX


def polygon(points, blur=0):
    mask = Image.new('L', ROAD.size)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(blur)) if blur else mask


def outline(crop_points):
    # Vertices traced on a nearest-neighbor inspection crop of the actual fox.
    return [(398 + round(x/5), 190 + round(y/5)) for x, y in crop_points]


BODY = outline([
    (101,270),(119,257),(101,250),(119,232),(143,224),(149,211),(175,209),
    (198,199),(216,195),(233,194),(250,180),(270,177),(289,170),(318,164),
    (333,155),(359,150),(374,140),(383,129),(400,126),(419,118),(444,113),
    (452,106),(481,106),(486,103),(514,104),(523,102),(530,103),(543,97),
    (568,99),(593,99),(600,97),(624,100),(645,104),(671,105),(710,102),
    (723,100),(729,90),(738,87),(751,67),(759,66),(758,90),(775,86),
    (786,72),(794,70),(790,92),(783,111),(785,128),(793,142),(799,158),
    (807,173),(817,182),(832,191),(830,198),(823,206),(812,210),(787,204),
    (766,199),(741,197),(726,203),(714,212),(704,213),(699,220),(690,220),
    (681,230),(670,232),(662,237),(653,236),(646,242),(635,238),(626,235),
    (618,236),(603,240),(593,233),(584,224),(560,223),(542,219),(523,214),
    (502,216),(483,213),(477,217),(467,229),(453,242),(432,252),(412,260),
    (399,262),(388,255),(387,240),(389,223),(395,206),(392,180),(385,177),
    (376,200),(368,219),(355,233),(340,239),(325,251),(307,259),(292,269),
    (273,273),(253,280),(232,282),(211,288),(186,292),(176,287),(149,287),
    (157,278),(130,280),(137,273),(113,276)])
# Near and far legs overlap beneath the painted shoulders. The body is painted
# on top to keep each moving joint attached through the entire walk cycle.
LEGS = [
    (outline([(401,194),(438,183),(462,194),(473,217),(463,245),(449,264),(430,272),(409,280),(385,290),(367,302),(360,324),(349,348),(346,354),(354,358),(350,365),(333,367),(319,364),(314,352),(319,337),(325,319),(333,297),(343,282),(366,267),(384,250),(389,222)]), -1),
    (outline([(454,204),(485,196),(501,205),(506,231),(500,254),(487,274),(478,285),(493,297),(502,315),(512,327),(523,335),(527,344),(525,351),(510,353),(499,348),(489,329),(478,307),(464,295),(453,284),(448,268),(454,246)]), 1),
    (outline([(595,195),(625,183),(646,198),(651,218),(645,238),(650,254),(663,269),(667,286),(654,306),(651,322),(641,334),(630,343),(613,345),(606,342),(606,331),(615,319),(627,311),(632,295),(629,281),(615,271),(600,257),(593,241),(587,223)]), -1),
    (outline([(615,198),(641,190),(663,200),(668,218),(657,238),(666,252),(679,266),(693,281),(703,301),(713,318),(722,335),(733,342),(741,351),(740,359),(734,364),(714,362),(706,356),(695,336),(681,312),(674,298),(655,282),(637,270),(623,254),(613,232)]), 1),
]
body_mask = polygon(BODY, .42)
leg_masks = [polygon(pts, .35) for pts, _ in LEGS]
# Reconstruct the unbroken wet street behind the original pose before the fox
# walks. Preserve local illumination by diffusing its actual boundary colors.
# Only fine road texture is borrowed from the adjacent illuminated lane.
blocked = polygon([(408,236),(416,222),(462,209),(484,203),(533,203),(550,192),
                   (560,196),(569,213),(574,229),(553,243),(560,266),(554,287),
                   (440,291),(414,282),(408,258)], 0)
area = (383,169,592,311)
obscured = np.asarray(blocked.crop(area)) > 0
original = np.asarray(ROAD.crop(area)).astype('float32')
color = np.empty_like(original)
for ch in range(3):
    color[:,:,ch] = np.mean(original[:,:,ch][~obscured])
color[~obscured] = original[~obscured]
for distance, passes in [(8,90),(4,90),(2,65),(1,85)]:
    for _ in range(passes):
        neighbours = (np.roll(color,distance,0)+np.roll(color,-distance,0)
                      +np.roll(color,distance,1)+np.roll(color,-distance,1))*.25
        color[obscured] = neighbours[obscured]
surface = np.asarray(ROAD).astype('float32')
detail = surface - np.asarray(ROAD.filter(ImageFilter.GaussianBlur(3))).astype('float32')
yy,xx=np.mgrid[area[1]:area[3],area[0]:area[2]]
# The unobstructed adjacent lane supplies the fine brushwork at the same
# depth as the removed animal. Its distant rain marks stay finer.
sample_y = yy
sample_x = 576 + (xx + 13)%116
grain = np.clip(detail[sample_y,sample_x],-27,34) * .57
patched = Image.fromarray(np.uint8(np.clip(color+grain,0,255)))
clean = ROAD.copy()
feather = blocked.crop(area).filter(ImageFilter.GaussianBlur(2.1))
clean.paste(patched, area[:2], feather)
body_layer = ROAD.convert('RGBA')
body_layer.putalpha(body_mask)
body_layer = body_layer.crop(FOX)
leg_layers = []
for mask in leg_masks:
    picture=ROAD.convert('RGBA')
    picture.putalpha(mask)
    leg_layers.append(picture.crop(FOX))
# Wetness lives exclusively on the pane, behind the window mullion and driver.
pane = polygon([(83,54),(701,44),(721,57),(714,372),(431,349),(398,311),
                (363,295),(342,307),(214,325),(187,307),(150,290),(118,282),
                (104,249),(96,220),(102,172),(132,163),(131,153),(112,145),
                (129,119),(119,104),(91,92)], .8)
pane_alpha = np.asarray(pane)/255.
pivot = np.array([663.,370.])
rx, ry = X-pivot[0], Y-pivot[1]
radius = np.hypot(rx,ry)
bearing = np.rad2deg(np.arctan2(ry,rx))
radii = np.clip((radius-76)/9,0,1) * np.clip((315-radius)/8,0,1)
droplets = [(float(RNG.uniform(65,722)),float(RNG.uniform(48,377)),float(RNG.uniform(.13,1)),
             float(RNG.uniform(.35,2)),float(RNG.uniform(0,6))) for _ in range(340)]
wet_haze = np.clip((np.sin(X/53+Y/87)+1)*1.4,0,3) * pane_alpha


def ease(t):
    t = max(0,min(1,t))
    return t*t*(3-2*t)


def wiper(t):
    if t < .59:
        return 0.
    if t < 1.38:
        return ease((t-.59)/.79)
    if t < 1.47:
        return 1.
    return 1 - ease((t-1.47)/.91)


def fox_at(t):
    phase = t*math.tau*1.40
    vertical = .9*math.cos(2*phase) - .9
    tx = -91 + 60*t
    ty = 1.3*t + vertical
    foreground = Image.new('RGBA',(fr-fx,fb-fy))
    # Front and back diagonal pairs trade support. The painted paws
    # retain their painted contours as the lower legs lift and reach.
    for i in (1,2,0,3):
        leg = leg_layers[i]
        sign = LEGS[i][1]
        reach = sign*(math.cos(phase)-1)*10.25
        lift = -max(0,-sign*math.sin(phase))*4.8
        rows=np.arange(0,fb-fy,2)
        mesh=[]
        for a in rows:
            b=min(a+2,fb-fy)
            shape=lambda row: np.clip((fy+row-227.)/35.,0,1)**1.40
            dx0,dx1=reach*shape(a),reach*shape(b)
            dy0,dy1=lift*shape(a),lift*shape(b)
            mesh.append(((0,a,fr-fx,b),(-dx0,a-dy0,-dx1,b-dy1,fr-fx-dx1,b-dy1,fr-fx-dx0,a-dy0)))
        foreground.alpha_composite(leg.transform(leg.size,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC))
    # Light tail lift dissipates into the animal's back.
    mesh=[]
    for a in range(0,fr-fx,3):
        b=min(a+3,fr-fx)
        off=lambda col: math.sin(phase*.5)*2.1*np.clip((474-(fx+col))/46,0,1)**1.5
        mesh.append(((a,0,b,fb-fy),(a,-off(a),a,fb-fy-off(a),b,fb-fy-off(b),b,-off(b))))
    foreground.alpha_composite(body_layer.transform(body_layer.size,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC))
    return foreground, (round(fx+tx),round(fy+ty))


def paint(index):
    t=index/24
    animal,(ax,ay)=fox_at(t)
    street=clean.copy()
    # Ripples break up the inverted, condensed reflection. Its anchor follows
    # the contact point rather than the animal's bobbing shoulders.
    reflection=animal.transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((animal.width,22),Image.Resampling.BILINEAR)
    reflecting=np.array(reflection)
    for row in range(22):
        reflecting[row]=np.roll(reflecting[row], round(2.1*math.sin(row*2+t*3.4)), axis=0)
        reflecting[row,:,3]=(reflecting[row,:,3]*(.11+.13*(.5+.5*math.cos(row*2)))*(1-row/25)).astype('uint8')
    reflection=Image.fromarray(reflecting)
    street.paste(reflection,(ax,round(261+1.3*t)),reflection)
    shadow=Image.new('L',ROAD.size)
    s=ImageDraw.Draw(shadow)
    s.ellipse((ax+31,round(261+1.3*t),ax+135,round(266+1.3*t)),fill=65)
    shadow=shadow.filter(ImageFilter.GaussianBlur(2.1))
    street=Image.composite(Image.new('RGB',ROAD.size,(38,28,43)),street,shadow)
    street.paste(animal,(ax,ay),animal)

    swept=wiper(t)
    max_sweep=swept if t<1.38 else 1.
    # A faint film of water clears behind each passing blade. Rain starts
    # beading again on the swept arc after the rubber settles.
    angle=-176.+94*swept
    max_angle=-176.+94*max_sweep
    sector = np.clip((bearing+176.)/2,0,1)*np.clip((max_angle-bearing)/2,0,1)*radii
    clear=sector*(1-.24*ease((t-2.35)/.9))
    lamp=((.48+.52*math.sin(t*6.4))*.7+.28*math.sin(t*11)) * np.exp(-((X-646)/55)**2-((Y-70)/30)**2)
    road_light=.99+.019*np.sin(Y*.48-t*3.2)*np.exp(-((X-632)/68)**2-((Y-251)/75)**2)
    pix=np.asarray(street).astype('float32')*road_light[:,:,None]
    pix+=lamp[:,:,None]*np.array([8.,4.,.7])
    pix+=wet_haze[:,:,None]*((1-clear)[:,:,None])*np.array([1.3,1.4,2.3])
    street=Image.fromarray(np.uint8(np.clip(pix,0,255)))
    beads=Image.new('RGBA',ROAD.size)
    pen=ImageDraw.Draw(beads)
    for bx,by,weight,speed,distort in droplets:
        yy=48+(by-48+t*speed*(1.5+weight*3))%327
        xx=bx-.21*(yy-by)+.32*math.sin(t+distort)
        ix,iy=int(xx),int(yy)
        if not (0<=ix<WIDTH and 0<=iy<HEIGHT): continue
        alpha=round(89*weight*pane_alpha[iy,ix]*(1-.97*clear[iy,ix]))
        if alpha<4:continue
        length=1+int(4*weight)
        pen.line((xx,yy,xx-.22*length,yy+length),fill=(28,29,44,alpha),width=2)
        pen.line((xx,yy,xx-.22*length,yy+length-1),fill=(187,195,207,round(alpha*.78)),width=1)
    street.paste(beads,(0,0),beads)
    # Twin metal linkage and crowned rubber blade. The heel stays anchored to
    # the same dashboard bolt as the rest of the bus shakes.
    rad=math.radians(angle);vec=np.array([math.cos(rad),math.sin(rad)])
    normal=np.array([-vec[1],vec[0]])
    def pos(distance,offset=0):
        return tuple(pivot + distance*vec + offset*normal)
    blade=Image.new('RGBA',ROAD.size);d=ImageDraw.Draw(blade)
    d.line([pos(0),pos(58,-5),pos(171,-7),pos(193,0)],fill=(26,26,37,255),width=5)
    d.line([pos(2,-1),pos(60,-6),pos(172,-8)],fill=(112,97,93,255),width=1)
    d.line([pos(112),pos(153,-4),pos(194,-3),pos(236,-2),pos(270)],fill=(31,28,39,255),width=3)
    d.line([pos(82,0),pos(153,1),pos(225,1.5),pos(308,0)],fill=(20,21,31,255),width=4)
    d.line([pos(83,-1.5),pos(175,-1),pos(261,-1),pos(307,-1.5)],fill=(113,107,109,255),width=1)
    d.ellipse((pivot[0]-6,pivot[1]-4,pivot[0]+6,pivot[1]+4),fill=(45,40,46),outline=(105,88,78))
    # The blade is outside the glass. The wheel and driver occlude it at rest.
    blade_alpha = np.array(blade.getchannel('A'))
    blade_alpha[:,:434] = np.uint8(blade_alpha[:,:434]*pane_alpha[:,:434])
    street.paste(blade,(0,0),Image.fromarray(blade_alpha))
    # A small amount of suspension travel. A full-bleed 16:9 extraction hides
    # the trim of the four-panel drawing without losing the driver's hand.
    scale=(WIDTH-10)/1280.; sx=4.7+.65*math.sin(t*4.2);sy=3.3+.43*math.sin(t*5.6)
    return street.transform((1280,720),Image.Transform.AFFINE,(scale,0,sx,0,scale,sy),Image.Resampling.BICUBIC)


if __name__=='__main__':
    from rebuild import generate
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=HERE/'road.mp4')
    p.add_argument('--ffmpeg',default='ffmpeg')
    args=p.parse_args()
    generate(Path(__file__), 'paint', 78, '1280x720', 13, args.output,args.ffmpeg)
