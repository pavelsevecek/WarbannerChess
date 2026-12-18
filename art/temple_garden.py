"""Stone paths, moss, ponds and spring planting in the temple precinct."""
from math import cos, sin, pi, tau
from random import Random

import bpy
from courtyard import Masonry
from forge import OUT
from garden_plants import rose
from undergrowth import Meadow, linear
import sakura
import temple

SLATE=("515853","75766c","6e7771","79796e","4d514d","68676b")
LEAF=("356344","658136","3d6d32","376039","7b9539")
AZALEA=("dc3567","fa85a7","ce4a71","ede3c9","ea5757")


def boulder(p,x,y,r,h,bank=False):
    # Cut a rounded block with oblique fracture planes. Each plane carries
    # across several rings, so the chipped edges follow the grain of the rock.
    rand=p.rng.uniform
    hue=linear(p.rng.choice(SLATE))
    spin=rand(0,tau)
    dx,dy=cos(spin),sin(spin)
    aspect=rand(.59,.94)
    lean=rand(-.24,.26)
    power=rand(2.3,4.5)
    moss=rand(0,1)
    planes=[(rand(-.31,.33),rand(-.28,.29),1.,rand(.74,.98))]
    for i in range(6):
        a=tau*(i+rand(-.25,.25))/6
        planes.append((cos(a),sin(a),rand(-.18,.72),rand(.74,1.07)))
    n,steps=(20,10) if r>.28 else (14,7) if r>.12 else (8,4)

    def point(u,v,w):
        scale=max((abs(u)**power+abs(v)**power+abs(w)**power)**(1/power),
                  max((a*u+b*v+c*w)/d for a,b,c,d in planes))
        fault=sin(15*w+4*u-3*v+spin)
        scale*=1.+.028*fault+.037*sin(6*u+4*v+spin)+rand(-.028,.028)
        u,v,z=r*(u+lean*w)/scale,r*aspect*v/scale,h*w/scale
        # UV holds moss coverage and pond membership for the stone shader.
        p.point(x+u*dx-v*dy,y+u*dy+v*dx,z,moss,float(bank),hue,
                (.46+.61*min(1.,w*1.63))*(.97+.089*fault))

    for j in range(steps):
        k=len(p.verts)
        for i in range(n):
            a=tau*(i+rand(-.17,.17))/n
            t=-.16+(pi/2+.16)*(j+rand(-.16,.16))/steps
            point(cos(a)*cos(t),sin(a)*cos(t),sin(t))
            if j:
                a,b=k+i,k+(i+1)%n
                p.faces.append((a-n,b-n,b,a))
    point(0,0,1)
    for i in range(n):
        p.faces.append((k+i,k+(i+1)%n,k+n))


def outcrop(p,plants,x,y,r,h,bank=False):
    boulder(p,x,y,r,h,bank)
    rand=p.rng.uniform
    # Loose chips and tufts in pockets at the foot of the larger stones.
    for i in range(2 if bank else 5):
        a=rand(0,tau)
        d=r*rand(.74,1.22)
        u,v=x+d*cos(a),y+d*sin(a)
        if (abs(v)<.62 or max(abs(u),abs(v))<5.04 or abs(u)<1.05):
            continue
        size=r*rand(.12,.36)
        boulder(p,u,v,size,size*rand(.37,.77),bank)
        if not bank:
            plants.tuft(u,v,0,rand(.088,.19),.13)
            if i%2:
                plants.rosette(u,v,0,rand(.085,.17))


def azalea(p,x,y,r):
    # Fan out short sprays from the shaded heart of each clipped bush.
    rand=p.rng.uniform
    h=r*rand(.61,.93)
    hue=linear(p.rng.choice(LEAF))
    for i in range(33):
        a=i*2.4+rand(-.28,.28)
        reach=(i/33)**.53
        length=r*reach*rand(.9,1.12)
        height=h*(1.14-.84*reach**2)*rand(.88,1.1)
        width=r*rand(.27,.52)
        tile=p.rng.randrange(4)
        k=len(p.verts)
        for u,v in ((0,0),(1,0),(1,1),(0,1)):
            side=width*(2*u-1)
            d=length*(.27+.73*v)
            p.point(x+d*cos(a)-side*sin(a),y+.82*(d*sin(a)+side*cos(a)),
                    height*(.08+.92*v),.5*(tile%2+u),1.-.5*(tile//2+v),
                    hue,(.53+2.18*v)*rand(.81,1.27))
            p.colors[-1]=(*p.colors[-1][:3],.25)
        p.faces.append((k,k+1,k+2,k+3))
    if p.rng.random()<.32:
        return
    tint=linear(p.rng.choice(AZALEA))
    for i in range(round(32*r)):
        a=i*2.4
        u=p.rng.uniform(.1,.85)
        rose(p,x+r*u*cos(a),y+r*u*.78*sin(a),h*(.97-.72*u*u),r*.11,tint)


def iris(p,x,y):
    # A fan of sword-shaped leaves with paired violet standards and falls.
    height=p.rng.uniform(.17,.32)
    for i in range(7):
        a=i*2.4
        dx,dy=cos(a),sin(a)
        k=len(p.verts)
        for j,(length,width,z) in enumerate(((0,.013,0),(.2,.019,.59),(.5,0,.88))):
            for s in (-1,1):
                p.point(x+height*dx*length+s*dy*width,y+height*dy*length-s*dx*width,
                        height*z,s*.5+.5,z,linear("658a3d"),.31+.43*j)
        p.faces.extend(((k,k+1,k+3,k+2),(k+2,k+3,k+5,k+4)))
    k=len(p.verts)
    for u,z in ((-.007,0),(.007,0),(.005,height),(-.005,height)):
        p.point(x+u,y,z,.5,z/height,linear("8aaa57"))
    p.faces.append((k,k+1,k+2,k+3))
    for i in range(6):
        a=tau*i/6
        k=len(p.verts)
        for u,v,z,dye in ((0,0,0,"ffdd67"),(.022,-.021,.025,"ae8ce1"),
                          (.052,0,.062 if i%2 else -.008,"7254b7"),(.022,.021,.025,"e2c8f4")):
            p.point(x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v,height+z,.5,1.,linear(dye))
        p.faces.append((k,k+1,k+2,k+3))


def bridge(p,side):
    # Low lacquered footbridge across the narrow part of the pond.
    def point(t,y,z):
        return side*(6.69+1.57*t),side*y,.08+.18*(1.-t*t)+z
    def beam(a,b,y,w,z,h,dye):
        p.solid([[point(t,u,v) for t,u in ((a,y-w),(b,y-w),(b,y+w),(a,y+w))]
                 for v in (z,z+h)],dye)
    for i in range(20):
        a=i*.1-1
        beam(a,a+.096,0,.56,-.043,.05,p.rng.choice(("87392a","9e4535","833024")))
        for y in (-.52,.52):
            beam(a,a+.1,y,.05,-.077,.104,"ba321b")
            beam(a,a+.1,y,.029,.176,.044,"d44322")
            beam(a,a+.1,y,.018,.101,.024,"a62d19")
    for t in (-1,-.6,-.2,.2,.6,1):
        for y in (-.52,.52):
            x,v,z=point(t,y,0)
            p.box(x,v,z-.058,.079,.079,.313,"b6311e")
            p.box(x,v,z+.255,.088,.088,.034,"382e29")
            p.box(x,v,z+.289,.055,.055,.048,"e7b551")


def pond(water,rocks,plants,side):
    def shore(a):
        dz=3.92*sin(a)
        neck=1.3-.32*cos(2*a)**5
        x=6.71+cos(a)*neck+.15*sin(3*a)+.088*sin(9*a)
        return side*x,side*(dz+.11*cos(7*a))
    n=88
    center=len(water.verts)
    water.point(side*6.71,0,.036,.5,.5,(0,0,0))
    for i in range(n):
        a=tau*i/n
        x,y=shore(a)
        water.point(x,y,.036,x,y,(1,1,1))
        water.faces.append((center,center+1+i,center+1+(i+1)%n))
        if abs(y)<.57:
            continue
        r=rocks.rng.uniform(.128,.255)
        outcrop(rocks,plants,x,y,r,r*rocks.rng.uniform(.44,.98),True)
        if not i%4:
            for j in range(4):
                iris(plants,x+plants.rng.uniform(-.14,.14),y+plants.rng.uniform(-.18,.18))
        if i%7==3:
            # A few notched floating leaves inside the rock border.
            for j in range(4):
                u=side*6.71+(x-side*6.71)*.61+plants.rng.uniform(-.23,.23)
                v=y*.8+plants.rng.uniform(-.24,.24)
                if abs(v)<.73:
                    continue
                k=len(plants.verts)
                color=linear(plants.rng.choice(LEAF))
                r=plants.rng.uniform(.062,.119)
                for m in range(11):
                    t=a+m*.578
                    d=r if m else 0
                    plants.point(u+d*cos(t),v+d*sin(t),.048+.002*j,.5,0,color)
                plants.faces.append(tuple(range(k,k+11)))
                if j==0:
                    rose(plants,u,v,.074,.048,linear("ffb9ce"))


def build():
    temple.build()
    blossoms=sakura.blossoms()
    stone,rocks=Masonry(),Meadow()
    water,plants,beds,petals=Meadow(),Meadow(),Meadow(),Meadow()
    rng=Random(2493)
    rand=rng.uniform
    for s in (-1,1):
        pond(water,rocks,plants,s)
        bridge(stone,s)
        for j in range(9):
            # Unequal lengths along each course of the temple approach.
            cut=rand(-.61,.61)
            for a,b in ((-1.,cut),(cut,1.)):
                stone.box((a+b)/2,s*(5.23+.447*j),-.04,b-a-.019,.427,.086,
                          rng.choice(("9c9990","9f9c99","acaaa0","908e87")))
        for j in range(3):
            stone.box(s*(8.39+j*.26),0,-.03,.245,1.22,.069,SLATE[2])
        for j in range(14):
            y=rand(-5.,5.)
            if abs(y)<1.15:
                y+=1.65 if y>=0 else -1.65
            outcrop(rocks,plants,s*rand(8.34,8.92),y,rand(.21,.48),rand(.19,.55))
        for t in (-1,1):
            for j in range(22):
                x,y=rand(1.61,8.69),rand(5.45,8.76)
                if y<7.1 and x<4.6 and j%3:
                    continue
                r=rand(.22,.58)
                outcrop(rocks,plants,s*x,t*y,r,r*rand(.48,1.36))
            for j in range(28):
                x,y=rand(1.56,8.6),rand(5.43,8.63)
                if 5.9<y<7.17 and x<4.4:
                    continue
                azalea(beds,s*x,t*y,min(rand(.23,.56),.22*(max(x,y)-4)))
            for j in range(16):
                x,y=rand(5.48,8.66),rand(4.28,5.45)
                azalea(beds,s*x,t*y,min(rand(.19,.44),.22*(max(x,y)-4)))
            for j in range(37):
                x,y=rand(1.22,5.),rand(5.08,5.64)
                plants.tuft(s*x,t*y,0,rand(.09,.2),.05)
                plants.rosette(s*x,t*y,0,rand(.13,.23))
    # Keep the sightline to each doorway open and stagger the tree heights.
    for i,(x,y,h) in enumerate(((-5.74,4.63,2.76),(5.79,4.83,2.31),
                               (5.91,-4.74,2.64),(-5.73,-4.6,2.43),
                               (-3.56,7.34,3.72),(4.14,7.74,3.3),
                               (3.48,-7.53,3.09),(-3.92,-7.42,3.61),
                               (-8.43,2.48,3.54),(8.63,-2.31,3.27))):
        sakura.tree("Sakura%d"%i,x,y,h,431+i,blossoms)
        for j in range(5):
            a=2.4*j
            azalea(beds,x+.34*cos(a),y+.34*sin(a),rand(.19,.37))
        for j in range(140):
            u,v=x+rng.gauss(0,1.14),y+rng.gauss(0,1.15)
            if max(abs(u),abs(v))<4.36:
                continue
            # Each airborne petal carries its fall phase in UV.y.
            phase=rand(.02,.98) if j<17 else 0.
            z=h*.86 if phase else .012
            k=len(petals.verts)
            a=rand(0,tau)
            size=rand(.012,.032)
            color=linear(rng.choice(("ffc8d9","fb95b2","fff0f4")))
            for m in range(5):
                b=a+tau*m/5
                petals.point(u+size*cos(b),v+size*.69*sin(b),z,.5,phase,color)
            petals.faces.append(tuple(range(k,k+5)))
    stone.finish("TemplePaths")
    rocks.finish("GardenStones")
    water.finish("KoiPonds")
    plants.finish("Irises")
    canopy=bpy.data.images.load(str(OUT/"canopy.png"))
    canopy.filepath="//../assets/canopy.png"
    beds.finish("Azaleas",canopy)
    petals.finish("CherryPetals")
