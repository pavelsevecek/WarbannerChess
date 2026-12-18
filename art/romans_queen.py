"""Imperial empress in bronze parade armor with a pearl diadem and spatha."""
from math import sin, cos
from forge import V, TAU, TRIM, GOLD, SILVER, PLATE, WOOD, HORSE, HIDE, VOID, CLOTH, FELT
from soldier import stud, tube
from eastern_royals import livery, necklace
from romans_royals import UP, wreath, meander, fibula, leaf
from queen_hair import _scalp, _lock, _section
import queen_sword
import queen


def diadem(p,joint):
    _scalp(p)
    livery(p,{WOOD:HIDE})
    # Braided coil behind three banks of dark pin curls, stepped upwards
    # in an arch from either temple. Pearls pick out the edge of the roll.
    p.ball(HIDE,(0,-.054,.984),(.061,.05,.062),n=24,m=16)
    for i in range(3):
        path=[]
        for k in range(73):
            a=TAU*k/72
            b=10*a+i*TAU/3
            r=51+7*sin(b)
            path.append((r*sin(a),-77+4*sin(2*b),982+r*cos(a),7))
        _lock(p,path,i,.95,7,1,HIDE if i else HORSE)
    for row in range(3):
        for k in range(-10,11):
            a=k*.152+.026*row
            center=V((67*sin(a),21-37*abs(sin(a))-19*row,
                      966+47*cos(a)+14*row))
            bulk=.001*center
            p.ball(HIDE,bulk,(.013,.017,.014),n=10,m=7)
            curl=[]
            for j in range(16):
                t=j/15
                b=t*TAU*1.47+.6*k
                r=13-10*t
                q=center+V((r*cos(b),9+6*t,r*sin(b)))
                curl.append((*q,4.5-2*t))
            _lock(p,curl,k,.97,6,1,VOID if k%3 else HIDE)
            if row==2 and k%2==0:
                stud(p,bulk+UP*.014,.0048,FELT)
    wreath(p,.069,.961,.85)
    # The arched gold forehead plate clears the brow at the center.
    def arch(a,t):
        return V((.074*sin(a),.073*cos(a),.96+.006*cos(a)+t*(.014+.076*cos(a)**4)))
    rows=[]
    for i in range(45):
        a=1.49*(i/22-1)
        q=V((sin(a),cos(a),0))
        rows.append([arch(a,0),arch(a,1),arch(a,1)-.005*q,arch(a,0)-.005*q])
    p.rings(rows,TRIM)
    for i in (0,1):
        tube(p,GOLD,[r[i] for r in rows],.0029)
    for k in range(-7,8):
        a=k*.184
        n=V((sin(a),cos(a),0))
        stud(p,arch(a,1)+UP*.005,.004,FELT)
        queen.jewel(p,arch(a,.46),.006,n)
    fibula(p,(0,.076,.993),.018)
    for s in (-1,1):
        tip=V((s*.054,.02,.883))
        necklace(p,[(s*.052,.013,.914),tip],4,.0027)
        p.ball(FELT,tip,(.005,.005,.009),n=10,m=7)
    # A silk fillet and two loose ringlets follow the moving tresses rig.
    hair=joint('tresses','LooseHair',(0,0,0))
    for s in (-1,1):
        rows=[]
        for k in range(46):
            t=k/45
            z=932-(342-23*s)*t
            x,w,y,bow=_section(z)
            a=V((x+s*w*.52+5*cos(t*15),y-8+3*cos(t*11),z))*.001
            rows.append([a+V((u*.011,d*.002,u*.009*t)) for u,d in
                        [(1,-1),(-1,-1),(-1,1),(1,1)]])
        hair.rings(rows,CLOTH)
        for j in [0,1]:
            tube(hair,GOLD,[r[j] for r in rows],.0018)
        for k in range(4):
            path=[]
            for i in range(49):
                t=i/48
                z=927-(231+19*k)*t
                x,w,y,bow=_section(z)
                a=TAU*(4*t+k*.25)
                path.append((x+s*w*.23+6*sin(a),y-5+6*cos(a),z,5.7-5*t**4))
            _lock(hair,path,k,.86,7,1,HIDE if k%3 else HORSE)


def tunic(p,s):
    def at(u,t,d=0):
        a=.048+u*3.04
        fold=.008*sin(38*u+t*.93)*t+.005*sin(61*u-t)
        return V((s*sin(a)*(.116+.067*t+fold+d),
                  cos(a)*(.097+.048*t+fold+d)-s*.039*t,
                  .556-t*(.312-.058*cos(a))+.011*t*cos(18*u)))
    # Each panel opens with its own thigh on the forward step.
    for lo,hi,mat in [(0,.794,CLOTH),(.794,.81,GOLD),(.81,.944,HIDE),
                      (.944,.957,TRIM),(.957,1,CLOTH)]:
        rows=[]
        for k in range(6):
            t=lo+(hi-lo)*k/5
            rows.append([at(i/72,t,d) for d,sign in ((0,1),(-.006,-1))
                        for i in range(73)[::s*sign]])
        p.rings(rows,mat)
    meander(p,lambda u,v:at(u,.876+.046*v,.004),12,.0018)
    # Two overlapping ranks of leather pteruges, weighted with bronze tips.
    for row in (0,1):
        for k in range(11):
            u=(k+.48+.28*row)/11
            end=.593-.215*row+.039*cos(k*.78)
            def tab(w,t):
                return at(u+w*.039,end*t,.011+.008*row+.007*t)
            loops=[]
            for t,width in [(1,.58),(.97,1),(.88,1),(.42,1),(0,.93)]:
                front=[tab(width*i/3,t) for i in range(-3,4)][::-s]
                loops.append(front+[V((q.x*.96,q.y*.96,q.z)) for q in reversed(front)])
            p.rings(loops[:3],TRIM)
            p.rings(loops[2:],HIDE)
            tube(p,GOLD,loops[2][:7],.0016)
            stud(p,tab(0,.79),.005,GOLD)


def spatha(blade,case):
    # Broad parallel edges meet in a short triangular tip. The scabbard
    # has a lateral slot along the edge used during the overarm draw.
    rows=[]
    for z,w in [(0,.022),(.315,.021),(.543,.016),(.601,.013),(.665,.00018)]:
        rows.append([(w*x,.0037*y,z) for x,y in [(1,0),(.74,1),(.18,1),(0,.48),
                    (-.18,1),(-.74,1),(-1,0),(-.74,-1),(-.18,-1),(0,-.48),(.18,-1),(.74,-1)]])
    blade.rings(rows,SILVER,False)
    for s in (-1,1):
        tube(blade,TRIM,[(0,.0025*s,z) for z in (.019,.123,.38,.546)],.0014)
    blade.rod(FELT,(0,0,-.19),(0,0,-.009),.011)
    for i in range(15):
        z=-.186+.0119*i
        blade.rod(TRIM,(0,0,z),(0,0,z+.002),.0116)
    blade.loft(HIDE,[(-.022,.013,.012),(-.014,.032,.019),
               (-.002,.046,.025),(.01,.046,.025)],24)
    blade.loft(GOLD,[(.005,.048,.026),(.013,.048,.026)],24)
    blade.ball(TRIM,(0,0,-.208),(.037,.029,.032),n=18,m=10)
    for s in (-1,1):
        fibula(blade,(0,.029*s,-.208),.017,(0,s,0))
    queen_sword._sleeve(case,HIDE,[(z,0) for z in [.015,.14,.37,.54,.65,.67]])
    for z,w in [(.036,.017),(.12,.016),(.309,.014)]:
        queen_sword._mount(case,z,w)
    for z in (.186,.251,.399,.544,.605,.65):
        queen_sword._sleeve(case,GOLD,[(z-.004,.002),(z+.004,.002)])
    for z in (.078,.217,.354,.47,.577):
        fibula(case,(0,.01,z),.013)
    case.ball(TRIM,(0,0,.667),(.02,.012,.013))


def decorate(j):
    livery(j['head'],{HORSE:HIDE})
    livery(j['hips'],{PLATE:HIDE,SILVER:TRIM})
    p=j['chest']
    livery(p,{PLATE:TRIM,SILVER:GOLD})
    # A gilded winged disk projects from the highest point of the cuirass.
    for s in (-1,1):
        for i in range(6):
            leaf(p,V((.015*s,.119,.727-.006*i)),
                 V((s*(.092-.006*i),.084+.007*i,.782-.019*i)),
                 V((.54*s,1,0)),.0075)
        fibula(p,(s*.082,.076,.785),.024,(s*.43,1,.2))
        livery(j['upper',s],{PLATE:CLOTH,SILVER:TRIM})
        for part in ('hand','fore','shin','foot'):
            livery(j[part,s],{PLATE:HIDE,SILVER:TRIM})
    fibula(p,(0,.124,.718),.028)


def build():
    queen.build(headdress=diadem,coat=tunic,weapon=spatha,decorate=decorate)
