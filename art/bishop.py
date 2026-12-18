"""Warrior bishop. A field harness worn with a girdled, split riding robe."""
from math import sin,cos,pi
import bpy
from forge import V, TAU, HIDE, HORSE, CLOTH, PLATE, GOLD, TRIM, IRON, SILVER, PLUME
from soldier import SoldierPart, armor_material, stud, shell, edge, tube, cuirass, arm, leg, MAIL
import bishop_head
import bishop_portrait
import bishop_arms
import bishop_motion
import vestments


class BishopPart(SoldierPart):
    def __init__(self,*args):
        super().__init__(*args)
        self.clips={}

    def clip(self,name,frames):
        self.clips[name]=frames
        super().clip(name,frames)


def cross(p,x,y,z,r,sign=1):
    # Four flared arms with bevelled faces and a chased silver boss.
    c=V((x,y,z))
    outer=V((0,sign,0))
    for i in range(4):
        a=i*pi/2
        radial=V((cos(a),0,sin(a)))
        tangent=radial.cross(outer)
        rows=[]
        for t,w,d in [(.025,.16,.1),(.54,.123,.11),(.9,.257,.105),(.985,.23,.066)]:
            v=c+radial*(t*r*(1.33 if i==3 else 1.))
            rows.append([v+r*(tangent*f*w+outer*g*d) for f,g in
                         [(-1,-1),(1,-1),(1,.48),(.8,1),(-.8,1),(-1,.48)]])
        p.rings(rows,GOLD,False)
        stud(p,c+radial*(.83*r*(1.33 if i==3 else 1.))+outer*r*.12,r*.075,SILVER)
    p.rod(TRIM,c-outer*.004,c+outer*.006,r*.31,r*.263,12)
    stud(p,c+outer*.006,r*.174,PLUME)


def ornaments(p):
    # Articulated gorget with a padded roll of wool at the neck.
    for i in range(3):
        h=.772+.018*i
        w=.108-.014*i
        d=.082-.008*i
        def flare(a,v,k):
            v.z-=.015*max(0,cos(a))**2
            v.y+=.011*cos(a)+.015*max(0,cos(a))**24
            return v
        rows=shell(p,PLATE,[(h,w,d),(h+.005,w,d),(h+.025,w-.017,d-.012)],flare,36,False)
        edge(p,rows[0],.0023,TRIM if i==0 else IRON)
        for k in (12,16,20,24):
            stud(p,rows[1][k],.0024)
    rows=shell(p,CLOTH,[(.816,.076,.071),(.828,.078,.073),
                 (.838,.071,.069,0,.006),(.841,.057,.058,0,.007)],n=36)
    edge(p,rows[1],.002,TRIM)
    # Pectoral cross and a linked neck chain.
    for side in (-1,1):
        chain=[V((side*x,y,z)) for x,y,z in [
            (.079,.066,.802),(.076,.087,.781),(.058,.102,.75),
            (.031,.11,.725),(.007,.115,.712)]]
        tube(p,TRIM,chain,.0018)
        for a,b in zip(chain,chain[1:]):
            for i in range(5):
                stud(p,a.lerp(b,i/5),.003,GOLD if i%2 else TRIM)
    tube(p,GOLD,[(-.007,.115,.712),(0,.118,.708),(.007,.115,.712)],.002)
    cross(p,0,.116,.677,.034)
    cross(p,0,-.095,.716,.031,-1)
    # Rolled seams on either side of the back plate.
    for side in [-1,1]:
        tube(p,TRIM,[(side*x,y,z) for x,y,z in [
            (.02,-.082,.777),(.014,-.09,.755),(.012,-.087,.7),
            (.019,-.089,.676),(.019,-.081,.633)]],.0016)


def girdle(p):
    shell(p,MAIL,[(.428,.082,.05),(.49,.09,.055),(.567,.1,.072),(.608,.094,.074)])
    for i in range(3):
        z=.553+.017*i
        rx=.116-.004*i
        ry=.085-.003*i
        rows=shell(p,PLATE,[(z,rx,ry),(z+.006,rx,ry),
                      (z+.03,rx-.009,ry-.006)],n=40,cap=False)
        edge(p,rows[0],.002,IRON)
    # A broad tooled belt, gilt mounts, and an enamelled buckle.
    def dip(a,v,k):
        v.z-=.008*cos(a)**2
        return v
    rows=shell(p,HIDE,[(.554,.116,.088),(.554,.129,.108),(.558,.131,.11),
                     (.589,.127,.105),(.595,.122,.103),(.594,.09,.072)],dip,48,False)
    for k in (2,3):
        edge(p,rows[k],.0024,HORSE)
        for i in range(0,48,2):
            if abs(24-i)>2:
                stud(p,rows[k][i]+V((0,0,.004 if k==2 else -.004)),.0025)
    for i in range(0,48,4):
        if i!=24:
            stud(p,rows[2][i].lerp(rows[3][i],.5),.006,TRIM)
    for side in [-1,1]:
        for x in [.024,.038]:
            p.box(TRIM,(side*x,.106,.566),(.006,.007,.038),.0016)
        p.box(TRIM,(0,.109,.566+side*.017),(.078,.008,.004),.0011)
        p.rod(TRIM,(0,.113*side,.566),(0,.12*side,.566),.024,.019,12,False)
        p.rod(IRON,(0,.119*side,.566),(0,.121*side,.566),.017,.017,12,False)
        cross(p,0,.122*side,.567,.012,side)



def rosary(p):
    # Rosary hanging in two loops from the girdle.
    for length in (.077,.107):
        def loop(t):
            angle=.14+1.24*t
            radius=.017*sin(t*pi)-.009*abs(1-2*t)**4
            return V(((.141+radius)*sin(angle),(.119+radius)*cos(angle),.57-length*sin(pi*t)))
        tube(p,HIDE,[loop(i/20) for i in range(21)],.0019)
        for i in range(22):
            stud(p,loop(i/21),.0052,TRIM if i%5==0 else IRON)


def build(kit=None):
    armor_material()
    bpy.context.scene.frame_end=bishop_motion.FRAMES["idle"]
    root=BishopPart("Root")
    root.obj.location.z=-.004
    root.finish()
    j={}
    def joint(key,name,pivot,parent=None):
        j[key]=BishopPart(name,pivot,root if parent is None else j[parent])
        return j[key]

    hips=joint("hips","BishopGirdle",(0,0,.52))
    if kit:
        kit.belt(hips,robe=True)
    else:
        girdle(hips)
    rosary(joint("rosary","PrayerBeads",(0,0,0)))
    chest=joint("chest","BishopHarness",(0,0,.606),"hips")
    if kit:
        kit.cuirass(chest,robe=True)
        kit.head(joint,"bishop")
    else:
        cuirass(chest,collar=False)
        ornaments(chest)
        head=joint("head","BishopPortrait",(0,.013,.843),"chest")
        bishop_portrait.build(head,joint)
        bishop_head.mitre(joint("mitre","Mitre",head.pivot,"head"))
    for s,label in [(-1,"Left"),(1,"Right")]:
        thigh=joint(("thigh",s),label+"Cuisses",(s*.055,0,.52),"hips")
        shin=joint(("shin",s),label+"Greave",(s*.066,.032-.045*s,.29),("thigh",s))
        boot=joint(("foot",s),label+"Sabaton",(s*.078,-.07*s,.047),("shin",s))
        getattr(kit,"bishop_leg",leg)(thigh,shin,boot,s,tassets=False)
        # Recess the flaring poleyn wings under the longer vestment.
        # Keep the same greaves and articulated sabatons as the foot soldier.
        for v in thigh.verts:
            v.y*=1-.21*vestments.smooth(.31,.463,v.z)
        for v in shin.verts:
            fit=vestments.smooth(.176,.25,v.z)
            v.x-=.20*fit*(v.x-shin.pivot.x)
            v.y-=.19*fit*(v.y-shin.pivot.y)
        upper=joint(("upper",s),label+"Pauldron",(s*.117,0,.795),"chest")
        fore=joint(("fore",s),label+"Vambrace",(s*.155,.004,.602),("upper",s))
        hand=joint(("hand",s),label+"Gauntlet",(s*.162,.161,.582),("fore",s))
        make_arm=getattr(kit,"bishop_arm",kit.arm) if kit else arm
        cap=make_arm(upper,fore,hand,s)
        # Leave the wrist free to turn inside the cuff as the shaft rolls.
        for v in fore.verts:
            v.y-=.019*vestments.smooth(.135,.178,v.y)
        for v in hand.verts:
            v.y+=.021
        # Raised flutes on the top plates echo the arches of the staff.
        for i in [-1,0,1]:
            k=(7 if s==1 else 21)+2*i
            tube(upper,TRIM if i==0 else SILVER,[r[k] for r in cap[1:]],.0018)
            stud(upper,cap[1][k],.0027)
    (kit.staff if kit else bishop_arms.staff)(joint("staff","BattleStaff",bishop_motion.REST))
    for p in j.values():
        p.finish()
    bishop_portrait.dress([j["head"],j["lid",-1],j["lid",1]])
    if hasattr(kit,"dress_bishop"):
        kit.dress_bishop(j)
    bishop_motion.animate(j,getattr(kit,"staff_drop_roll",0))
    vestments.bind(j,eastern=bool(kit))

