"""The old sanctuary and the four paved approaches to the Roman forum."""
from math import cos, sin, pi, degrees
from random import Random
from forge import V, Part, STONE, TAU
from garden_plants import cypress
from undergrowth import Meadow, linear

UP=V((0,0,1))


class Stone(int):
    def __new__(cls,color):
        tile=int.__new__(cls,STONE)
        tile.tint=(*linear(color),1.)
        return tile


LIME=[Stone(t) for t in ("d7c5a5","ded5c2","c7bca9","e8d7b9","ccbea2")]
TUFA=[Stone(t) for t in ("948372","c7b391","ad9b7f","b29a80")]


def build():
    low=Part("Debris")
    grass=Meadow()
    rng=Random(186)
    rand=rng.uniform

    def limestone():
        return rng.choice(LIME)

    def rubble(x,y,r):
        # Rough faces of the old foundations show through the travertine.
        n=rng.randint(6,9)
        edge=[V((cos(i*TAU/n),sin(i*TAU/n)*rand(.62,1.08),0))*rand(.81,1.16) for i in range(n)]
        rows=[]
        for level,width in [(-.2,1.),(.44,.87),(.72,.55)]:
            rows.append([V((x,y,r*(level+rand(-.13,.11))))+v*r*width for v in edge])
        low.rings(rows,rng.choice(TUFA),False)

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

    def arcade(side,x,y,angle,h):
        # Keep each surviving bay together for the camera's sightline test.
        high=Part("Arch"+side)
        u=V((cos(angle),sin(angle),0))
        v=UP.cross(u)
        base=V((x,y,.03))
        rot=(0,0,degrees(angle))
        for k in (-3,-1,1):
            foot=base+k*.96*u
            low.box(limestone(),foot-.063*UP,(.68,.71,.126),.019,rot)
            for i in range(5):
                a=rand(0,TAU)
                rubble(foot.x+.49*cos(a),foot.y+.49*sin(a),rand(.07,.23))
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

        high.finish()

    arcade("North",2.35,8.8,-.28,1.5)
    arcade("West",-8.45,-2.28,1.27,1.21)
    arcade("South",-3.78,-10.1,2.97,1.56)
    arcade("East",8.42,2.55,-1.49,1.56)
    for i,(x,y,h) in enumerate([(-5.46,4.73,1.81),(-5.46,3.95,.91),(5.54,-4.45,1.73),
                                (5.4,4.87,1.23),(-4.57,-5.53,1.44)]):
        pillar=Part("Pillar%d"%i)
        column(pillar,V((x,y,0)),h,.04,h<1.5)
        pillar.finish()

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
        # Low courses of a dismantled portico. Leave a broad path through
        # the middle of each side and scatter chips along the broken ends.
        rot=(0,0,degrees(angle))
        for sign in (-1,1):
            for j in range(5):
                foot=edge(6.18,sign*(1.94+j*.86))
                low.box(rng.choice(TUFA),foot+.044*UP,(.53,.851,.105),.014,rot)
                if rng.random()>.24:
                    low.box(limestone(),foot+.142*UP,(.37,.849,.094),.011,rot)
                else:
                    for k in range(5):
                        x,y,_=foot+out*rand(.32,.78)+along*rand(-.4,.4)
                        rubble(x,y,rand(.058,.21))
            # A few clay storage jars left in the shade of the arcade.
            base=edge(rand(6.84,7.21),sign*rand(2.6,4.9))
            for j in range(rng.randint(2,4)):
                amphora(low,base+along*j*.29+out*rand(-.15,.15),rand(.33,.56),
                        rng.choice(("c56a41","a34d2e","c78b56")))
        for index,(a,b) in enumerate(((6.79,6.79),(9.75,-7.12),(9.75,-8.48))):
            center=edge(a,b)
            low.box(rng.choice(TUFA),center+.088*UP,(1.,1.,.19),.024)
            low.box(limestone(),center+.204*UP,(1.07,1.07,.073),.016)
            low.box(Stone("5a4834"),center+.24*UP,(.88,.88,.024))
            tree=Meadow()
            tree.rng.seed(31*i+index)
            cypress(tree,center.x,center.y,rand(2.16,3.37),rand(.31,.44))
            tree.finish("Cypress%d"%(i*3+index))
            for j in range(21):
                t=TAU*j/21
                grass.rosette(center.x+.365*cos(t),center.y+.365*sin(t),.246,rand(.14,.28))
    low.finish()
    grass.finish("ForumWeeds")


def amphora(p,base,h,color):
    clay=Stone(color)
    band=Stone("542d25")
    profile=[(0,.105),(.07,.105),(.41,.244),(.62,.246),(.76,.185),(.81,.096),
             (.94,.096),(.95,.123),(1.,.123),(1.,.081),(.89,.081)]
    def ring(z,r):
        return [base+h*V((r*cos(i*TAU/14),r*sin(i*TAU/14),z)) for i in range(14)]
    p.rings([ring(z,r) for z,r in profile],clay,True,False)
    p.rings([ring(.88,.084),ring(.9,.084)],band)
    for z in (.44,.57):
        p.rings([ring(z,.249),ring(z+.034,.249)],band,True,False)
    for s in (-1,1):
        p.path(clay,[base+h*V((r*s,0,z)) for r,z in
                    ((.093,.91),(.23,.88),(.273,.77),(.22,.66))],h*.024,6)
