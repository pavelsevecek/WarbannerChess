"""The broken arcade of a limestone sanctuary, now just offshore."""
from math import cos, sin, pi, degrees
from random import Random
from forge import V, Part, STONE, TAU
from undergrowth import Meadow, linear

UP=V((0,0,1))


class Stone(int):
    def __new__(cls,color):
        tile=int.__new__(cls,STONE)
        tile.tint=(*linear(color),1.)
        return tile


LIME=[Stone(t) for t in ("d7c5a5","ded5c2","c7bca9","e8d7b9","ccbea2")]
REEF=[Stone(t) for t in ("6b7272","535957","868782","797261")]


def build():
    high=Part("Ruins")
    low=Part("Debris")
    grass=Meadow()
    rng=Random(186)
    rand=rng.uniform

    def limestone():
        return rng.choice(LIME)

    def reef(x,y,depth,r,h):
        # Faceted reefs continue below the waterline even at the wave trough.
        n=rng.randint(6,9)
        edge=[V((cos(i*TAU/n),sin(i*TAU/n)*rand(.62,1.08),0))*rand(.81,1.16) for i in range(n)]
        rows=[]
        for level,width in [(-1.5,1.16),(.28,1.),(.74,.79),(1.,.4)]:
            rows.append([V((x,y,depth+h*(level+rand(-.13,.11))))+v*r*width for v in edge])
        low.rings(rows,rng.choice(REEF),False)

    def drum(p,base,axis,length,broken):
        # Sixteen flutes, their rims chipped across the exposed fracture.
        u=axis.orthogonal().normalized()
        v=axis.cross(u)
        rows=[[],[],[],[]]
        for i in range(48):
            t=TAU*i/48
            radial=(u*cos(t)+v*sin(t))*(.167 if i%3==0 else .149)
            top=length+(.065*sin(t)+.027*cos(4*t)+rand(-.018,.018) if broken else 0.)
            for row,(z,k) in zip(rows,[(0,.97),(.013,1.),(top-.016,.94),(top,.89)]):
                row.append(base+axis*z+radial*k)
        p.rings(rows,limestone())

    def column(p,base,h,angle,broken=False):
        rot=(0,0,degrees(angle))
        p.box(limestone(),base+.044*UP,(.49,.49,.104),.013,rot)
        def band(z,w,t):
            p.rod(limestone(),base+UP*z,base+UP*(z+t),w,n=20)
        band(.094,.215,.057)
        band(.15,.177,.036)
        drum(p,base+UP*.183,UP,h-.183 if broken else h-.37,broken)
        if not broken:
            band(h-.19,.172,.044)
            p.rod(limestone(),base+UP*(h-.146),base+UP*(h-.075),.162,.231,20)
            p.box(limestone(),base+UP*(h-.04),(.47,.47,.08),.011,rot)

    def arcade(x,y,angle,h):
        # Water has taken the western bay down to a few springing stones.
        u=V((cos(angle),sin(angle),0))
        v=UP.cross(u)
        base=V((x,y,.03))
        rot=(0,0,degrees(angle))
        for k in (-3,-1,1):
            foot=base+k*.96*u
            low.box(rng.choice(REEF),foot-.4*UP,(.83,.9,.68),.055,rot)
            low.box(limestone(),foot-.063*UP,(.68,.71,.126),.019,rot)
            for i in range(7):
                a=rand(0,TAU)
                reef(foot.x+.49*cos(a),foot.y+.49*sin(a),-.35,rand(.19,.48),rand(.21,.41))
            column(high,foot,h if k!=-3 else h*.56,angle,k==-3)
        for i in range(15):
            key=i==6
            center=base+UP*h-u*(1.92 if i>=13 else 0.)
            a=(i%13)*pi/13+.004
            b=a+pi/13-.008
            half=.23 if key else .186
            rows=[]
            for d,bevel in [(-half,.011),(-half+.012,0),(half-.012,0),(half,.011)]:
                row=[]
                for t,r in [(a+bevel,.804+bevel),(b-bevel,.804+bevel),
                            (b-bevel,1.115-bevel),(a+bevel,1.115-bevel)]:
                    if key:
                        r+=.062 if r>1. else -.055
                    row.append(center+v*d+(cos(t)*u+sin(t)*UP)*r)
                rows.append(row)
            high.rings(rows,limestone(),False)
            if key:
                seal=center+.949*UP
                high.rod(Stone("ae8951"),seal-.242*v,seal+.242*v,.086,n=14)
                high.rod(Stone("3e827e"),seal-.246*v,seal+.246*v,.058,n=12)

    arcade(2.35,8.8,-.28,1.5)
    arcade(-8.45,-2.28,1.27,1.21)
    arcade(-3.78,-10.1,2.97,1.56)
    for x,y,h in [(-5.46,4.73,1.81),(-5.46,3.95,.91),(5.54,-4.45,1.73),
                  (5.4,4.87,1.23),(-4.57,-5.53,1.44)]:
        column(high,V((x,y,0)),h,.04,h<1.5)

    for i in range(4):
        angle=i*pi/2
        out=V((cos(angle),sin(angle),0))
        along=UP.cross(out)
        def edge(a,b):
            return a*out+b*along
        # Low stumps and horizontal pieces remain visible below the camera cut.
        for b in (-3.14,.86,2.85):
            foot=edge(rand(5.35,5.57),b+rand(-.21,.21))
            column(low,foot,rand(.34,.46),angle+rand(-.13,.13),True)
        for b in (-2.29,1.48):
            start=edge(5.49,b)+.148*UP
            drum(low,start,(along+out*rand(-.16,.16)).normalized(),rand(.56,.74),True)
        for j in range(18):
            foot=edge(rand(5.29,5.75),rand(-4.72,4.72))
            r=rand(.052,.147)
            low.box(limestone(),foot+.28*r*UP,(1.4*r,1.86*r,r),.09*r,
                    (rand(-19,19),rand(-8,8),degrees(angle)+rand(-34,34)))
            for k in range(7):
                x,y,_=foot+out*rand(-.06,.06)+along*rand(-.24,.24)
                grass.tuft(x,y,-.014,rand(.074,.198),.24)
                if k==0:
                    grass.rosette(x,y,-.01,.15)
                    grass.inflorescence(x,y,-.012,.23,linear("ba86c0"))
        for j in range(11):
            x,y,_=edge(rand(6.11,6.94),rand(-5.87,5.87))
            reef(x,y,-.35,rand(.15,.46),rand(.19,.48))
    high.finish()
    low.finish()
    grass.finish("Seagrass")
