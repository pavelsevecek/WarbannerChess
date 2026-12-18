"""Longbows, strings and back quivers. The grip is at zero, with +Y downrange."""
from math import cos, pi, radians, sin
from mathutils import Quaternion
from forge import V, TAU, HIDE, HORSE, WOOD, GOLD, TRIM, IRON, VOID, SILVER, CLOTH, PLUME
from soldier import tube, stud
from soldier_motion import curve, rotation


X=V((1,0,0))
Y=V((0,1,0))
Z=V((0,0,1))
SECTIONS=("limb","mid","tip")
MOUTH=V((.095,-.133,.819))
SLANT=V((.195,.017,.359)).normalized()


def nock(draw):
    return V((.016,-.115-.285*draw,.028))


def _grip(p):
    p.loft(HIDE,[(-.058,.015,.014),(-.041,.012,.014),(.012,.011,.014),
                 (.028,.010,.013),(.055,.016,.014)],n=16)
    # Overlapping turns of leather leave a narrow shelf above the fingers.
    tube(p,HORSE,[V((.011*cos(a),.013*sin(a),-.046+.009*a/TAU))
                  for a in (i*TAU/12 for i in range(91))],.0018)
    for s in (-1,1):
        p.rod(GOLD,Z*.044*s,Z*.055*s,.016,.018,n=16)
        p.rod(VOID,Z*.047*s,Z*.051*s,.0175,n=16)
    p.box(TRIM,(.012,0,.021),(.016,.02,.004),.001)


def _limb(joint,kit,s,label,accent):
    # The yumi has a long reflexed upper limb and the grip below centre.
    yumi=kit.__name__=="japanese"
    length=(.522 if s<0 else .738) if yumi else (.52 if s<0 else .578)
    def axis(t):
        y=-.115*t*t
        if yumi:
            y+=.021*sin(TAU*t)*sin(pi*t)+.053*(t**10-t*t)
        elif kit.__name__=="celts":
            y+=.021*(t**8-t*t)
        return V((0,y,s*(.05+t*(length-.05))))
    def surface(t,u,v,pad=0):
        normal=(axis(t+.0001)-axis(t-.0001)).cross(s*X).normalized()
        w=.016-.010*max(t,0)**1.45+pad
        d=.012-.006*t+pad
        return axis(t)+X*(s*u*w)+normal*(v*d)
    # Flat back, rounded belly, two pale laminations running along the edges.
    outline=[(1,.49),(.8,.9),(.52,1),(-.52,1),(-.8,.9),(-1,.49),
             (-.98,-.27),(-.69,-.77),(-.29,-1),(.29,-1),(.69,-.77),(.98,-.27)]
    def band(p,mat,a,b,h):
        p.rings([[surface(t,u,v,h) for u,v in outline] for t in (a,b)],mat)
    parent="bow"
    cuts=(0,.31,.65,1.)
    for i,section in enumerate(SECTIONS):
        a,b=cuts[i:i+2]
        p=joint((section,s),label+section.title(),axis(a),parent)
        parent=(section,s)
        ts=[a+(b-a)*k/12 for k in range(13)]
        p.rings([[surface(t,u,v) for u,v in outline] for t in ts],VOID if yumi else WOOD,
                planar=lambda pt:(.09+abs(pt.z),.45+pt.y*.9+pt.x))
        for side in (-1,1):
            tube(p,GOLD if yumi else TRIM,[surface(t,side,.36) for t in ts],.0018)
        # Bind the stave at the flex points. Collars bridge the joints on draw.
        for m,start,end in [(GOLD,-.013,-.004),(accent,-.004,.03),(TRIM,.03,.04)]:
            band(p,m,a+start,a+end,.002)
        if i==0:
            # Braided gold wire on the back of the lower fade.
            for side in (-1,1):
                path=[]
                for k in range(33):
                    turn=TAU*k/16
                    path.append(surface(.05+.23*k/32,side*.53*sin(turn),1.08+.13*side*cos(turn)))
                tube(p,GOLD,path,.0017)
        if yumi:
            for t in (.12,.21):
                for h in (0,.013):
                    band(p,TRIM,a+t+h,a+t+h+.006,.001)
    # Grooved horn nocks with a loop of waxed thread below each finial.
    tip=axis(1)
    tangent=(tip-axis(.99)).normalized()
    p.rod(IRON,axis(.925),tip,.009,.007)
    p.rod(GOLD,axis(.923),axis(.938),.010)
    p.rod(VOID,tip,tip+.014*tangent,.007,.002)
    p.rod(TRIM,tip-.005*tangent,tip+.004*tangent,.008)
    stud(p,tip+.013*tangent,.004,GOLD)
    p.notch=tip
    tail=nock(0.)
    cord=joint(("string",s),label+"String",tail,"bow")
    cord.rod(TRIM,tail,tip,.0019,n=7)
    cord.rod(HIDE,tail,tail.lerp(tip,.09),.0024,n=7)
    cord.rod(GOLD,tail.lerp(tip,.09),tail.lerp(tip,.112),.0025,n=7)


def bend(j,key,draw):
    """Flex each limb to the draw hand while conserving both string lengths."""
    tail=nock(draw)
    for s in (-1,1):
        joints=[j[section,s] for section in SECTIONS]
        points=[p.pivot for p in joints]+[joints[-1].notch]
        rest=points[-1]-nock(0.)
        spans=[b-a for a,b in zip(points,points[1:])]
        # Each section inherits the preceding section's bend at its base.
        def line(angle):
            tip=points[0].copy()
            for span,fraction in zip(spans,(.22,.66,1.)):
                tip+=Quaternion(X,s*angle*fraction)@span
            return tip-tail
        lo,hi=0.,.8
        if draw:
            for _ in range(16):
                mid=(lo+hi)*.5
                if line(mid).length_squared>rest.length_squared:
                    lo=mid
                else:
                    hi=mid
        for section,fraction in zip(SECTIONS,(.22,.44,.34)):
            key((section,s),Quaternion(X,s*lo*fraction))
        key(("string",s),rest.rotation_difference(line(lo)),tail-nock(0.))


def _shaft(p,tail,direction,length,accent):
    # Three vanes, trimmed to a low swept profile and bound at both ends.
    def at(t):
        return tail+t*direction
    p.rod(WOOD,at(.005),at(length),.0047,.0041,n=9)
    p.rod(VOID,tail,at(.016),.0052,n=8)
    for t in (.012,.097):
        p.rod(TRIM,at(t),at(t+.008),.006,n=8)
    x=direction.orthogonal().normalized()
    y=direction.cross(x)
    for i in range(3):
        a=TAU*i/3
        wing=x*cos(a)+y*sin(a)
        side=direction.cross(wing)*.001
        rows=[]
        for t,r in [(.019,.005),(.029,.018),(.045,.018),(.05,.017),(.081,.011),(.098,.005)]:
            base=at(t)+wing*.003
            end=at(t)+wing*r+.65*side
            rows.append([base-side,end-side,end+side,base+side])
        for k in range(len(rows)-1):
            p.rings(rows[k:k+2],VOID if k==2 else accent if i==0 else CLOTH,False,False)


def _arrow(p,accent):
    _shaft(p,V((0,0,0)),Y,.481,accent)
    p.rod(IRON,.45*Y,.478*Y,.0057,.007)
    for t in (.448,.455,.469):
        p.rod(GOLD,t*Y,(t+.004)*Y,.007)
    # Faceted bodkin with a polished spine and a reinforced socket.
    p.rings([[Y*t+X*(w*u)-Z*(h*v) for u,v in [(1,0),(0,1),(-1,0),(0,-1)]]
             for t,w,h in [(.472,.006,.006),(.48,.017,.007),(.494,.012,.005),
                           (.52,.0004,.0004)]],SILVER,False)


def _quiver(p,kit,accent):
    # A tapering leather case carried diagonally, with the fletching clear
    # of the right shoulder and the lower end lashed above the left hip.
    axis=SLANT
    x=Y.cross(axis).normalized()
    y=axis.cross(x)
    def at(t):
        return MOUTH+t*axis
    def rim(t,r):
        return [at(t)+r*(cos(a)*x+sin(a)*y) for a in (TAU*k/24 for k in range(24))]
    p.rings([rim(t,r) for t,r in [(-.406,.029),(-.39,.038),(-.16,.045),
             (-.04,.051),(0,.054),(0,.048),(-.041,.045)]],HIDE,True,False)
    p.rod(VOID,at(-.045),at(-.04),.046,n=24)
    for t,w,r,m in [(-.411,.027,.04,IRON),(-.39,.009,.042,GOLD),
                    (-.291,.166,.047,CLOTH),(-.294,.009,.049,TRIM),(-.134,.01,.05,TRIM),
                    (-.076,.071,.055,accent),(-.079,.007,.056,GOLD),(-.01,.01,.057,TRIM)]:
        p.rings([rim(t,r),rim(t+w,r)],m,True,False)
    p.rod(IRON,at(-.413),at(-.408),.04,n=24)
    for pt in rim(-.04,.055)[::2]:
        stud(p,pt,.0038,GOLD)
    badge={"japanese":"mon","vikings":"brooch","celts":"triskele"}[kit.__name__]
    getattr(kit,badge)(p,at(-.207)-.047*y,.042,-y)
    # Short anchor straps disappear under the shoulder and belt fittings.
    for t in (-.056,-.30):
        c=at(t)
        p.rod(HIDE,c,c+.085*Y,.015,n=10)
        tube(p,HORSE,rim(t,.056 if t>-.1 else .045),.005,closed=True)
    for i in range(7):
        a=TAU*i/6
        side=(x*cos(a)+y*sin(a)) if i<6 else V((0,0,0))
        direction=(axis+.096*side).normalized()
        start=at(.143+.015*sin(4*i))+.047*side
        _shaft(p,start,-direction,.21,accent)


def fall(j,key,t,angles,offsets):
    # As the archer falls back, the case slips out over his shoulder.
    # The heel of the case contacts first, then the rim bounces and rolls.
    if t<=13:
        key("quiver",Quaternion())
        return
    x,y,z,tilt,yaw,roll=curve(t,[
        (13,.153,-.308,.577,12,2,0),(17,.305,-.513,.314,57,14,-22),
        (19,.408,-.637,.185,72,21,-43),(21,.499,-.729,.115,82,28,-62),
        (23,.54,-.777,.074,89,31,-75),(26,.557,-.790,.096,86,33,-93),
        (30,.57,-.8,.074,89,35,-111),(34,.566,-.796,.074,89,35,-104)])
    chest=j["hips"].pivot+offsets["hips"]+angles["hips"]@j["chest"].origin
    inverse=(angles["hips"]@angles["chest"]).inverted()
    orient=rotation((tilt,0,yaw))@Quaternion(SLANT,radians(roll))
    key("quiver",inverse@orient,inverse@(V((x,y,z))-chest)-j["quiver"].origin)


def build(joint,kit):
    accent=kit.GREEN if kit.__name__=="celts" else PLUME if kit.__name__=="japanese" else IRON
    _grip(joint("bow","Longbow",(0,0,0)))
    for s,label in [(-1,"Lower"),(1,"Upper")]:
        _limb(joint,kit,s,label,accent)
    _arrow(joint("arrow","FlightArrow",(0,0,0)),accent)
    _quiver(joint("quiver","Quiver",MOUTH,"chest"),kit,accent)
