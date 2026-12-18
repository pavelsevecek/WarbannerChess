"""Charger, tack and barding. Rest coordinates are shared with the horse's skin.
Z is up, +Y is the direction of travel and X is the sword side of the saddle.
"""
from math import sin,cos,pi,exp
import bpy
from forge import V, TAU, PLATE, IRON, SILVER, VOID, STONE, HIDE, HORSE, CLOTH, TRIM, FELT
from soldier import SoldierPart, tube, edge, shell, stud, armor_material
import horse_skin
import horse_head
import knight_rider
import knight_motion


class MountedPart(SoldierPart):
    def __init__(self,*args):
        super().__init__(*args)
        self.clips={}

    def clip(self,name,frames):
        self.clips[name]=frames
        super().clip(name,frames)


def panel(p,mat,rows,inside):
    """Wrap a curved sheet back over its lining to give the exposed edge depth."""
    p.rings([row+[q+inside(q) for q in reversed(row)] for row in rows],mat)


def peytral(p):
    # Breast harness. Each floating lame tucks underneath the one above.
    def line(z,w,h,back,sag,lip=0):
        points=[]
        for k in range(33):
            a=1-k/16
            u=abs(a)
            x=(w+lip)*sin(1.78*a)
            y=back+(h+lip)*cos(1.78*a)+.009*(1-u)**12+.016*sin(pi*u)**2
            points.append(V((x,y,z+sag*u**1.5-.026*(1-u)**5)))
        return points

    profile=[(.566,.171,.199,.231,.091),(.606,.181,.213,.231,.077),
             (.668,.185,.218,.23,.067),(.721,.183,.217,.225,.048),
             (.776,.173,.203,.216,.019)]
    def inside(q):
        return -.008*V((q.x,q.y-.23,0)).normalized()
    for i,(a,b) in enumerate(zip(profile,profile[1:])):
        lower=line(*a,.006)
        upper=line(*b)
        rows=[[v.lerp(u,t)+V((v.x,v.y-.23,0)).normalized()*(.004*sin(pi*t))
              for v,u in zip(lower,upper)] for t in (0,.22,.57,1)]
        panel(p,HIDE if i==0 else PLATE,rows,inside)
        tube(p,TRIM if i in (1,3) else SILVER,lower,.0023)
        for k in (1,4,10,22,28,31):
            stud(p,rows[1][k],.0036)
        if i==3:
            tube(p,SILVER,upper,.003)
        for k in (0,-1):
            tube(p,HIDE,[row[k] for row in rows],.004)
    # Sliding leather straps leading under the saddle flaps.
    for s in [-1,1]:
        strap=[(.174,.204,.726),(.177,.156,.75),(.161,.106,.779),(.126,.058,.82)]
        tube(p,HIDE,[(x*s,y,z) for x,y,z in strap],.011,10)
        stud(p,(s*.184,.19,.735),.005)
    # Ridged boss and sunburst on the central keel.
    for y,mat,r in [(.458,IRON,.042),(.462,TRIM,.036),(.466,PLATE,.031)]:
        p.rod(mat,(0,y-.011,.658),(0,y,.658),r,r*.93,16)
    for k in range(8):
        a=TAU*k/8
        p.rod(TRIM,(0,.469,.658),(.027*cos(a),.467,.658+.027*sin(a)),.006,.001,6)
    stud(p,(0,.471,.658),.011,SILVER)


def crinet(p):
    # Lames fan over the mane, leaving the underside of the arched neck free.
    stations=[(.806,.145,.169,.243),(.859,.133,.16,.251),(.91,.118,.146,.274),
              (.961,.103,.132,.302),(1.009,.095,.119,.335),(1.053,.089,.109,.371),
              (1.088,.077,.098,.404)]
    def section(station,d):
        z,w,h,y=station
        row=[]
        for k in range(23):
            a=(k/11-1)*1.78
            ridge=.006*max(0,cos(a))**9
            drop=.04*(1-cos(a))+.006*sin(a*2)**2
            row.append(V(((w+d+.007+.18*drop)*sin(a),
                          y-.58*drop-(h+d+.005+ridge)*cos(a),z-drop)))
        return row
    for i,(a,b) in enumerate(zip(stations,stations[1:])):
        lo,up=section(a,.006),section(b,0)
        mid=[a.lerp(b,.34) for a,b in zip(lo,up)]
        panel(p,PLATE,[lo,mid,up],lambda v:-.006*V((v.x,v.y-a[-1],0)).normalized())
        tube(p,TRIM if i in (0,5) else SILVER,lo,.002)
        for k in (0,-1):
            tube(p,HIDE,[lo[k],up[k]],.0032)
        for k in (1,4,18,21):
            stud(p,mid[k],.003)
    # Curled and swept locks follow the exposed channel between the plates.
    for i in range(50):
        t=i/49
        y=.079+.293*t
        z=.851+.286*t**.70
        length=.019+.017*sin(pi*t)+.007*cos(i*7.1)
        x=.009*sin(i*4.4)
        path=[]
        for k in range(6):
            u=k/5
            path.append(V((x-.019*u*u,y+.015-(.015+length)*u,
                           z-.022+.037*sin(u*2.12)+.006*u*sin(i))))
        for k,(a,b) in enumerate(zip(path,path[1:])):
            p.rod(VOID,a,b,.0085*(1-(k/5)**3),.0085*(1-((k+1)/5)**3)+.00025,5)


def saddle(p):
    # Wool caparison. Sweep the hem over the round of the croup.
    for s in (-1,1):
        rows=[]
        for i in range(11):
            t=i/10
            row=[]
            for k in range(31):
                a=k/30
                y=-.429+.539*a+.041*t*(1-a)**4
                h=.889-.03*sin(pi*a)+.012*a
                hem=.547+.086*abs(sin((a-.244)*pi))+.135*max(1-4*a,0)**2
                x=.182+.02*(1-a)-.029*(1-a)**9-.181*t**5
                x+=.005*(sin(46*a+1.9*t)+.52*sin(71*a-t))*(1-t)**2
                z=hem+(h-hem)*t-.014*sin(t*pi)**4*(1-a)**5
                row.append(V((s*x,y,z)))
            rows.append(row[::s])
        panel(p,CLOTH,rows,lambda q:V((-s*.007,0,0)))
        tube(p,HIDE,rows[0],.004)
        tube(p,FELT,[a.lerp(b,.35) for a,b in zip(*rows[:2])],.003)
        tube(p,TRIM,rows[1],.0018)
        for k in (0,-1):
            tube(p,TRIM,[r[k] for r in rows],.0027)
        # Sewn eight-pointed sun, following the folds of the rear quarters.
        at=rows[4][8 if s>0 else -9]
        for k in range(8):
            a=TAU*k/8
            radius=.053 if k%2==0 else .038
            v=at+V((s*.003,0,0))
            p.rod(FELT,v,v+V((0,radius*cos(a),radius*sin(a))),.011,.0007,5)
        stud(p,at+V((s*.005,0,0)),.013,TRIM)
    # Padded saddle tree.
    shell(p,CLOTH,[(.804,.155,.211,0,-.143),(.845,.153,.239,0,-.143),
                   (.864,.102,.233,0,-.143),(.881,.061,.189,0,-.143)])
    shell(p,HIDE,[(.831,.121,.158,0,-.066),(.88,.144,.148,0,-.069),
                  (.902,.104,.13,0,-.072)])
    for d,y,w,h in ((-1,-.193,.14,.099),(1,.065,.107,.067)):
        rim=shell(p,HIDE,[(.853,w,.032,0,y),(.90,w,.029,0,y),
                          (.894+h*.85,w*.8,.021,0,y+.012*d),
                          (.894+h,w*.69,.013,0,y+.014*d)])
        edge(p,rim[-1],.003,TRIM)
        for k in range(0,24,3):
            stud(p,rim[2][k],.0034)

def tail(dock,switch):
    # Stream the locks from the dock into the mobile lower half. Overlap the
    # joint with loose short locks so the parting never opens during a swish.
    dock.ball(VOID,(0,-.496,.753),(.044,.053,.042),n=18)
    for i in range(45):
        a=i*2.39996
        r=.048*((i+1)/45)**.5
        x,y=r*sin(a),r*cos(a)
        end=.119+.106*(.5+.5*sin(1.57+i*5.11))**2+.047*sin(i*8)
        def center(z):
            t=.786-z
            f=.62+.46*sin(4*t)+.18*sin(i+t*8)
            # An arched dock tapers into looser, uneven waves at the ends.
            return (.011*sin(t*9)+x*f+.011*t*sin(i+21*t),
                    -.467-.143*(1-exp(-13*t))-.017*sin(9*t+.27*a)+y*f+
                    .026*t*sin(13*t+.92*i))
        def lock(p,top,bottom,base,count,lower):
            strand=[]
            for k in range(count+1):
                u=k/count
                z=bottom+u*(top-bottom)
                w=.00045+base*(1-(1-u)**(2.2 if lower else 4))
                w*=min(1,.42+(1-u)*4)
                strand.append((z,w,w*.8,*center(z)))
            p.loft(VOID,strand,5)
        size=.0117+.0039*cos(16*i)
        lock(dock,.782,.436-.053*sin(a)**2,size,14,False)
        lock(switch,.564,end,size,15,True)


def hoof(p):
    x,y,z=p.pivot
    def wall(mat,profiles):
        return shell(p,mat,[(h,w,d,x,y+ofs) for h,w,d,ofs in profiles],n=18)
    wall(IRON,[(.000,.039,.045,.006),(.005,.041,.046,.006),(.008,.041,.046,.006)])
    rows=wall(STONE,[(.006,.041,.046,.006),(.013,.042,.046,.004),
                     (.039,.037,.039,-.005),(.056,.032,.033,-.011)])
    edge(p,rows[2],.001,VOID)
    wall(VOID,[(.048,.033,.037,-.011),(.056,.034,.034,-.014),
               (.063,.029,.031,-.017),(.072,.023,.026,-.021)])


def build(kit=None):
    armor_material()
    bpy.context.scene.frame_end=knight_motion.FRAMES["idle"]
    root=MountedPart("Root")
    root.obj.location.z=-.003
    root.finish()
    j={}
    def joint(key,name,pivot,parent=None):
        part=MountedPart(name,pivot,j[parent] if parent else root)
        j[key]=part
        return part

    body=joint("body","Harness",(0,-.04,.677))
    saddle(body)
    peytral(body)
    crinet(joint("neck","Crinet",(0,.199,.752),"body"))
    horse_head.head(joint("poll","Chanfron",(0,.41,1.077),"neck"),joint)
    tail(joint("tail","Dock",(0,-.491,.756),"body"),
         joint("switch","Tail",(0,-.594,.516),"tail"))
    fore=[(.097,.265,.695),(.105,.201,.51),(.108,.300,.285),(.108,.28,.101),(.108,.315,.052)]
    hind=[(.099,-.35,.715),(.109,-.236,.51),(.110,-.405,.283),(.11,-.405,.101),(.11,-.37,.052)]
    for side,label in [(-1,"L"),(1,"R")]:
        for chain,pivots in [(knight_motion.FORE,fore),(knight_motion.HIND,hind)]:
            parent="body"
            for key,(x,y,z) in zip(chain,pivots):
                name=key+"_"+label
                if key!=chain[-1]:
                    name="Joint_"+name
                joint((key,side),name,(side*x,y,z),parent)
                parent=key,side
            hoof(j[parent])

    if kit:
        kit.barding(body,j["poll"])
    knight_rider.build(j,joint,kit)
    for part in j.values():
        part.finish()
    if kit:
        kit.dress(j)
    knight_motion.animate(j)
    horse_skin.bind(j)

