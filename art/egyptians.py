"""Pleated linen, broad faience collars and the winged sun of the Nile guard."""
from math import sin, cos, pi
from forge import V, TAU, CLOTH, GOLD, TRIM, PLUME, HORSE, HIDE, VOID
from soldier import tube, stud, shell, edge
from egyptians_inlay import LAPIS, TURQUOISE, CARNELIAN
from egyptians_head import head
from egyptians_arms import pawn_weapon, shield, staff, _wings
import light_infantry

weapon_pose=None
staff_drop_roll=90


def disk(p,center,r,normal=(0,1,0)):
    c=V(center)
    n=V(normal).normalized()
    for mat,scale,t in [(TRIM,1,0),(GOLD,.91,.12),(CARNELIAN,.74,.23)]:
        p.rod(mat,c+r*(t-.15)*n,c+r*t*n,r*scale,n=24)


def collar(p):
    # Each rank of beads fans outward over the chest and up onto the shoulders.
    def pos(a,t,lift=0):
        u=sin(a)
        v=cos(a)
        z=.832-.057*t-.065*t*v*v
        swell=.016*sin(pi*t)+lift
        return V(((.054+.101*t+swell)*u,(.055+.074*t+swell)*v,z+lift))
    for i,mat in enumerate([GOLD,LAPIS,TURQUOISE,GOLD,CARNELIAN,LAPIS,TURQUOISE,GOLD]):
        ring=[[pos(-k*TAU/64,t) for k in range(64)] for t in [(i+1)/8,i/8]]
        p.rings(ring,mat,True,False)
        edge(p,ring[0],.0018,TRIM)
        if i in (1,2,4,5,6):
            n=32+4*i
            for j in range(n):
                a=j*TAU/n
                p.rod(GOLD,pos(a,(i+.1)/8,.001),pos(a,(i+.92)/8,.001),.0011,n=5)
    for k in range(42):
        a=k*TAU/42
        q=pos(a,1)
        p.rod(GOLD,q,q-V((0,0,.011)),.005,.001,n=7)
    disk(p,(0,.13,.716),.022)


def cuirass(p,robe=False):
    def fold(a,v,k):
        r=.003*sin(20*a+.42*k)
        return v+V((r*sin(a),r*cos(a),0))
    shell(p,CLOTH,[(.55,.104,.088),(.607,.111,.092),(.65,.116,.096),
            (.71,.129,.108),(.758,.133,.103),(.797,.109,.08),
            (.822,.056,.054),(.829,.042,.043)],fold,64)
    for s in [-1,1]:
        for dx in (-.01,0,.01):
            tube(p,GOLD if dx else LAPIS,[(s*(x+dx),y,z) for x,y,z in [
                 (.092,.076,.748),(.085,.084,.697),(.068,.082,.64),(.052,.087,.572)]],
                 .0026 if dx else .007)
    if robe:
        # A spotted leopard pelt on the priest's right shoulder.
        def drape(u,t):
            return V((.101-.073*t+.036*u,.098+.024*t-.039*u*u+.008*sin(pi*t),.782-.225*t))
        rows=[]
        for k in range(17):
            line=[drape(i/8,k/16) for i in range(-8,9)]
            rows.append(line+[v-V((0,.012,0)) for v in reversed(line)])
        p.rings(rows,HORSE)
        for i in range(9):
            for s in [-1,1]:
                c=drape(s*(.37+.16*sin(3*i)),(i+.7)/10)+V((0,.002,0))
                p.ball(VOID,c,(.008,.003,.01),n=9,m=5)
                stud(p,c+V((0,.002,0)),.0047,TRIM)
    collar(p)


def belt(p,robe=False):
    r=.142 if robe else .126
    d=.125 if robe else .111
    rings=shell(p,LAPIS,[(.535,r,d),(.548,r+.001,d+.001),(.581,r-.002,d-.002),
                          (.59,r-.004,d-.004)],n=48)
    for row in rings:
        edge(p,row,.003,GOLD)
    for i in range(32):
        a=TAU*i/32
        p.rod(TRIM,(r*sin(a),d*cos(a),.546),(r*sin(a),d*cos(a),.583),.0035,n=6)
    disk(p,(0,d+.003,.563),.028)


def kilt(p):
    def pleat(a,v,k):
        r=.005*cos(30*a)
        return v+V((r*sin(a),r*cos(a),(.009-.002*k)*sin(4*a)))
    hem=shell(p,CLOTH,[(.357,.155,.142),(.37,.155,.141),(.392,.154,.139),
              (.453,.145,.128),(.498,.133,.12),(.557,.117,.102)],pleat,120)
    for i,mat in enumerate([GOLD,LAPIS,TURQUOISE]):
        edge(p,hem[i],.0027,mat)
    # Pleats widening toward the straight lower edge of the triangular apron.
    def apron(t,u):
        return V((u*(.026+.064*t),.115+.049*t-.016*u*u*t+.002*cos(24*u),.543-.174*t))
    for i in range(-8,8):
        rows=[]
        for t in (0,.45,.9,1):
            a=apron(t,i/8)
            b=apron(t,(i+1)/8)
            rows.append([b,b-V((0,.004,0)),a-V((0,.004,0)),a])
        p.rings(rows,PLUME if i%2 else CLOTH,False)
    for i in (-1,1):
        tube(p,GOLD,[apron(k/10,i) for k in range(11)],.004)
    for t,mat in [(1,TRIM),(.966,LAPIS),(.93,GOLD)]:
        tube(p,mat,[apron(t,k/12) for k in range(-12,13)],.0034)


def bind_pawn(j,clips):
    light_infantry.bind(j,clips,kilt)


def dress(j):
    light_infantry.dress(j,"Egyptian")


def leg(thigh,shin,boot,s):
    light_infantry.leg(thigh,shin,boot,s)
    x,y=boot.pivot.xy
    for h,mat in [(.062,TRIM),(.071,TURQUOISE),(.079,GOLD)]:
        a=V((x,y,h))
        shin.rod(mat,a,a+V((0,0,.008)),.032,n=20)


def armlets(upper,fore,hand,s):
    a,b,c=upper.pivot,fore.pivot,hand.pivot
    for part,start,d,rad in [(upper,b.lerp(a,.47),(a-b).normalized(),.045),
                             (fore,b.lerp(c,.72),(c-b).normalized(),.03)]:
        for k,m in enumerate([GOLD,LAPIS,TURQUOISE,LAPIS,GOLD]):
            part.rod(m,start+d*(.008*k),start+d*(.008*k+.008),rad+(.002 if k in (0,4) else 0),n=28)
        stud(part,start+d*.02+V((s*rad,0,0)),.007,CARNELIAN)


def pawn_arm(upper,fore,hand,s):
    light_infantry.arm(upper,fore,hand,s,True)
    armlets(upper,fore,hand,s)


def sleeve(upper,fore,hand,s):
    a,b,c=upper.pivot,fore.pivot,hand.pivot
    def bend(u,v,k):
        q=b.lerp(a,(v.z-b.z)/(a.z-b.z))
        return v+V((q.x,q.y,.007*cos(u)))
    sleeve=shell(upper,CLOTH,[(.592,.035,.04),(.64,.046,.048),(.714,.048,.055),
                        (.763,.052,.058),(.795,.047,.05),(.814,.022,.029)],bend,28)
    for i,m in [(1,GOLD),(2,LAPIS),(3,TRIM)]:
        edge(upper,sleeve[i],.003,m)
    fore.ball(PLUME,b,(.038,.039,.04))
    fore.rod(CLOTH,b,c,.038,.021,n=20)
    fore.rod(GOLD,b.lerp(c,.14),b.lerp(c,.7),.039,.031,n=24)
    for i in range(5):
        t=.16+.103*i
        fore.rod(LAPIS if i%2 else TURQUOISE,b.lerp(c,t),b.lerp(c,t+.046),.04-.0016*i,n=24)
    armlets(upper,fore,hand,s)
    return sleeve


def arm(upper,fore,hand,s):
    cap=sleeve(upper,fore,hand,s)
    center=V((s*.162,.181,.584))
    hand.ball(HIDE,center+V((s*.006,-.011,0)),(.025,.028,.033))
    for i in range(4):
        z=.021-.014*i
        hand.ball(HIDE,center+V((0,.015+.3*z,z)),(.024,.012,.0076))
    hand.ball(HIDE,center+V((-s*.016,0,.013)),(.011,.02,.016))
    disk(hand,center+V((s*.031,-.01,0)),.012,(s,0,0))
    return cap


def bishop_arm(upper,fore,hand,s):
    cap=sleeve(upper,fore,hand,s)
    hand.rod(GOLD,(s*.162,.126,.584),(s*.162,.137,.584),.025,n=20)
    light_infantry.grip(hand,s,.202)
    return cap


def bishop_leg(thigh,shin,boot,s,tassets=False):
    thigh.rod(PLUME,shin.pivot,thigh.pivot,.04,.054,n=20)
    ankle=boot.pivot
    shin.rod(CLOTH,ankle,shin.pivot,.025,.042,n=20)
    for i,m in enumerate((TRIM,LAPIS,GOLD)):
        a=ankle.lerp(shin.pivot,.046+.035*i)
        shin.rod(m,a,a+V((0,0,.009)),.029,n=20)
    light_infantry.sandal(boot,s)


def dress_bishop(j):
    light_infantry.dress_skin(j,"Egyptian")


def mantle(p):
    # The emblem remains visible from the player's usual view behind the army.
    def at(x,z,d=0):
        t=(.803-z)/.34
        return V((x,-.105-.088*t+.037*(x/.14)**2+.008*sin(72*x+1.2*t)-d,z))
    def hem(t,u):
        return at(u*(.125+.029*t),.803-(.336-.037*u*u)*t)
    for a,b,m in [(0,.7,CLOTH),(.7,.74,GOLD),(.74,.79,LAPIS),(.79,.84,TURQUOISE),
                  (.84,.87,GOLD),(.87,1,CLOTH)]:
        rows=[]
        count=max(1,round((b-a)*15))
        for k in range(count+1):
            line=[hem(a+(b-a)*k/count,i/24) for i in range(-24,25)]
            rows.append(line+[v+V((0,.005,0)) for v in reversed(line)])
        p.rings(rows,m,True,False)
    for s in [-1,1]:
        tube(p,TRIM,[hem(i/20,s) for i in range(21)],.003)
    _wings(p,lambda x,z,d:at(-x,.668+z,d+.007),.123,.022,.004,.47)
    disk(p,at(0,.678,.015),.036,(0,-1,0))
    for i in range(-10,11):
        q=hem(1,i/11)
        p.rod(GOLD,q,q-V((0,0,.019)),.003,.004,n=7)
