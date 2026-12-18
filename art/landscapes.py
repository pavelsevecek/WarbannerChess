"""Alternative scenery around the shared playfield."""
from math import cos, sin, tau
from random import Random
import numpy as np

import forge
from forge import field, image_file
from terrain import clay_cells, elevation, paths, ramp
from undergrowth import Meadow, linear
import oasis
import ruins
import forum
import courtyard
import temple_garden
import garden


def drift_map():
    """Tileable dune slopes in RG and branching ice fractures in B."""
    forge.rng=np.random.default_rng(175)
    y,x=np.mgrid[:forge.N,:forge.N]/forge.N
    # Let the crests split and join as two wind directions converge.
    warp=.43*field(3)+.21*field(5,3)+.06*field(11)
    phase=tau*(19*y-7*x+warp)
    crest=np.sin(phase)+.46*np.sin(tau*(23*y-6*x+warp*.6))
    height=(crest+.19*crest**2)*ramp(-1.4,.9,field(4)+.15*field(12))
    dx=np.roll(height,1,1)-np.roll(height,-1,1)
    dy=np.roll(height,1,0)-np.roll(height,-1,0)
    # Use a warped cell boundary for the main fracture and a network of
    # shorter hairline cracks that stop in clearer patches.
    def cracks(n):
        def warp_axis(t):
            return n*t+.094*field(6)+.023*field(24)+.007*field(83)
        return ramp(.055,.0,clay_cells(warp_axis(x),warp_axis(y),n))
    ice=cracks(7)*ramp(-1.5,.34,field(4)+.2*field(18))
    ice+=.62*cracks(14)*ramp(-.38,1.21,field(8))
    image_file("drifts",np.stack([.5+.49*dx,.5+.49*dy,ice],axis=2),True)


def crags(winter):
    """Wind-cut sandstone shelves and tilted plates of broken slate."""
    rocks=Meadow()
    rng=Random(271 if winter else 582)
    rand=rng.uniform
    palette=("444952","5b6064","505769","575354") if winter else ("a95332","b35f42","cf8054","a45c43")

    def slab(x,y,r,h,angle):
        base=elevation(x,y)-.07*r
        n=rng.randint(8,13)
        tint=linear(rng.choice(palette))
        lean=rand(-.41,.38) if winter else rand(-.14,.18)
        tilt=rand(-.64,.64) if winter else rand(-.12,.12)
        outline=[]
        for i in range(n):
            a=tau*(i+rand(-.23,.23))/n
            outline.append((cos(a)*rand(.79,1.14),sin(a)*rand(.41,.76),rand(-.09,.08)))
        if winter:
            profile=[(-.9,1.35),(.09,1.19),(.48,.9),(.56,.67),(.77,.69),(.94,.45),(1.,.18)]
        else:
            profile=[(-.74,1.38),(.13,1.19),(.33,1.04),(.39,.84),(.58,.81),
                     (.67,.76),(.71,.82),(.93,.74),(1.,.62),(1.02,.27)]
        edge=rand(.77,1.26)
        for j,(level,width) in enumerate(profile):
            start=len(rocks.verts)
            for i,(u,v,fault) in enumerate(outline):
                k=width**edge*rand(.85,1.14)
                a,b=r*(u*k+lean*level),r*v*k
                z=base+h*(level+fault+tilt*u*k+rand(-.034,.034))
                rocks.point(x+a*cos(angle)-b*sin(angle),y+a*sin(angle)+b*cos(angle),z,
                            u,v,tint,rand(.81,1.14)*min(1.,.54+.65*level) if j else .26)
                if j:
                    a,b=start+i,start+(i+1)%n
                    rocks.faces.append((a-n,b-n,b,a))
        rocks.faces.append(tuple(range(start,start+n)))

    def outcrop(x,y,r,h,count):
        angle=rand(0,tau)
        for i in range(count):
            a=i*2.4+angle
            d=0 if not i else rand(.58,1.46)*r
            scale=1. if not i else rand(.21,.77)
            slab(x+d*cos(a),y+d*sin(a),r*scale,h*scale*rand(.65,1.17),angle+rand(-.44,.44))

    # The shoulders of the cart roads, clear of the palisades and stores.
    for x,y,r in [(-6.37,-.55,.42),(6.46,.36,.48),(5.96,-3.75,.37),(-6.64,3.89,.55),
                  (3.16,5.54,.38),(-1.23,5.73,.32),(-3.5,-5.65,.44),(.61,-5.61,.28)]:
        outcrop(x,y,r,r*.94,6)
    for i in range(53):
        x,y=rand(-9.8,9.8),rand(-9.8,9.8)
        if max(abs(x),abs(y))<6.92 or paths(x,y)<.27:
            continue
        if abs(y)>7.35 and x*y<0 and 1.5<abs(x)<7.5:
            continue
        r=rand(.14,.58)
        outcrop(x,y,r,r*rand(.47,1.18),4)
    for i in range(19):
        a=tau*(i+rand(-.23,.23))/19
        d=rand(14.,19.)
        r=rand(1.2,2.63)
        h=r*(rand(.43,1.06) if winter else rand(.64,1.63))
        outcrop(d*cos(a),d*sin(a),r,h,7)
    rocks.finish("Slate" if winter else "Sandstone")


def sedge():
    grass=Meadow()
    rng=grass.rng
    for _ in range(380):
        x,y=rng.uniform(-9,9),rng.uniform(-9,9)
        if max(abs(x),abs(y))<4.97 or paths(x,y)<.18:
            continue
        for _ in range(rng.randint(3,11)):
            a,b=x+rng.gauss(0,.11),y+rng.gauss(0,.082)
            grass.tuft(a,b,elevation(a,b)-.019,rng.uniform(.082,.24),1.)
    grass.finish("Sedge")


def build():
    drift_map()
    crags(False)
    crags(True)
    sedge()
    oasis.build()
    ruins.build()
    forum.build()
    courtyard.build()
    temple_garden.build()
    garden.build()
