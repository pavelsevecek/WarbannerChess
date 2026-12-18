"""The temple porticoes and shop houses around the Roman square."""
from math import cos, sin, tau

from courtyard import Masonry
from palace import turned

MARBLE=("d7c5a5","ded5c2","c7bca9","e8d7b9","ccbea2")
PLASTER=("c79665","d4b88e","aa6749","d9c7a7","bc8359")
TILE=("b75d3e","c37250","cb7651","9e5036")
TRIM="ecdbbb"
GOLD="deae51"
SHADOW="30272a"
TIMBER="604034"


def roof(p,x,y,z,width,run,rise,gable=False):
    # The shops have their eaves along the street. Turn the ridge through
    # ninety degrees for the temple, with its pediment facing the square.
    def extrude(points,start,end,dye):
        if gable:
            p.solid([[(x+u,y-t,z+h) for u,h in points] for t in (start,end)],dye)
        else:
            p.solid([[(x+t,y+u,z+h) for u,h in points] for t in (start,end)],dye)
    a,b=width/2,run/2
    extrude([(-b,0),(b,0),(0,rise)],-a+.15,a-.15,MARBLE[2])
    for side in (-1,1):
        # Raised cover tiles run down each slope to the gutter.
        def panel(h):
            return [(0,rise),(side*b,0),(side*b,h),(0,rise+h)][::side]
        extrude(panel(.085),-a,a,p.rng.choice(TILE))
        count=round(width/.21)
        for i in range(count):
            t=-a+width*(i+.5)/count
            extrude(panel(.128),t-.027,t+.027,p.rng.choice(TILE))
    extrude([(-.09,rise+.05),(.09,rise+.05),(.05,rise+.175),(-.05,rise+.175)],
            -a-.025,a+.025,TILE[2])


def column(p,x,y,z,h,r):
    p.box(x,y,z,2.9*r,2.9*r,.10,MARBLE[2])
    turned(p,x,y,[(z+.1,r*1.34),(z+.16,r*1.34),(z+.2,r),
                  (z+h-.24,.86*r),(z+h-.19,r),(z+h-.105,1.34*r)],p.rng.choice(MARBLE))
    p.box(x,y,z+h-.105,2.83*r,2.83*r,.105,TRIM)


def standard(p,x,z):
    # A straight Roman vexillum hangs from a gilt crossbar.
    p.box(x,12.58,z-.035,.89,.069,.053,GOLD)
    p.box(x,12.58,z-1.36,.69,.036,1.33,"932838")
    for side in (-1,1):
        p.box(x+.30*side,12.55,z-1.34,.024,.028,1.27,GOLD)
    for dz in (1.21,1.28):
        p.box(x,12.55,z-dz,.62,.028,.032,GOLD)
    for r,y,dye in [(.195,12.57,GOLD),(.155,12.54,"8c1d2e")]:
        p.front([(x+r*cos(i*tau/14),z-.63+r*sin(i*tau/14)) for i in range(14)],y,.046,dye)
    p.front([(x+.13*cos(i*tau/4),z-.63+.13*sin(i*tau/4)) for i in range(4)],12.50,.04,GOLD)


def temple(p,x,count):
    w=1.18*(count-1)+.95
    h=3.82 if count==6 else 3.26
    for j in range(5):
        p.box(x,14.11+.09*j,.115*j-.01,w+.52-.115*j,5.2-.18*j,.125,MARBLE[j])
    # Cella set back behind the columns, with two bronze leaves in a deep frame.
    p.box(x,15.54,.56,w-.32,2.32,h-.51,MARBLE[0])
    p.box(x,14.33,.575,1.99,.18,2.28,SHADOW)
    for s in (-1,1):
        # A house at the end of each lane frames the temple against the city.
        lane=x+s*(w/2+.25)
        p.box(lane,18.5,-.02,3.8,2.5,3.88,PLASTER[2])
        for u in (-1.25,0,1.25):
            p.box(lane+u,17.23,2.52,.56,.08,.79,SHADOW)
            p.box(lane+u,17.18,2.42,.74,.18,.1,MARBLE[0])
        roof(p,lane,18.5,3.86,4.1,2.85,.53)
        p.box(x+s*1.04,14.22,.575,.19,.38,2.36,TRIM)
        p.box(x+s*.45,14.21,.575,.865,.09,2.24,"75513a")
        for dz in (.79,1.47,2.15):
            p.box(x+s*.45,14.14,dz,.65,.075,.49,"513734")
        for j in (0,1):
            column(p,x+s*(w-.95)*.5,13.57+j*.88,.575,h-.575,.19)
        standard(p,x+s*(w/2-1.065),h-.05)
    p.box(x,14.21,2.90,2.54,.52,.18,TRIM)
    for i in range(count):
        column(p,x+1.18*(i-(count-1)/2),12.68,.575,h-.575,.19)
    p.box(x,14.49,h,w,4.29,.32,MARBLE[2])
    p.box(x,14.49,h+.09,w+.09,4.37,.18,"954132")
    p.box(x,14.49,h+.32,w+.23,4.56,.126,TRIM)
    for i in range(-count*2,count*2+1):
        p.box(x+i*.26,12.29,h+.19,.121,.155,.13,MARBLE[0])
    rise=.16*w
    z=h+.446
    roof(p,x,14.49,z,4.68,w+.36,rise,True)
    p.front([(x-w/2,z),(x+w/2,z),(x,z+rise)],12.34,.12,TRIM)
    p.front([(x-.39*w,z+.062),(x+.39*w,z+.062),(x,z+rise-.086)],12.23,.04,"946e51")
    # Gilded sun disk and feathered wings in the tympanum.
    r=rise*.21
    p.front([(x+r*cos(i*tau/16),z+1.63*r+r*sin(i*tau/16)) for i in range(16)],12.21,.095,GOLD)
    for s in (-1,1):
        for i in range(3):
            u=1.9+.45*i
            p.front([(x+s*r*a,z+r*b) for a,b in
                     [(1.15,.75+i*.47),(u*2,.75+i*.47),(u*2+.65,1.10+i*.47),(1.15,1.10+i*.47)][::s]],
                    12.21,.07,GOLD)


def shops(p,left,right):
    # Narrow tabernae on the ground floor, with a shaded walk and shuttered
    # apartments above. Adjacent lots share the same arcade roof.
    n=round((right-left)/1.69)
    pitch=(right-left)/n
    x=(right+left)/2
    w=right-left
    p.box(x,13.84,-.035,w,4.34,.145,MARBLE[2])
    p.box(x,13.94,.11,w,4.16,.105,MARBLE[1])
    for i in range(n+1):
        column(p,left+.25+i*(w-.5)/n,12.22,.215,1.91,.135)
    p.box(x,12.87,2.125,w,1.84,.15,MARBLE[0])
    p.box(x,12.87,2.275,w,1.97,.075,TRIM)
    p.solid([[(x0,y,z+dz) for x0,y,z in ((left,11.81,2.35),(right,11.81,2.35),
             (right,13.72,2.83),(left,13.72,2.83))] for dz in (0,.102)],p.rng.choice(TILE))
    for i in range(n):
        u=left+pitch*(i+.5)
        p.box(u,15.21,.21,pitch-.01,2.76,2.76,SHADOW)
        p.box(u,13.85,.21,pitch*.73,.28,1.85,p.rng.choice((TIMBER,SHADOW)))
        for s in (-1,1):
            p.box(u+s*pitch*.428,13.61,.21,.142*pitch-.007,.56,2.73,MARBLE[3])
        if p.rng.random()<.5:
            p.box(u,13.48,.21,pitch*.72,.53,.56,"9c6547")
            p.box(u,13.45,.77,pitch*.78,.63,.075,TRIM)
    i=0
    while i<n:
        bays=min(n-i,p.rng.choice((2,3)))
        mid=left+pitch*(i+bays*.5)
        width=bays*pitch
        h=p.rng.choice((3.66,3.96,4.13,4.94))
        wall=p.rng.choice(PLASTER)
        p.box(mid,15.06,2.74,width-.02,3.13,h-2.74,wall)
        p.box(mid,15.06,h-.13,width-.012,3.29,.13,MARBLE[0])
        for j in range(bays):
            u=left+pitch*(i+j+.5)
            for z in ([3.03,4.04] if h>4.5 else [3.015]):
                p.box(u,13.48,z,.54,.077,.54,SHADOW)
                p.box(u,13.43,z-.067,.705,.229,.071,TRIM)
                p.box(u,13.43,z+.54,.677,.164,.055,MARBLE[0])
                shutter=p.rng.choice((TIMBER,"53665a","823c2d"))
                for s in (-1,1):
                    p.box(u+s*.39,13.42,z,.215,.078,.531,shutter)
        roof(p,mid,15.06,h,width-.01,3.57,.51)
        i+=bays


def build():
    for side,name in enumerate(("ForumNorth","ForumWest","ForumSouth","ForumEast")):
        p=Masonry()
        p.rng.seed(812+side)
        if side%2==0:
            x,count=(0.,6) if side==0 else (2.34,4)
            width=1.18*(count-1)+.95
            temple(p,x,count)
            shops(p,-11.8,x-width/2-.51)
            shops(p,x+width/2+.51,11.8)
        else:
            shops(p,-11.8,11.8)
        for i in range(side):
            p.turn()
        p.finish(name)
