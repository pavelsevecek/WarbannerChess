"""Mounted man-at-arms. Work in the infantry rest space, then mount the harness."""
from copy import copy
from math import cos, pi, sin

from forge import CLOTH, FELT, GOLD, HIDE, HORSE, IRON, PLATE, PLUME, SILVER, TRIM, VOID, V, Euler, TAU
from soldier import MAIL, arm, buckle, cuirass, drape, edge, shell, stud, tube
from soldier_arms import shield, sword
from soldier_helm import helmet


OFFSET = V((0, -.072, .427))


def _seat(p):
    # A short mail skirt split for the saddle. The fauld ends above the hips.
    shell(p, HIDE, [(.465,.078,.064),(.474,.103,.082),
                   (.519,.115,.091),(.576,.092,.07)])
    def slit(t,v,i):
        v.z += (.042 if i==0 else .011)*abs(cos(t))**8
        return v
    skirt = shell(p, MAIL, [(.471,.111,.093),(.525,.121,.097),
                           (.559,.115,.091),(.591,.091,.074)], slit, 32)
    edge(p, skirt[0], .002, HIDE)
    for i in range(3):
        z=.526+.023*i
        w=.126-.008*i
        rows=shell(p, PLATE, [(z,w,.098-.005*i),(z+.008,w,.098-.005*i),
                            (z+.036,w-.009,.089-.005*i)],n=28,cap=False)
        edge(p,rows[0],.002,TRIM)
        for k in (8,11,17,20):
            stud(p,rows[1][k])
    belt=shell(p,HIDE,[(.562,.124,.098),(.573,.121,.096),
                       (.594,.115,.094)],n=36,cap=False)
    for row in (belt[0],belt[-1]):
        edge(p,row,.0018,HORSE)
    buckle(p,0,.099,.578,.046,.029)
    for i in range(9,28):
        if abs(i-18)>1:
            stud(p,belt[1][i]+V((0,0,.003)),.003)


def _harness(p,s):
    # Splayed thigh, heels down, ball of each foot over its stirrup tread.
    hip=V((s*.058,0,.52))
    knee=V((s*.215,.111,.372))
    ankle=V((s*.209,.038,.144))

    def plates(mat,a,b,profile,ridge=0.):
        axis=(b-a).normalized()
        lateral=V((1,0,0))
        lateral=(lateral-lateral.dot(axis)*axis).normalized()
        front=axis.cross(lateral)
        sections=[]
        for k,w,d in profile:
            ctr=a.lerp(b,k)
            row=[]
            for i in range(20):
                t=TAU*i/20
                row.append(ctr+lateral*w*cos(t)+front*(d*sin(t)+ridge*max(0,sin(t))**10))
            sections.append(row)
        p.rings(sections,mat)
        return sections

    plates(MAIL,knee,hip,[(0,.034,.036),(.35,.043,.048),(.79,.057,.057),(1,.05,.053)])
    cuisse=plates(PLATE,knee,hip,[(.09,.042,.045),(.33,.05,.055),
                                 (.59,.053,.058),(.76,.056,.059)])
    edge(p,cuisse[0],.002)
    for k in [.2,.53]:
        r=.05 if k<.3 else .055
        rows=plates(HIDE,knee,hip,[(k,r,r+.005),(k+.051,r+.001,r+.006)])
        stud(p,rows[0][0 if s>0 else 10],.0034)
    # Tassets follow the thighs, each lame telescoping under its neighbor.
    for i in range(3):
        t=.33+.111*i
        rows=plates(PLATE,knee,hip,[(t,.056,.064),(t+.025,.058,.066),
                                   (t+.15,.054,.063)],.005)
        edge(p,rows[0],.0018,IRON)
        for k in [2,8]:
            stud(p,rows[1][k],.0025)

    # Poleyn with an outward swept fan. The shin tapers sharply below the calf.
    plates(MAIL,ankle,knee,[(.66,.032,.031),(.93,.036,.04),(1.09,.035,.034)])
    rows=plates(PLATE,ankle,knee,[(.84,.034,.04),(.94,.046,.053),
                                 (1,.047,.058),(1.12,.039,.049)],.006)
    edge(p,rows[-1])
    wing=knee+V((s*.038,-.008,0))
    p.ball(PLATE,wing,(.012,.053,.042),(-23,0,0),n=16,m=7)
    boss=wing+V((s*.012,0,0))
    stud(p,boss,.005)
    rows=plates(PLATE,ankle,knee,[(0,.028,.035),(.17,.025,.03),
                              (.52,.036,.041),(.67,.038,.043),(.9,.034,.037)],.009)
    edge(p,rows[0])
    edge(p,rows[-1])
    for k,r in [(.17,.028),(.68,.04)]:
        band=plates(HIDE,ankle,knee,[(k,r,r+.012),(k+.054,r,r+.012)])
        stud(p,band[0][0 if s==1 else 10],.003)

    # Boot, articulated foot plates, heel spur and forged iron stirrup.
    # Rotate the entire assembly about the ankle to keep the sole on the tread.
    first=len(p.verts)
    x,y,_=ankle
    sole=.097
    shell(p,HIDE,[(sole,.03,.076,x,y+.035),(.126,.032,.073,x,y+.031),
                  (.149,.03,.046,x,y+.012),(.174,.028,.035,x,y)],n=16)
    shell(p,VOID,[(sole,.031,.078,x,y+.037),(.108,.032,.079,x,y+.037)],n=18)
    for i in range(6):
        f=i/5
        cy=y+.018+.082*f
        top=.167-.038*f
        w=.033-.012*f**4
        shell(p,PLATE,[(.112,w,.02,x,cy),(top-.011,w,.022,x,cy),
                       (top-.003,.83*w,.02,x,cy),(top,.009,.015,x,cy)],n=14)
        stud(p,(x+s*w*.95,cy,top-.009),.002)
    tube(p,TRIM,[(x-.03,y+.014,.126),(x-.028,y-.027,.127),
                 (x,y-.044,.13),(x+.028,y-.027,.127),(x+.03,y+.014,.126)],.0044)
    p.rod(IRON,(x,y-.034,.126),(x,y-.079,.143),.005,.003,8)
    for k in range(8):
        t=TAU*k/8
        p.rod(TRIM,(x,y-.08,.143),(x,y-.08+.013*cos(t),.143+.013*sin(t)),.003,.0005,5)
    p.box(IRON,(x,y+.058,sole-.004),(.095,.034,.009),.003)
    tube(p,SILVER,[(x-.044,y+.058,sole),(x-.042,y+.058,.137),
                   (x-.028,y+.058,.166),(x,y+.058,.177),
                   (x+.028,y+.058,.166),(x+.042,y+.058,.137),
                   (x+.044,y+.058,sole)],.005)
    ring=V((x,y+.058,.184))
    p.box(TRIM,ring,(.032,.012,.014),.002)
    rotation=Euler((.103,0,-s*.18)).to_matrix()
    for i in range(first,len(p.verts)):
        p.verts[i]=ankle+rotation@(p.verts[i]-ankle)
    ring=ankle+rotation@(ring-ankle)
    # A doubled leather strap passes behind the knee and over the stirrup eye.
    for d in [-.006,.006]:
        path=[(s*.127,-.033+d,.458),(s*.192,-.035+d,.366),
              (s*.214,.012+d,.271),ring+V((0,d,0))]
        tube(p,HIDE,path,.0068)


def _crest(p):
    # Fitted sallet with gilded visor edging, socket and a swept feather crest.
    helmet(p)
    for v in p.verts:
        v.x*=1.07
        v.y=.018+(v.y-.013)*1.045
        v.z-=.019
    tube(p,TRIM,[(0,.088,.943),(0,.071,.972),(0,.045,.993),
                 (0,.018,1.),(0,-.016,.993),(0,-.044,.976)],.0035)
    p.rod(TRIM,(0,-.013,.987),(0,-.028,1.025),.016,.009)
    p.rod(GOLD,(0,-.026,1.019),(0,-.029,1.027),.013,n=14)
    for k in [-2,2,-1,1,0]:
        rows=[]
        spine=[]
        for i in range(17):
            t=i/16
            center=V((.017*k*t+.007*sin(6*t+k)*t,
                      -.027-(.181-.019*abs(k))*t**1.4,
                      1.022+(.074-.013*abs(k))*sin(pi*t)-.053*t*t))
            spine.append(center)
            width=(.022-.002*abs(k))*(.04+sin(pi*t)**.68)*(.92+.08*cos(23*t+4*k))
            across=V((.21*k,cos(pi*t),sin(pi*t))).normalized()
            rows.append([center+across*width*cos(TAU*j/8)-
                        V((1,0,0))*.004*sin(TAU*j/8) for j in range(8)])
        p.rings(rows,FELT if abs(k)==1 else PLUME)
        tube(p,CLOTH,spine,.0015)


def _rider_shield(p,make_shield=shield):
    # Attach the smaller heater to the outside of the forearm so the glove
    # stays free for the reins. The shield's original vertical loop is retained.
    first=len(p.verts)
    make_shield(p)
    rot=Euler((-.06,.17,1.058)).to_matrix()
    center=V((-.183,.066,.624))
    for i in range(first,len(p.verts)):
        p.verts[i]=center+rot@((p.verts[i]-V((-.162,.181,.584)))*.87)
    for s in [-1,1]:
        end=center+rot@V((0,0,.047*s))
        tube(p,HIDE,[end,(-.161,.061,.607+s*.036),
                     (-.126,.065,.607+s*.023),(-.116,.07,.607)],.0072)


def build(j,joint,kit=None):
    """Mount a full-size soldier. All pivots and vertices end in horse rest space."""
    parts=[]
    def mounted(key,name,pivot,parent):
        part=joint(key,name,V(pivot)+OFFSET,parent)
        parts.append(part)
        # The infantry sculptors expect a standing soldier's coordinates.
        # This shallow copy shares geometry, keeping the actual hierarchy intact.
        local=copy(part)
        local.pivot=V(pivot)
        return local

    seat=mounted("seat","RiderSeat",(0,0,.52),"body")
    _seat(seat)
    chest=mounted("chest","RiderCuirass",(0,0,.606),"seat")
    if kit:
        kit.cuirass(chest)
        kit.head(mounted,"knight")
    else:
        cuirass(chest)
        for side in [-1,1]:
            tube(chest,TRIM,[(side*.076,.061,.786),(side*.065,.082,.755),
                             (side*.039,.089,.732),(0,.102,.713)],.0027)
        chest.rod(TRIM,(0,.099,.712),(0,.104,.712),.015,.013,12)
        stud(chest,(0,.105,.712),.006,CLOTH)
        _crest(mounted("head","CrestedSallet",(0,.013,.843),"chest"))
    cape=mounted("cape","RiderMantle",(0,-.066,.805),"chest")
    (kit.mantle if kit else drape)(cape)
    for v in cape.verts:
        t=max(0,(.806-v.z)/.37)
        v.y-=.102*t*t+.018*sin(pi*t)
        v.z+=.032*t*t-.014*t*t*t
    for s,label in [(-1,"Left"),(1,"Right")]:
        _harness(seat,s)
        upper=mounted(("upper",s),label+"RiderPauldron",(s*.117,0,.795),"chest")
        fore=mounted(("fore",s),label+"RiderVambrace",(s*.155,.012,.617),("upper",s))
        hand=mounted(("hand",s),label+"RiderGauntlet",(s*.162,.15,.582),("fore",s))
        (kit.arm if kit else arm)(upper,fore,hand,s)
        if s==1:
            (kit.rider_weapon if kit else sword)(hand)
        else:
            make_shield=getattr(kit,"rider_shield",kit.shield) if kit else shield
            if make_shield:
                _rider_shield(fore,make_shield)
            hand.rod(HIDE,(-.162,.181,.545),(-.162,.181,.626),.009,n=10)
    for part in parts:
        for v in part.verts:
            v+=OFFSET
