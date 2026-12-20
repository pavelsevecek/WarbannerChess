"""Render the check and result cues for Warbanner Chess with NumPy and FFmpeg."""

from pathlib import Path
import subprocess
import sys

import numpy as np

RATE = 44100
TAU = 2 * np.pi
ROOT = Path(__file__).resolve().parents[1]


def time(length):
    return np.arange(round(length * RATE)) / RATE


def hz(key):
    return 440 * 2 ** ((key - 69) / 12)


def rise(x):
    return .5 - .5 * np.cos(np.pi * np.clip(x, 0, 1))


def noise(t, low, high):
    f = np.fft.rfftfreq(len(t), 1 / RATE)
    spectrum = np.fft.rfft(rng.standard_normal(len(t)))
    shape = (1 - np.exp(-(f / low)**2)) * np.exp(-(f / high)**2)
    signal = np.fft.irfft(spectrum * shape, len(t))
    return signal / signal.std()


def add(start, signal, pan=0):
    pos = round(start * RATE)
    length = min(len(signal), len(mix) - pos)
    mix[pos:pos+length] += signal[:length, None] * np.sqrt([1-pan, 1+pan])


def brass(onset, key, length, power, pan, mellow=False):
    # Stagger the players. A soft lip attack settles into pitch and opens up
    # the upper partials. Only the longer notes develop vibrato.
    t = time(length + .19)
    attack = rng.uniform(.022, .043) * (1.5 if mellow else 1)
    lift = rise(t / attack)
    tongue = 1 + .24 * np.exp(-((t-attack)/.046)**2)
    air = lift * tongue * (1 - rise((t-length)/min(.17, length*.58)))
    air *= .83 + .17 * np.exp(-3*t) + .035 * np.sin(t*15)
    pitch = hz(key) * 2**(rng.normal(0, 4)/1200)
    vibrato = .003 * rise((t-.16)/.42) * np.sin(TAU*rng.uniform(4.6, 5.6)*t)
    phase = rng.uniform(0, TAU) + TAU*pitch/RATE * np.cumsum(
        1 - .032*np.exp(-t/.022) + vibrato + .0014*np.sin(13*t))
    # Different bell resonances for the trumpets and lower horns.
    center = 530 if mellow else 1240
    tone = np.zeros_like(t)
    for n in range(1, min(19, int(8000/pitch))):
        resonance = np.exp(-((n*pitch-center)/(.68*center))**2)
        strength = (.66 + 1.22*resonance) / n**.81
        brightness = (.25 + .75*air) ** (n*.46)
        tone += strength * brightness * np.sin(n*phase - .05*n*n)
    add(onset + rng.uniform(0, .019), power*air*tone, pan)


def chord(start, length, keys, power):
    # Close pairs of bells in the upper parts, wider and darker low brass.
    for i, key in enumerate(keys):
        for side in [-1, 1]:
            brass(start, key, length, power*[1., .61, .58, .92][i],
                  side*(.25+.13*i), i >= 2)


def drum(start, key, level):
    t = time(1.55)
    phase = TAU*hz(key)*(t - .009*np.exp(-t*30))
    skin = np.sin(phase) + .46*np.sin(1.503*phase) + .19*np.sin(1.98*phase)
    mallet = noise(t, 135, 1700)*np.exp(-65*t)
    add(start, level*rise(t/.007)*(skin*np.exp(-4*t)+.5*mallet), -.1)


def shimmer(start, strength, low, high, length, attack):
    t = time(length)
    for pan in [-.84, .84]:
        breath = rise(t/attack) * np.exp(-4*np.maximum(t-attack, 0)/length)
        add(start, strength*breath*noise(t, low, high), pan)


def bell(start, pitch, gain, partials, decay, pan=0):
    t = time(decay * 6)
    note = np.zeros_like(t)
    for ratio, weight in partials:
        note += weight*np.sin(TAU*pitch*ratio*t) * np.exp(-t*ratio**.58/decay)
    add(start, gain*note*rise(t/.006), pan)


def victory():
    # D major. The first downbeat lands as the title locks into place.
    for start, length, keys, power in [
        (.00, .145, [69, 64, 57, 45], .62),
        (.215, .064, [69, 64, 57, 45], .6),
        (.322, .064, [69, 64, 57, 45], .68),
        (.43, .56, [74, 69, 66, 50], 1.0),
        (1.075, .16, [78, 74, 69, 54], .76),
        (1.29, .27, [76, 73, 69, 52], .83),
        (1.61, .14, [73, 69, 64, 45], .7),
        (1.825, 1.24, [74, 69, 66, 50], 1.0),
    ]:
        chord(start, length, keys, power)
    for at, key, weight in [
        (.005, 45, 1.03), (.24, 45, .43), (.33, 45, .68), (.44, 38, 1.9),
        (1.295, 45, .92), (1.62, 45, .62), (1.73, 45, .78), (1.84, 38, 2.3)
    ]:
        drum(at, key, weight*1.22)
    for at, weight in [(.44, 1), (1.84, 1.15)]:
        shimmer(at-.32, .19*weight, 800, 7600, .61, .31)
        shimmer(at, .36*weight, 3500, 13900, 2.25, .022)
        bell(at, hz(74), .37, [(1,1), (2.01,.36), (3.02,.21), (4.21,.13)], .54)
    for i, key in enumerate([78, 81, 86, 90]):
        bell(2.17+i*.124, hz(key), .40, [(1,1), (2.02,.16), (3.97,.04)], .4, (i-1.5)*.38)


def defeat():
    # Slow, falling strings over a D pedal, with a cracked bronze toll.
    shimmer(0, .16, 95, 1050, 3.5, .79)
    shimmer(.25, .048, 1600, 5200, 2.8, .64)
    for key, fall, gain in [(26, 0, .78), (38, 0, .72), (45, -1, .4),
                            (53, -1, .31), (57, -1, .22), (65, -1, .14)]:
        t = time(4.8)
        for pan in [-.72, .72]:
            tuning = key + fall*rise((t-.62)/1.48) + rng.normal(0, .052)
            tuning += .037*np.sin(TAU*t*rng.uniform(3.6, 4.4))
            phase = TAU/RATE*np.cumsum(hz(tuning)) + rng.uniform(0, TAU)
            bow = rise(t/.67)*(1-rise((t-1.62)/2.59))
            body = np.sin(phase) + .42*np.sin(2*phase) + .26*np.sin(3*phase)
            add(0, gain*bow*(body+.12*np.sin(5*phase)), pan)
    drum(.085, 33, 1.05)
    drum(.935, 36, 2.3)
    bronze = [(.5, .46), (1, 1), (1.008, .24), (1.196, .61), (1.51, .4),
              (2.01, .58), (2.63, .25), (3.01, .27), (4.09, .22), (5.3, .14)]
    bell(.083, hz(50), .49, bronze, .89, -.3)
    bell(.94, hz(38), .96, bronze, .99, .25)
    shimmer(.94, .22, 280, 4500, .36, .008)


def draw():
    # One felt mallet on a damped bar, with no major or minor third.
    bell(.09, hz(65), .77, [(1, 1), (2, .24), (3.99, .12), (6.31, .045)], .28)
    shimmer(.085, .045, 420, 2400, .105, .007)


def puzzle_chime(second_key, decay):
    partials = [(.5, .24), (1, 1), (2.005, .18), (3.98, .06), (5.43, .025)]
    bell(0, hz(74), .83, partials, .063, -.12)
    bell(.104, hz(second_key), 1, partials, decay, .12)


def puzzle_success():
    # Rise a fifth and let the higher bar ring.
    puzzle_chime(81, .094)


def puzzle_mistake():
    # Drop a tritone and damp the second tap for a quick retry.
    puzzle_chime(68, .073)


def check():
    # A heavy beater hits the skin. The initial tension quickly settles.
    t = time(1.3)
    phase = TAU*hz(36)*(t - .012*np.exp(-34*t))
    skin = np.zeros_like(t)
    for ratio, weight, decay in [(1, 1, 4.9), (1.59, .61, 6.3), (2.14, .49, 8),
                                 (2.32, .33, 10), (2.91, .35, 13), (4.17, .24, 20),
                                 (5.36, .16, 28), (7.81, .1, 39)]:
        skin += weight*np.sin(ratio*phase)*np.exp(-decay*t)
    strike = .62*noise(t, 180, 2300)*np.exp(-85*t)
    add(0, rise(t/.003)*(skin+strike))
    # The lower head answers through the shell, just behind the impact.
    drum(.012, 29, .66)


def hall(t, amount, decay):
    # Stereo early reflections and a progressively darker diffuse tail.
    length = 2**(2*len(t)-1).bit_length()
    dry = np.fft.rfft(mix.mean(axis=1), length)
    for channel in (0, 1):
        impulse = (noise(t, 75, 7100)*np.exp(-9*t/decay) +
                   noise(t, 45, 2100)*np.exp(-6*t/decay))
        impulse *= rise((t-.025)/.063)
        impulse /= np.linalg.norm(impulse)
        for delay, level in [(.023,.28), (.045,.25), (.071,.16)]:
            impulse[round((delay+rng.uniform(0,.012))*RATE)] += level
        room = np.fft.rfft(impulse, length)*dry
        mix[:,channel] += amount*np.fft.irfft(room, length)[:len(t)]


if __name__ == "__main__":
    ffmpeg = sys.argv[1] if len(sys.argv) > 1 else "ffmpeg"
    for score, duration, wet, decay, level in [
        (victory, 4.93, .49, 2.46, .32),
        (defeat, 4.96, .55, 3.45, .32),
        (draw, 1.85, .23, 1.1, .166),
        (puzzle_success, .54, .14, .35, .105),
        (puzzle_mistake, .54, .14, .35, .105),
        (check, 1.38, .25, 1.48, .31),
    ]:
        if len(sys.argv) > 2 and score.__name__ not in sys.argv[2:]:
            continue
        rng = np.random.default_rng(193)
        t = time(duration)
        mix = np.zeros((len(t), 2))
        score()
        hall(t, wet, decay)
        mix = np.tanh(mix * (1.3 / np.max(np.abs(mix)))) * level
        mix *= rise((duration-t)/.49)[:, None]
        print(score.__name__, 'peak', np.abs(mix).max(), 'rms', np.mean(mix**2)**.5)
        subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(RATE),
                        "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "6",
                        str(ROOT / "assets" / (score.__name__ + ".ogg"))],
                       input=mix.astype("<f4").tobytes(), check=True)
