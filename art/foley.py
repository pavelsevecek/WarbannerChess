"""Mix movement and attack sounds for Warbanner Chess. See README for the two Kenney CC0 packs."""

from functools import lru_cache
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

import numpy as np

RATE = 44100
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def band(wave, low, high):
    """Roll off sub-bass and distant high frequencies without shifting contacts."""
    f = np.fft.rfftfreq(len(wave), 1 / RATE)
    response = (1 - np.exp(-(f/low)**2)) * np.exp(-(f/high)**2)
    return np.fft.irfft(np.fft.rfft(wave)*response, len(wave))


def decode(data):
    pcm = subprocess.check_output([ffmpeg, "-loglevel", "error", "-i", "-", "-ac", "1",
                                   "-ar", str(RATE), "-f", "f32le", "-"], input=data)
    return np.frombuffer(pcm, dtype="<f4")


@lru_cache(None)
def sample(name):
    return decode(recordings[name])


class Cue:
    def __init__(self, seconds):
        self.t = np.arange(round(seconds*RATE)) / RATE
        self.stereo = np.zeros((len(self.t), 2))

    def layer(self, wave, start, gain, pan=0):
        offset = round(start*RATE)
        count = min(len(wave), len(self.t)-offset)
        self.stereo[offset:offset+count] += wave[:count, None] * gain * np.sqrt([1-pan, 1+pan])

    def sound(self, name, start, gain, speed=1., low=100, high=7800, trim=0., length=None, pan=0):
        raw = sample(name)
        stop = min(len(raw), (trim+length)*RATE) if length else len(raw)
        wave = np.interp(np.arange(trim*RATE, stop, speed), np.arange(len(raw)), raw)
        wave = band(wave, low, high)
        wave[:30] *= np.linspace(0, 1, 30)
        fade = min(len(wave), 1000)
        wave[-fade:] *= np.linspace(1, 0, fade)
        self.layer(wave/np.max(np.abs(wave)), start, gain, pan)

    def brush(self, center, width, low, high, gain, pan=0):
        # Diffuse friction under a sole or cloth, with no pitched resonances.
        noise = band(rng.standard_normal(len(self.t)), low, high)
        envelope = np.exp(-.5*((self.t-center)/width)**2)
        self.layer(envelope*noise/noise.std(), 0, gain, pan)

    def swing(self, contact, duration, pitch, direction, strength):
        # The edge approaches quickly and drops in pitch as it passes the camera.
        for pos, freq, gain in [(-.72, 570, .07), (-.35, 1230, .17),
                                (-.16, 2690, .19), (.13, 1170, .13), (.36, 420, .075)]:
            self.brush(contact+pos*duration, duration*.265, freq*pitch*.47, freq*pitch,
                       strength*gain, direction*pos*.7)

    def render(self, name, level, contact=None):
        # Keep transient detail and just a few early outdoor reflections.
        mono = self.stereo.mean(axis=1)
        for ear in (0, 1):
            for delay, strength in [(.014, .09), (.032, .055), (.059, .033)]:
                n = round(RATE*delay*rng.uniform(.82, 1.15))
                self.stereo[n:,ear] += mono[:-n]*strength
        if contact is not None:
            # Each recording has a different lead-in. Pin the strike's transient
            # to the frame where the weapon connects, keeping the wind-up intact.
            frame = round(contact*RATE)
            radius = round(.065*RATE)
            window = self.stereo[frame-radius:frame+radius].mean(axis=1)
            shift = radius - np.argmax(np.abs(window))
            self.stereo = np.roll(self.stereo, shift, axis=0)
            if shift > 0:
                self.stereo[:shift] = 0
            elif shift < 0:
                self.stereo[shift:] = 0
        self.stereo *= np.minimum(1, np.minimum(self.t/.002, (self.t[-1]-self.t)/.034))[:,None]
        self.stereo *= level/np.max(np.abs(self.stereo))
        subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(RATE),
                        "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "6",
                        str(ASSETS / (name+".ogg"))], input=self.stereo.astype("<f4").tobytes(), check=True)


def steps(i):
    grass = f"footstep_grass_00{i}"
    sole = f"footstep_carpet_00{i}"
    leather = ["handleSmallLeather", "dropLeather", "handleSmallLeather2"][i]

    # The pawn rolls from heel to toe on loose turf.
    step = Cue(.33)
    step.sound(grass, .004, .63, .82, 145, 3900)
    step.sound(sole, .049, .41, .79, 155, 3000)
    step.sound(f"footstep0{[5,3,6][i]}", .014, .28, .92, 200, 2900)
    step.sound(leather, .018, .16, 1.04, 550, 4000)
    step.sound(f"footstep_snow_00{i}", .055, .13, 1.17, 520, 4300)
    step.render(f"boot{i+1}", .072)

    # A soft sole under the bishop's long trailing robe.
    step = Cue(.4)
    step.sound(sole, .005, .63, .94, 145, 2800)
    step.sound(grass, .027, .3, .86, 175, 3200)
    step.sound(f"cloth{i+1}", .012, .27, .87, 370, 3200, length=.27)
    step.brush(.126, .071, 400, 2400, .031)
    step.render(f"robe{i+1}", .058)

    # The queen has a lighter heel and a leather scabbard on her back.
    step = Cue(.32)
    step.sound(f"footstep0{[3,4,9][i]}", 0, .37, 1.12, 245, 2900)
    step.sound(grass, .012, .48, 1.15, 230, 4900)
    step.sound(leather, .023, .2, 1.09, 550, 3900)
    step.render(f"queen_step{i+1}", .062)

    # The king's slower gait carries a heavy trailing mantle.
    step = Cue(.28)
    step.sound(f"footstep0{i}", 0, .57, .79, 140, 2450)
    step.sound(sole, .004, .8, .72, 125, 2900)
    step.sound(f"cloth{i+1}", .032, .16, .68, 370, 2750, trim=.035, length=.15)
    step.sound(grass, .027, .33, .71, 180, 2650)
    step.brush(.063, .033, 290, 1850, .051)
    step.render(f"king_step{i+1}", .065)

    # One pair of hooves on earth. Short, dull shoe edges sit over the soil.
    trot = Cue(.34)
    toe = [.041, .051, .038][i]
    for at, ratio in [(0., .89), (toe, .72)]:
        trot.sound(f"impactWood_light_00{i}", at, .53, ratio, 330, 3450)
        trot.sound(f"footstep0{[1,7,2][i]}", at, .52, ratio, 150, 3000, trim=.014)
        trot.sound(grass, at+.004, .39, .71, 190, 4550)
    trot.sound("clothBelt", .085, .033, .85, 760, 5000, trim=.058, length=.15)
    trot.render(f"hoof{i+1}", .087)

    # Timber under load, with the axle creak low in the rolling gravel.
    roll = Cue(.52)
    roll.brush(.218, .122, 104, 355, .088)
    roll.sound(f"footstep_snow_00{i}", .004, .21, .55, 230, 2200)
    roll.sound(f"creak{i+1}", .074, .046, .31, 220, 950, trim=[.09,.083,.042][i], length=.084)
    # The axle binds in short, irregular bursts as the load shifts.
    for at in [.012, .17, .261]:
        roll.sound(f"impactPlank_medium_00{i}", at, .35, rng.uniform(.72,.95), 130, 1700)
        for j in range(5):
            at += rng.uniform(.008,.024)
            roll.sound(f"impactWood_light_00{i}", at, rng.uniform(.05,.21), 1.16, 480, 2900)
    roll.render(f"wheel{i+1}", .068)


def attacks():
    # All tracks start with the attack animation. Times are in seconds at 30 fps.
    for name, contact, duration, pitch, direction, level in [
        ("steel", 17/30, .156, 1.35, 1, .238),
        ("mounted_cut", 24/30, .217, 1.08, -1, .264),
        ("staff", 18/30, .205, .73, 1, .235),
        ("ram", 21/30, .24, .54, 1, .285),
        ("greatsword", 38/30, .273, .87, -1, .285),
        ("scepter", 22/30, .167, .83, 1, .243),
        ("bow_shot", 24/30, .193, 1.74, 1, .264),
    ]:
        cue = Cue(2.65 if name=="greatsword" else contact+.49)
        strength = {"ram": .32, "staff": .56, "scepter": .46}.get(name, .74)
        cue.swing(contact, duration, pitch, direction, strength)
        if name=="ram":
            cue.sound("clothBelt2", .085, .09, .67, 310, 4200, length=.32)
            cue.sound("impactWood_medium_001", .39, .18, .83, 200, 2700)
            cue.sound("impactPlank_medium_002", contact, .94, .7, 75, 5700)
            cue.sound("chop", contact-.031, .73, .96, 140, 6100, trim=.02)
            cue.sound("impactWood_heavy_004", contact+.061, .58, .73, 100, 3000)
            cue.sound("beltHandle1", contact+.083, .093, .61)
            cue.sound("impactPlank_medium_001", contact+.118, .2, .9)
        elif name=="bow_shot":
            # The archer draws, releases on frame 17 and hits seven frames later.
            release = 17/30
            cue.sound("cloth2", .05, .056, .94, 300, 3500)
            cue.sound("creak3", .263, .047, .62, 280, 3100, length=.18)
            cue.sound("impactWood_light_002", release, .65, 1.27, 470, 6900)
            cue.brush(release+.008, .006, 1700, 8600, .068)
            # String tension falls rapidly after the nock leaves the bow.
            t = cue.t[:round(RATE*.23)]
            phase = 2*np.pi*161*(t+.007*(1-np.exp(-t/.015)))
            for harmonic, gain in [(1,.23),(2,.21),(3,.16),(5,.12),(8,.08)]:
                wave = np.sin(phase*harmonic)*np.exp(-t*(16+2*harmonic))
                cue.layer(wave, release, gain, -.12)
            cue.sound("impactWood_medium_003", contact-.002, .53, .94, 100, 6000)
            cue.sound("impactPunch_medium_002", contact-.01, .55, .88, 90, 3600, trim=.031)
            cue.sound("chop", contact-.023, .34, 1.21, 500, 7900, trim=.026)
        elif name=="staff":
            cue.sound("cloth2", .155, .12, 1.1)
            cue.sound("chop", contact-.037, 1.18, 1.12, 175, 6100, trim=.01)
            cue.sound("impactWood_medium_003", contact, .98, .87, 150, 3600)
            cue.sound("impactPlank_medium_004", contact-.014, .49, 1.26, 530, 6300)
        elif name=="scepter":
            # A velvet sleeve lifting, then a compact blow from the gold finial.
            cue.sound("cloth4", .222, .13, .92, 270, 3100)
            cue.sound("clothBelt2", .438, .045, .93, 610, 4900)
            cue.sound("impactPunch_medium_003", contact-.012, .86, .78, 145, 3600)
            cue.sound("bookClose", contact-.014, .47, 1.24, 180, 4900, length=.18)
            cue.sound("metalClick", contact-.014, .39, .62, 1650, 6200, length=.065)
            cue.sound("dropLeather", contact+.044, .24, .87, 240, 2900)
        else:
            # A moving blade has a short, broadband scrape with a dry contact.
            cue.sound("knifeSlice", contact-.146/pitch, .75, pitch, 1020, 9800, trim=.09)
            cue.sound("impactPunch_medium_002", contact-.01, .535, pitch, 135, 4500)
            cue.brush(contact+.022, .018, 2100, 9200, .065)
            if name=="mounted_cut":
                cue.sound("beltHandle1", .226, .042, .9, 550, 4700)
                cue.sound("footstep01", contact-.065, .36, .74, 125, 2500)
                cue.sound("drawKnife3", contact-.043, .69, .8, 820, 7000, trim=.067)
            elif name=="greatsword":
                cue.sound("drawKnife1", .308, .235, .76, 640, 6700)
                cue.sound("cloth3", .62, .09)
                cue.sound("knifeSlice2", contact-.027, .38, .79, 830, 7200)
                cue.sound("drawKnife2", 2.124, .16, 1.1, 520, 4800)
                cue.sound("dropLeather", 2.324, .176)
        cue.render(name, level, contact)


def longbow():
    # Foot archers draw on frames 7–20 and hold for five frames at the cheek.
    release, contact = 25/30, 34/30
    cue = Cue(contact+.49)
    cue.sound("cloth2", .035, .084, .93, 350, 3900)
    cue.sound("handleSmallLeather", 7/30, .085, .77, 310, 3600)
    cue.sound("creak1", 7/30, .059, .302, 165, 1660, trim=.136, length=.116)
    cue.sound("creak3", .436, .066, .41, 275, 2050, trim=.044, length=.113)
    cue.sound("clothBelt2", .377, .068, 1.12, 620, 4500, trim=.05, length=.337)
    # Short dry ticks as the limbs flex under increasing load.
    for i, at in enumerate([.318, .338, .353, .469, .483, .515, .58, .59, .603]):
        cue.sound("impactWood_light_003", at, .068, 1.5+i*.115, 500, 3600, length=.04)

    # A short snap followed by the falling, rapidly damped string harmonics.
    cue.sound("impactWood_light_002", release, .5, 1.84, 580, 7200, pan=-.14)
    cue.sound("chop", release-.011, .62, 1.96, 1150, 8600, trim=.026)
    cue.brush(release+.008, .007, 1800, 8900, .082, -.14)
    t = cue.t[:round(RATE*.26)]
    phase = 2*np.pi*(123*t+.65*(1-np.exp(-t/.008)))
    for harmonic, gain in [(1,.2), (2,.18), (3,.16), (5,.13), (8,.11), (13,.084)]:
        cue.layer(np.sin(harmonic*phase)*np.exp(-t*(12+harmonic)), release, gain, -.14)

    # Air over the fletching, with a descending whistle under the rush.
    cue.swing(contact-.053, .20, 1.49, 1, .59)
    t = cue.t[:round(RATE*(contact-release))]
    envelope = np.sin(np.pi*t/(contact-release))**2
    cue.layer(np.sin(2*np.pi*(2090*t-1520*t*t))*envelope, release, .037, .12)

    cue.sound("impactWood_medium_003", contact-.002, .67, .87, 130, 6600)
    cue.sound("impactPunch_heavy_003", contact-.014, .79, .91, 85, 3200)
    cue.sound("chop", contact-.023, .49, 1.17, 490, 8200, trim=.026)
    cue.sound("metalClick", contact+.009, .097, .74, 1350, 6900, trim=.075, length=.081)
    cue.render("longbow", .264, contact)


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT / ".preview"
    ffmpeg = sys.argv[2] if len(sys.argv)>2 else "ffmpeg"
    recordings = {}
    for pack in ["impact-sounds", "rpg-audio"]:
        with ZipFile(folder/f"kenney_{pack}.zip") as archive:
            for filename in archive.namelist():
                if filename.startswith("Audio/") and filename.endswith(".ogg"):
                    recordings[Path(filename).stem] = archive.read(filename)
    rng = np.random.default_rng(264)
    for variant in range(3):
        steps(variant)
    attacks()
    longbow()
