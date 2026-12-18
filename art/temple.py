"""The main hall, pagoda, sanmon and bell pavilion of a Buddhist temple."""
import cedars
from courtyard import Masonry
from palace import turned
from undergrowth import linear

RED="b63c27"
BEAM="64291f"
WOOD="462827"
PAPER="fff0ca"
GOLD="efba50"
BRONZE="55706a"
SLATE="344052"
STONE="918b83"


def lit(p,start):
    # Reserve low vertex alpha for the paper lit from within at dusk.
    for i in range(start,len(p.colors)):
        p.colors[i]=(*p.colors[i][:3],.25)


def roof(p,y,z,w,d,h,gable=False):
    # Sweep four courses inwards from the eaves. The end slopes stop
    # partway up an irimoya roof, leaving a plaster gable below the ridge.
    a,b=w/2,d/2
    ridge=.58*a if gable else .045
    eave=.23*h
    center=len(p.verts)
    p.point(0,y,z-.21,.5,.5,linear(WOOD))
    for side in range(4):
        end=side%2
        count=round((d if end else w)/.19)
        sign=1 if side<2 else -1
        for t,lift,dye in [(0,-.18,BEAM),(0,-.11,GOLD),(0,-.085,SLATE),
                           (0,0,SLATE),(.27,0,SLATE),(.62,0,SLATE),(1.,0,SLATE)]:
            half_x=a+(ridge-a)*min(t/(.62 if gable else 1.),1.)
            half_y=b+(.045-b)*t
            plaster=gable and end and t>.62
            color=linear("e6d7bb" if plaster else dye)
            start=len(p.verts)
            # Each narrow raised seam runs from the gutter to the ridge.
            for j in range(2*count+1):
                u=(j-.24*(j%2))/count-1.
                x,v=(half_x,u*half_y) if end else (u*half_x,-half_y)
                x,v=sign*x,y+sign*v
                rise=h*(.39*t+.61*t*t)+eave*(1.-t)*u**4
                seam=.027*(1.-.7*t) if j%2 and lift==0 and not plaster else 0.
                p.point(x,v,z+rise+lift+seam,u,t+lift,color)
                if j and lift==-.18:
                    p.faces.append((center,start+j,start+j-1))
                elif j:
                    k=start+j
                    n=2*count+1
                    p.faces.append((k-1-n,k-n,k,k-1))
    # The bracketed soffit carries the overhang between the beams.
    p.box(0,y,z-.25,w*.86,d*.81,.20,WOOD)
    if gable:
        p.box(0,y,z+h-.055,2*ridge+.48,.21,.19,SLATE)
        for s in (-1,1):
            x=s*(ridge+.13)
            turned(p,x,y,[(z+h,.097),(z+h+.18,.15),(z+h+.38,.026)],BRONZE,8)
            p.box(x,y,z+h+.164,.23,.24,.045,GOLD)


def lantern(p,x,y,z):
    p.box(x,y,z-.24,.038,.038,.33,WOOD)
    turned(p,x,y,[(z-.64,.106),(z-.19,.106)],WOOD)
    start=len(p.verts)
    turned(p,x,y,[(z-.59,.132),(z-.52,.192),(z-.31,.192),(z-.24,.132)],"ff5631")
    lit(p,start)
    for dz in (.32,.51):
        turned(p,x,y,[(z-dz,.195),(z-dz+.017,.195)],"942e23")
    turned(p,x,y,[(z-.81,.042),(z-.64,.018)],GOLD,6)


def steps(p,w,n):
    for i in range(n):
        p.box(0,11.98+i*.088,.103*i-.011,w-.085*i,5.88-i*.176,.114,STONE if i%2 else "b8afa0")
    p.box(0,12.,.103*n,w-.32,5.87-n*.36,.09,BEAM)
    return .103*n+.09


def pillar(p,x,y,z,h,r):
    p.box(x,y,z,2.8*r,2.8*r,.117,STONE)
    turned(p,x,y,[(z+.11,1.21*r),(z+.22,1.21*r),(z+.26,r),(z+h-.18,r)],RED)
    for dz in (.24,h-.34):
        turned(p,x,y,[(z+dz,r*1.07),(z+dz+.056,r*1.07)],GOLD)
    for i in range(3):
        w=(2.6+i)*r
        p.box(x,y,z+h-.26+i*.085,w,w,.086,BEAM if i==1 else RED)


def screens(p,y,z,width,h,n):
    p.box(0,y+1.3,z,width,2.6,h,BEAM)
    pitch=width/n
    for i in range(n):
        x=(i-(n-1)/2)*pitch
        start=len(p.verts)
        p.box(x,y,z+.20,pitch-.107,.078,h-.38,PAPER)
        lit(p,start)
        for j in (-1,0,1):
            p.box(x+j*pitch*.23,y-.048,z+.164,.034,.033,h-.33,WOOD)
        for j in range(1,5):
            p.box(x,y-.062,z+.18+j*(h-.38)/5,pitch-.085,.035,.032,BEAM)


def frame(p,y,z,w,h,n):
    for j in range(n+1):
        x=(j/n-.5)*w
        for v in (y,y+2.48):
            pillar(p,x,v,z,h,.133)
    for dz,depth,dye in [(h-.41,.19,RED),(h-.29,.23,GOLD),(h-.24,.38,BEAM)]:
        p.box(0,y,z+dz,w+.65,depth,.047 if dye==GOLD else .145,dye)
    for j in range(3*n+1):
        p.box((j/(3*n)-.5)*(w+.4),y,z+h-.125,.094,1.08,.114,RED)


def hall(p):
    z=steps(p,7.8,5)
    frame(p,10.26,z,6.48,2.65,5)
    screens(p,11.29,z,6.54,2.61,5)
    for s in (-1,1):
        for u in (1.3,2.6):
            lantern(p,s*u,10.04,2.86)
        # Lacquered balustrades leave a broad approach to the central bay.
        for i in range(7):
            p.box(s*(1.21+.39*i),9.99,z,.087,.087,.52,RED)
        p.box(s*2.38,9.99,z+.44,2.57,.14,.08,RED)
    roof(p,12.03,3.46,9.,5.89,1.79,True)


def gate(p):
    z=steps(p,5.7,2)
    frame(p,10.14,z,4.32,1.96,3)
    roof(p,11.54,2.49,6.62,4.69,.80,True)
    p.box(0,11.54,3.04,4.27,2.98,.19,RED)
    screens(p,10.28,3.22,3.85,1.23,3)
    for i in range(4):
        pillar(p,(i-1.5)*1.24,10.19,3.22,1.23,.094)
    for s in (-1,1):
        lantern(p,s*1.44,10.,1.97)
    roof(p,11.54,4.65,5.93,4.32,1.29,True)


def pagoda(p):
    z=steps(p,4.32,3)
    for i in range(3):
        w=3.11-i*.37
        h=1.25 if i==0 else .85
        p.box(0,11.72,z,w,w,h,"ead9bb")
        for s in (-1,1):
            for t in (-1,1):
                p.box(s*w/2,11.72+t*w/2,z,.139,.139,h,RED)
        p.box(0,11.72,z+h-.22,w+.23,w+.23,.19,RED)
        screens(p,11.72-w/2-.03,z,w-.05,h,3)
        roof(p,11.72,z+h+.22,w+1.96,w+1.96,.68)
        z+=h+.53
    # The bronze and gilt sorin above the last tier.
    z+=.31
    turned(p,0,11.72,[(z,.16),(z+.22,.092),(z+1.13,.017)],BRONZE)
    for i in range(9):
        a=z+.16+i*.085
        r=.203-.011*i
        turned(p,0,11.72,[(a,r),(a+.035,r)],GOLD)


def belfry(p):
    z=steps(p,5.,3)
    frame(p,10.17,z,3.81,2.58,1)
    p.box(0,11.41,2.65,.26,2.56,.27,BEAM)
    turned(p,0,11.41,[(.84,.79),(.96,.79),(1.02,.68),(2.14,.586),
                      (2.32,.46),(2.40,.11),(2.68,.11)],BRONZE,24)
    for t in (.92,1.19,1.98):
        r=.80 if t<1 else .70 if t<1.5 else .63
        turned(p,0,11.41,[(t,r),(t+.054,r)],"bc9053",24)
    roof(p,11.55,3.22,6.,4.98,1.49,True)


def walls(p,opening):
    for s in (-1,1):
        w=9.6-opening
        x=s*(opening+w/2)
        p.box(x,9.6,-.035,w,.36,.39,STONE)
        p.box(x,9.6,.35,w,.22,1.11,"e9decb")
        p.box(x,9.6,1.38,w,.38,.11,WOOD)
        for i in range(5):
            u=s*(opening+(w-.13)*i/4)
            p.box(u,9.6,.35,.127,.32,1.06,BEAM)
        p.solid([[(u,y,z) for y,z in ((9.19,1.49),(10.01,1.49),(9.6,1.76))]
                 for u in (x-w/2,x+w/2)],SLATE)
        p.box(x,9.6,1.73,w,.105,.072,"53596a")


def build():
    cedars.build()
    for i,(name,structure,opening) in enumerate([
            ("TempleNorth",hall,3.85),("TempleWest",pagoda,2.12),
            ("TempleSouth",gate,2.82),("TempleEast",belfry,2.46)]):
        p=Masonry()
        structure(p)
        walls(p,opening)
        for j in range(i):
            p.turn()
        p.finish(name)
