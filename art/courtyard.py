"""The castle's inner ward, built one quarter turn at a time."""
from math import cos, sin, pi, tau, sqrt

import bpy
from undergrowth import Meadow, linear

ASHLAR=("88827b","9e9788","8d8a84","958c7f","a69e91","9b9891")
TRIM="c7b8a0"
MORTAR="4a4541"
IRON="302d30"
GOLD="e3b552"


class Masonry(Meadow):
    """Batch the blocks with their vertex colors and hard edges."""
    def solid(self,rows,dye):
        n=len(rows[0])
        color=linear(dye)
        for j,row in enumerate(rows):
            k=len(self.verts)
            for x,y,z in row:
                # Project on an oblique plane so the vertical faces have tangents too.
                self.point(x,y,z,x+.32*y,z+.61*y,color)
            if j:
                for i in range(n):
                    a,b=k+i,k+(i+1)%n
                    self.faces.append((a-n,b-n,b,a))
            else:
                self.faces.append(tuple(reversed(range(k,k+n))))
        self.faces.append(tuple(range(k,k+n)))

    def box(self,x,y,z,w,d,h,dye):
        self.solid([[(x+i*w/2,y+j*d/2,t) for i,j in ((1,-1),(1,1),(-1,1),(-1,-1))]
                    for t in (z,z+h)],dye)

    def front(self,points,y,depth,dye):
        # Project a relief from the wall towards the center of the courtyard.
        self.solid([[(x,d,z) for x,z in points] for d in (y,y-depth)],dye)

    def turn(self):
        # Move the completed section around the board before starting the next one.
        self.verts=[(-y,x,z) for x,y,z in self.verts]

    def finish(self,name):
        super().finish(name)
        bpy.data.meshes[name].polygons.foreach_set("use_smooth",[False]*len(self.faces))


def wall(p,x,w,y,h,opening=0):
    p.box(x,y+.28,-.04,w,.56,h,MORTAR)
    for j in range(round(h/.24)):
        a=x-w/2
        while a<x+w/2:
            b=min(x+w/2,a+p.rng.uniform(.38,.68))
            if x+w/2-b<.22:
                b=x+w/2
            p.box((a+b)/2,y,j*.24,b-a-.011,p.rng.uniform(.089,.127),.227,p.rng.choice(ASHLAR))
            a=b
    # Stop the plinth and its trim at the jambs, clear of the oak leaves.
    width=(w-opening)/2 if opening else w
    for side in (-1,1) if opening else (0,):
        center=x+side*(opening+width)/2
        p.box(center,y+.16,.0,width,.64,.26,"706659")
        p.box(center,y+.17,.26,width,.61,.09,TRIM)
    p.box(x,y+.15,h-.16,w,.78,.17,TRIM)
    pitch=w/round(w/.72)
    for i in range(round(w/.72)):
        u=x-w/2+(i+.5)*pitch
        p.box(u,y-.06,h-.39,.19,.23,.24,ASHLAR[2])
        p.box(u,y-.09,h-.26,.24,.26,.11,ASHLAR[5])
        p.box(u,y+.1,h,.58*pitch,.5,.38,ASHLAR[1])
        p.box(u,y+.1,h+.38,.66*pitch,.56,.067,TRIM)


def gate(p):
    wall(p,0,4.2,7.23,2.64,opening=1.8)
    # An arched pair of oak doors with wrought iron cross straps.
    p.front([(-.89,0),(.89,0)]+[(.89*cos(i*pi/16),1.2+.89*sin(i*pi/16))
                              for i in range(17)],7.18,.04,"30211c")
    for i in range(-7,7):
        a,b=i*.125+.005,(i+1)*.125-.005
        top=lambda x:1.2+sqrt(.89**2-x*x)
        p.front([(a,0),(b,0),(b,top(b)),(a,top(a))],7.16,.065,
                p.rng.choice(("624026","694728","765134","50311e")))
    for s in (-1,1):
        for j in range(5):
            p.box(1.015*s,7.08,.24*j,.26,.29,.231,TRIM if j%2 else ASHLAR[1])
        p.box(1.015*s,7.04,1.12,.33,.34,.11,TRIM)
        for z in (.21,.77,1.31):
            p.box(.52*s,7.07,z,.77,.059,.067,IRON)
            for u in (.21,.47,.78):
                p.box(s*u,7.03,z+.019,.028,.04,.029,GOLD)
        p.box(.123*s,7.07,.83,.115,.08,.19,IRON)
        p.box(.123*s,7.01,.864,.062,.06,.067,GOLD)
    for i in range(15):
        a,b=pi*(i+.016)/15,pi*(i+.984)/15
        r=1.23 if i==7 else 1.15
        p.front([(d*cos(t),1.2+d*sin(t)) for t,d in ((a,.87),(a,r),(b,r),(b,.87))],
                7.18,.29 if i==7 else .24,TRIM if i%2 else "b8aa92")


def tower(p,x,y,r,h):
    # Recessed joints separate staggered courses of wedge-shaped stone.
    def ring(z,d,angle):
        return x+d*cos(angle),y+d*sin(angle),z
    def course(z,depth,d,n,dye):
        p.solid([[ring(t,d,tau*i/n) for i in range(n)] for t in (z,z+depth)],dye)
    course(-.03,h,r-.028,24,MORTAR)
    for j in range(round(h/.27)+1):
        battlement=j==round(h/.27)
        n=9 if battlement else 12
        z=h*j/round(h/.27)
        for i in range(n):
            start=tau*(i+.5*(j%2))/n
            a,b=start+.008,start+tau*(.57 if battlement else .988)/n
            d=r+.134 if battlement else r+p.rng.uniform(.006,.028)
            height=.35 if battlement else h/round(h/.27)-.012
            p.solid([[ring(t,u,v) for u,v in ((d,a),(d,b),(r-.16,b),(r-.16,a))]
                     for t in (z,z+height)],p.rng.choice(ASHLAR))
    course(-.04,.47,r+.09,24,ASHLAR[2])
    course(.43,.09,r+.13,24,TRIM)
    course(h-.29,.13,r+.086,24,ASHLAR[5])
    course(h-.16,.16,r+.149,24,TRIM)
    for s in (-1,1):
        p.box(x+s*r*.32,y-r+.015,1.63,.092,.055,.6,IRON)


def hanging(p,x,dye):
    # Gold-edged, pointed hangings with the royal crown on the breast.
    p.box(x,7.24,2.01,1.08,.07,.06,GOLD)
    for w,y,col in ((.44,7.27,GOLD),(.407,7.23,dye)):
        p.front([(x,.85-w),(x+w,.85),(x+w,2.01),(x-w,2.01),(x-w,.85)],y,.037,col)
    p.front([(x+a,1.36+b) for a,b in ((-.2,-.12),(.2,-.12),(.269,.155),
             (.113,.033),(0,.244),(-.113,.033),(-.269,.155))],7.194,.019,GOLD)
    p.box(x,7.174,1.17,.412,.025,.032,GOLD)


def terrace(p,dye):
    # The four approaches to the board are carpeted between stone balustrades.
    p.box(0,6.12,.0,1.56,2.02,.016,dye)
    for s in (-1,1):
        for x in (.65,.72):
            p.box(s*x,6.12,.016,.026,2.02,.005,GOLD)
        for i in range(5):
            p.box(s*(.14+i*.13),5.22,.016,.084,.038,.005,GOLD)
        # Miter the ends of the steps where they meet at right angles.
        for j in range(2):
            x,a,b=1.14+.065*j,5.31+.14*j,6.03-.04*j
            step=[(x,a),(a,a),(b,b),(x,b)]
            p.solid([[(s*u,v,.091*z) for u,v in step[::s]] for z in (j,j+1)],ASHLAR[3])
        for i in range(3):
            if i==2 and s<0: # The next wall supplies the shared corner pier.
                continue
            x=s*(1.44+2.12*i)
            p.box(x,5.68,.18,.42,.42,.278,ASHLAR[2])
            p.box(x,5.68,.455,.516,.516,.067,TRIM)
            p.box(x,5.68,.522,.34,.34,.037,ASHLAR[1])
            if i<2:
                p.box(x+s*1.06,5.68,.372,1.76,.237,.072,TRIM)
                for j in range(6):
                    u=x+s*(.35+j*.284)
                    p.box(u,5.68,.18,.125,.15,.20,ASHLAR[5])
                    p.box(u,5.68,.317,.179,.186,.051,TRIM)


def build():
    castle,court=Masonry(),Masonry()
    for i in range(4):
        dye="8c2531" if i%2 else "203f68"
        gate(castle)
        tower(castle,7.42,7.42,1.04,4.05)
        for s in (-1,1):
            wall(castle,4.68*s,5.32,7.47,2.16)
            tower(castle,2.09*s,7.56,.73,3.24)
            hanging(castle,4.54*s,dye)
        terrace(court,dye)
        castle.turn()
        court.turn()
    castle.finish("Fortress")
    court.finish("Court")
