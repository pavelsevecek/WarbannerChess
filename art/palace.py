"""Four tiled iwans and the vaulted galleries of the Persian garden."""
from math import cos, sin, pi, tau

from courtyard import Masonry
from undergrowth import linear


SAND="dcb787"
IVORY="ffeac1"
HONEY="b78957"
GOLD="ffca55"
LAPIS="16448a"
INK="102459"
TURQUOISE="13baba"
MINT="77e3d5"


def turned(p,x,y,profile,dye,n=12):
    p.solid([[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z) for i in range(n)]
             for z,r in profile],dye)


def tile(p,x,y,z,r,dye,n=4):
    # Flush inlays need only a front face. Two nested eight-pointed stars
    # form the larger rosettes in the spandrels.
    start=len(p.verts)
    color=linear(dye)
    for i in range(n):
        a=tau*i/n
        d=r*.62 if n==16 and i%2 else r
        u,v=x+d*cos(a),z+d*sin(a)
        p.point(u,y,v,u,v,color)
    p.faces.append(tuple(range(start,start+n)))


def rosette(p,x,y,z,r):
    tile(p,x,y,z,r,GOLD,16)
    tile(p,x,y-.007,z,.8*r,TURQUOISE,16)
    tile(p,x,y-.014,z,.39*r,INK,8)
    tile(p,x,y-.021,z,.23*r,IVORY,8)


def arch(p,x,y,depth,rise,radius,height,top,stone,bands):
    # Two arcs meet at a point. Carry the springing line straight down
    # the jambs so that the mosaic follows the entire portal.
    for side in (-1,1):
        def edge(i,w):
            a=i*.95/8
            u=(cos(a)-cos(.95))/(1-cos(.95))
            return x+side*(radius+w)*u,rise+(height+w)*sin(a)/sin(.95)

        for i in range(8):
            a,b=edge(i,0),edge(i+1,0)
            p.front([a,(a[0],top),(b[0],top),b][::side],y+depth,depth,stone)
            last=0.
            for width,relief,dye in bands:
                p.front([edge(i,last),edge(i,width),edge(i+1,width),edge(i+1,last)][::side],
                        y,relief,dye)
                last=width
        last=0.
        for width,relief,dye in bands:
            p.box(x+side*(radius+(last+width)*.5),y-relief*.5,0,width-last,relief,rise,dye)
            last=width


def dome(p):
    # Glazed drum, fluted crown and a turned gilt finial.
    y=9.84
    def ring(profile,dye):
        turned(p,0,y,profile,dye,48)
    ring([(2.84,1.35),(3.36,1.35)],LAPIS)
    ring([(3.19,1.38),(3.24,1.38)],GOLD)
    ring([(3.25,1.4),(3.36,1.43)],TURQUOISE)
    profile=[(3.35,1.41),(3.56,1.425),(3.78,1.36),(3.99,1.22),
             (4.17,1.01),(4.32,.76),(4.47,.43),(4.56,.23),(4.65,.062)]
    glaze=("0ca8b5","19b6be","0b9fb0","18bac1")
    for j,(z,r) in enumerate(profile):
        start=len(p.verts)
        for i in range(96):
            a=tau*i/96
            u,v=r*cos(a),r*sin(a)
            dye=linear("127a96" if i%3==0 else glaze[(i//3)%4])
            k=.98 if i%3==0 else 1.
            p.point(k*u,y+k*v,z,u,v+z,dye)
            if j:
                m,n=start+i,start+(i+1)%96
                p.faces.append((m-96,n-96,n,m))
    turned(p,0,y,[(4.56,.226),(4.66,.089),(4.7,.034),(4.77,.082),
                  (4.84,.034),(4.98,.007)],GOLD)


def portal(p):
    # The recessed passage ends at a pair of carved cedar doors.
    p.box(0,9.93,-.03,4.4,.26,3.04,"855440")
    p.box(0,9.77,.03,1.6,.11,1.92,INK)
    for s in (-1,1):
        p.box(.364*s,9.65,.04,.709,.17,1.81,"713d26")
        for z in (.53,1.39):
            p.box(.364*s,9.54,z-.334,.554,.08,.668,"482931")
            rosette(p,.364*s,9.49,z,.241)
        p.box(.084*s,9.5,.85,.045,.088,.158,GOLD)
    p.box(0,8.86,-.021,4.38,2.12,.052,SAND)
    p.box(0,8.76,-.009,3.91,2.16,.022,IVORY)
    # The blue facing and sandstone share the exposed inner plane of each
    # jamb. End one exactly where the next begins, including at the lintel.
    front,seam,back=8.15,8.316,9.8
    top=2.95
    p.box(0,9.2,top,4.4,2.1,3.05-top,SAND)
    for s in (-1,1):
        p.box(1.67*s,(front+seam)/2,0,1.06,seam-front,top,LAPIS)
        p.box(1.67*s,(seam+back)/2,0,1.06,back-seam,top,SAND)
    arch(p,0,front,back-front,1.11,1.14,1.46,top,LAPIS,
         [(.072,.029,IVORY),(.155,.042,TURQUOISE),(.188,.053,GOLD),(.236,.031,INK)])
    for s in (-1,1):
        # Frame the tile field in cream sandstone with a narrow gilt fillet.
        for x,w,d,col in [(2.064,.28,.26,SAND),(1.925,.057,.302,IVORY),
                          (1.853,.042,.216,GOLD),(2.146,.077,.318,IVORY)]:
            p.box(x*s,8.219,0,w,d,2.94,col)
        p.box(1.68*s,8.104,0,1.023,.21,.226,HONEY)
        p.box(1.68*s,8.09,.216,1.057,.24,.062,IVORY)
        rosette(p,1.394*s,8.111,2.326,.408)
        for x,z,r in [(.795,2.544,.172),(.99,2.193,.125),(1.651,1.765,.167)]:
            rosette(p,x*s,8.115,z,r)
        for i in range(5):
            rosette(p,1.592*s,8.116,.41+i*.253,.118)
            tile(p,1.76*s,8.116,.53+i*.253,.062,MINT)
            tile(p,1.43*s,8.116,.53+i*.253,.062,GOLD)
        turned(p,s*2.053,8.36,[(3.06,.135),(3.17,.149),(3.3,.084),(3.39,.012)],TURQUOISE)
    p.box(0,8.217,2.834,3.682,.23,.11,TURQUOISE)
    p.box(0,8.208,2.928,4.54,.39,.086,IVORY)
    p.box(0,8.18,3.012,4.61,.433,.043,GOLD)
    p.box(0,8.178,3.054,4.72,.488,.066,INK)
    for i in range(-12,13):
        tile(p,i*.143,8.086,2.884,.046,IVORY)
    dome(p)


def gallery(p):
    for s in (-1,1):
        p.box(5.99*s,9.69,-.02,7.58,.22,2.36,HONEY)
        p.box(5.2*s,9.17,2.18,5.99,1.96,.16,SAND)
        p.box(5.2*s,8.459,2.162,6.,.58,.124,LAPIS)
        p.box(5.2*s,8.42,2.285,6.,.69,.087,IVORY)
        for i in range(3):
            x=(3.2+i*2)*s
            p.box(x,9.555,.11,1.46,.13,1.77,"8f624b")
            p.box(x,9.489,.27,1.24,.072,1.53,"473143")
            arch(p,x,8.238,.439,1.102,.804,.854,2.168,SAND,
                 [(.086,.037,IVORY),(.133,.051,TURQUOISE),(.153,.033,INK)])
            for side in (-1,1):
                rosette(p,x+side*.704,8.211,1.907,.212)
        for i in (1,2):
            x=(2.2+i*2)*s
            p.box(x,8.46,0,.367,.437,.168,HONEY)
            turned(p,x,8.46,[(.16,.193),(.239,.193),(.34,.125),(.874,.117),
                             (.982,.181),(1.036,.19)],IVORY)
            turned(p,x,8.46,[(.29,.165),(.345,.165)],GOLD)
            p.box(x,8.46,1.017,.414,.475,.09,LAPIS)
    # Each gallery supplies the shared corner pier on its right.
    p.box(8.2,8.2,-.04,.392,.392,1.15,IVORY)


def build():
    palace=Masonry()
    for _ in range(4):
        portal(palace)
        gallery(palace)
        palace.turn()
    palace.finish("Palace")
