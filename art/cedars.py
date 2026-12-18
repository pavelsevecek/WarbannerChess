"""Japanese cedar groves beyond the garden walls."""
from math import cos, sin, tau
from random import Random

import bpy
import numpy as np
from forge import OUT, V
from undergrowth import Meadow, linear


def needles():
    """Paint four branching sprays of sugi, with fresh tips on darker wood."""
    rng=Random(761)
    rand=rng.uniform
    size=512
    atlas=np.zeros((2*size,2*size,4),dtype='f')
    for tile in range(4):
        u,v=(tile%2)*size,(tile//2)*size
        pixels=atlas[v:v+size,u:u+size]

        def mark(x,y,dx,dy,width,color):
            # Taper each shoot to a fine point, with antialiased edges.
            lo=max(6,int(x+min(0,dx)-width-1))
            hi=min(size-6,int(x+max(0,dx)+width+2))
            bot=max(6,int(y+min(0,dy)-width-1))
            top=min(size-6,int(y+max(0,dy)+width+2))
            if lo>=hi or bot>=top:
                return
            b,a=np.ogrid[bot:top,lo:hi]
            t=np.clip(((a-x)*dx+(b-y)*dy)/(dx*dx+dy*dy),0.,1.)
            alpha=np.clip(.55+width*(1-.77*t)-np.hypot(a-x-t*dx,b-y-t*dy),0.,1.)
            patch=pixels[bot:top,lo:hi]
            patch[:,:,:3]+=alpha[:,:,None]*(color-patch[:,:,:3])
            patch[:,:,3]=np.maximum(alpha,patch[:,:,3])

        bend=rand(-37,37)
        mark(256,10,bend,436,6.,(.21,.15,.094))
        for i in range(29):
            side=(-1)**i
            t=(i+rand(.15,.94))/29
            x,y=256+bend*t,35+391*t
            dx=side*rand(138,181)*(1-t**1.85)
            dy=rand(24,74)-t*11
            mark(x,y,dx,dy,4.3,(.16,.25,.12))
            for j in range(13):
                f=(j+rand(.11,.95))/13
                a,b=x+dx*f,y+dy*f
                angle=rand(-.74,.98)+.84*t
                l=rand(26,53)
                sx,sy=side*cos(angle)*l,sin(angle)*l
                green=np.array([.245+.08*t,.43+.092*t,.247-.046*t])*rand(.64,1.17)
                mark(a,b,sx,sy,5.6,green*.68)
                for k in range(14):
                    g=(k+.3)/14
                    needle=angle+(-1)**k*rand(.42,1.18)
                    reach=rand(10,20)*(1.-.32*g)
                    mark(a+sx*g,b+sy*g,side*reach*cos(needle),reach*sin(needle),
                         rand(1.82,2.89),green*(.75+.53*g))
    image=bpy.data.images.new("cedars",width=size*2,height=size*2,alpha=True)
    image.pixels.foreach_set(atlas.ravel())
    image.filepath_raw=str(OUT/"cedars.png")
    image.file_format='PNG'
    image.save()
    image.filepath="//../assets/cedars.png"
    return image


UP=V((0,0,1))


def cedar(p,x,y,h,count):
    rand=p.rng.uniform
    lean=V((rand(-.024,.024),rand(-.024,.024),1.))*h
    base=V((x,y,0))
    bark=linear(p.rng.choice(("674736","54382e","754734")))
    # Flared roots, tapered bole and a thin leader beneath the last sprays.
    for height,radius in [(-.02,.029),(.07,.016),(.51,.009),(.88,.0014)]:
        start=len(p.verts)
        for j in range(7):
            a=j*tau/7
            point=base+lean*height+V((cos(a),sin(a),0))*radius*h
            p.point(*point,j/7,height,bark,rand(.76,1.12))
            if height>0:
                m,n=start+j,start+(j+1)%7
                p.faces.append((m-7,n-7,n,m))
    tint=p.rng.choice(((.63,.85,.74),(.59,.77,.93),(.82,.91,.65),(.63,.82,.63)))
    spread=h*rand(.183,.235)
    phase=rand(0,tau)
    skirt=rand(.14,.26)

    def spray(stems,width,shade):
        tile=p.rng.randrange(4)
        for v,stem in stems:
            j=len(p.verts)
            for s in (-1,1):
                u=(tile%2+.5+.49*s)*.5
                uv_y=(tile//2+.01+.98*v)*.5
                p.point(*(stem+s*width),u,1.-uv_y,tint,shade*(.48+.52*v))
                p.colors[-1]=(*p.colors[-1][:3],.25)
            if v:
                p.faces.append((j-2,j,j+1,j-1))

    # Upright interior shoots clothe the leader, particularly where the
    # lateral branches are edge-on from the other side of the garden.
    for lo,hi,r in [(skirt,.67,.72),(.46,.875,.60),(.73,1.01,.37)]:
        for j in range(3):
            a=phase+j*tau/3+rand(-.24,.24)
            width=V((-sin(a),cos(a),0))*spread*r
            tip=base+lean*(hi+rand(-.018,.018))+UP.cross(width)*rand(.09,.33)
            spray([(0.,base+lean*lo),(1.,tip)],width,rand(.7,1.04))

    # Lower limbs droop under their own weight and turn back towards
    # the light at their tips. Whorls get closer together at the crown.
    for i in range(count):
        t=1.-(1.-i/count)**1.15
        a=phase+i*2.4+rand(-.32,.32)
        radial=V((cos(a),sin(a),0))
        across=UP.cross(radial)
        root=base+lean*(skirt+(.935-skirt)*t)
        length=spread*(1.-.77*t**1.84)*rand(.84,1.18)
        pitch=rand(-.48,-.07)+1.07*t**2
        tilt=(-1)**i*rand(.45,1.27)
        along=cos(pitch)*radial+sin(pitch)*UP
        width=length*rand(.51,.68)*(cos(tilt)*across+sin(tilt)*along.cross(across))
        mid=root+length*(.52*along-.075*UP)
        spray([(0.,root),(.52,mid),(1.,root+length*along)],width,rand(.77,1.08)*(.66+.34*t))


def build():
    image=needles()
    for side,direction in enumerate(("North","West","South","East")):
        p=Meadow()
        p.rng.seed(299+side)
        rand=p.rng.uniform
        # Stagger younger trees behind the plaster wall and raise the
        # skyline in loose groups on the far side of the halls.
        for distance,number in ((12.9,19),(16.9,25),(20.3,25)):
            for j in range(number):
                x=distance*(2.*(j+rand(.22,.78))/number-1.)
                if distance<15. and abs(x)<5.3:
                    continue
                y=distance+rand(-1.,1.)
                h=rand(3.72,6.39)+.74*cos(x*.53+side)+.15*(y-14.)
                cedar(p,x,y,h,98 if distance<18. else 78)
        for j in range(side):
            p.verts=[(-y,x,z) for x,y,z in p.verts]
        p.finish("Cedars"+direction,image)
