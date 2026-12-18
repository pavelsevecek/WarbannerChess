"""Gilt round shields, thrusting spear, cavalry saber and crescent battle staff."""
from math import cos, sin, pi, radians, degrees
from forge import V, TAU, WOOD, GOLD, TRIM, PLUME, HIDE, IRON, SILVER, PLATE
from soldier import tube, stud
from soldier_motion import bend_joint, curve, rotation
import bishop_arms


def rosette(p,center,r,axis=V((0,1,0)),metal=GOLD):
    """Eight faceted petals around an enamel boss."""
    axis=axis.normalized()
    u=axis.orthogonal().normalized()
    v=axis.cross(u)
    for i in range(8):
        a=i*pi/4
        outward=u*cos(a)+v*sin(a)
        across=axis.cross(outward)
        base=len(p.verts)
        for x,y,h in [(.1,0,0),(.46,-.23,0),(1,0,0),(.46,.23,0),(.54,0,.145)]:
            p.verts.append(center+r*(x*outward+y*across+h*axis))
        for k in range(4):
            p.face([base+k,base+(k+1)%4,base+4],metal)
    p.rod(TRIM,center-.025*r*axis,center+.16*r*axis,.28*r,.215*r,12)
    stud(p,center+.15*r*axis,.155*r,PLUME)


def shield(p):
    hand=V((-.162,.181,.584))
    a=radians(22)
    right,front=V((cos(a),sin(a),0)),V((-sin(a),cos(a),0))
    up=V((0,0,1))
    def point(r,t,h=0):
        return hand+front*(.085-1.10*r*r+h)+r*(right*cos(t)-up*sin(t))
    def ring(r,h):
        return [point(r,TAU*i/64,h) for i in range(64)]
    # Curved planking and concentric layers of repoussé brass. Wind from the
    # rear center out to the rim, then return over the convex front.
    p.rings([ring(r,h) for r,h in [(.02,-.015),(.108,-.015),(.174,-.015),
            (.184,-.012),(.184,-.002),(.173,0),(.106,0),(.019,0)]],WOOD)
    for mat,profile in [
            (TRIM,[(.184,-.014),(.187,-.011),(.187,.002),(.181,.004),(.167,.003)]),
            (PLUME,[(.17,.002),(.153,.002)]),
            (GOLD,[(.155,.002),(.151,.006),(.139,.007),(.133,.003)]),
            (PLATE,[(.135,.002),(.094,.003),(.055,.002)]),
            (TRIM,[(.06,.003),(.054,.012),(.039,.013)]),
            (GOLD,[(.042,.012),(.035,.025),(.021,.034),(.005,.038)])]:
        p.rings([ring(r,h) for r,h in profile],mat,True,False)
    for r,h in [(.184,.004),(.169,.004),(.154,.005),(.133,.005),(.059,.007)]:
        tube(p,GOLD,ring(r,h),.002,6,True)
    for k in range(32):
        a=k*TAU/32
        stud(p,point(.161,a,.003),.0033,GOLD)
        # Twin cut borders interlace in a zigzag around the rolled rim.
        for s in [-1,1]:
            p.rod(TRIM,point(.167,a,.003),point(.155,a+s*pi/32,.004),.0016,n=5)
        if k%2:
            continue
        r=.13 if k%4==0 else .107
        path=[point(.055,a-.14,.01),point(.088,a-.112,.005),point(r,a,.005),
              point(.088,a+.112,.005),point(.055,a+.14,.01)]
        tube(p,GOLD,path,.0026,6)
        p.rod(TRIM,point(.058,a,.009),point(r-.01,a,.006),.008,.001,6)
        stud(p,point(.117,a+pi/16,.005),.0036,TRIM)
    rosette(p,point(0,0,.038),.022,front)
    p.rod(HIDE,hand-up*.062,hand+up*.062,.009)
    for s in (-1,1):
        p.rod(IRON,hand+s*up*.056,hand+s*up*.071+.068*front,.008,.012)
        p.rod(TRIM,point(.071,s*pi/2,-.022),point(.071,s*pi/2,-.013),.015,.019)


GRIP=V((.162,.181,.584))


def spear(p):
    def at(h):
        return GRIP+V((0,0,h))
    p.rod(WOOD,at(-.489),at(.508),.0082,.009)
    p.rod(IRON,at(-.507),at(-.46),.005,.0096)
    p.rod(HIDE,at(-.084),at(.083),.0095)
    p.rod(IRON,at(.431),at(.527),.01,.0125)
    for h in (-.46,-.084,.079,.429,.458,.49,.51):
        p.rod(GOLD,at(h),at(h+.005),.011,.0125)
    # Broad, diamond-section leaf with barbed shoulders and a chased midrib.
    levels=[(.512,.011,.007),(.502,.024,.002),(.523,.021,.006),(.545,.02,.007),
            (.589,.014,.006),(.634,.007,.003),(.681,.0003,.0003)]
    p.rings([[at(h)+V((w*x,d*y,0)) for x,y in [(1,0),(.69,.54),(0,1),
             (-.69,.54),(-1,0),(-.69,-.54),(0,-1),(.69,-.54)]]
             for h,w,d in levels],SILVER,False)
    for s in [-1,1]:
        p.rod(TRIM,at(.521)+V((0,s*.006,0)),at(.624)+V((0,s*.003,0)),.002,.0005,6)
        tube(p,IRON,[at(.461)+V((s*x,0,z)) for x,z in
                     [(.008,0),(.016,.005),(.025,0),(.028,-.009)]],.002)


def brace(j,pose,t):
    # Plant the spear before lowering the body. The elbow folds out while
    # the hand stays on the grip, keeping the metal shoe on the ground.
    hips=rotation(pose["hips"])
    torso=hips@rotation(pose["chest"])
    chest=j["hips"].pivot+pose["shift"]+hips@j["chest"].origin
    shoulder=chest+torso@j["upper",1].origin
    a,b=j["fore",1].origin,j["hand",1].origin
    span=V((.219,.15,.517))-shoulder
    elbow=bend_joint(a,b,span,V((.6,-.5,-1)))
    upper=a.rotation_difference(elbow)
    fore=b.rotation_difference(span-elbow)
    weight,=curve(t,[(0,0),(10,1)])
    for key,q in [("upper",torso.inverted()@upper),("fore",upper.inverted()@fore)]:
        joint=rotation(pose[key,1]).slerp(q,weight)
        pose[key,1]=tuple(map(degrees,joint.to_euler()))


def thrust(j,pose,t,action):
    """Keep the spear upright while walking. Lower it outside the elbow,
    extend the leading arm into the target at frame 17, then recover."""
    phase=TAU*t/(30 if action=="walk" else 90)
    pitch,lean=-4+2*sin(phase),3
    if action=="kneel":
        brace(j,pose,t)
        pitch,lean=curve(t,[(0,-4,3),(10,0,0)])
    if action=="walk":
        pose["upper",1]=(5+7*cos(phase),-8,0)
        pose["fore",1]=(3-3*sin(phase),2,4)
        pitch-=6+3*cos(phase)
    if action=="attack":
        pose["upper",1]=curve(t,[(0,4,-4,-3),(8,-21,-17,-3),(12,-14,-21,-6),
            (17,15,-24,1),(20,29,-29,-18),(28,-8,-14,0),(38,4,-4,-3)])
        pose["fore",1]=curve(t,[(0,-7,4,10),(8,28,5,9),(12,19,3,5),
            (17,28,3,7),(20,7,3,-8),(28,10,4,6),(38,-7,4,10)])
        pitch,lean=curve(t,[(0,-4,3),(6,-24,4),(12,-78,-3),
                           (17,-85,-13),(21,-89,-12),(28,-68,-10),(38,-4,3)])
    if action=="die":
        pitch,lean=curve(t,[(0,-4,3),(7,9,28),(14,-62,35),(21,-90,20),(38,-90,20)])
    # Cancel rotations above the wrist so the long shaft never follows
    # the torso's full pitch or rolls through the opposite shoulder.
    parent=rotation(pose["hips"])@rotation(pose["chest"])@rotation(pose["upper",1])@rotation(pose["fore",1])
    world=rotation((pitch,0,0))@rotation((0,lean,0))
    pose["hand",1]=tuple(map(degrees,(parent.inverted()@world).to_euler()))


def saber(p):
    tilt,roll=radians(19),radians(-27)
    up=V((0,sin(tilt),cos(tilt)))
    side=V((cos(roll),sin(roll)*cos(tilt),-sin(roll)*sin(tilt)))
    face=up.cross(side)
    def point(z,x=0,d=0):
        return GRIP+up*z+side*x+face*d
    blade=[]
    for k in range(25):
        t=k/24
        w=.017+.004*sin(pi*t)-.0168*t**12
        blade.append([point(.05+.47*t,.109*t*t-.064*t+x*w,.0028*y) for x,y in
                      [(1,0),(.74,1),(.39,.6),(-.68,.87),(-1,0),(-.68,-.87),(.39,-.6),(.74,-1)]])
    p.rings(blade,SILVER,False)
    tube(p,GOLD,[row[1] for row in blade[:21]],.0014)
    p.rod(HIDE,point(-.064),point(.052),.0095)
    for s in (-1,1):
        tube(p,GOLD,[point(z,s*x) for z,x in [(.049,0),(.055,.027),(.046,.062),(.032,.075)]],.0055)
        stud(p,point(.032,s*.075),.009,GOLD)
        rosette(p,point(.051,0,s*.008),.017,s*face)
    tube(p,TRIM,[point(-.05),point(-.073,.002),point(-.085,.018),point(-.081,.031)],.011)
    stud(p,point(-.081,.031),.009,PLUME)


def staff(p):
    bishop_arms._haft(p)
    bishop_arms._socket(p)
    # An open crescent with a pierced center and a suspended eight-point star.
    center=p.pivot+V((0,0,.721))
    front=V((0,1,0))
    rows=[]
    for i in range(41):
        u=i/40
        a=(u-.5)*pi*1.52
        radial=V((sin(a),0,-cos(a)))
        width=.002+.037*sin(pi*u)**1.3
        depth=.003+.015*sin(pi*u)
        rows.append([center+radial*(.112-width*x)+front*depth*y for x,y in
                     [(0,0),(.17,.79),(.62,1),(1,.52),(1,-.52),(.62,-1),(.17,-.79)]])
    p.rings(rows,GOLD,False)
    tube(p,SILVER,[row[0] for row in rows],.0025)
    for s in [-1,1]:
        tube(p,TRIM,[row[2*s] for row in rows],.0022)
        for k in range(6,36,4):
            stud(p,rows[k][2*s],.004,PLUME)
    star=center+V((0,0,.009))
    p.rod(GOLD,center-V((0,0,.08)),star,.004)
    for s in [-1,1]:
        rosette(p,star+.001*s*front,.052,s*front)
