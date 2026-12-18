"""A yari, a mounted swordsman's tachi and a monk's six-ring staff."""
from math import cos, sin, pi, radians
from forge import V, TAU, GOLD, TRIM, CLOTH, HIDE, IRON, SILVER, VOID, PLATE
from soldier import tube, stud
from eastern_arms import GRIP
from japanese_royals import mon
import bishop_arms


def spear(p):
    def at(z):
        return GRIP+V((0,0,z))
    p.rod(VOID,at(-.484),at(.501),.0086,.0095)
    p.rod(IRON,at(-.513),at(-.465),.004,.01)
    p.rod(HIDE,at(-.097),at(.106),.0098)
    p.rod(IRON,at(.404),at(.497),.010,.012)
    for h in (-.468,-.099,.104,.405,.423,.445,.478,.49):
        p.rod(GOLD,at(h),at(h+.005),.011,.012,n=12)
    for i in range(12):
        z=.118+.022*i
        p.rod(CLOTH,at(z),at(z+.009),.0097,n=10)
    # A triangular ridge runs up the long, straight point. Two forged
    # side blades sweep out from the socket of the jumonji yari.
    levels=[(.486,.009,.007),(.516,.017,.009),(.542,.016,.008),
            (.635,.009,.004),(.681,.0003,.0003)]
    p.rings([[at(h)+V((w*x,d*y,0)) for x,y in
             [(1,0),(0,1),(-1,0),(-.64,-.63),(.64,-.63)]]
             for h,w,d in levels],SILVER,False)
    for s in (-1,1):
        rows=[]
        for x,z,w in [(0,.517,.015),(.019,.517,.012),(.041,.523,.009),
                      (.056,.535,.006),(.064,.551,.0002)]:
            rows.append([at(z)+V((s*x,.39*w*y,w*d))
                         for y,d in [(1,0),(0,1),(-1,0),(0,-1)][::s]])
        p.rings(rows,SILVER,False)
        # Short silk ties under the blade.
        for i in range(4):
            a=i*pi/4
            root=at(.417)+V((s*.012*cos(a),.01*sin(a),0))
            end=root+V((s*(.026+.008*i),-.014*sin(a),-.07-.014*sin(i*3)))
            p.rod(CLOTH,root,end,.0025,.006,6)


def saber(p):
    # The grip follows the mounted sword arc. Build the steel ridge and
    # the bright edge separately so both stay visible during the cut.
    tilt,roll=radians(19),radians(-27)
    up=V((0,sin(tilt),cos(tilt)))
    side=V((cos(roll),sin(roll)*cos(tilt),-sin(roll)*sin(tilt)))
    face=up.cross(side)
    def at(z,x=0,y=0):
        return GRIP+up*z+side*x+face*y
    rows=[]
    for i in range(33):
        t=i/32
        w=.014-.005*t-.0089*t**17
        x=.038*t*t+.006*t+.009*t**17
        rows.append([at(.054+.466*t,x+w*u,w*.28*v)
                     for u,v in [(1,-.52),(1,.52),(.48,1),(-.45,.74),
                                  (-1,0),(-.45,-.74),(.48,-1)]])
    p.rings(rows,PLATE,False)
    tube(p,SILVER,[row[4] for row in rows],.0018)
    tube(p,IRON,[row[0] for row in rows],.001)
    p.rod(CLOTH,at(-.112),at(.05),.011)
    for s in (-1,1):
        tube(p,VOID,[at(-.106+.15*i/80,.011*cos(i*pi/5),.011*sin(s*i*pi/5))
                     for i in range(81)],.0036,5)
    p.rod(VOID,at(.044),at(.052),.043,n=24)
    p.rod(GOLD,at(.046),at(.05),.044,n=24)
    for i in range(8):
        a=i*pi/4
        stud(p,at(.052,.031*cos(a),.031*sin(a)),.0037,GOLD)
    for a,b,r in [(-.114,-.107,.014),(.037,.045,.014),(.052,.076,.015)]:
        p.rod(TRIM,at(a),at(b),r,n=12)


def staff(p):
    bishop_arms._haft(p)
    bishop_arms._socket(p)
    # The six loose brass rings are threaded around the curved head.
    c=p.pivot+V((0,0,.707))
    hoop=[c+V((.079*sin(i*TAU/40),0,.093*cos(i*TAU/40))) for i in range(40)]
    tube(p,GOLD,hoop,.0085,10,True)
    for s in (-1,1):
        for k in range(3):
            a=1.7+.34*k
            hook=c+V((s*.079*sin(a),0,.093*cos(a)))
            normal=V((s*.53,-.85,0))
            ring=[hook+normal*.03*sin(i*TAU/20)+V((0,0,.029*cos(i*TAU/20)-.009))
                  for i in range(20)]
            tube(p,TRIM if k==1 else GOLD,ring,.0044,7,True)
            stud(p,hook,.011,TRIM)
        tube(p,GOLD,[c+V((s*x,0,z)) for x,z in
             [(0,-.094),(.029,-.065),(.024,-.026),(.008,-.012),(0,.017)]],.005)
        mon(p,c+V((0,s*.005,0)),.033,(0,s,0))
    p.ball(GOLD,c+V((0,0,.092)),(.021,.018,.019))
    p.rod(GOLD,c+V((0,0,.103)),c+V((0,0,.136)),.014,.001)
