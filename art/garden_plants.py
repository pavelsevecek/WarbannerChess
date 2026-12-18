"""Clipped box, damask roses and the rows of cypresses flanking the pools."""
from math import cos, sin, pi, tau

from oasis import palm
from terrain import elevation
from undergrowth import Meadow, linear

BOX=linear("558433")
CYPRESS=[linear(c) for c in ("235945","286541","376943","316347")]
ROSES=[linear(c) for c in ("da2040","ff7e95","ffe5bc","bd193a","ff5271")]


def join_ring(p,n):
    k=len(p.verts)-n
    for i in range(n):
        a,b=k+i,k+(i+1)%n
        p.faces.append((a-n,b-n,b,a))


def hedge(p,x,y,length,width,height):
    # Sheared shoulders and a flat top, broken up by the new spring growth.
    rand=p.rng.uniform
    outline=[(-.42,0),(.42,0),(.5,.34),(.49,.82),(.39,.98),
             (.21,1.),(0,1.),(-.21,1.),(-.39,.98),(-.49,.82),(-.5,.34)]
    count=round(length/.058)
    n=len(outline)
    for i in range(count+1):
        u=x+length*(i/count-.5)
        weight=rand(.71,1.17)
        for j,(v,t) in enumerate(outline):
            light=weight*(.13+t**2)*rand(.49,1.54)
            p.point(u+rand(-.012,.012),y+v*width+rand(-.012,.012),
                    height*t+rand(-.016,.012),j/n,i/count,BOX,light)
        if i:
            join_ring(p,n)
        else:
            p.faces.append(tuple(reversed(range(len(p.verts)-n,len(p.verts)))))
    p.faces.append(tuple(range(len(p.verts)-n,len(p.verts))))


def rose(p,x,y,z,size,dye):
    # The scalloped rim opens onto a smaller, offset whorl of folded petals.
    rand=p.rng.uniform
    spin=rand(0,tau)
    dx,dy=rand(-.4,.4),rand(-.4,.4)
    for j,(r,h,k) in enumerate(((.26,-1.,.17),(1.,.11,.86),(.59,.49,1.24),(.2,.28,.57))):
        for i in range(8):
            a=spin+tau*i/8+.22*j
            radius=r*size*rand(.88,1.09)
            v=h+.22*((i+j)%2)-r*(dx*cos(a)+dy*sin(a))
            p.point(x+radius*cos(a),y+radius*sin(a),z+size*v,i/8,j/3,dye,k*rand(.75,1.22))
        if j:
            join_ring(p,8)
    p.faces.append(tuple(range(len(p.verts)-8,len(p.verts))))


def rosebed(p,x,y,length,width,h):
    hedge(p,x,y,length,width,h)
    rand=p.rng.uniform
    clusters=round(length/.31)
    for i in range(clusters):
        u=x+length*((i+.5)/clusters-.5)
        dye=ROSES[i%len(ROSES)]
        for j in range(p.rng.randint(3,5)):
            a=rand(0,.5)+2.4*j
            r=rand(.04,.079)
            rose(p,u+.095*cos(a),y+width*.24*sin(a),h+r*rand(.23,.61),r,dye)


def cypress(p,x,y,h,w):
    # Ribs of ascending sprays rise from a shaded core to a narrow spire.
    rand=p.rng.uniform
    color=p.rng.choice(CYPRESS)
    lean=rand(-.085,.085)
    spin=rand(0,tau)
    n=18
    for j in range(23):
        t=j/22
        r=w*(.05+.95*sin(pi*t**.58)**.68)
        for i in range(n):
            a=spin+tau*i/n+.034*j
            radius=r*rand(.83,1.14)*(1. if i%2 else .81)
            z=h*(.055+.945*t)+r*rand(-.14,.18)
            light=(.34+.9*t)*rand(.55,1.31)*(1.24 if i%2 else .65)
            p.point(x+lean*t+radius*cos(a),y+radius*sin(a),z,i/n,t,color,light)
        if j:
            join_ring(p,n)
    p.faces.append(tuple(range(len(p.verts)-n,len(p.verts))))


def build():
    beds,trees=Meadow(),Meadow()
    for _ in range(4):
        for s in (-1,1):
            rosebed(beds,3.61*s,5.09,2.41,.39,.16)
            rosebed(beds,3.97*s,6.23,3.56,.44,.27)
            rosebed(beds,4.06*s,6.83,3.38,.72,.3)
            for x,h,w in ((2.72,2.82,.31),(4.,1.64,.26),(5.42,2.19,.31)):
                cypress(trees,s*x,6.84,h*trees.rng.uniform(.95,1.05),w)
        # Each corner is planted once. Lower the oasis palm to the paving.
        rosebed(beds,5.09,5.09,.39,.39,.21)
        rosebed(beds,6.8,6.8,1.44,1.44,.26)
        start=len(trees.verts)
        palm(trees,6.8,6.8,2.43,-.18)
        z0=elevation(6.8,6.8)
        trees.verts[start:]=[(x,y,z-z0) for x,y,z in trees.verts[start:]]
        for p in (beds,trees):
            p.verts=[(-y,x,z) for x,y,z in p.verts]
    beds.finish("GardenBeds")
    trees.finish("GardenTrees")
