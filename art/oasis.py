"""Date palms on the far banks, agaves and dry bunchgrass beside the track."""
from math import sin, cos, pi
from random import Random
from forge import V, TAU
from terrain import elevation, paths
from undergrowth import Meadow, linear

UP=V((0,0,1))


def radial(a):
    return V((cos(a),sin(a),0))


def frond(p,root,a,size,age):
    # Upright new growth gives way to a skirt of drooping older leaves.
    rand=p.rng.uniform
    out,side=radial(a),radial(a+pi/2)
    green=linear(p.rng.choice(("768647","63814d","68804a","8a944d")) if age<.84 else "ab8544")
    reach=.98-.51*(1-age)**3-.28*age**5
    lift=.86-1.48*age
    bend=rand(.15,.28)
    sweep=rand(-.18,.18)

    def spine(t):
        return root+size*t*(out*reach+UP*(lift+4*bend*(1-t))+side*sweep*t)

    # Each pair of tapered leaflets starts on the arched central rib.
    for i in range(13):
        t=i/12
        n=len(p.verts)
        for s in (-1,1):
            pt=spine(t)+side*s*size*(.026-.022*t)
            p.point(*pt,.5+.5*s,t,green,.47+.84*t)
        if i:
            p.faces.append((n-2,n,n+1,n-1))
    for i in range(2,13):
        t=i/12
        for s in (-1,1):
            u=t-rand(.06,.085)
            spread=size*rand(.15,.225)*sin(pi*u)**.63
            fan=spread*(s*side-UP*rand(.29,.88))
            k=rand(.67,1.25)
            n=len(p.verts)
            p.point(*spine(u),0,u,green,k*.57)
            p.point(*spine(u+.053),1,u+.053,green,k*.71)
            p.point(*(spine(u+.1)+fan*.59+UP*.13*spread),1,t,green,k*1.15)
            p.point(*(spine(u+.04)+fan*.6+UP*.13*spread),0,t,green,k)
            p.point(*(spine(u+.144)+fan),.5,t,green,k*1.45)
            p.faces.extend(((n,n+1,n+2,n+3)[::s],(n+3,n+2,n+4)[::s]))


def palm(p,x,y,height,lean):
    rand=p.rng.uniform
    root=V((x,y,elevation(x,y)))
    drift=V((lean,rand(-.25,.25),0))
    thickness=rand(.056,.078)
    bark=linear("946744")
    # Ring scars left by fallen fronds, flared at the foot and crown.
    count=round(height*9)
    for j in range(-2,count+1):
        t=j/count
        center=root+drift*t*(1.68-.68*t)+UP*height*t
        r=thickness*(1+.56*(1-t)**7+.73*t**9)
        for i in range(8):
            pt=center+radial(i*TAU/8)*r*rand(.92,1.06)+UP*.012*(-1)**(i+j)
            p.point(*pt,i/8,0,bark,rand(.52,.83) if (j+i)%2 else rand(.93,1.27))
            if j>-2:
                k=len(p.verts)-1
                b=k-7 if i==7 else k+1
                p.faces.append((k-8,b-8,b,k))
    spin=rand(0,TAU)
    for i in range(15):
        age=i/14
        frond(p,center-UP*(.01+.114*age),spin+2.4*i+rand(-.18,.18),
              (.58+.17*height)*rand(.82,1.13),age)


def agave(p,x,y,size):
    # Pale curled margins, deeply shaded gutters and a russet terminal spine.
    rand=p.rng.uniform
    root=V((x,y,elevation(x,y)-size*.085))
    spin=rand(0,TAU)
    color=linear(p.rng.choice(("6a8560","628572","738549","63907c")))
    for i in range(21):
        age=i/20
        a=spin+2.4*i+rand(-.15,.15)
        out,side=radial(a),radial(a+pi/2)
        length=size*rand(.84,1.19)
        direction=out*(.08+age*.84)+UP*(1.11-age**1.5*.89)
        width=length*rand(.072,.131)
        hue=color if age<.88 else linear("a27c45")
        for t,w in ((0,.51),(.36,1.),(.72,.76),(.935,.16)):
            center=root+length*t*(direction+UP*(1-t)*age*.6)
            for s in (-1,0,1):
                pt=center+w*width*(side*s+UP*.45*abs(s))
                p.point(*pt,.5+.5*s,t,hue,(.21+1.03*t)*(.71 if s==0 else 1.34))
                if t and s!=-1:
                    k=len(p.verts)-1
                    p.faces.append((k-4,k-1,k,k-3))
        p.point(*(root+direction*length),.5,1.,linear("753e25"))
        k=len(p.verts)-1
        p.faces.extend(((k-3,k,k-2),(k-2,k,k-1)))


def build():
    palms=Meadow()
    # Leave the pavilions open. Pair tall and short trunks in the hollows
    # so even the low, wide camera can see the lower crowns.
    for tree in [(1.74,8.82,1.27,-.28),(2.58,9.36,1.91,.41),(5.96,9.15,1.46,.27),
                 (5.51,10.11,2.61,-.46),(-3.25,11.43,2.54,-.13),
                 (9.56,-4.02,1.41,.23),(10.83,-4.93,2.26,-.3),(9.06,2.13,1.58,.17),
                 (9.69,7.62,2.62,.49),(9.51,8.65,1.91,-.21),
                 (-4.81,-8.65,1.57,-.36),(-4.01,-9.56,2.21,.43),(-.79,-9.15,1.29,.17),
                 (4.2,-11.43,2.88,-.35),(-8.95,-8.14,2.71,.42),(-9.51,-7.35,1.72,-.31),
                 (-9.31,-2.68,1.23,-.31),(-9.26,3.17,1.46,.31),(-10.11,3.86,2.32,-.29)]:
        palm(palms,*tree)
    palms.finish("Palms")

    scrub=Meadow()
    rng=Random(1304)
    rand=rng.uniform
    patches=[(-5.96,-.06,.32),(-6.17,-1.59,.24),(-5.72,3.51,.31),(-5.88,-3.24,.19),
             (5.94,1.1,.28),(5.58,-.18,.18),(5.94,-1.19,.34),(5.2,-3.19,.17)]
    for _ in range(170):
        x,y=rand(-9.,9.),rand(-9.,9.)
        if 5.1<max(abs(x),abs(y))<8.2 and (abs(y)>4.8 or abs(x)>6.7) and paths(x,y)>.28:
            patches.append((x,y,rand(.12,.36) if rng.random()<.25 else 0.))
    for x,y,size in patches:
        if size:
            agave(scrub,x,y,size)
            agave(scrub,x+size*.74,y-size*.38,size*rand(.32,.57))
        for _ in range(rng.randint(3,7)):
            a,b=x+rand(-.39,.39),y+rand(-.39,.39)
            if paths(a,b)>.12:
                for _ in range(4):
                    u,v=a+rand(-.042,.042),b+rand(-.042,.042)
                    scrub.tuft(u,v,elevation(u,v)-.012,rand(.088,.192),1.)
    scrub.finish("Scrub")
