"""A crown, fluted field harness and silk riding coat. Positive Y faces the enemy."""
from math import degrees
from forge import *
from soldier import SoldierPart, shell, stud, edge, tube, leg, armor_material
import queen_face
import queen_hair
import queen_sword
import queen_motion as motion

SIDES=(-1,1)
MAIL=PLUME


def jewel(p,center,r,normal=(0,1,0)):
    n=V(normal).normalized()
    a=V(center)
    for mat,t,d,w,h in [(TRIM,0,.20,1,.95),(GOLD,.20,.31,.95,.79),
                        (IRON,.31,.33,.79,.75),(GEM,.33,.57,.75,.56),(GEM,.57,.68,.56,.32)]:
        p.rod(mat,a+n*(r*t),a+n*(r*d),w*r,h*r,n=10,smooth=False)


def harness(p,back_mount=True):
    # Narrow waist, shaped breast and deep armholes. A single rigid plate
    # spans the chest and carries the raised central ridge of the plackart.
    shell(p,MAIL,[(.577,.075,.057),(.692,.091,.068),(.753,.094,.069),
                  (.794,.088,.057),(.825,.044,.04)],n=32)
    def flute(a,v,i):
        front=max(0,cos(a))
        v.y+=.016*front**2+.007*front**27+.0028*front*sin(11*a)**2
        if i>6:
            v.z-=.02*front**3
        return v
    breast=shell(p,PLATE,[(.58,.073,.056),(.61,.075,.06),(.64,.078,.064),
                 (.685,.091,.072),(.717,.101,.081),(.74,.105,.082),
                 (.758,.103,.075),(.776,.097,.066),(.799,.084,.055),
                 (.81,.066,.046)],flute,56)
    edge(p,breast[-1],.0025,TRIM)
    for s in SIDES:
        # Flared ridges spreading out from the waist.
        for i in (1,2,3):
            path=[row[28-i*s] for row in breast[1:5]]
            tube(p,TRIM if i==1 else SILVER,path,.0018)
        tube(p,HIDE,[(.067*s,-.058,.76),(.074*s,-.037,.798),
                     (.074*s,.02,.805),(.077*s,.061,.769)],.009)
    for i in range(3):
        z=.586+i*.036
        def arch(a,v,k):
            v.z+=.017*k*abs(cos(a))**5-.004*cos(a)
            v.y+=max(0,cos(a))**2*(.016+.010*i)
            return v
        r=.082+.006*i
        band=shell(p,PLATE,[(z,r,.067+i*.006),(z+.015,r+.002,.067+i*.006),
                    (z+.036,r+.005,.071+i*.006)],arch,48,False)
        edge(p,band[2],.0021,GOLD if i==2 else TRIM)
        for k in (16,19,29,32):
            stud(p,band[1][k],.0022)
    # A pointed gorget leaves the throat and chin visible.
    for i in range(3):
        w=.093-.021*i
        d=.071-.014*i
        z=.79+.017*i
        def collar(a,v,k):
            v.z-=.029*max(0,cos(a))**5*(1-i*.27)
            v.y+=.009+.025*max(0,cos(a))**6*(1-i*.39)
            return v
        row=shell(p,PLATE,[(z,w,d),(z+.008,w-.002,d),
             (z+.023,w-.014,d-.012)],collar,40,False)
        edge(p,row[0],.002,GOLD)
    throat=shell(p,CLOTH,[(.816,.052,.045,0,.005),(.836,.044,.04,0,.007),
                 (.842,.04,.038,0,.008),(.846,.028,.03,0,.007)],n=36)
    edge(p,throat[2],.0014,TRIM)
    # Gilded, swept leaves with a garnet or sapphire at the center.
    for s in SIDES:
        for i in range(3):
            a=V((s*.009,.111,.747-.006*i))
            b=V((s*(.08-.011*i),.073+.012*i,.786-.02*i))
            mid=a.lerp(b,.55)+V((0,.009,-.006))
            tube(p,TRIM,[a,mid,b],.0032)
            tube(p,GOLD,[a,mid+V((0,.001,.006)),b],.0019)
            stud(p,b,.003,GOLD)
        for i in range(5):
            stud(p,(s*(.023+i*.011),.105-.005*i,.771+.004*i),.0027,FELT)
    jewel(p,(0,.111,.746),.016)
    stud(p,(0,.113,.722),.0045,FELT)
    if not back_mount:
        return
    # Back harness. Both straps pass through brass bridges on the scabbard.
    for s in SIDES:
        a=V((s*.067,-.041,.79))
        b=V((s*.076,-.052,.637))
        tube(p,HIDE,[a,(s*.064,-.061,.755),(s*.065,-.068,.686),
                     b,(s*.055,-.066,.595)],.012)
        for z in (.673,.774):
            stud(p,(s*.066,-.079,z),.004,TRIM)
    for depth in (.12,.309):
        at=motion.GUARD+motion.SHEATH@V((0,-.016,depth))
        end=V((.065 if depth<.2 else -.05,-.071,at.z))
        p.rod(HIDE,at,end,.014,n=10)
        p.box(HIDE,(at.x,-.098,at.z),(.029,.033,.025),.003,(0,25,0))


def girdle(p):
    def flare(a,v,k):
        v.z-=.012*abs(cos(a))**4
        return v
    shell(p,MAIL,[(.451,.109,.083),(.523,.108,.08),(.61,.076,.061)],n=40)
    for i in range(4):
        h=.503+.022*i
        w=.119-.008*i
        d=.093-.006*i
        rows=shell(p,PLATE,[(h,w,d),(h+.01,w-.001,d),
                 (h+.029,w-.012,d-.005)],flare,40,False)
        edge(p,rows[0],.002,TRIM if i%2==0 else IRON)
        for k in (11,15,25,29):
            stud(p,rows[1][k],.0026,GOLD)
    band=shell(p,HIDE,[(.565,.1,.085),(.57,.103,.088),(.6,.093,.079),
               (.603,.083,.067)],flare,48,False)
    for row in band[1:3]:
        edge(p,row,.0021,TRIM)
    for k in range(0,48,2):
        if k!=24:
            pt=band[1][k].lerp(band[2][k],.5)
            stud(p,pt,.0054,TRIM)
            stud(p,pt+V((pt.x,pt.y,0)).normalized()*.004,.0026,GOLD)
    p.box(TRIM,(0,.087,.574),(.041,.012,.041),.003,(0,45,0))
    jewel(p,(0,.092,.574),.016)
    for s in SIDES:
        p.box(GOLD,(s*.035,.081,.575),(.007,.007,.032),.001,(0,0,-s*18))
        p.box(CLOTH,(s*.102,0,.539),(.026,.051,.058),.007,(0,-s*11,0))
        jewel(p,(s*.115,0,.553),.014,(s,0,0))


def riding_coat(p,s):
    # Separate skirts follow the cuisses. The front opening widens on the
    # long step and keeps both knees clear when the wearer drops her weight.
    def hem(u,t):
        a=.27+.86*pi*u
        fold=.006*sin(31*u+1.3*t)+.003*sin(56*u+2*t)
        x=sin(a)*(.117+.033*t+fold)
        y=cos(a)*(.091+.033*t+fold)-s*.034*t
        y-=.013*max(0,cos(a))**3*(1-t)**2
        z=.526-(.157+.047*sin(a)-.023*cos(a))*t+.006*t*cos(34*u)
        return V((s*x,y,z))
    levels=[0,.18,.4,.6,.77,.812,.85,.937,.97,1.]
    n=34
    for k,(a,b) in enumerate(zip(levels,levels[1:])):
        rows=[]
        for t in (a,b):
            points=[hem(i/n,t) for i in range(n+1)]
            if s<0:
                points.reverse()
            rows.append(points+[V((pt.x*.961,pt.y*.962,pt.z)) for pt in points[::-1]])
        # The second layer gives the exposed, slightly scalloped edge thickness.
        p.rings(rows,TRIM if k==5 else GOLD if k==8 else CLOTH,True,False)
    for u in (0,1):
        tube(p,TRIM,[hem(u,t) for t in levels],.002)
    for i in range(8):
        c=.061+.125*i
        tube(p,GOLD,[hem(c+du,t)*1.001 for du,t in [(-.035,.88),(0,.852),(.035,.88),(0,.921),(-.035,.88)]],.0012,5)
    # Tapered hanging plates point toward the knee above each silk panel.
    for i in range(4):
        w=.046-i*.0038
        z=.498-.027*i
        y=.106+.009*i-s*.004*i
        rows=[]
        for dz,f in [(0,.9),(.008,1),(.028,.96),(.036,.9)]:
            pts=[]
            for k in range(13):
                u=k/6-1
                pts.append(V((s*.067+w*u*f,y-.017*u*u-.017*u*s-.12*dz,
                              z+dz-.012*(1-abs(u))**2)))
            rows.append([pt-V((0,.006,0)) for pt in pts]+pts[::-1])
        p.rings(rows,PLATE,True,True)
        tube(p,GOLD if i==3 else TRIM,rows[1][13:],.0016,5)
        for k in (13,25):
            tube(p,TRIM,[row[k] for row in rows],.00145,5)
        for k in (15,23):
            stud(p,rows[2][k],.0026)
    for x in (.044,.094):
        p.box(HIDE,(s*x,.084-.017*(x>.05),.531),(.013,.013,.063),.003,(14,0,-s*23))
        stud(p,(s*x,.09-.017*(x>.05),.546),.003)


def sleeve(upper,fore,s):
    # Custom tapered rerebrace and a fan of small shoulder lames.
    x=s*.107
    def section(p,mat,data):
        return shell(p,mat,[(z,a,b,x,0) for z,a,b in data],n=24)
    section(upper,MAIL,[(.595,.029,.03),(.667,.038,.042),(.771,.036,.042),(.802,.03,.033)])
    section(upper,PLATE,[(.635,.031,.032),(.659,.035,.039),(.714,.04,.043)])
    for i in range(4):
        z=.688+.023*i
        r=.04+.003*i
        def tip(a,v,k):
            v.z+=.006*cos(a)-.013*s*sin(a)
            v.x-=s*.004*k
            return v
        rows=shell(upper,PLATE,[(z,r,.048,x,0),(z+.007,r+.002,.052,x,0),
                  (z+.031,r-.002,.048,x,0),(z+.041,r-.008,.036,x,0)],tip,24)
        edge(upper,rows[0],.0017,TRIM)
        for k in ([4,8] if s==1 else [16,20]):
            stud(upper,rows[1][k],.0026,GOLD)
    def sweep(a,v,k):
        v.z-=.018*max(0,s*sin(a))**2*(1-k/6)
        return v
    crown=shell(upper,PLATE,[(.769,.052,.064,x,0),(.78,.054,.065,x,0),
             (.802,.052,.057,x-s*.003,0),(.82,.039,.046,x-s*.011,0),
             (.831,.013,.029,x-s*.018,0),(.832,.005,.009,x-s*.018,0)],sweep,36)
    edge(upper,crown[0],.0022,GOLD)
    for i in range(-2,3):
        k=(9 if s==1 else 27)+i*2
        tube(upper,TRIM,[row[k] for row in crown[1:5]],.00175)
        stud(upper,crown[1][k],.0025,GOLD)
    # Couter, articulated inner elbow and a ridged, gold-edged vambrace.
    c=fore.pivot
    fore.ball(MAIL,c,(.034,.033,.034),n=18,m=10)
    fore.ball(PLATE,c+V((s*.009,-.013,0)),(.034,.038,.036),n=18,m=9)
    fore.ball(PLATE,c+V((s*.034,.002,.001)),(.012,.045,.029),(16,0,0))
    jewel(fore,c+V((s*.045,0,.001)),.008,(s,0,0))
    section(fore,HIDE,[(.448,.015,.015),(.474,.019,.018),(.52,.028,.028),(.607,.026,.028)])
    arm=section(fore,PLATE,[(.464,.019,.02),(.479,.022,.022),(.532,.031,.032),
               (.557,.034,.034),(.591,.027,.029)])
    for k in [0,3,6,9,12,15,18,21]:
        tube(fore,TRIM if k%6==0 else SILVER,[row[k] for row in arm],.00125,5)
    for i in (0,3,4):
        edge(fore,arm[i],.0017,GOLD)
    section(fore,HIDE,[(.565,.034,.035),(.577,.033,.034)])
    section(fore,PLATE,[(.455,.021,.019),(.462,.024,.024),(.48,.022,.024)])


def gauntlet(hand,s):
    # Model in the local grip frame with the thumb toward the crossguard.
    c=hand.pivot+motion.PALM@motion.HOLD
    def pt(x,y,z):
        return c+motion.PALM@V((s*x,y,z))
    def pad(mat,center,radii,angle=0):
        q=motion.PALM@motion.rotation((0,0,s*angle))
        hand.ball(mat,pt(*center),radii,tuple(map(degrees,q.to_euler())),n=10,m=6)
    pad(HIDE,(.006,-.014,0),(.021,.021,.029))
    pad(IRON,(.002,-.031,0),(.019,.015,.019))
    pad(PLATE,(.02,-.008,0),(.01,.022,.028))
    for i in range(4):
        z=.020-.0135*i
        for k in range(3):
            a=(k+.15)*.982
            pad(PLATE if k<2 else IRON,(.019*cos(a),.018*sin(a),z),(.008,.011,.0068),k*48)
        stud(hand,pt(.024,.008,z),.0019,TRIM)
    pad(HIDE,(-.016,-.006,.011),(.009,.016,.017))
    pad(PLATE,(-.017,.008,.014),(.009,.012,.009))
    tube(hand,GOLD,[pt(.024,-.021,-.021),pt(.029,-.012,0),pt(.024,-.021,.021)],.0013)


def build(*,headdress=queen_hair.build,coat=riding_coat,weapon=queen_sword.build,decorate=None,held=None):
    armor_material('regalia','Queen • fluted plate, silk and gilt')
    bpy.context.scene.frame_end=motion.FRAMES['idle']
    root=SoldierPart("Root")
    root.obj.location.z=-.003
    root.finish()
    j={}
    def joint(key,name,pivot,parent=None):
        p=j[key]=SoldierPart(name,pivot,root if parent is None else j[parent])
        return p
    girdle(joint('hips','Girdle',(0,0,.52)))
    harness(joint('chest','RoyalCuirass',(0,0,.606),'hips'),back_mount=held is None)
    head=joint('head','QueenPortrait',(0,.009,.846),'chest')
    queen_face.build(head,joint)
    headdress(joint('hair','CrownAndLocks',head.pivot,'head'),joint)
    for s,label in [(-1,'Left'),(1,'Right')]:
        thigh=joint(('thigh',s),label+'Cuisses',(s*.055,0,.52),'hips')
        shin=joint(('shin',s),label+'Greave',(s*.066,.032-.045*s,.29),('thigh',s))
        boot=joint(('foot',s),label+'Sabaton',(s*.078,-.07*s,.047),('shin',s))
        leg(thigh,shin,boot,s,tassets=False)
        for p in (thigh,shin,boot):
            # The queen's atlas reserves jade for the iris and the old
            # plume slot for mail. Match the foot soldier's boot pattern.
            p.uvs=[(u-.25,v+.5) if int(u*4)==JADE and v<.25 else (u,v) for u,v in p.uvs]
            for v in p.verts:
                v.x=p.pivot.x+.89*(v.x-p.pivot.x)
                v.y=p.pivot.y+.92*(v.y-p.pivot.y)
        coat(thigh,s)
        upper=joint(('upper',s),label+'Pauldron',(s*.107,0,.793),'chest')
        fore=joint(('fore',s),label+'Vambrace',(s*.107,0,.61),('upper',s))
        sleeve(upper,fore,s)
        gauntlet(joint(('hand',s),label+'Gauntlet',(s*.107,0,.452),('fore',s)),s)
    if held:
        held.equip(joint)
    else:
        blade=joint('sword','Greatsword',motion.GUARD,'chest')
        case=joint('case','BackScabbard',motion.GUARD,'chest')
        weapon(blade,case)
        for p in (blade,case):
            p.verts=[motion.GUARD+motion.SHEATH@v for v in p.verts]
    if decorate:
        decorate(j)
    for p in j.values():
        p.finish()
        if p.mesh and p.mesh.validate():
            raise ValueError('Mesh validation failed on '+p.obj.name)
    motion.animate(j,held.pose if held else motion.sword_pose)

