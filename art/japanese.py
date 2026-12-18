"""Japanese field armor. All rigid parts share the game's infantry pivots."""
from math import sin, cos, pi
from forge import V, VOID, CLOTH, PLUME, HIDE, GOLD, TRIM, IRON, WOOD
from soldier import shell, edge, tube, stud, gauntlet, MAIL
from japanese_royals import mon, sode, lames
from japanese_arms import spear as pawn_weapon, saber as rider_weapon, staff
from japanese_head import head as helmet
from eastern_head import dress
from eastern_arms import thrust as weapon_pose

shield=None


def standard(p):
    """Sashimono with a bamboo frame, loops and the clan badge on both faces."""
    def at(z):
        return V((.046,-.118-.093*(z-.56),z))
    for z in (.633,.773):
        p.rod(IRON,(.046,-.077,z),at(z),.012)
        p.rod(GOLD,at(z-.014),at(z+.014),.012)
    p.rod(WOOD,at(.589),at(1.16),.0078,.0055)
    stud(p,at(1.16),.01,GOLD)
    p.rod(VOID,at(1.135)+V((.019,0,0)),at(1.135)-V((.189,0,0)),.0055)
    def cloth(u,t):
        return at(.81+.313*t)+V((-.01-.162*u,
              -.008*u*sin(6*t+3*u)-.008*u*u,.015*u*u*(1-t)))
    rows=[]
    for j in range(15):
        row=[cloth(i/10,j/14) for i in range(11)]
        rows.append(row+[q+V((0,.003,0)) for q in reversed(row)])
    p.rings(rows,CLOTH)
    for t in (.046,.092,.918):
        tube(p,TRIM,[cloth(i/10,t) for i in range(11)],.0034)
    for i in range(5):
        t=.07+i*.22
        q=cloth(0,t)
        p.rod(PLUME,q+V((.012,0,-.011)),q+V((.012,0,.011)),.0094)
        p.rod(CLOTH,cloth(t,1),cloth(t,1)+V((0,0,.017)),.006)
    for s in (-1,1):
        mon(p,cloth(.5,.61)+V((0,.006*s,0)),.052,(0,s,.09*s))


def head(joint,role):
    helmet(joint,role)
    if role=="pawn":
        standard(joint("flag","Sashimono",(0,-.092,.62),"chest"))


def cuirass(p,robe=False):
    shell(p,CLOTH,[(.567,.104,.08),(.626,.109,.087),(.739,.126,.092),
          (.788,.117,.084),(.815,.092,.062),(.849,.05,.046)],n=32)
    if robe:
        # Crossed collar under a long string of wooden prayer beads.
        for s in (-1,1):
            tube(p,PLUME,[(s*.045,.045,.834),(s*.048,.083,.785),
                (-s*.039,.095,.688),(-s*.056,.074,.596)],.016)
        strand=[]
        for k in range(23):
            a=(k-11)*.143
            q=V((.098*sin(a),.02+.092*cos(a),.81-.143*cos(a)))
            strand.append(q)
            stud(p,q,.0115,WOOD if k%5 else TRIM)
        tube(p,VOID,strand,.003)
        mon(p,(0,-.096,.725),.047,(0,-1,0))
        return
    # Segmented cuirass. Continuous, lacquered plates wrap around the ribs.
    for i in range(6):
        z=.598+i*.031
        w=.115+.016*sin(pi*i/6)
        d=.094+.009*sin(pi*i/6)
        band=shell(p,CLOTH if i>1 else VOID,[(z,w,d),(z+.008,w+.002,d+.002),
                   (z+.036,w-.003,d-.003)],n=36)
        edge(p,band[0],.003,VOID)
        for k in range(0,36,2):
            for s in (-1,1):
                a=band[1][k].lerp(band[1][k+s],.18)
                b=band[2][k].lerp(band[2][k-s],.14)
                p.rod(TRIM if i>1 else CLOTH,a,b,.0025,n=5)
    for s in (-1,1):
        strap=[(s*.074,.084,.752),(s*.073,.079,.793),
               (s*.08,.037,.824),(s*.08,-.027,.825),(s*.074,-.079,.756)]
        tube(p,VOID,strap,.014)
        tube(p,GOLD,[(x,y,z+.011) for x,y,z in strap],.0025)
        stud(p,strap[0],.013,GOLD)
    mon(p,(0,.107,.725),.047)
    mon(p,(0,-.106,.717),.044,(0,-1,0))
    for i in range(3):
        z=.79+.014*i
        shell(p,PLUME if i%2 else CLOTH,[(z,.096-.009*i,.079-.007*i),
              (z+.016,.088-.009*i,.074-.007*i)],n=32)


def archer_belt(p,robe=False):
    belt=shell(p,PLUME,[(.534,.127,.103),(.56,.126,.1),(.608,.116,.095)])
    for i in (0,2):
        edge(p,belt[i],.0028,TRIM)
    for i in range(3):
        p.ball(CLOTH,(0,.101,.57),(.044,.018,.013),(0,48*i,0))
    if robe:
        return
    # Articulated skirt flaps are on the thighs. The shorter side panels
    # move with the obi and cover the gap as the legs separate.
    for s in (-1,1):
        def at(u,t,d):
            return V((s*(.155-.027*t-.014*u*u+d),-s*u*.054,.382+.153*t))
        lames(p,at,4,8,4)


def belt(p,robe=False):
    archer_belt(p,robe)
    if robe:
        return
    def scabbard(t):
        return V((-.146-.034*t,.085-.334*t,.551-.122*t+.028*t*t))
    tube(p,VOID,[scabbard(i/10) for i in range(11)],.014,10)
    p.rod(GOLD,scabbard(-.02),scabbard(0),.036,n=16)
    p.rod(HIDE,scabbard(-.29),scabbard(-.01),.011)
    for t in (-.29,-.22,-.15,-.08,.015,.24,.96):
        p.rod(TRIM,scabbard(t),scabbard(t+.021),.015)


def leg(thigh,shin,boot,s):
    hip,knee,foot=thigh.pivot,shin.pivot,boot.pivot
    def bend(a,v,i):
        q=foot if v.z<knee.z else hip
        center=knee.lerp(q,(v.z-knee.z)/(q.z-knee.z))
        return v+V((center.x,center.y,0))
    shell(thigh,CLOTH,[(.238,.038,.038),(.29,.052,.058),(.34,.069,.071),
                 (.43,.06,.066),(.533,.053,.061)],bend)
    for side in (-1,1):
        def at(u,t,d):
            return V((s*.064+side*u*(.059-.007*t),
                      side*(.132-.031*t-.014*u*u+d),.346+.192*t))
        lames(thigh,at,5,8,5)
    shell(shin,VOID,[(.06,.028,.034),(.143,.034,.036),
               (.214,.042,.047),(.28,.043,.045)],bend)
    for k in range(7):
        a=(k-3)*.49
        tube(shin,IRON,[bend(a,V((sin(a)*w,cos(a)*d,z)),0) for z,w,d in
             [(.073,.03,.035),(.143,.035,.037),(.217,.043,.049),(.263,.044,.046)]],.0055)
    for z,w in [(.09,.034),(.189,.042),(.237,.046)]:
        ring=shell(shin,PLUME,[(z,w,w+.006),(z+.015,w,w+.006)],bend)
        edge(shin,ring[1],.002,TRIM)
    x,y=foot.xy
    shell(boot,VOID,[(.009,.035,.083,x,y+.037),(.027,.035,.083,x,y+.037),
               (.042,.033,.069,x,y+.029),(.059,.03,.042,x,y),(.091,.029,.034,x,y)])
    shell(boot,WOOD,[(0,.035,.08,x,y+.039),(.013,.036,.083,x,y+.039)])
    for side in (-1,1):
        tube(boot,TRIM,[(x+side*.035,y,.018),(x,y+.049,.053),(x,y+.093,.036)],.004)


def arm(upper,fore,hand,s):
    a,b,c=upper.pivot,fore.pivot,hand.pivot
    def sleeve(t,v,k):
        q=b.lerp(a,(v.z-b.z)/(a.z-b.z))
        return v+V((q.x,q.y,0))
    cap=shell(upper,CLOTH,[(.59,.034,.041),(.636,.047,.048),(.698,.049,.056),
             (.764,.052,.062),(.799,.05,.054),(.817,.021,.03)],sleeve,28)
    sode(upper,s)
    fore.ball(MAIL,b,(.042,.043,.042))
    axis=(c-b).normalized()
    u=axis.cross(V((0,0,1))).normalized()
    v=axis.cross(u)
    rows=[]
    for t,r in [(0,.034),(.19,.039),(.33,.038),(.9,.027),(1.16,.023)]:
        rows.append([b.lerp(c,t)+r*(u*cos(k*pi/10)+v*sin(k*pi/10)) for k in range(20)])
    fore.rings(rows,VOID)
    for k in range(0,20,2):
        tube(fore,IRON,[row[k] for row in rows],.0045)
    for row in rows[1:]:
        edge(fore,row,.0034,TRIM)
    gauntlet(hand,s)
    return cap


def mantle(p):
    # Streamers tied at the shoulder blades leave the lamellar skirt visible.
    for s in (-1,1):
        rows=[]
        for i in range(14):
            t=i/13
            row=[V((s*(.045+.038*t+.025*u),-.095-.078*t-.024*sin(pi*t)+.005*u*u,
                    .81-.367*t+.024*t*u)) for u in (-1,-.5,0,.5,1)]
            rows.append(row+[v+V((0,.007,0)) for v in reversed(row)])
        p.rings(rows,CLOTH)
        for k in [0,4]:
            tube(p,TRIM,[row[k] for row in rows],.0022)
        tube(p,GOLD,rows[12][:5],.0036)


def barding(p,poll):
    for s in (-1,1):
        path=[]
        for k in range(15):
            a=k*.107
            pt=V((s*.209*sin(a),.231+.239*cos(a),.652+.068*a))
            path.append(pt)
            if k in (3,7,11):
                stud(p,pt,.017,TRIM)
                p.rod(CLOTH,pt-V((0,0,.102)),pt,.026,.004,n=12)
        tube(p,VOID,path,.014)
        tube(p,GOLD,[v+V((0,0,.011)) for v in path],.004)
        mon(p,(s*.21,-.282,.68),.064,(s,0,0))
    mon(p,(0,.49,.655),.05)
    for i in range(4):
        poll.rod(CLOTH,(0,.453,1.13+.021*i),(0,.45,1.151+.021*i),.024-.003*i,.019-.003*i)
    stud(poll,(0,.45,1.217),.012,GOLD)
