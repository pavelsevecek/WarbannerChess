"""The sultan's court dress, turban, aigrette and crescent mace."""
from math import sin, cos, pi, asin, sqrt
from forge import (TAU, V, WOOD, FELT, PLATE, TRIM, CLOTH, HIDE, PLUME as VELVET,
                   IRON, VOID, HORSE, GEM, GOLD)
from soldier import shell, edge, tube, stud, angle
from eastern_royals import livery, star, necklace, UP
from king_robes import train_point, outer
import king


def aigrette(p):
    # The white plume sweeps over the front of the turban and curls back.
    def feather(side):
        def at(t,u):
            spread=(.012 if side else .021)*(.02+sin(t*pi)**.69)
            x=side*(.003+.036*t)+spread*u
            y=.091-.031*t-.095*t**3+.006*abs(u)
            z=.982+(.229 if side else .276)*t-.11*t**3-.013*abs(u)
            return V((x,y,z))
        rows=[]
        for k in range(25):
            t=k/24
            row=[]
            for i in range(12):
                a=TAU*i/12
                pt=at(t,cos(a))
                pt.y+=.0036*sin(a)
                pt.z+=.003*cos(2.71*k+i)*abs(cos(a))**3
                row.append(pt)
            rows.append(row)
        p.rings(rows,FELT)
        tube(p,TRIM,[at(i/16,0)+V((0,.0036,0)) for i in range(16)],.00125)
        for s in (-1,1):
            for i in range(2,20):
                t=i/22
                p.rod(FELT,at(t,0),at(t+.072,s*1.14),.003,.0004,5)
    for side in (-1,1,0):
        feather(side)


def crown(p):
    # The scarf covers the nape and continues between the collar and beard.
    def scarf(a,v,k):
        v.z+=.084*max(0,cos(a))**1.6*(1-k/6)
        f=.005*sin(14*a+.24*k)
        v.x+=f*sin(a)
        v.y+=f*cos(a)-.055*max(0,cos(a))**1.23
        return v
    neck=shell(p,CLOTH,[(.788,.094,.093),(.801,.098,.088),(.833,.082,.071),
               (.864,.066,.059),(.913,.063,.061),(.939,.068,.066),
               (.961,.066,.066)],scarf,64)
    edge(p,neck[1],.002,GOLD)
    # Draw the folds down behind the ears and cross them above the brow.
    for i in range(5):
        z=.934+i*.0127
        r=.078+.014*sin(pi*i/4)
        def wind(a,v,k):
            v.z+=.019*cos(a)+(.015 if i%2 else -.014)*sin(a+.43*i)
            v.z+=.003*cos(3*a+.3*k)
            f=.0028*sin(19*a+k*.73+i)
            return v+V((f*sin(a),f*cos(a),0))
        rows=shell(p,VELVET if i%2==0 else CLOTH,[
            (z-.008,.054,.058),(z-.003,r-.006,r-.004),
            (z+.003,r,r+.001),(z+.012,r+.002,r+.004),
            (z+.02,r-.003,r),(z+.028,r-.014,r-.011),
            (z+.027,.051,.054)],wind,64)
        if i in (1,4):
            edge(p,rows[2],.0017,GOLD)
    # A ribbed gold dome and eight arched bezels rise from the silk.
    def flute(a,v,k):
        return v+.043*cos(16*a)*V((v.x,v.y,0))
    cap=shell(p,TRIM,[(.981,.067,.067),(1.01,.07,.07),(1.031,.064,.064),
              (1.05,.051,.051),(1.066,.032,.032),(1.081,.014,.014),
              (1.093,.008,.008)],flute,96)
    for i in range(16):
        tube(p,GOLD,[row[i*6] for row in cap],.0026,7)
        if i%2==0:
            a=angle(i,16)
            n=V((sin(a),cos(a),.44))
            star(p,cap[2][i*6],.014,n)
        else:
            stud(p,cap[2][i*6],.004,FELT)
    for i in (1,4,5):
        edge(p,cap[i],.0024,GOLD)
    p.ball(GEM,(0,0,1.099),(.011,.011,.014),n=12,m=7)
    p.rod(GOLD,(0,0,1.109),(0,0,1.132),.006,.0005)
    aigrette(p)
    star(p,(0,.096,.986),.032)
    for s in (-1,1):
        n=V((s,0,0))
        star(p,(.094*s,0,.966),.014,n)
        necklace(p,[(s*.017,.092,.977),(s*.045,.079,.959),
                    (s*.066,.061,.949),(s*.088,.038,.947),
                    (s*.097,.017,.954),(s*.095,0,.968)],21,.0036)


def collar(p):
    # Gilded lamellar capelet with scallops above a short damask yoke.
    def fit(a,v,k):
        v.z+=.048*abs(sin(a))**3*(1-k/9)-.03*max(0,cos(a))**6*(1-k/8)
        v.z+=.006*cos(24*a)*max(0,1-k*.25)
        v.y-=.018*max(0,-cos(a))*(1-k/9)
        return v
    yoke=shell(p,VELVET,[(.72,.177,.101),(.721,.185,.116),
               (.735,.19,.12),(.759,.183,.114),(.783,.17,.098),
               (.8,.147,.087),(.815,.104,.079),(.829,.077,.072),
               (.834,.06,.061),(.828,.05,.05)],fit,96,False)
    for i,mat,r in [(1,GOLD,.0035),(2,TRIM,.002),(6,GOLD,.004),(7,GOLD,.002)]:
        edge(p,yoke[i],r,mat)
    for i in range(24):
        k=i*4
        a=angle(i,24)
        n=V((sin(a),cos(a),.61)).normalized()
        arc=[yoke[j][(k+d)%96]+n*.003 for j,d in
             [(2,-2),(3,-2),(4,-2),(5,0),(4,2),(3,2),(2,2),(1,0)]]
        tube(p,TRIM,arc,.0023,6,True)
        if i%2:
            king.jewel(p,yoke[3][k],.01,n)
        else:
            star(p,yoke[3][k]+n*.004,.018,n)
        stud(p,yoke[1][k],.004,FELT)
    for s in (-1,1):
        for h in (.0,.016):
            necklace(p,[(0,.122,.642+h),(.047*s,.117,.655+h),
                        (.078*s,.101,.684+h),(.096*s,.092,.718+h),
                        (.119*s,.088,.754+h)],23,.005)
    star(p,(0,.124,.659),.048)


def embroidery(p):
    # The same eight-pointed seal is embroidered into the folds of the train.
    def point(a,r,h=.005):
        return train_point(r*sin(a),.445-.236*r*cos(a),h)
    for r,w,mat in [(.78,.004,GOLD),(.68,.0022,TRIM),(.48,.0034,GOLD),
                    (.28,.003,GOLD),(.21,.002,FELT)]:
        points=[]
        for i in range(16):
            a=point(TAU*i/16,r*(.66 if i%2 else 1))
            b=point(TAU*(i+1)/16,r*(1 if i%2 else .66))
            for k in range(6):
                at=a.lerp(b,k/6)
                # Embroidery must follow the pleats, including between tips.
                t=(.796-at.z)/.76
                u=at.x/(.141+.073*t+.009*sin(pi*t))
                points.append(train_point(u,t,.006))
        tube(p,mat,points,w,6,True)
    for i in range(8):
        a=TAU*i/8
        tube(p,TRIM,[point(a,.18+k*.032) for k in range(15)],.002)
        stud(p,point(a,.58),.007,FELT)
        stud(p,point(a,.84),.005,GOLD)
        tube(p,GOLD,[point(a+pi/8,.57+k*.028) for k in range(9)],.0017)
    stud(p,point(0,0),.015,GOLD)


def decorate(j):
    # Dark locks and charcoal undertones beneath the original facial animation.
    for key in ('head','beard'):
        livery(j[key],{WOOD:VOID,HORSE:IRON})
    livery(j['train'],{PLATE:GOLD})
    p=j['gown']
    # Facing panels open out over the ankle. Each stitch follows the hem rig.
    for s in (-1,1):
        def at(u,t):
            a=s*(.176+.28*u+.24*t*t)
            return outer(a,.566-.408*t)+V((sin(a),cos(a),0))*.004
        rows=[]
        for i in range(25):
            pts=[at(k/8,i/24) for k in range(9)][::s]
            rows.append(pts+[pt-V((0,.006,0)) for pt in pts[::-1]])
        p.rings(rows,HIDE)
        for u in (0,1):
            tube(p,GOLD,[at(u,i/24) for i in range(25)],.0026)
        for i in range(7):
            t=(i+.5)/7
            path=[]
            for k in range(16):
                a=TAU*k/16
                size=1/(abs(sin(a))+abs(cos(a)))
                pt=at(.5+.4*sin(a)*size,t+.072*cos(a)*size)
                path.append(pt+.003*V((s*.45,.89,0)))
            tube(p,GOLD,path,.002,5,True)
            stud(p,at(.5,t),.004,FELT)
        livery(j['fore',s],{PLATE:GOLD,CLOTH:HIDE,VELVET:TRIM})


def scepter(p):
    # A crescent-shaped head straddles a suspended jeweled sunburst. Its tips
    # reach the old scepter's impact plane in the king's 22nd attack frame.
    base=p.pivot
    def at(z):
        return base+z*UP
    p.rod(HIDE,at(-.109),at(.279),.009,.008)
    for z in [-.086,-.043,.043,.061,.152,.249,.269]:
        p.rod(TRIM,at(z-.006),at(z+.006),.012,n=16)
        p.rod(GOLD,at(z-.003),at(z+.003),.013,n=16)
    for i in range(6):
        a=TAU*i/6
        tube(p,GOLD,[at(.062+.186*k/32)+.009*V((sin(a+.21*k),
                     cos(a+.21*k),0)) for k in range(33)],.0015)
    p.ball(GOLD,at(-.104),(.014,.014,.015))
    p.ball(TRIM,at(.279),(.022,.022,.019))
    p.ball(GEM,at(.271),(.017,.017,.012))
    c=at(.345)
    # Two eccentric arcs share endpoints. Roll the gold edge above both faces.
    rows=[]
    outer_r=.057
    end=2.38
    rise=.019
    x,z=outer_r*sin(end),-outer_r*cos(end)-rise
    inner_r=sqrt(x*x+z*z)
    inner_end=pi-asin(x/inner_r)
    for k in range(45):
        t=(k-22)/22.35
        a,b=end*t,inner_end*t
        out=c+outer_r*V((sin(a),0,-cos(a)))
        inside=c+V((inner_r*sin(b),0,rise-inner_r*cos(b)))
        rows.append([out.lerp(inside,f)+V((0,.011*w*(1-.89*t*t),0))
                     for f,w in [(0,-.63),(0,.63),(.22,1),(.76,1),
                                 (1,.67),(1,-.67),(.76,-1),(.22,-1)]])
    p.rings(rows,GOLD,False)
    for i in (2,3,6,7):
        tube(p,TRIM,[row[i] for row in rows],.0013)
    p.rod(GOLD,at(.312),at(.354),.0035)
    for s in (-1,1):
        star(p,c+V((0,.002*s,.011)),.032,(0,s,0))


def build():
    king.build(collar=collar,crown=crown,scepter=scepter,emblem=embroidery,decorate=decorate)
