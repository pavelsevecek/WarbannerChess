"""Jointed basalt, lava fragments and two eroded mountain ridges."""
from math import cos, sin, sqrt, tau
from random import Random
import bpy

from terrain import elevation
from undergrowth import Meadow, linear

LAVA=[linear(c) for c in ("393942","494854","555663","414450","595553","5d5050")]


def rock(mesh,rng,x,y,r,h,angle,column=False):
    # The tilted fracture plane cuts all the way through the column. A
    # narrower top ring catches a thin highlight along the broken rim.
    rand=rng.uniform
    base=elevation(x,y)
    n=6 if column else rng.randint(5,8)
    if column:
        profile=[(-r,1.),(h-.14*r,.98),(h,.83)]
        tilt=rand(-.23,.23)
    else:
        profile=[(-r,.93),(.32*h,1.),(.9*h,.63),(h,.28)]
        tilt=rand(-.5,.5)
    tint=rng.choice(LAVA)
    lean=rand(-.06,.06) if column else rand(-.35,.35)
    for i in range(n):
        t=angle+tau*i/n
        k=r*(rand(.97,1.02) if column else rand(.68,1.22))
        dx,dy=k*cos(t),k*sin(t)
        fault=tilt*dx+rand(-.044,.044)*r
        for j,(z,width) in enumerate(profile):
            u=dx*width+lean*z
            v=dy*width
            w=z+fault
            mesh.point(x+u,y+v,base+w,u+.48*w,v-.32*w,tint,
                       .35 if not j else rand(.76,1.08)*(1.27 if j==len(profile)-1 else 1.))
    step=len(profile)
    start=len(mesh.verts)-step*n
    for i in range(n):
        a,b=start+i*step,start+(i+1)%n*step
        for j in range(step-1):
            mesh.faces.append((a+j,b+j,b+j+1,a+j+1))
    mesh.faces.append(tuple(start+i*step+step-1 for i in range(n)))


def columns(mesh,rng,x,y,r,height):
    # Hexagonal packing, with a few gaps and shorter broken stumps around
    # the edges. The near banks step up away from the playable squares.
    angle=rng.uniform(0,tau)
    for i in range(-2,3):
        for j in range(-3,4):
            u,v=1.5*i,sqrt(3)*(j+.5*i)
            d=sqrt(u*u+v*v)
            if d>4.2 or (d>2. and rng.random()<.29):
                continue
            a=x+r*(u*cos(angle)-v*sin(angle))
            b=y+r*(v*cos(angle)+u*sin(angle))
            edge=max(abs(a),abs(b))
            h=height*(1.-.16*d)*rng.uniform(.54,1.22)
            h=min(h,.26*(edge-4.3-r)-elevation(a,b))
            if edge>5.+1.2*r and h>.35*r:
                rock(mesh,rng,a,b,r*.96,h,angle,True)


def ridge(mesh,rng,radius,height):
    # Faults trace long spurs down the mountainside. Offset the second
    # skyline to show through the saddles of the closer ridge.
    count=256
    spin=rng.uniform(0,tau)
    for row in range(13):
        t=row/12
        start=len(mesh.verts)
        for i in range(count):
            a=spin+tau*(i+rng.uniform(-.23,.23))/count
            u=a+spin+.045*sin(4*a+3*t)
            spine=1.-abs(sin(7*u+sin(5*u)))
            spur=1.-abs(sin(24*u+1.9*cos(11*u)))
            relief=.38+.44*spine+.22*spur+.13*sin(3*u)+.072*sin(78*u)
            d=radius*(.69+.38*t+.04*sin(5*a)-.055*spur+.009*sin(83*u+6*t))
            x,y=d*cos(a),d*sin(a)
            z=height*(relief*t**.81+rng.uniform(-.043,.043))-.39*(1.-t)
            light=(.49+.31*t+.47*spur)*rng.uniform(.81,1.21)
            mesh.point(x,y,z,x,y,LAVA[3],light)
            if row:
                a,b=start+i,start+(i+1)%count
                mesh.faces.append((a-count,a,b,b-count))


def build():
    rng=Random(4607)
    basalt=Meadow()
    for x,y,r,h in [(-5.92,2.68,.17,.54),(-5.51,-.37,.119,.38),(-6.1,-3.55,.21,.68),
                    (5.82,-2.08,.169,.62),(5.63,1.66,.132,.51),(6.28,3.92,.2,.7),
                    (2.54,5.73,.15,.51),(-3.42,5.64,.116,.41),(-1.87,-5.69,.157,.54),
                    (3.41,-5.84,.13,.46)]:
        columns(basalt,rng,x,y,r,h)
    for side in range(4):
        for _ in range(17):
            x,y=rng.uniform(5.46,7.4),rng.uniform(-5.6,5.6)
            for turn in range(side):
                x,y=-y,x
            for i in range(rng.randint(4,9)):
                r=rng.uniform(.11,.32) if not i else rng.uniform(.034,.139)
                a,b=x+rng.gauss(0,.24),y+rng.gauss(0,.24)
                if max(abs(a),abs(b))>5.+1.65*r:
                    rock(basalt,rng,a,b,r,r*rng.uniform(.46,1.12),rng.uniform(0,tau))
    basalt.finish("Basalt")
    bpy.data.meshes["Basalt"].shade_flat()

    peaks=Meadow()
    for i in range(15):
        a=tau*(i+.12)/15
        d=rng.uniform(8.8,10.7)/max(abs(cos(a)),abs(sin(a)))
        columns(peaks,rng,d*cos(a),d*sin(a),rng.uniform(.23,.4),rng.uniform(1.18,2.09))
    ridge(peaks,rng,15.,3.92)
    ridge(peaks,rng,23.,6.3)
    peaks.finish("Peaks")
    bpy.data.meshes["Peaks"].shade_flat()
