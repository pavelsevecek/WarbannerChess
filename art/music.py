"""Render the menu and match scores. Pass FFmpeg's path, then optional track names."""
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SR = 44100
PI = np.pi
TAU = PI * 2


def seconds(beat):
    # Six eighth notes per measure. Slightly linger at phrase endings.
    return beat * (5 / 12) + .032*np.sin(TAU*beat/24) + .074*np.sin(TAU*beat/48)


def length(start, beats):
    return seconds(start+beats) - seconds(start)


def clock(duration):
    return np.arange(round(duration*SR)) / SR


def rise(x):
    return .5 - .5*np.cos(PI*np.clip(x, 0, 1))


def hz(key):
    return 440 * 2 ** ((key - 69) / 12)


def noise(t, low, high):
    freq = np.fft.rfftfreq(len(t), 1/SR)
    spec = np.fft.rfft(rng.standard_normal(len(t)))
    spec *= (1-np.exp(-(freq/low)**2))*np.exp(-(freq/high)**2)
    out = np.fft.irfft(spec, len(t))
    return out / out.std()


def place(beat, wave, pan, wet, delay=0):
    pos = round(SR*(seconds(beat)+delay)) % N
    cut = min(N-pos, len(wave))
    data = wave[:, None] * np.sqrt([1-pan, 1+pan])
    for bus, weight in [(mix, 1), (send, wet)]:
        bus[pos:pos+cut] += data[:cut] * weight
        bus[:len(data)-cut] += data[cut:] * weight


def lute(beat, key, strength, pan=-.3, sustain=1):
    # Paired strings. The plucking point sets the nulls in the spectrum.
    f = hz(key)
    decay = 1.04*(220/f)**.24*sustain
    t = clock(4.2*decay)
    point = rng.uniform(.135, .243)
    sound = np.zeros_like(t)
    for course, gain in [(0, .75), (rng.uniform(1.5, 3.9), .39)]:
        pitch = f*2**(course/1200)
        phase = TAU*pitch*(t+.00027*(1-np.exp(-t*27))) + rng.uniform(-.24, .24)
        for h in range(1, min(24, int(9600/f))):
            freq = pitch*h
            body = .56 + .42*np.exp(-((freq-290)/155)**2) + .2*np.exp(-((freq-620)/142)**2)
            amp = np.sin(PI*h*point)/(h**1.47*np.sin(PI*point))
            amp *= body * np.exp(-freq/(2360+1800*strength))
            ring = np.exp(-t*(.64+.46*h**1.26)/decay)
            sound += gain * amp * ring * np.sin(h*phase*(1+.000022*h*h))
    sound *= rise(t/.0045)*(1-rise((t-3.32*decay)/(.88*decay)))
    tip = clock(.109)
    nail = noise(tip, 1100, 4700)*.028 + noise(tip, 280, 1010)*.046
    sound[:len(tip)] += nail*rise(tip/.002)*np.exp(-tip*54)
    place(beat, sound*strength*(f/220)**.12, pan+rng.uniform(-.08, .08),
          .43, rng.normal(.008, .009))


def bow(beat, key, beats, vol, pan=0, swell=.72):
    # A small section, each bow changing direction at a slightly different time.
    dur = length(beat, beats)
    f = hz(key)
    t = clock(dur + .84)
    for side in (-1, 1):
        attack = rng.uniform(.72, 1.15)*swell
        amp = rise(t/attack)*(1-rise((t-dur+.04)/.86))
        amp *= .87 + .1*np.sin(3*t+rng.uniform(0, TAU)) + .11*np.sin(PI*t/dur)
        vib = np.sin(TAU*rng.uniform(4.35,5.3)*t + .48*np.sin(t*4))
        tuning = .00095*side + rng.normal(0, .0011) + .00098*np.sin(5*t+side)
        tuning += .0029*vib*rise(t/.61) - .0041*np.exp(-8*t)
        phase = TAU*f/SR*np.cumsum(1+tuning) + rng.uniform(0, TAU)
        voice = np.zeros_like(t)
        for h in range(1, min(int(5800/f), 22)):
            freq = f*h
            chest = .72+1.15*np.exp(-((freq-332)/176)**2)+.54*np.exp(-((freq-925)/245)**2)
            weight = chest*np.exp(-freq/2060)/h**1.24
            voice += weight*np.sin(phase*h+rng.uniform(0, TAU))
        voice += noise(t, 970, 4250)*.016
        place(beat, voice*vol*amp*.55, pan+.4*side, .6, rng.uniform(-.43,-.24))


def reed(beat, key, beats, level, slide=0):
    dur = length(beat, beats)
    t = clock(dur+.22)
    start = min(.176, dur*.31)
    env = rise(t/start)*(1-rise((t-.86*dur)/(.14*dur+.21)))
    breath = noise(t, 720, 3960)
    vib = np.sin(TAU*rng.uniform(4.63, 5.14)*t+.42*np.sin(t*5))
    air = env*(.87+.05*vib+.19*np.sin(PI*t/dur)+.025*noise(t, 4, 11))
    pitch = key+(.06*vib+.019*np.sin(10*t))*rise(t/.59)
    pitch += slide*np.exp(-t/.046)-.1*(1-env)
    phase = TAU/SR*np.cumsum(hz(pitch))
    pipe = np.sin(phase) + .24*air*np.sin(phase*2+.3) + .136*np.sin(phase*3+1.2)
    pipe += .071*air*np.sin(phase*4) + .029*np.sin(phase*5+.84)
    pipe += breath*(.027+.09*np.exp(-t*15))
    place(beat, level*air*pipe, .22, .72, -.033)


def chime(beat, key, vol):
    t = clock(5.7)
    wave = np.zeros_like(t)
    for ratio, gain in [(1, 1), (1.003, .28), (2.005,.31), (3.014,.08), (4.17,.043), (6.21,.022)]:
        wave += gain*np.sin(TAU*hz(key)*ratio*t)*np.exp(-1.06*t*ratio**.66)
    place(beat, wave*vol*rise(t/.014)*(1-rise((t-4.8)/.88)), .39, .96)


def drum(beat, level):
    t = clock(2.2)
    phase = TAU*55*(t-.011*np.exp(-t*18))
    drumhead = np.sin(phase)+.36*np.sin(phase*1.47)+.11*np.sin(phase*2.07)
    hand = .25*noise(t, 150, 820)*np.exp(-22*t)
    place(beat, level*rise(t/.018)*(hand+drumhead*np.exp(-3.3*t))*(1-rise(t-1.2)), .07, .32)


# Bass, broken chord, and the two upper bowed voices.
DM = (38, 45, 53, 57, 62, 65)
BB = (34, 41, 50, 57, 62, 65)
FC = (36, 41, 48, 57, 60, 65)
C = (36, 43, 52, 55, 60, 64)
AC = (36, 45, 52, 57, 60, 64)
GM = (43, 50, 53, 58, 62, 67)
AS = (33, 40, 48, 52, 57, 62)
DF = (41, 45, 50, 57, 62, 65)
CE = (40, 43, 48, 55, 60, 64)
FA = (33, 41, 48, 57, 60, 65)
F = (41, 48, 53, 57, 60, 65)
GD = (38, 43, 50, 55, 58, 62)
score = [
    DM, BB, FC, C, DM, AC, GM, AS,
    DF, CE, BB, FA, GM, DF, CE, AS,
    BB, C, DM, AC, BB, FA, GM, C,
    F, CE, GD, DM, BB, GM, AS, DM,
]
patterns = [
    [(0,1,.75), (1,2,.56), (2,3,.4), (4,4,.42)],
    [(0,1,.74), (1,2,.48), (3,3,.61), (4,2,.28)],
    [(0,1,.81), (1,2,.46), (2,3,.44), (3,4,.56), (5,2,.32)],
    [(0,1,.72), (1,3,.46), (3,2,.34)],
    [(0,1,.74), (1,2,.44), (2,3,.54), (3,4,.61), (4,3,.35), (5,2,.32)],
    [(0,1,.76), (1,2,.44), (2,3,.35), (3,5,.5), (4.5,4,.38), (5,3,.28)],
    [(0,1,.82), (1,3,.52), (2,4,.38), (3,2,.45), (4,3,.39), (5,4,.31)],
    [(0,1,.76), (.13,3,.46), (.24,4,.45)],
]
figures = [
    0,1,2,3, 2,0,1,7, 4,0,6,3, 5,4,2,7,
    4,6,5,0, 4,5,6,3, 0,2,1,7, 2,3,7,7
]


def silent_court():
    for bar, chord in enumerate(score):
        b = bar*6
        level = [.82, .94, 1, 1.04, 1.15, 1.17, .91, .78][bar//4]
        for pos, voice, weight in patterns[figures[bar]]:
            lute(b+pos, chord[voice], level*weight*rng.uniform(.88,1.09), -.34)
        bow(b, chord[0], 5.92, level*.29, .11)
        bow(b+.2, chord[3], 5.52, level*.087, -.17, .94)
        if 4 <= bar < 30:
            bow(b+.18, chord[4], 5.67, level*.081, .2, 1.13)
        if 15 <= bar <= 25:
            bow(b+.45, chord[5], 5.25, level*.058, -.24, 1.27)
        if 8 <= bar < 24:
            drum(b, .177 if bar >= 16 else .117)
            if bar % 4 in (1, 2):
                drum(b+3.05, .081)
            if bar in (11, 15, 19, 23):
                drum(b+5, .064)
    # Answer the low strings from the right, with a little space around each phrase.
    for bar, line in [
        (0, [(0.15,69), (3,65), (5,64), (6,62), (10.5,57)]),
        (2, [(1,60), (2,62), (3.07,65), (7,64), (9,60)]),
        (4, [(.13,69), (2,72), (3.12,69), (5,65), (6,64), (9,60)]),
        (6, [(.11,62), (2,65), (3,67), (5,65), (6.14,64), (9.1,57)]),
        (9, [(3,67), (4.5,64), (5,60)]),
        (11, [(1.5,60), (2,65), (4,69)]),
        (14, [(3.15,67), (5,64), (6,62), (9,61)]),
        (17, [(3,67), (4,72), (5,76)]),
        (19, [(2,64), (3,69), (4.5,72)]),
        (21, [(1.5,72), (3.1,69), (5,65)]),
        (23, [(0,67), (3.05,64), (4,62), (5,60)]),
        (24, [(.16,69), (3,65), (5,67), (6.07,64), (9,60)]),
        (26, [(.14,62), (2,58), (3,55), (5,57), (6.11,57)]),
        (28, [(0.16,65), (2,69), (3.08,72), (5,69), (6,67), (9,62)]),
        (30, [(.12,64), (3,61), (5,57), (6.13,62), (7.05,64), (9,57)]),
    ]:
        for pos, key in line:
            accent = 1 if pos%3 < .4 else .63
            lute(bar*6+pos, key, accent*(.92 if bar < 8 or bar >= 24 else .59), .14, 1.14)

    for bar, line in [
        (7, [(5,57,1), (6,62,3.8), (10,65,1), (11,64,.96), (12,60,3)]),
        (10, [(0,62,2.9), (3,65,1.93), (5,67,.95), (6,69,3.5)]),
        (12, [(.08,70,3.85), (4,69,1), (5,67,.93), (6,65,2.76), (9,62,2.43)]),
        (14, [(0,60,2.86), (3,62,2), (5,60,.84), (6,57,3.1)]),
        (15, [(5,64,.93), (6,65,2.66), (9,69,2.74), (12,67,4.1)]),
        (18, [(0,69,2.9), (3,72,2.1), (5,69,.9), (6,64,3.88)]),
        (20, [(0,65,2.82), (3,62,1.93), (5,64,.94), (6,65,3.83)]),
        (22, [(0,67,3.94), (4,65,.92), (5,62,.93), (6,60,2.7), (9,64,2.01)]),
        (24, [(0,65,5.18)]),
    ]:
        for pos, key, dur in line:
            dynamic = .152 if dur > 1 else .113
            reed(6*bar+pos, key, dur, dynamic*rng.uniform(.92, 1.06), -.34)
    for bar, pos, key, strength in [
        (0,.16,81,.05), (3,3,79,.035), (7,0,76,.041),
        (12,0,74,.037), (16,.11,77,.068), (18,3,84,.042),
        (22,0,79,.044), (24,0,81,.052), (27,.08,76,.032), (31,.14,74,.037)
    ]:
        chime(bar*6+pos, key, strength)


# The Long Watch. Each character holds for five seconds. Keep the same
# bow across common tones instead of rearticulating the chord on a pulse.
# The four voices are bass viol, tenor, alto and a high, airy harmonic.
voices = {
    'd': (38, 45, 57, 64),  # D open ninth
    'm': (38, 53, 57, 62),
    'b': (34, 50, 57, 65),
    'a': (33, 48, 57, 65),
    'c': (36, 52, 55, 62),
    'g': (43, 50, 58, 65),
    'l': (33, 52, 60, 64),
    'f': (41, 48, 57, 67),
    'e': (40, 48, 55, 64),
    's': (33, 52, 57, 62),
    'G': (43, 50, 59, 64),
    'C': (36, 52, 59, 67),
    'p': (38, 50, 55, 58),
    'F': (41, 50, 57, 62),
}
watch = (
    "ddbbacmmggll"
    "Febbffcggbdd"
    "GGCffemmlGGs"
    "bbaggcffemmb"
    "gppFccmmbssd"
)


def viol(at, beats, key, part, level):
    # Staggered bow changes, slow swells and a little independent pitch drift.
    dur = length(at, beats)
    fade = rng.uniform(1.64, 2.47)
    t = clock(dur + fade).astype('f')
    f = hz(key)
    start = rng.uniform(0, TAU)
    shape = rise(t/fade) * (1-rise((t-dur)/fade))
    shape *= .91 + .084*np.sin(t*.82 + start) + .044*np.sin(1.38*t-start)
    for side in (-1, 1):
        vibrato = np.sin(TAU*rng.uniform(4.1, 4.8)*t + .77*np.sin(t*2))
        drift = .0013*np.sin(t*rng.uniform(.92, 1.61)+start*side)
        drift += side*(.00072 + .00025*part) + vibrato*(.0012+.00023*part)
        phase = np.cumsum(1+drift, dtype='d')*(f/SR) + rng.random()
        # Interpolate one period of gently bowed string tone. The top
        # voice is mostly fundamental, like a stopped string harmonic.
        x = np.linspace(0, TAU, 4097)
        cycle = np.sin(x)
        for h in range(2, 21):
            body = .75 + .6*np.exp(-((h*f-340)/170)**2)
            weight = body*np.exp(-h*f/2250) / h**(1.16+.18*part)
            cycle += weight*np.sin(x*h+rng.uniform(0, TAU))
        index = (phase-np.floor(phase))*4096
        i = index.astype('i')
        signal = cycle[i] + (index-i)*(cycle[i+1]-cycle[i])
        pan = [.0, -.21, .23, -.09][part] + side*[.26, .45, .49, .66][part]
        place(at, signal*shape*level*.53, pan, .68+.11*part,
              -.5*fade + rng.uniform(-.39, .39))


def felt(at, key, level, pan):
    # Soft harp with two slightly different decay times, like a sympathetic string.
    t = clock(10.)
    freq = hz(key)
    wave = np.zeros_like(t)
    for h, gain in [(1, 1), (1.0024, .28), (2.0003, .41), (3.001, .19),
                    (4.0023, .107), (5.004, .029), (6.007, .041), (8.02, .013)]:
        phase = TAU*h*freq*t
        decay = (.31 + .21*h**1.25)*(freq/275)**.25
        wave += gain*np.sin(phase+rng.uniform(0, .45))*np.exp(-t*decay)
    env = rise(t/rng.uniform(.041, .083))*(1-rise((t-7)/3))
    place(at, level*wave*env, pan, 1.11, rng.uniform(-.046, .046))


def long_watch():
    assert len(watch) == 60
    for part, level in enumerate([.29, .149, .105, .064]):
        notes = [voices[ch][part] for ch in watch]
        for i, key in enumerate(notes):
            if key == notes[i-1]:
                continue
            count = 1
            while notes[(i+count) % len(notes)] == key:
                count += 1
            viol(i*12, count*12, key, part, level*rng.uniform(.91, 1.08))

    # One phrase per minute. Fragments of the menu's A–F–E–D line float
    # between the sustained parts, with long rests where only the bows move.
    for minute, phrase in enumerate([
        [(2,57), (6,64), (13,69), (27,65), (32,62), (49,60), (62,64),
         (78,57), (85,62), (102,65), (106,58), (127,60), (138,52)],
        [(1,57), (8,62), (15,60), (25,57), (42,50), (51,60), (56,65),
         (68,67), (84,62), (91,58), (109,57), (120,52), (123,57), (134,64)],
        [(9,62), (15,59), (28,55), (31,60), (39,64), (52,60), (56,55),
         (73,53), (76,57), (82,65), (99,64), (112,59), (116,62), (133,57)],
        [(1,50), (5,57), (16,65), (28,60), (44,62), (49,58), (63,55),
         (66,60), (78,69), (91,65), (98,64), (114,62), (139,57)],
        [(3,58), (18,55), (33,50), (46,57), (51,60), (67,55), (79,57),
         (83,65), (101,62), (117,57), (120,52), (134,50)],
    ]):
        for j, (offset, key) in enumerate(phrase):
            level = rng.uniform(.099, .175) * (220/hz(key))**.21
            felt(144*minute+offset, key, level, -.34 if j%3 else .35)

    # A distant answering viola rises out of the ensemble every few phrases.
    for at, key, beats in [(35, 62, 9), (71, 65, 14), (86, 64, 6), (93, 62, 9),
                           (176, 62, 10), (202, 65, 9), (213, 64, 8), (223, 62, 12),
                           (302, 67, 11), (313, 64, 9), (348, 60, 11), (359, 57, 10),
                           (412, 62, 15), (464, 65, 9), (476, 62, 8), (484, 55, 10),
                           (509, 60, 10), (532, 62, 17), (593, 62, 14), (614, 65, 8),
                           (643, 64, 10), (658, 60, 10), (692, 62, 8)]:
        viol(at, beats, key, 2, .069)


def flute(at, beats, key, level, pan):
    """Soft wood flue, with a little more air at the start of each breath."""
    duration = length(at, beats)
    onset = min(duration*.45, rng.uniform(1.05, 2.1))
    release = min(duration*.6, 2.35)
    t = clock(duration+release).astype('f')
    breath = rise(t/onset) * (1-rise((t-duration)/release))
    breath *= .86+.09*np.sin(t*1.41)+.07*np.sin(t*2.72)
    drift = .0012*np.sin(t*2.3)+.0016*np.sin(t*28.1)*rise(t/1.67)
    drift -= .005*np.exp(-3*t)
    phase = (hz(key)/SR)*np.cumsum(1+drift, dtype='d')
    phase = ((phase-np.floor(phase))*TAU).astype('f')
    tone = np.sin(phase)+.27*np.sin(2*phase+.3)+.116*np.sin(3*phase+1.)
    tone += breath*(.048*np.sin(4*phase)+.034*np.sin(5*phase+.62))
    air = noise(clock(2.**19/SR), 720, 3450)
    tone += np.resize(air,len(t))*(.025+.054*np.exp(-2*t))
    place(at, tone*breath*level, pan, 1.03, -.45*onset)


def ripple(at, key, strength, pan):
    # A soft struck wire and two sympathetic strings. The high modes die
    # quickly and leave a quieter, slowly beating pair of fundamentals.
    t = clock(11.).astype('f')
    f = hz(key)
    wave = np.zeros_like(t)
    for ratio, weight, damping in [(1., .81, .39), (1.0021, .33, .31),
                                   (2.0006, .49, .68), (3.002, .28, 1.36),
                                   (4.018, .119, .91), (5.07, .051, 2.8),
                                   (6.123, .034, 2.2)]:
        decay = damping*(f/360)**.29
        wave += weight*np.sin(TAU*f*ratio*t+rng.random())*np.exp(-decay*t)
    wave *= rise(t/rng.uniform(.017,.042))*(1-rise((t-7.)/4.))
    place(at, wave*strength*(330/f)**.25, pan, .91, rng.uniform(-.04,.04))


def lanterns():
    # Six 50-second stanzas. A D pedal opens onto F major, with a brighter
    # Lydian fourth in the middle. Each row voices bass, tenor, alto and top.
    # The first and last measures share the open D/A/E of The Long Watch.
    d = (38, 45, 52, 62)
    dm = (38, 53, 57, 64)
    f = (41, 48, 57, 64)
    fa = (33, 48, 53, 60)
    bb = (34, 50, 57, 65)
    g = (43, 50, 58, 65)
    c = (36, 52, 55, 62)
    ce = (40, 48, 55, 64)
    a = (33, 52, 57, 60)
    sus = (33, 52, 57, 62)
    ly = (41, 48, 59, 64)
    em = (40, 50, 55, 59)
    gm = (43, 50, 59, 64)
    harmony = [
        d, dm, bb, f, ce, c,
        f, fa, bb, g, dm, sus,
        dm, c, gm, ly, ce, em,
        gm, a, f, ce, c, sus,
        bb, fa, g, bb, c, f,
        ce, dm, bb, g, sus, d,
    ]
    # The high voice is a pipe, the other three are bowed. Hand off
    # common tones without beginning a new bow at every measure.
    for part, level in enumerate([.186, .128, .083, .065]):
        for i, key in enumerate(row[part] for row in harmony):
            if harmony[i-1][part] == key:
                continue
            count = 1
            while harmony[(i+count) % len(harmony)][part] == key:
                count += 1
            if part == 3:
                flute(i*20, count*20, key, level, .17)
            else:
                viol(i*20, count*20, key, part, level*rng.uniform(.89, 1.06))

    # Broken reflections of the upper voice on opposite sides of the hall.
    # The spacing opens out as the harmony darkens, then gathers again.
    figures = [
        [(2,57),(5,64),(11,69)], [(1,65),(6,64),(14,57)],
        [(3,50),(5,57),(9,62),(15,69)], [(0,60),(8,64),(11,65)],
        [(5,55),(9,60)], [(1,62),(4,67),(13,64)],

        [(1,53),(4,60),(7,69),(16,67)], [(0,65),(8,60)],
        [(3,57),(6,62),(11,65),(14,72)], [(1,70),(6,65),(14,62)],
        [(2,57),(7,64),(13,65)], [(5,64),(12,57)],

        [(4,53),(9,57),(12,64)], [(1,55),(13,62)],
        [(2,59),(6,67),(16,64)], [(4,60),(8,64),(11,71)],
        [(0,67),(9,60)], [(5,55),(11,59),(16,62)],

        [(1,50),(4,59),(7,62),(15,67)], [(3,60),(9,64),(12,69)],
        [(4,72),(12,69)], [(1,67),(4,64),(8,60),(15,55)],
        [(6,60),(11,62)], [(4,57),(8,64),(14,62)],

        [(2,50),(5,57),(10,65),(13,69)], [(3,60),(7,65),(15,67)],
        [(0,58),(6,62),(12,69)], [(4,65),(12,62)],
        [(1,55),(4,60),(7,64),(14,62)], [(0,60),(9,57),(15,53)],

        [(4,55),(8,60),(14,67)], [(2,65),(9,64),(13,57)],
        [(3,62),(8,57)], [(1,55),(7,62),(12,65)],
        [(3,64),(11,57)], [(0,50),(6,57),(10,64)],
    ]
    assert len(figures) == len(harmony) == 36
    for bar, notes in enumerate(figures):
        for n, (offset, key) in enumerate(notes):
            level = [.196,.14,.158,.098][n]*rng.uniform(.9,1.06)
            ripple(bar*20+offset,key,level,[-.29,.23,-.12,.42][n])
    for at, key, beats in [(48,69,13), (63,67,12), (78,64,9), (167,65,15),
                           (183,62,12), (201,57,14), (271,67,8), (280,69,13),
                           (301,71,10), (314,69,8), (322,67,15), (411,72,9),
                           (421,67,13), (437,64,10), (517,65,16), (539,62,14),
                           (560,60,14), (584,57,12), (644,62,19), (670,57,12)]:
        flute(at, beats, key, .039, -.32)


def choir(at, beats, key, level, pan, openness):
    """Wordless paired voices. Move from a closed vowel toward an open one."""
    duration = length(at, beats)
    fade = min(duration*.56, rng.uniform(2.3, 3.9))
    t = clock(duration+fade).astype('f')
    f = hz(key)
    env = rise(t/fade)*(1-rise((t-duration)/fade))
    mouth = openness*env*(.72-.24*np.cos(t*.79))
    x = np.linspace(0,TAU,4097)
    for side in (-1,1):
        # Interpolate vowel spectra at a common phase so the pitch stays put.
        closed = np.sin(x)
        opened = .8*closed
        scale = rng.uniform(.91,1.13)
        for h in range(2, min(29,int(6200/f))):
            freq = f*h/scale
            wave = np.sin(h*x + rng.uniform(-.33,.33))/h**1.43
            closed += wave*(.43+1.82*np.exp(-((freq-342)/136)**2)
                            +.92*np.exp(-((freq-854)/171)**2))
            opened += wave*(.52+2.19*np.exp(-((freq-608)/166)**2)
                            +1.82*np.exp(-((freq-1140)/242)**2)
                            +.79*np.exp(-((freq-2450)/325)**2))
        vibrato = np.sin(t*rng.uniform(26.,31.)+np.sin(t*1.67))
        pitch = 1.+side*.00177 + .0022*np.sin(t*1.25+side) + .0028*env*vibrato
        pitch -= .009*np.exp(-t*2.5)
        phase = np.cumsum(pitch,dtype='d')*(f/SR) + rng.random()
        index = (phase-np.floor(phase))*4096
        i = index.astype('i')
        blend = index-i
        a = closed[i] + blend*(closed[i+1]-closed[i])
        b = opened[i] + blend*(opened[i+1]-opened[i])
        tone = a + mouth*(b-a)
        gain = (.84+.14*np.sin(t*1.03+side)+.04*vibrato)*env
        place(at, gain*tone*level*.51, pan+.38*side, 1.04, -.5*fade+rng.uniform(-.46,.46))


def stone_and_sky():
    # Alternating lengths let the voices answer without a metrical pulse.
    # A low viol and three vowel parts. The third stanza rises into Dorian,
    # the fifth falls back through a long G minor cadence.
    stanzas = [
        [(28,38,45,52,62), (23,38,50,57,65), (18,36,48,55,64),
         (32,34,50,53,62), (19,33,45,52,62)],
        [(20,43,50,58,62), (17,41,48,57,65), (26,36,52,55,62),
         (20,38,50,57,65), (37,33,48,52,64)],
        [(27,38,45,53,62), (25,43,50,59,64), (21,36,48,55,67),
         (18,40,50,55,64), (29,38,45,53,62)],
        [(19,41,48,57,65), (24,40,48,55,67), (34,33,48,57,64),
         (21,36,43,52,60), (22,38,45,53,62)],
        [(25,34,41,53,62), (29,43,50,58,65), (19,41,48,57,60),
         (29,38,50,55,58), (18,33,45,52,60)],
        [(23,38,45,53,62), (19,36,48,55,64), (32,34,50,57,65),
         (22,33,45,52,62), (24,38,45,52,62)],
    ]
    at = 0
    for scene, chords in enumerate(stanzas):
        assert sum(chord[0] for chord in chords) == 120
        for i, (beats, bass, tenor, alto, high) in enumerate(chords):
            # Thinner at either end so two scores can share the bass in a dissolve.
            colour = [.33, .58, .89, .71, .49, .31][scene]
            viol(at, beats, bass, 0, .228 if scene in (2,3) else .245)
            choir(at, beats, tenor, .184, -.13, colour)
            choir(at+.29, beats, alto, .134, .18, colour*.8)
            if (scene,i) in [(0,0), (1,4), (3,3), (4,4), (5,4)]:
                flute(at+1, beats-2, high, .055, .24)
            else:
                choir(at-.6, beats, high, .082, -.21, colour)
            at += beats

    # A low woodwind in the gaps, then a high solo against the wider vowels.
    for at, key, beats in [
        (18,57,11), (35,53,10), (48,52,9), (68,50,20), (96,53,12),
        (124,55,11), (137,57,15), (160,60,12), (174,55,9), (195,53,11),
        (220,57,12), (253,62,13), (268,64,11), (281,67,13),
        (296,72,11), (309,67,12), (333,65,14), (347,62,9),
        (372,69,11), (384,67,10), (399,64,19), (430,60,9), (445,55,13),
        (476,57,14), (500,58,11), (513,62,13), (535,60,10), (548,57,9),
        (570,55,10), (585,52,12), (620,57,12), (633,55,12), (649,53,17),
        (680,52,11), (693,50,14),
    ]:
        flute(at, beats, key, .068 if key<62 else .04, .32)

    # Individual bows answer from the opposite side of the room.
    for at, key, beats in [(64,48,16), (111,52,10), (152,53,9), (183,50,11),
                           (228,48,10), (258,50,23), (320,52,12), (371,53,11),
                           (416,48,14), (450,50,10), (486,50,15), (533,53,18),
                           (573,50,9), (605,45,12), (664,50,14)]:
        viol(at, beats, key, 1, .065)


def room(ambient):
    # Circular convolution keeps the reverb audible across the loop point.
    stretch = 1.76 if ambient else 1.
    t = clock(4.8*stretch)
    f = np.fft.rfftfreq(N, 1/SR)
    eq = (1-np.exp(-(f/40)**4))**.5 * (1+.28*np.exp(-((f-2400)/1830)**2))
    for side in (0, 1):
        ir = (noise(t, 125, 6200)*np.exp(-t*3.97/stretch)
              + noise(t, 103, 2180)*np.exp(-t*2.13/stretch))
        ir *= rise((t-.021)/.068)
        ir *= .77/np.linalg.norm(ir)
        for dt, weight in [(.021,.31), (.037,.24), (.052,.18), (.086,.17), (.126,.11)]:
            ir[round((dt+rng.uniform(0, .011))*SR)] += weight
        source = send[:, side]*.62 + send[:, 1-side]*.38
        wet = np.fft.rfft(source)*np.fft.rfft(ir, N)
        mix[:, side] = np.fft.irfft(eq*(np.fft.rfft(mix[:, side])+wet), N)


def write(track, path, title, codec):
    subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR),
                    "-ac", "2", "-i", "-", "-metadata", "title="+title,
                    "-metadata", "album=Warbanner Chess", *codec, str(path)],
                   input=track.astype("<f4").tobytes(), check=True)


def finish(master, score, title, gain_db):
    f = np.fft.rfftfreq(len(master), 1/SR)
    db = 5.6*f**2/(f**2 + 1300**2) - 2.2*np.exp(-((f-275)/159)**2)
    for channel in (0, 1):
        master[:, channel] = np.fft.irfft(np.fft.rfft(master[:, channel])*10**(db/20))
    master *= .121/np.sqrt(np.mean(master**2))
    print(title, "peak, RMS", np.max(abs(master)), np.mean(master**2)**.5)
    # Leave headroom for the quiet piece movements at unity player gain.
    write(master*10**(gain_db/20), ROOT/"assets"/(score.__name__+".ogg"), title,
          ["-c:a", "libvorbis", "-q:a", "7"])
    if (ROOT/".preview").is_dir():
        # Fade only the listening copy. The game loops the full tails.
        end = clock(4.)
        master[-len(end):] *= (1-rise(end/4))[:, None]
        master[:4410] *= rise(clock(.1)/.1)[:, None]
        write(master, ROOT/".preview"/(title+".mp3"), title,
              ["-c:a", "libmp3lame", "-b:a", "256k"])


if __name__ == "__main__":
    ffmpeg = sys.argv[1] if len(sys.argv) > 1 else "ffmpeg"
    for piece, title, duration, seed, gain_db in [
        (silent_court, "The Silent Court", 80, 2743, -18),
        (long_watch, "The Long Watch", 300, 1098, -21),
        (lanterns, "Lanterns on the Water", 300, 7812, -21),
        (stone_and_sky, "Stone and Sky", 300, 2147, -21),
    ]:
        if sys.argv[2:] and piece.__name__ not in sys.argv[2:]:
            continue
        N = SR * duration
        rng = np.random.default_rng(seed)
        mix = np.zeros((N, 2))
        send = np.zeros_like(mix)
        piece()
        room(piece != silent_court)
        finish(np.tanh(mix * (.127/np.sqrt(np.mean(mix**2)))), piece, title, gain_db)
