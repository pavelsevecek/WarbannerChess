"""A Roman twin-skein ballista with a gilded aquila on a square vexillum."""
from math import atan2, cos, degrees, pi, radians, sin, sqrt

from forge import (V, TAU, WOOD, HORSE, SKIN, HIDE, IRON, GOLD, TRIM, PLATE,
                   CLOTH, PLUME, JADE, SILVER, VOID)
from rook import SiegePart, SIDES, bolt
from soldier import tube
from soldier_motion import curve
from soldier_surfaces import armor_material
import rook_carriage
import rook_motion

UP=V((0,0,1))
Y=V((0,1,0))
AXLE=V((0,0,.527))
HEIGHT=.61
PIN=.15
CROSS=.118
ARM=.276
LENGTH=.664
REST=34
ZERO=rook_motion.ZERO


def draw(angle):
    # The two halves of the cord keep their length as the arms sweep out.
    a=radians(angle)
    x=PIN+ARM*cos(a)
    reach=sqrt(max(0,(PIN+ARM)**2-x*x))
    return CROSS-ARM*sin(a)-reach,degrees(atan2(reach,x))


NOCK,STRING=draw(REST)


def chassis(p):
    for s in SIDES:
        x=.134*s
        p.box(SKIN,(x,0,.258),(.067,.64,.058),.005)
        for d in SIDES:
            p.beam(WOOD,(x,d*.243,.278),(s*.072,d*.014,.51),.06,.061,.004)
            p.box(IRON,(x,d*.243,.26),(.075,.078,.062),.002)
            bolt(p,(x+s*.039,d*.243,.26),(s,0,0),.008,GOLD)
            p.box(WOOD,(s*.116,d*.151,.327),(.242,.038,.034),.003)
        p.beam(HORSE,(x,0,.28),(x,0,.442),.052,.049)
        p.box(IRON,(s*.072,0,.501),(.034,.082,.109),.005)
        a=V((s*.107,0,.527))
        p.rod(TRIM,a,a+V((s*.035,0,0)),.041,.034,16)
        bolt(p,a+V((s*.036,0,0)),(s,0,0),.018,GOLD)
        # The rearmost bracket takes the weight of the standard.
        p.beam(WOOD,(x,-.254,.26),(0,-.436,.285),.033,.046)
    p.rod(IRON,(-.115,0,.527),(.115,0,.527),.026,n=18)
    p.box(IRON,(0,-.433,.291),(.081,.064,.067),.006)


def shield(p,s):
    # Gently curved rectangular shields with a square umbo and thunderbolts.
    def point(y,z,h=0):
        return V((s*(.236-.64*y*y+h),y,.367+z))
    for i in range(19):
        y=(i-9)*.029
        a=point(y,0)
        p.box(CLOTH,a,(.021,.031,.179),.002,(0,0,degrees(atan2(1.28*y*s,1))))
    for d in SIDES:
        for z,mat,r in [(.09,TRIM,.009),(.073,GOLD,.0026)]:
            tube(p,mat,[point(k*.028,d*z,.01) for k in range(-10,11)],r)
        tube(p,TRIM,[point(.277*d,z,.01) for z in (-.09,.09)],.009)
        for k in range(-4,5):
            bolt(p,point(k*.061,d*.081,.014),(s,0,0),.0045,GOLD)
        for k in (-1,1):
            path=[point(d*x,k*z,.014) for x,z in
                  [(.044,.013),(.101,.047),(.089,.021),(.162,.043),(.145,.019),(.237,.061)]]
            tube(p,GOLD,path,.005)
        for i in range(4):
            y=.185+.02*i
            tube(p,TRIM,[point(d*y,-.008,.013),point(d*(y+.008),.008,.013)],.002)
    p.box(IRON,point(0,0,.013),(.011,.115,.116),.003)
    for i in SIDES:
        for k in SIDES:
            bolt(p,point(.044*i,.043*k,.02),(s,0,0),.007,GOLD)
    p.rod(GOLD,point(0,0,.017),point(0,0,.024),.052,.046,n=24)
    p.ball(PLATE,point(0,0,.024),(.026,.041,.041),n=20,m=10)
    bolt(p,point(0,0,.049),(s,0,0),.012,TRIM)


def rail(p):
    p.box(SKIN,(0,-.047,.519),(.098,.732,.079),.006)
    # Leave the groove and both sides of the nock open to the cord.
    for s in SIDES:
        x=.033*s
        p.box(HORSE,(x,-.045,.569),(.032,.726,.035),.004)
        p.box(TRIM,(x,-.045,.587),(.031,.729,.005),.001)
        p.box(CLOTH,(s*.05,-.044,.537),(.005,.71,.035),.001)
        for z in (.52,.554):
            p.box(GOLD,(s*.053,-.044,z),(.004,.714,.004))
        for i in range(-5,5):
            bolt(p,(s*.053,.07*i,.537),(s,0,0),.005,TRIM)
    for y in (-.395,-.22,-.07,.295):
        p.box(IRON,(0,y,.535),(.114,.033,.102),.002)
        p.box(TRIM,(0,y,.535),(.116,.009,.103),.002)
    # Paired transverse beams join the winding towers above and below the slot.
    for z in (.482,.738):
        p.box(WOOD,(0,CROSS,z),(.47,.12,.054),.005)
        p.box(CLOTH,(0,CROSS+.06,z),(.465,.005,.037),.001)
        for d in SIDES:
            p.box(GOLD,(0,CROSS+.064,z+.019*d),(.465,.006,.005))
        for x in (-.21,-.09,0,.09,.21):
            bolt(p,(x,CROSS+.063,z),(0,1,0),.008,IRON)
        for s in SIDES:
            p.box(IRON,(s*.212,CROSS,z),(.032,.135,.066),.004)
            bolt(p,(s*.212,CROSS+.068,z),(0,1,0),.009,GOLD)
    for s in SIDES:
        x=s*PIN
        p.box(SKIN,(s*.079,CROSS,.61),(.029,.108,.219),.003)
        p.box(GOLD,(s*.079,CROSS+.055,.61),(.016,.004,.214))
        # A pair of forked cheeks suspend the winch from the stock.
        p.box(SKIN,(s*.069,-.316,.501),(.074,.054,.037),.004)
        p.box(IRON,(s*.102,-.316,.471),(.02,.055,.102),.004)
        bolt(p,(s*.113,-.316,.504),(s,0,0),.011,GOLD)
        p.rod(HIDE,(x,CROSS,.501),(x,CROSS,.719),.047,n=24)
        for k in range(16):
            rope=[]
            for i in range(14):
                t=i/13
                a=TAU*k/16+t*1.7
                r=.044+.005*cos(pi*t)**2
                rope.append((x+r*cos(a),CROSS+r*sin(a),.505+.21*t))
            tube(p,JADE,rope,.0092,6)
        for z in (.508,.711):
            p.rod(IRON,(x,CROSS,z-.011),(x,CROSS,z+.011),.062,n=24)
            p.rod(TRIM,(x,CROSS,z-.006),(x,CROSS,z+.006),.064,n=24)
        for z in (.448,.775):
            for mat,h,r in [(IRON,0,.059),(GOLD,.009,.056),(PLATE,.016,.042)]:
                p.rod(mat,(x,CROSS,z+h-.01),(x,CROSS,z+h+.004),r,n=24)
        p.rod(TRIM,(x,CROSS,.794),(x,CROSS,.81),.031,.02,n=10)
        p.rod(IRON,(x-.036,CROSS-.041,.805),(x+.036,CROSS+.041,.805),.009,n=10)
        for k in range(10):
            a=TAU*k/10
            bolt(p,(x+.049*cos(a),CROSS+.049*sin(a),.789),UP,.0045,IRON)


def limb(joint,s,label):
    pivot=V((s*PIN,CROSS,HEIGHT))
    p=joint(('arm',s),'Arm_'+label,pivot,'stock')
    def pin(u):
        a=radians(REST)
        return pivot+V((s*cos(a),-sin(a),0))*u
    p.beam(WOOD,pin(0),pin(ARM),.041,.042,.003)
    for d in SIDES:
        p.beam(TRIM,pin(.044)+UP*.021*d,pin(ARM)+UP*.021*d,.018,.005)
    for u in (.057,.085,.213,.263):
        p.rod(IRON,pin(u-.01),pin(u+.01),.032,.03,n=10,smooth=False)
        p.rod(GOLD,pin(u-.003),pin(u+.003),.033,n=10)
    p.ball(TRIM,pin(ARM),(.022,.022,.026))
    nock=V((0,NOCK,HEIGHT))
    line=joint(('string',s),'String_'+label,nock,'stock')
    line.rod(JADE,nock,pin(ARM),.0062,n=10)
    for u in (0,.036,.88,.925):
        line.rod(HIDE,nock.lerp(pin(ARM),u),nock.lerp(pin(ARM),u+.034),.008,n=10)


def quarrel(p):
    # Local origin at the leading steel point for hit timing and picking.
    def at(d):
        return p.pivot-Y*d
    p.rod(HORSE,at(LENGTH),at(.124),.015,.018,n=14)
    for d in (.138,.164,.495,.629):
        p.rod(GOLD,at(d),at(d+.011),.02,n=12)
    p.rod(IRON,at(.127),at(.147),.027,.019,n=12)
    rows=[]
    for h,w,r in [(.144,.061,.004),(.116,.053,.019),(.084,.039,.022),
                  (.029,.014,.009),(.001,.001,.001)]:
        rows.append([at(h)+V((u*w,0,v*r)) for u,v in
                     [(1,0),(.76,-.31),(0,-1),(-.76,-.31),(-1,0),(-.76,.31),(0,1),(.76,.31)]])
    p.rings(rows,SILVER,False)
    for k in (2,6):
        tube(p,TRIM,[r[k] for r in rows[:-1]],.0028)
    for s in SIDES:
        for i in range(9):
            t=i/9
            a=at(.512+t*.101)
            b=at(.538+t*.101)+V((s*.018,0,.018+.022*t))
            p.beam(CLOTH if i%3 else TRIM,a,b,.005,.012)
    p.rod(HIDE,at(.639),at(LENGTH),.017,n=12)


def windlass(p):
    y,z=p.pivot.y,p.pivot.z
    p.rod(WOOD,(-.135,y,z),(.135,y,z),.046,n=16)
    for k in range(-6,6):
        x=k*.014
        p.rod(JADE,(x,y,z),(x+.014,y,z),.054,.051,n=18)
    for s in SIDES:
        c=V((s*.138,y,z))
        p.rod(IRON,(s*.087,y,z),(s*.118,y,z),.061,n=16)
        p.rod(TRIM,(s*.092,y,z),(s*.102,y,z),.063,n=16)
        for i in range(2):
            a=pi*i/2+.43
            v=V((0,.081*cos(a),.081*sin(a)))
            p.rod(HORSE,c-v,c+v,.008,n=9)
            for d in SIDES:
                p.ball(GOLD,c+d*v,(.011,.011,.011),n=9,m=5)


def standard(joint):
    staff=joint('standard','Signum',(0,-.434,.282),'chassis')
    staff.rod(WOOD,staff.pivot,(0,-.434,1.253),.017,.012,n=16)
    for z in (.321,.526,.759,.799,1.225,1.254):
        staff.rod(TRIM,(0,-.434,z-.009),(0,-.434,z+.009),.022,n=16)
    staff.loft(GOLD,[(z,w,d,0,-.434) for z,w,d in [
        (1.26,.013,.01),(1.296,.036,.014),(1.371,.001,.001)]],n=6,smooth=False)
    staff.rod(TRIM,(-.257,-.41,1.219),(.257,-.41,1.219),.011,n=14)
    for s in SIDES:
        tube(staff,GOLD,[(0,-.434,1.272),(s*.14,-.419,1.229),(s*.24,-.41,1.219)],.0035)
        staff.ball(GOLD,(s*.254,-.41,1.219),(.021,.015,.015),n=12,m=7)
    p=joint('drape','Vexillum',(0,-.41,1.219),'standard')
    for i in range(-3,4):
        x=i*.059
        p.rod(HIDE,(x-.014,-.41,1.219),(x+.014,-.41,1.219),.014,n=12)
    def pos(u,v,h=0):
        fold=.006*sin(9*u+1.4*v)+.003*sin(16*u-v)
        return V((.211*u,-.41+fold+.008*(1-v)*u*u+h,1.027+.191*v+.006*cos(5*u)*(1-v)))
    for face in SIDES:
        base=len(p.verts)
        for j in range(29):
            for i in range(33):
                p.verts.append(pos(i/16-1,j/14-1,face*.001))
                if i and j:
                    a=base+(j-1)*33+i-1
                    border=min(i,33-i,j,29-j)
                    mat={1:TRIM,2:PLUME,3:GOLD}.get(border,CLOTH)
                    p.face([a,a+33,a+34,a+1][::face],mat,True)
        def pt(u,v):
            return pos(u*face,v,.006*face)
        # Each feather has a slightly raised gold leading edge and tapers
        # into a bronze tip. Fit the contours to both sides of the pleats.
        for s in SIDES:
            for i in range(6):
                a,b=.751-.051*i,.62-.172*i
                pts=[]
                for j in range(11):
                    t=j/10
                    x=.048+(a-.048)*t
                    z=t*b+(1-t)*(.24-.068*i)-.06*sin(pi*t)
                    pts.append(pt(s*x,z))
                tube(p,TRIM,pts,.0118)
                tube(p,GOLD,[q+V((0,.01*face,.004)) for q in pts],.0056)
            # Laurel branches rising from the thunderbolt under its talons.
            arc=[pt(s*.675*sin(k*pi/32),-.669*cos(k*pi/32)) for k in range(15)]
            tube(p,TRIM,arc,.003)
            for k in range(1,14,2):
                for d in SIDES:
                    pt2=arc[k]+(arc[k+1]-arc[k])*.85+V((s*d*.013,0,-d*.011))
                    p.rod(GOLD,arc[k],pt2,.006,.001,n=7)
        p.ball(TRIM,pt(0,.023),(.027,.019,.061),n=14,m=8)
        p.ball(GOLD,pt(0,.345),(.023,.015,.024),n=14,m=8)
        p.rod(GOLD,pt(.02,.36),pt(.19,.282),.012,.002,n=7)
        bolt(p,pt(.027,.37)+Y*face*.014,(0,face,0),.005,VOID)
        for s in SIDES:
            tube(p,GOLD,[pt(s*.04,-.173),pt(s*.101,-.358),pt(s*.092,-.421)],.005)
            tube(p,TRIM,[pt(s*.02,-.245),pt(s*.074,-.361)],.01)
        tube(p,GOLD,[pt(i/32,-.382) for i in range(-9,10)],.006)
    for i in range(-9,10):
        v=pos(i*.101,-1)
        p.rod(GOLD,v,v-UP*.034,.004,.008,n=7)


def sample(t,clip):
    parts=rook_motion.pose(t,clip)
    phase=TAU*t/rook_motion.CLIPS[clip]
    angle=REST
    pitch=9.
    flutter=2*sin(phase*2)
    if clip=='walk':
        pitch+=sin(phase*3)
        flutter=-6+4*sin(phase*3)
    elif clip=='idle':
        pitch+=.7*sin(phase*2)
    elif clip=='attack':
        # The capstan takes up the last turns, then the trigger disengages.
        angle,=curve(t,[(0,REST),(13,53),(15,53),(16,47),(17,37),(18,23),
                        (19,10),(20,0),(25,0),(42,41),(48,REST)])
        pitch,flutter=curve(t,[(0,9,0),(10,0,2),(21,.25,-3),(23,3,-13),
                              (28,-2,5),(33,0,-2),(45,9,2),(48,9,0)])
    elif clip=='die':
        rook_motion.break_up(t,parts)
        tilt,flutter=curve(t,[(0,0,0),(5,-5,17),(14,22,-13),(25,93,10),
                              (29,82,-15),(36,94,0)])
        parts['standard']=((tilt,0,-11*tilt/94),ZERO)
        pitch,bank,y,z=curve(t,[(0,9,0,0,0),(8,14,6,.039,0),(16,-12,-6,.09,.02),
                             (25,-23,9,.16,-.135),(29,-16,3,.169,-.108),(36,-20,6,.18,-.15)])
        parts['stock']=((pitch,bank,-.64*bank),(0,y,z))
        for s in SIDES:
            parts['shield',s]=parts['truss',s]
    nock,yaw=draw(angle)
    for s in SIDES:
        parts['arm',s]=((0,0,s*(REST-angle)),ZERO)
        parts['string',s]=((0,0,s*(yaw-STRING)),(0,nock-NOCK,0))
    parts['drape']=((flutter,0,0),ZERO)
    parts.setdefault('stock',((pitch,0,0),ZERO))
    parts['windlass']=(((REST-angle)*4,0,0),ZERO)
    # Tip reaches the defender on the same frame as the other rook attacks.
    delta=nock-NOCK
    if clip=='attack' and 21<=t<30:
        delta=.841-(NOCK+LENGTH)
    parts['shot']=(ZERO,(0,delta,0))
    return parts


def build():
    armor_material('siege','Ballista • oak, bronze and twisted cord')
    root=SiegePart('Root')
    joints={}
    def joint(key,name,pivot,parent):
        p=joints[key]=SiegePart(name,pivot,root if parent is None else joints[parent])
        return p
    rook_carriage.build(joint)
    chassis(joints['chassis'])
    rail(joint('stock','Ballista',AXLE,'chassis'))
    windlass(joint('windlass','Windlass',(0,-.316,.426),'stock'))
    for s,label in [(-1,'Left'),(1,'Right')]:
        limb(joint,s,label)
        shield(joint(('shield',s),'Scutum_'+label,(s*.209,0,.286),'chassis'),s)
    quarrel(joint('shot','Shot',(0,NOCK+LENGTH,HEIGHT),'stock'))
    standard(joint)
    root.finish()
    for part in joints.values():
        part.finish()
        if part.mesh and part.mesh.validate():
            raise ValueError('Invalid geometry on '+part.obj.name)
    for clip,end in rook_motion.CLIPS.items():
        poses=[sample(t,clip) for t in range(end+1)]
        for key,part in joints.items():
            if key[0]=='tire':
                continue
            if key=='shot' and clip=='attack':
                # The spent bolt disappears before the next round is drawn back.
                for t,f in [(0,1),(21,1),(25,.001),(31,.001),(40,1),(48,1)]:
                    part.obj.scale=(f,)*3
                    part.obj.keyframe_insert('scale',frame=t)
            part.clip(clip,[(i,*frame.get(key,(ZERO,ZERO))) for i,frame in enumerate(poses)])
