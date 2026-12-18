"""Egyptian camel archer with an articulated recurved bow."""
from copy import copy
from math import cos, sin, sqrt
from forge import V, TAU, GOLD, WOOD, TRIM, PLUME, HIDE, VOID, SILVER
from soldier import tube, shell
from soldier_motion import rotation, curve
from egyptians_inlay import TURQUOISE, LAPIS
import egyptians


OFFSET=V((0,.012,.632))
SCALE=.896
LIMB=V((0,-.114,.332))
NOCK=V((.016,0,.032))
YAW=22


def _riding_leg(p,s):
    hip=V((s*.058,0,.52))
    knee=V((s*.244,.175,.254))
    ankle=V((s*.244,.104,-.018))
    thigh=V((s*.179,.105,.439))
    p.rod(PLUME,thigh,hip,.079,.086,n=24)
    p.ball(PLUME,thigh,(.074,.073,.073))
    p.rod(PLUME,knee,thigh,.045,.077,n=24)
    for t,m in [(.18,GOLD),(.22,LAPIS),(.26,TRIM)]:
        p.rod(m,knee.lerp(thigh,t),knee.lerp(thigh,t+.04),.049+.035*t,n=24)
    p.ball(PLUME,knee,(.045,.046,.044))
    egyptians.disk(p,knee+V((s*.043,0,0)),.022,(s,0,0))
    p.rod(HIDE,ankle,knee,.028,.041,n=20)
    for t,m in [(.1,GOLD),(.62,TRIM),(.8,GOLD),(.85,LAPIS),(.9,GOLD)]:
        p.rod(m,ankle.lerp(knee,t),ankle.lerp(knee,t+.05),.03+.014*t,n=20)
    x,y,z=ankle
    shell(p,HIDE,[(z-.036,.032,.075,x,y+.035),(z-.015,.033,.075,x,y+.032),
                  (z+.009,.031,.047,x,y+.012),(z+.029,.028,.035,x,y)])
    shell(p,VOID,[(z-.047,.032,.075,x,y+.037),(z-.033,.033,.076,x,y+.037)])


def _weapon(joint):
    grip=joint("bow","CompositeBow",(0,0,0),"body")
    grip.rod(HIDE,(0,0,-.059),(0,0,.059),.014)
    for s,label in [(-1,"Lower"),(1,"Upper")]:
        base=V((0,0,s*.048))
        grip.rod(GOLD,base*.68,base*1.21,.016)
        p=joint(("limb",s),label+"Limb",base,"bow")
        path=[base+V((0,y,s*z)) for y,z in [(0,0),(-.001,.053),(-.014,.118),
                    (-.042,.18),(-.083,.235),(-.116,.274),(-.125,.299),
                    (-.124,.317),(LIMB.y,LIMB.z)]]
        tube(p,WOOD,path,.011,10)
        for side in (-1,1):
            tube(p,GOLD,[pt+V((side*.009,0,0)) for pt in path],.003)
        for i,m in enumerate([LAPIS,GOLD,TURQUOISE,GOLD,LAPIS,GOLD]):
            a,b=path[1:3]
            p.rod(m,a.lerp(b,i/6),a.lerp(b,(i+1)/6),.013)
        tube(p,GOLD,path[-3:],.012)
        string=joint(("string",s),label+"String",(0,0,0),"bow")
        string.rod(TRIM,(0,0,0),(0,0,s),.002,n=6)

    arrow=joint("arrow","FlightArrow",(0,0,0),"body")
    arrow.rod(WOOD,(0,0,0),(0,.446,0),.005,n=8)
    arrow.rod(GOLD,(0,.421,0),(0,.449,0),.006,n=8)
    arrow.rod(SILVER,(0,.443,0),(0,.48,0),.016,.0005,n=4,smooth=False)
    for i in range(3):
        a=i*TAU/3
        d=V((cos(a),0,sin(a)))
        w=.001*V((-sin(a),0,cos(a)))
        rows=[]
        for y,r in [(.009,.006),(.025,.018),(.067,.015),(.091,.005)]:
            c=V((0,y,0))
            rows.append([c-w,c+d*r-w,c+d*r+w,c+w])
        arrow.rings(rows,TURQUOISE if i else PLUME,False)


def build(joint):
    # Use the same portrait, costume and grips as the other Nile guard.
    parts=[]
    def standing(key,name,pivot,parent):
        part=joint(key,name,OFFSET+SCALE*V(pivot),parent)
        parts.append(part)
        local=copy(part)
        local.pivot=V(pivot)
        return local

    hips=standing("hips","Archer",(0,0,.52),"body")
    shell(hips,PLUME,[(.431,.124,.088),(.49,.134,.113),(.548,.119,.101)])
    egyptians.belt(hips)
    egyptians.cuirass(standing("chest","ArcherCuirass",(0,0,.606),"hips"))
    egyptians.head(standing,"knight")
    egyptians.mantle(standing("cape","ArcherMantle",(0,-.066,.805),"chest"))
    for s,label in [(-1,"Left"),(1,"Right")]:
        _riding_leg(hips,s)
        upper=standing(("upper",s),label+"Sleeve",(s*.117,0,.795),"chest")
        fore=standing(("fore",s),label+"Bracer",(s*.155,.012,.617),("upper",s))
        hand=standing(("hand",s),label+"Glove",(s*.162,.15,.582),("fore",s))
        egyptians.arm(upper,fore,hand,s)
    for part in parts:
        for v in part.verts:
            v*=SCALE
            v+=OFFSET
    _weapon(joint)


def _arm(j,key,s,chest,hand,goal,pole):
    """Solve from shoulder to grip. The drawing elbow rises as the bow turns."""
    a,b=j["fore",s].origin,j["hand",s].origin
    shoulder=j["chest"].pivot+chest@j["upper",s].origin
    span=goal-hand@V((0,.031,.002))*SCALE-shoulder
    d=span.normalized()
    reach=min(span.length,a.length+b.length-.001)
    along=(reach**2+a.length_squared-b.length_squared)/(2*reach)
    outward=(pole-d*d.dot(pole)).normalized()
    elbow=d*along+outward*sqrt(max(0,a.length_squared-along**2))
    upper=a.rotation_difference(elbow)
    fore=b.rotation_difference(d*reach-elbow)
    key(("upper",s),chest.inverted()@upper,chest.inverted()@(span-d*reach))
    key(("fore",s),upper.inverted()@fore)
    key(("hand",s),fore.inverted()@hand)


def pose(j,key,action,t,phase):
    breath=sin(phase)
    aim=draw=release=fall=glance=bow_head=lower=cant=0.
    if action=="attack":
        aim,draw,release=curve(t,[(0,0,0,0),(7,.62,.25,0),(14,1,1,0),(16,1,1,0),
            (18,1,-.08,1),(20,1,.04,.98),(24,.96,0,.91),(33,.46,0,.55),(44,0,0,0)])
    elif action=="die":
        fall,=curve(t,[(0,0),(9,.08),(26,1),(32,.91),(40,1)])
    elif action=="idle":
        glance,=curve(t,[(0,0),(26,0),(40,14),(58,5),(88,-7),(120,0)])
    elif action=="kneel":
        # Turn the lower limb past the knee before dropping the arrow point.
        bow_head,lower,cant=curve(t,[(0,0,0,0),(8,.15,0,23),(24,.08,.66,29),(41,1,1,35)])
    sway=breath if action=="walk" else 0.
    chest=rotation((-4+1.5*breath-29*fall-11*bow_head,2-17*fall-2.8*sway,-10-25*aim+15*fall))
    key("chest",chest)
    key("head",chest.inverted()@rotation((-6-27*fall-10*aim-33*bow_head,3*aim-25*fall,glance+5+17*aim)))
    key("cape",rotation((-3-4*breath-(12 if action=="walk" else 0),3*breath,0)))

    # Shoot to the left of the tall neck. Match the yaw in Stage._face.
    # Anchor the string beside the right cheek. Cant the lower limb away
    # from the rider's knee without changing the arrow's line of flight.
    direction=rotation((0,0,YAW))
    anchor=direction@V((.073,.071,1.426))
    shot=rotation((-23,0,YAW+3.7))@rotation((0,28,0))
    bow=rotation((-4-22*fall-19*lower,19+42*fall,43-17*fall)).slerp(shot,aim)
    if cant:
        bow=bow@rotation((0,cant,0))
    drawn=anchor-shot@(NOCK-V((0,.319,0)))
    grip=V((-.189,.265,1.254+.009*breath)).lerp(drawn,aim)
    grip+=V((-.076,.016,-.117))*fall
    grip+=V((-.012,.015,-.087))*lower
    key("bow",bow,grip)
    nock=NOCK-V((0,.18+.139*draw,0))
    for s in (-1,1):
        q=rotation((s*19*draw,0,0))
        key(("limb",s),q)
        tip=j["limb",s].pivot+q@V((0,LIMB.y,s*LIMB.z))
        line=tip-nock
        key(("string",s),V((0,0,s)).rotation_difference(line),nock,(1,1,line.length))
    start=grip+bow@nock
    _arm(j,key,-1,chest,bow,grip,V((-.8,0,-1)))
    fingers=start+aim*V((.015,.003,0))+release*V((.14,-.212,.012))
    _arm(j,key,1,chest,bow@rotation((0,0,30*aim)),fingers,V((1,.52-.98*aim,-1+.5*aim)))

    arrow=bow
    size=1.
    if action=="attack" and 16<t<44:
        if t<=25:
            # The tangent of the arc follows the arrow through frame 24.
            u=(t-16)/8
            start=anchor+rotation((0,0,YAW+3.7))@V((0,.737*u,-.314*u-.116*u*u))
            arrow=rotation((-23-12*u,0,YAW+3.7))
            size=1. if t<=24 else .001
        else:
            size,=curve(t,[(26,.001),(40,.001),(44,1)])
    key("arrow",arrow,start,(size,)*3)
