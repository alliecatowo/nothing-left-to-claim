"""Theatrical sound edit. All instruments and foley are resampled from Vesper's APU recordings."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import wave

import numpy as np

SR = 48000
LENGTH = 180
MARKS = {"first knock": .72, "hatch": 12.0, "hook rhythm": 32.0, "Room Six": 55.0,
         "first pot": 76.0, "bell": 83.5, "punch": 85., "zipper": 86.5,
         "the room answers": 90., "city doors": 100., "ferry": 121., "last boat line": 131.,
         "hands": 141., "hatch turns": 161., "title": 171., "knock": 175., "reply": 176.3}


def seconds(t):
    return int(round(t * SR))


def lin(db):
    return 10 ** (db / 20)


def mono(path):
    with wave.open(str(path)) as wav:
        assert wav.getframerate() == SR and wav.getsampwidth() == 2
        channels = wav.getnchannels()
        data = np.frombuffer(wav.readframes(wav.getnframes()), '<i2').reshape(-1, channels)
    return data.mean(axis=1, dtype=np.float32) / 32768


def encode_wave(path, samples):
    with wave.open(str(path), 'wb') as out:
        out.setparams((2, 2, SR, len(samples), 'NONE', ''))
        out.writeframes(np.rint(np.clip(samples, -.9999, .9999) * 32768).astype('<i2').tobytes())


def envelope(n, attack, release):
    a = min(n, seconds(attack)); r = min(n, seconds(release))
    arr = np.ones(n, dtype=np.float32)
    if a:
        arr[:a] *= np.sin(np.linspace(0, np.pi / 2, a, dtype=np.float32)) ** 2
    if r:
        arr[-r:] *= np.cos(np.linspace(0, np.pi / 2, r, dtype=np.float32)) ** 2
    return arr


def linear_env(n, points):
    return np.interp(np.arange(n, dtype=float) / SR,
                     [p[0] for p in points], [p[1] for p in points]).astype(np.float32)


def filtered(x, low=35., high=12000.):
    size = 1 << (len(x) + 4095).bit_length()
    hz = np.fft.rfftfreq(size, 1/SR)
    h = np.sqrt((hz ** 4 / (low ** 4 + hz ** 4)) / (1 + (hz / high) ** 8))
    return np.fft.irfft(np.fft.rfft(x, size) * h, size)[:len(x)].astype(np.float32)


def speed(x, multiplier):
    return np.interp(np.arange(0, len(x)-1, multiplier), np.arange(len(x)), x).astype(np.float32)


def normalize(x):
    return x / max(np.max(np.abs(x)), 1.e-8)


class Cue:
    def __init__(self, paths):
        self.inputs = paths
        self.dry = np.zeros((seconds(LENGTH), 2), dtype=np.float32)
        self.wet = np.zeros_like(self.dry)
        self.foley = {}
        self.notes = []
        self.rng = np.random.default_rng(83015)
        self.pulse = self.table('glass-score', .426, 293.65)
        self.bass = self.table('pocket-score', .63, 146.83)
        self.atom('knock', 'glass-taps', .015, .115, high=6800)
        self.atom('reply', 'glass-taps', .161, .36, high=6100)
        self.atom('soft-glass', 'glass-physical', .106, .3, high=5000)
        self.atom('glass-base', 'glass-physical', .015, .092, high=3300)
        self.atom('felt', 'pocket-physical', .015, .205, low=80, high=3500)
        self.atom('bristle', 'paint-on-wood', .013, .325, low=65, high=4300)
        self.atom('pencil', 'pencil-tick', .008, .175, high=5100)
        self.atom('bell', 'practice-call', 42/60, .975, high=8500)
        self.atom('punch', 'practice-call', 137/60, 2.55, high=7400)
        self.atom('zip', 'practice-call', 224/60, 4.10, high=7600)

    def source(self, name):
        return mono(self.inputs[name])

    def atom(self, name, source, a, b, low=45., high=10000.):
        x = self.source(source)[seconds(a):seconds(b)]
        # Remove leading digital silence so action marks denote the sound, not the file start.
        x = filtered(x, low, high)
        hit = np.flatnonzero(abs(x) >= np.max(abs(x)) * .055)
        if len(hit):
            x = x[max(0, int(hit[0]) - 12):]
        self.foley[name] = normalize(x) * envelope(len(x), .0003, .008)

    def table(self, name, start, f0):
        # Average the actual cycle from the isolated closing-note recording. Each
        # trailer chord is a new voicing of this same little cartridge instrument.
        chunk = self.source(name)[seconds(start):seconds(start + .05)]
        t = np.arange(len(chunk)) / SR
        window = np.hanning(len(t))
        coef = np.asarray([np.sum(chunk*window*np.exp(-2j*np.pi*k*f0*t)) for k in range(1, 15)])
        return coef / max(abs(coef[0]), .001)

    def write(self, x, at, amp, pan=0., room=.20):
        start = seconds(at)
        x = x[:min(len(x), len(self.dry)-start)]
        if len(x) <= 0: return
        direct = np.asarray([math.cos((pan+1)*math.pi/4), math.sin((pan+1)*math.pi/4)])*math.sqrt(2)
        self.dry[start:start+len(x)] += x[:, None] * (amp*direct)[None, :]
        if room:
            self.wet[start:start+len(x)] += x[:, None] * (amp*room*direct)[None, :]

    def hit(self, at, name, db, pan=0., tune=1., room=.25, high=None, reverse=False):
        x = self.foley[name]
        if reverse: x = x[::-1]
        if tune != 1: x = speed(x, tune)
        if high: x = filtered(x, 38, high)
        self.write(x, at, lin(db), pan, room)

    def note(self, at, key, length, db, *, style='bow', pan=0., attack=.09, tail=.34, room=.36, bend=0.):
        t = np.arange(seconds(length), dtype=float)/SR
        pitch = 440 * 2 ** ((key - 69) / 12.)
        coeff = self.bass if style in ('bass','horn','step') else self.pulse
        # Small mutual detuning produces the slow movement of the held stops.
        phase = pitch*t + (.00024*pitch)*np.sin(t*2*np.pi*.63 + key)*np.minimum(t,1.)
        if bend: phase += bend * pitch * (1.-np.exp(-2*t)) / 2.
        y = np.zeros_like(t)
        limits = {'bow': 6, 'bass': 3, 'hammer': 10, 'horn': 5, 'step': 2, 'glass': 7}
        tilt = {'bow': 2.2, 'bass': 1.7, 'hammer': 7., 'horn': 1.85, 'step': 1.35, 'glass': 4.0}
        for i in range(limits[style]):
            k = i+1
            wave_part = np.cos(2*np.pi*k*phase + np.angle(coeff[i]))
            y += wave_part * abs(coeff[i]) * np.exp(-i / tilt[style])
        env = envelope(len(t), attack, tail)
        if style in ('hammer', 'glass', 'step'):
            env *= np.exp(-t*({'hammer':2.4,'glass':1.3,'step':12.}[style]))
        else:
            env *= (.86+.14*np.sin(np.pi*t/max(length,.01)))
        self.write(normalize(y).astype(np.float32) * env, at, lin(db), pan, room)

    def chord(self, at, keys, length, db, attack, tail, room=.40):
        # Delay the inner voices by the length of a breath. None of these sustained
        # chords is a held emulator frame or a copy of a looping room track.
        for ix, key in enumerate(keys):
            shift = .043 * ix
            self.note(at+shift, key, length-shift, db - ix*.9, pan=(-.32,.18,.41,-.46)[ix],
                      style='bass' if ix==0 and key<53 else 'bow', attack=attack*(1+ix*.13),
                      tail=tail, room=room)

    def scene(self, name, at, start, length, levels, color, attack, tail, room=.08):
        x = self.source(name)[seconds(start):seconds(start+length)]
        assert abs(len(x)-seconds(length))<6,(name,length,len(x)/SR)
        # The first part is a room on the other side of a door. Open the highs
        # without restarting the scene, then narrow the perspective on the exit.
        lo = filtered(x, 43, color[0]); hi = filtered(x, 43, color[1]); n=len(x)
        blend = linear_env(n, color[2]); shape = linear_env(n,levels)
        x = (lo+(hi-lo)*blend)*shape*envelope(n,attack,tail)
        self.write(x,at,1.,0,room)

    def roomfall(self, at, length, db, pan, seedname='bristle'):
        # The breath of paper and felt is stretched into wind against the hatch.
        # Overlap short, randomly phased grains to avoid an audible loop seam.
        n=seconds(length);out=np.zeros(n,np.float32);source=self.foley[seedname]
        step=seconds(.047);grain_size=seconds(.134);win=np.hanning(grain_size)
        for a in range(-grain_size,n,step):
            ratio=self.rng.uniform(.075,.25);start=self.rng.integers(0,len(source));idx=(start+np.arange(grain_size)*ratio)%len(source)
            grain=np.interp(idx,np.arange(len(source)),source)*win*self.rng.uniform(.45,1.)
            low=max(0,-a);high=min(grain_size,n-a)
            out[a+low:a+high]+=grain[low:high]
        out=filtered(out,75,1200);out=normalize(out)*envelope(n,min(1.4,length*.28),min(1.55,length*.30))
        self.write(out,at,lin(db),pan,.30)

    def steps(self, at, count, spacing=.51, db=-20, start=-.44, stop=.34):
        for i in range(count):
            a=at+i*spacing+.022*(i%2);p=start+(stop-start)*i/max(1,count-1)
            self.hit(a,'felt',db-i*.6,p,tune=.52+.12*(i%2),high=1150,room=.32)
            self.note(a+.012, 40-(i%3), .205, db-2-i*.6,style='step',attack=.011,tail=.085,pan=p,room=.21)

    def verb(self):
        # A short wooden stairwell, dark repeated reflections and a slightly
        # longer tail from the glass hatch. The centre stays mono-compatible.
        for period, level, cross in ((.033,.23,.36),(.057,.26,.62),(.093,.19,.38),(.151,.14,.78),
                                (.218,.105,.45),(.327,.083,.67),(.46,.065,.46),(.59,.043,.61),(.81,.024,.72),
                                (1.08,.014,.45),(1.39,.009,.78),(1.76,.006,.48)):
            lag=seconds(period); delayed=self.wet[:-lag]
            self.dry[lag:]+=level*(delayed*(1.-cross)+delayed[:,::-1]*cross)

    def render(self):
        # 02:17. The room is heard before it is seen. The answer arrives from
        # the other side of the counter. The cigarette paper has a finer grain.
        self.roomfall(0,12.8,-22,.30); self.roomfall(.15,10.9,-28,-.52,'felt')
        self.hit(.72,'knock',-10.0,-.26,room=.78);self.hit(.925,'reply',-14.1,.07,room=.67)
        self.note(1.72,38,4.7,-23,style='horn',attack=1.15,tail=1.5,pan=-.36,bend=-.012)
        self.hit(3.85,'felt',-16.5,.26,tune=.81); self.hit(4.20,'bristle',-22,.34,tune=.79)
        self.note(5.0,57,3.8,-23,attack=.85,tail=1.35,pan=.15)
        self.hit(6.36,'pencil',-20.5,.26,tune=.74);self.note(7.45,53,3.25,-23,attack=.65,tail=1.05,pan=-.11)
        self.steps(8.65,4,.58,-22,.48,-.10)
        self.note(10.52,52,1.67,-22,attack=.24,tail=.65,pan=-.2)
        self.hit(11.66,'soft-glass',-15.8,-.08,tune=.54,room=.37);self.hit(11.98,'felt',-12.6,.16,tune=.61,room=.3)
        # A muffled club comes sharply into earshot at the top of the stairs.
        self.scene('opening-club',9.35, .04, 22.62,
          [(0,.32),(2.50,.68),(2.67,2.10),(5.,2.8),(15.,3.15),(21.4,3.15),(22.6,1.45)],
          (490,9800,[(0,0),(2.50,.0),(2.83,.84),(6.,1.),(20.,1.),(22.62,.28)]),1.3,.19,.20)
        self.hit(14.62,'pencil',-20,.42,tune=1.12);self.hit(18.65,'punch',-16.7,-.37,room=.32)
        self.hit(23.56,'zip',-14.8,.30,tune=.90);self.hit(28.04,'punch',-15.4,-.21);self.hit(31.74,'felt',-15,.28,tune=.64)
        # The gathering rack becomes a little percussion part, in the work song's
        # seven-frame sixteenths. The lowered fifth makes the next door feel close.
        beat=28/60
        self.scene('rush',31.99,.12,22.57,
          [(0,1.6),(2.1,2.25),(8,2.7),(14,3.05),(20,3.35),(22.1,2.46),(22.57,.33)],
          (1450,9800,[(0,.06),(3.,.58),(9.,1.),(20.,1.),(22.57,.23)]),.19,.32,.18)
        for i,k in enumerate((0,5,8,12,16,23,27,32,36,39,42,44)):
            instrument=('punch','pencil','zip','felt')[i%4]
            self.hit(32.02+k*beat,instrument,-20+(i/11*4),pan=(-.34,.26,-.12,.38)[i%4],room=.27)
        self.note(50.96,45,2.8,-22.7,attack=.88,tail=.68,pan=-.3)
        self.note(52.1,50,2.82,-21.6,attack=.94,tail=.62,pan=.33)
        self.hit(54.66,'felt',-13,.22,tune=.66,room=.12)
        # Room Six. Tiny close-miked gestures and a spare four-note line; the
        # filter opens only when the brush encounters the sign.
        self.roomfall(55.05,17.5,-32,.37,'felt');self.hit(55.32,'bristle',-19.9,-.27,tune=.77)
        self.chord(56.05,[50,57],4.8,-24.1,.9,1.25)
        self.note(57.45,69,1.52,-20.2,style='hammer',attack=.011,tail=.56,pan=.12,room=.58)
        self.hit(59.65,'bell',-18.5,-.15,tune=.87,room=.69)
        self.chord(60.45,[43,59],5.5,-23.6,1.05,1.85)
        self.note(61.54,65,2.6,-23.4,style='glass',attack=.019,tail=.84,pan=-.24,room=.65)
        self.hit(63.42,'pencil',-21.2,.35,room=.16);self.chord(65.0,[45,52,59],5.6,-24.5,1.1,1.65)
        self.hit(66.4,'bristle',-13.6,.17,tune=.95,room=.14)
        self.hit(68.95,'bristle',-15.1,.27,tune=.78,room=.17)
        self.note(67.64,64,3.35,-23.3,style='glass',attack=.033,tail=1.0,pan=.06)
        self.chord(70.03,[38,57,62],6.9,-23.8,1.4,1.6)
        self.note(72.85,62,2.03,-21.9,style='hammer',attack=.015,tail=.76,pan=.23)
        # Someone practises the shape of the call as a slow descending figure.
        self.chord(75.53,[45,62,66],5.82,-24.7,1.5,1.15)
        for a,k in [(76.58,69),(78.08,66),(79.58,64),(81.08,62)]:
            self.note(a,k,1.35,-19.5,style='hammer',attack=.009,tail=.54,pan=-.20+.022*(a-76.58),room=.53)
        self.hit(82.63,'felt',-25,.25,tune=.83,room=.14)
        self.hit(83.5,'bell',-10.8,-.28,room=.41)
        self.hit(85.,'punch',-11.7,.035,room=.31)
        self.hit(86.5,'zip',-10.7,.32,room=.43)
        self.note(88.03,45,1.83,-20.9,style='horn',attack=.79,tail=.72,pan=-.05)
        # Sync the APU's first contact, recorded in the room with the band, to 90.
        self.scene('doors-call',90.,91/60,8.30,[(0,4.75),(1.7,4.15),(7.,3.8),(8.30,2.4)],
                   (800,12000,[(0,.96),(1.0,1.),(8.3,1.)]),.004,.16,.25)
        self.note(97.52,45,2.9,-22.2,attack=.65,tail=.65,pan=.14)
        self.note(98.50,62,2.05,-23.9,attack=.36,tail=.68,pan=-.28)
        # The room spills onto the street. These two chapters share a downbeat;
        # the listening position moves outside, through the bus, into June's room.
        self.roomfall(99.70,6.7,-23.4,-.43)
        self.scene('late-room',99.56,.15,14.43,
          [(0,1.04),(.7,2.3),(3,3.75),(9.8,4.1),(13.,3.9),(14.43,1.85)],
          (900,11500,[(0,.04),(.8,.72),(3.,1.),(14.43,.81)]),.30,.56,.30)
        self.scene('dance',112.48,5.55,8.25,[(0,.18),(1.47,2.64),(3.3,3.42),(7.72,3.42),(8.25,.15)],
          (1160,11000,[(0,.08),(1.5,1.),(7.6,1.),(8.25,.06)]),.59,.28,.30)
        self.steps(101.35,3,.51,-23.6,.33,-.38)
        self.hit(104.47,'knock',-20.4,-.44,tune=.8,room=.62);self.hit(104.68,'reply',-23.3,-.40,tune=.8,room=.69)
        self.hit(118.88,'punch',-19.9,.17);self.roomfall(119.1,12.50,-21.8,-.33)
        # Ferry cuts. Bowed APU tone tuned down becomes the ferry's double horn.
        self.note(120.58,38,3.72,-18.6,style='horn',attack=.47,tail=1.05,pan=-.46,bend=-.009,room=.54)
        self.note(120.87,45,3.29,-23.7,style='horn',attack=.62,tail=.88,pan=-.33,room=.51)
        self.note(124.65,40,2.53,-24.,style='horn',attack=.48,tail=.93,pan=-.35,bend=-.005)
        self.hit(126.13,'felt',-16.5,.35,tune=.88,room=.17);self.hit(126.43,'bristle',-21.1,.27,tune=.81)
        self.note(127.82,57,2.73,-23.,attack=.85,tail=.92,pan=.16)
        self.hit(130.48,'soft-glass',-22.0,-.07,tune=.85,room=.33)
        # Leave the words entirely exposed. Only the almost inaudible air of the
        # hatch survives, followed by a single breath before the final Friday.
        self.roomfall(131.04,5.92,-53.0,.1,'felt')
        self.hit(137.12,'felt',-23.8,.32,tune=.71,room=.34)
        self.note(137.49,57,3.89,-24.3,attack=1.05,tail=1.1,pan=.07)
        self.note(138.96,53,2.38,-23.1,attack=.6,tail=.75,pan=-.20)
        # A single 20-second cadence, scored from the original cartridge's two
        # closing timbres. The minor third brightens into the major only once.
        for t,notes,d,g in [(140.52,[38,53,57],5.55,-20.4),(145.33,[43,55,62],5.02,-20.0),
                            (149.72,[47,54,62],4.33,-19.65),(153.53,[45,57,61],4.64,-19.6),
                            (157.29,[38,54,62,69],4.1,-19.25)]:
            self.chord(t,notes,d,g,.78 if t<150 else .52,1.05 if t<156 else 1.85,room=.43)
        for t,k,l,db in [(142.16,69,2.45,-20.6),(144.51,65,1.46,-20.8),(146.31,64,2.43,-20.7),
                         (148.50,62,2.13,-20.3),(150.13,66,1.82,-20.2),(151.77,69,2.08,-20.),
                         (153.58,73,2.34,-20.6),(155.37,76,2.58,-21.7),(157.35,74,3.87,-19.65)]:
            self.note(t,k,l,db,attack=.11,tail=min(.88,l*.45),pan=-.15,room=.61)
        self.hit(141.06,'punch',-21.,-.21,room=.28)
        for i,k in enumerate((0,2,4,5,6,7,8,9,10,11)):
            self.hit(148.47+k*.80,'felt' if i%3 else 'pencil',-23.5+i*.60,(-1)**i*.21,tune=.67+(i%3)*.12,room=.26)
        self.hit(160.95,'soft-glass',-13.4,.19,tune=.72,room=.49)
        self.steps(162.15,3,.62,-21.6,.5,-.14)
        self.hit(164.53,'felt',-14.6,-.16,tune=.54,room=.22)
        self.hit(164.75,'bristle',-19.5,.05,tune=.68,room=.20)
        self.roomfall(165.50,3.85,-41.0,-.22,'felt')
        # Title. The resolving D is set under the studio’s own glass. The two
        # final taps are separate gestures with a shared tail across the cut.
        self.chord(170.83,[38,57,62],4.17,-22.3,.58,1.46,room=.51)
        self.note(171.05,69,2.57,-21.0,style='glass',attack=.035,tail=1.04,pan=.05,room=.63)
        self.hit(175.,'knock',-19.8,-.30,tune=.82,room=.83)
        self.hit(176.30,'reply',-21.4,.31,tune=.89,room=.89)
        self.note(176.53,50,2.68,-36.8,attack=.36,tail=1.48,room=.5)
        self.verb()
        # Ride the complete room, including the tails. This keeps the rent-slip
        # passage intimate and lifts the widening dance floor into the final cue.
        balances = [(0, -1.7), (10.7, -1.7), (12, 0), (32, 0), (54.7, 0),
                    (55.05, -4.7), (76, -4.7), (82.8, -.5), (88.5, -.5),
                    (90, 1.0), (99, 1.0), (101, 4.6), (111, 4.6), (115, 2.4),
                    (120.55, 2.4), (121.45, -2.8), (138.6, -2.8), (141, -6.4),
                    (153, -5.8), (158.5, -4.6), (160.6, -4.6), (161.6, -.6),
                    (170, -.6), (171, -3), (174.5, -3), (175, .4), (180, .4)]
        # A short linear interpolation in amplitude is inaudible on these rides.
        room_gain = linear_env(len(self.dry), [(t, lin(db)) for t, db in balances])
        self.dry *= room_gain[:,None]
        return self.dry


def get_paths(score, native, casts):
    paths = {}
    for name in ('opening-club','rush','late-room','dance'):
        paths[name]=score/(name+'.wav')
    for name in ('glass-taps','glass-score','pocket-score','pocket-physical','glass-physical','pencil-tick','paint-on-wood'):
        paths[name]=native/(name+'.wav')
    for name in ('practice-call','doors-call'):
        paths[name]=casts/name/'native.wav'
    return paths


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--score',type=Path,help='Read original cartridge music takes from this directory')
    ap.add_argument('--foley',type=Path,help='Read original cartridge effects here')
    ap.add_argument('--takes',type=Path,help='Read original matinee takes here')
    ap.add_argument('--sources',type=Path,help='Read the portable source bundle instead')
    ap.add_argument('--collect',type=Path,help='Copy only the recordings used by this arrangement')
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--ffmpeg',default=shutil.which('ffmpeg'))
    args=ap.parse_args()
    if not args.ffmpeg:ap.error('Set --ffmpeg to a build with alimiter and ebur128 enabled')
    if any((args.score, args.foley, args.takes)):
        if args.sources or not all((args.score, args.foley, args.takes)):
            ap.error('Use --sources or supply all three original recording directories.')
        inputs = get_paths(args.score, args.foley, args.takes)
    else:
        library = args.sources or Path(__file__).resolve().parent/'sources'
        inputs = {name: library/(name+'.wav') for name in get_paths(library, library, library)}
    if args.collect:
        args.collect.mkdir(exist_ok=True,parents=True)
        for name,p in inputs.items():shutil.copyfile(p,args.collect/(name+'.wav'))
    output=args.output;output.parent.mkdir(parents=True,exist_ok=True)
    samples=Cue(inputs).render()
    # Preserve room perspective and the empty six-second beat: one stereo-linked
    # peak limiter catches the very short APU transients after a fixed program gain.
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)/'premaster.wav';premaster_gain=min(1.,.90/np.max(abs(samples)));encode_wave(tmp,samples*premaster_gain)
        gain=6.3-20*np.log10(premaster_gain)
        process=[args.ffmpeg,'-v','error','-y','-i',str(tmp),'-af',f'volume={gain}dB,alimiter=limit=0.81:attack=3.0:release=65:level=false:latency=1',
                 '-c:a','pcm_s16le','-ar',str(SR),'-ac','2','-map_metadata','-1',str(output)]
        subprocess.run(process,check=True)
    with wave.open(str(output)) as wf:
        frames=wf.getnframes(); assert frames==seconds(LENGTH),(frames, seconds(LENGTH))
    manifest={'duration_seconds':LENGTH,'sample_rate':SR,'marks_seconds':MARKS,
              'sha256':hashlib.sha256(output.read_bytes()).hexdigest(), 'inputs':{name:hashlib.sha256(path.read_bytes()).hexdigest() for name,path in inputs.items()}}
    (output.parent/'soundtrack-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(output,manifest['sha256'],frames,'frames')

if __name__=='__main__':main()
