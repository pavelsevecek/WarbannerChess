"""A rolling castle gate under three swept tile roofs. Forward is +Y."""
from math import cos, sin, tau

from forge import V, WOOD, CLOTH, PLUME, PLATE, IRON, VOID, TRIM, GOLD
from rook import SiegePart, bolt
from soldier import tube
from soldier_surfaces import armor_material
import rook_carriage
import rook_motion
import rook_ram

UP=V((0,0,1))
SIDES=(-1,1)
FACES=[V(v) for v in [(0,1,0),(-1,0,0),(0,-1,0),(1,0,0)]]


def crest(p,center,n,r):
    """Three gold stars encircled by a raised rim on a lacquer ground."""
    u=UP.cross(n)
    c=V(center)
    p.rod(VOID,c-n*.002,c+n*.002,r*1.09,n=24)
    tube(p,GOLD,[c+n*.003+r*(u*cos(tau*i/24)+UP*sin(tau*i/24))
                 for i in range(24)],r*.072,6,True)
    for i in range(3):
        a=tau*i/3
        q=c+r*.464*(u*sin(a)+UP*cos(a))
        p.rod(GOLD,q,q+n*.005,.36*r,.33*r,14)


def shachi(p,s,z):
    """A gilded guardian fish curling up from each end of the ridge."""
    def pt(x,y,h):
        return V((s*(.142+x),y,z+h))
    # The belly curls inwards. Split the tail and fan its outer edges.
    profile=[(.0,.0,.030,.024),(.019,-.007,.044,.028),(.043,-.005,.038,.023),
             (.068,-.020,.029,.018),(.091,-.039,.018,.014),(.113,-.046,.011,.009)]
    rows=[[pt(x+w*cos(tau*i/14),s*d*sin(tau*i/14),h) for i in range(14)]
          for h,x,w,d in profile]
    p.rings(rows,GOLD)
    for i in range(1,5):
        tube(p,TRIM,rows[i],.0016,5,True)
    for side in SIDES:
        p.rings([[pt(x+side*(a+u*w),s*v*d,h) for u,v in [(1,0),(0,1),(-1,0),(0,-1)]]
                 for x,h,a,w,d in [(-.045,.105,.004,.009,.009),
                                   (-.048,.126,.012,.014,.006),
                                   (-.063,.146,.024,.002,.002)]],GOLD,False)
        p.ball(VOID,pt(.025,.019*side,.031),(.008,.006,.008),n=8,m=5)
        p.ball(GOLD,pt(.026,.022*side,.032),(.004,.004,.004),n=8,m=5)
        p.rod(GOLD,pt(-.01,.017*side,.043),pt(-.056,.036*side,.066),.011,.001,7)
    for i in range(4):
        p.rod(TRIM,pt(-.034-.008*i,0,.042+.014*i),
              pt(-.064-.008*i,0,.052+.016*i),.009,.001,6)
    p.box(GOLD,pt(.038,0,.014),(.041,.038,.028),.005)
    p.box(VOID,pt(.053,0,.013),(.016,.04,.006),.001)


def roof(p,z,outer,inner,rise,top=False):
    # A common profile for the four slopes makes the hips meet even where
    # both the pitch and the camber change near an upturned corner.
    for face,n in enumerate(FACES):
        u=UP.cross(n)
        d=face%2
        def point(x,t):
            w=outer[d]*(1-t)+inner[d]*t
            l=outer[1-d]*(1-t)+inner[1-d]*t
            h=z+rise*(.42*t+.58*t*t)+.065*x**4*(1-t)**2
            return u*x*w+n*l+UP*h
        count=2*round(outer[d]/.043)
        slopes=[0,.25,.5,.75,1]
        # Broad curved tiles over a thick fascia, with ribs running up the slope.
        base=len(p.verts)
        for t in slopes:
            for i in range(count+1):
                p.verts.append(point(2*i/count-1,t))
        for j in range(4):
            for i in range(count):
                k=base+j*(count+1)+i
                p.face([k,k+1,k+count+2,k+count+1],PLATE,True)
        for i in range(1,count):
            x=2*i/count-1
            path=[point(x,t) for t in slopes]
            tube(p,IRON,path,.0058,6)
            bolt(p,path[0],n,.006,TRIM)
        # The timber underside carries a gold lip and a scalloped drip edge.
        # Carry the soffit through the same bend as the tiles above it.
        underside=len(p.verts)
        p.verts.extend(v-UP*.026 for v in p.verts[base:base+len(slopes)*(count+1)])
        for j in range(4):
            for i in range(count):
                k=underside+j*(count+1)+i
                p.face([k,k+count+1,k+count+2,k+1],VOID,True)
        for i in range(count):
            p.face([base+i,underside+i,underside+i+1,base+i+1],VOID)
        for mat,h,r in [(GOLD,.005,.004),(PLUME,.017,.007)]:
            tube(p,mat,[p.verts[base+i]+n*.002-UP*h for i in range(count+1)],r,6)
        hip=[point(1,t) for t in slopes]
        tube(p,IRON,hip,.013,8)
        tube(p,GOLD,[v+UP*.011 for v in hip],.0033,6)
        p.ball(GOLD,hip[0],(.015,.015,.015),n=8,m=5)
        # Bronze wind bells hang from the ends of the diagonal beams.
        tip=hip[0]-.016*(u+n)
        p.rod(TRIM,tip-UP*.058,tip-UP*.008,.0025,n=6)
        p.rod(GOLD,tip-UP*.077,tip-UP*.049,.015,.006,10)
        p.ball(VOID,tip-UP*.079,(.005,.005,.005),n=6,m=4)
    if top:
        p.box(IRON,(0,0,z+rise),(.37,.044,.038),.005)
        p.box(GOLD,(0,0,z+rise+.015),(.38,.048,.009),.002)
        for s in SIDES:
            shachi(p,s,z+rise+.018)


def storey(p,z,w,l,height):
    """Plastered walls, dark post-and-lintel frame and barred arrow slits."""
    p.box(CLOTH,(0,0,z+height*.5),(2*w,2*l,height),.003)
    for i,n in enumerate(FACES):
        u=UP.cross(n)
        width,depth=(l,w) if i%2 else (w,l)
        def beam(mat,x,h,dims,extra=0):
            c=n*(depth+extra)+u*x+UP*(z+h)
            p.box(mat,c,dims,rot=(0,0,i*90))
        for h in [.01,height-.024]:
            beam(VOID,0,h,(2*width+.046,.031,.026))
            beam(GOLD,0,h+.01,(2*width+.047,.004,.005),.016)
        for s in SIDES:
            beam(VOID,width*s,height*.5,(.022,.023,height))
            beam(TRIM,(width-.012)*s,height-.034,(.033,.025,.022),.004)
            x=.61*width*s
            beam(VOID,x,height*.49,(.078,.006,.079),.001)
            for k in [-1,0,1]:
                beam(WOOD,x+.02*k,height*.49,(.007,.01,.081),.004)
            for k in SIDES:
                beam(IRON,x,height*.49+.041*k,(.092,.013,.008),.004)
        crest(p,n*(depth+.004)+UP*(z+height*.49),n,.045)


def gatehouse(joint):
    for s in SIDES:
        side=joint(('truss',s),'Gate_pier_'+str(s),(s*.21,0,.235),'chassis')
        for d in SIDES:
            y=.271*d
            side.box(WOOD,(s*.189,y,.47),(.073,.068,.49),.004)
            for z in (.26,.595,.665):
                side.box(VOID,(s*.189,y,z),(.078,.072,.045),.002)
                bolt(side,(s*.189,y+.037*d,z),(0,d,0),.009,GOLD)
            side.beam(WOOD,(s*.167,y,.529),(s*.117,y,.666),.038,.046)
        # Tall side panels mask the chains without obstructing the stroke.
        x=s*.221
        side.box(CLOTH,(x,0,.461),(.021,.54,.438),.002)
        for y in (-.235,-.143,.143,.235):
            side.box(VOID,(x+.014*s,y,.467),(.018,.018,.461))
        for z in (.269,.338,.59,.654):
            side.box(VOID,(x+.018*s,0,z),(.022,.576,.021))
            side.box(TRIM,(x+.03*s,0,z),(.004,.574,.005))
        crest(side,(x+.016*s,0,.465),V((s,0,0)),.088)
        # The projecting posts frame the two open ends of the gate.
        for d in SIDES:
            side.box(CLOTH,(s*.194,d*.31,.437),(.071,.012,.268))
            for i in SIDES:
                side.box(VOID,(s*.194+.035*i,d*.315,.442),(.008,.014,.298))
            for z in (.317,.55):
                side.box(GOLD,(s*.194,d*.317,z),(.077,.006,.007))
    bay=joint('joists','Gatehouse',(0,0,.715),'chassis')
    for s in SIDES:
        bay.box(WOOD,(0,s*rook_ram.SPAN,.715),(.49,.051,.05),.003)
        bay.box(VOID,(0,s*.276,.672),(.554,.059,.06),.004)
        bay.box(CLOTH,(0,s*.309,.675),(.52,.009,.036))
        for d in SIDES:
            bay.box(VOID,(d*.193,s*.285,.637),(.124,.084,.029),.002)
            bay.box(TRIM,(d*.193,s*.29,.618),(.084,.078,.013),.002)
            bolt(bay,(d*.191,s*.316,.676),(0,s,0),.011,GOLD)
    bay.box(WOOD,(0,0,.722),(.51,.575,.046),.003)
    roof(bay,.701,(.353,.387),(.238,.255),.095)
    for s in SIDES:
        screen=joint(('screen',s),'Shutter_'+str(s),(0,s*.313,.668),'chassis')
        screen.box(PLUME,(0,s*.322,.657),(.118,.018,.064),.003)
        crest(screen,(0,s*.332,.658),V((0,s,0)),.027)


def nobori(p):
    # A long vertical banner laced to a bamboo upright and short crossbar.
    x,y,z=-.328,-.36,1.532
    p.rod(WOOD,(x,y,.726),(x,y,z+.035),.009,.006,10)
    p.rod(VOID,(x-.022,y,z),(x+.21,y,z),.005,n=8)
    p.ball(GOLD,(x,y,z+.035),(.011,.011,.018),n=10,m=5)
    for h in (.75,1.02,1.311,z):
        p.rod(GOLD,(x,y,h-.01),(x,y,h+.01),.01,n=8)
    def pt(u,v):
        return V((x+.018+.177*u,y-.008*sin(tau*1.4*u+3*v)*u-.014*v*u,
                  z-.02-.49*v-.013*v*u+.003*sin(9*u)*v))
    for i in range(6):
        h=i/5
        p.rod(PLUME,(x-.002,y,pt(0,h).z),pt(0,h),.006,n=6)
        p.rod(PLUME,pt(h,0),pt(h,0)+UP*.022,.006,n=6)
    for side in SIDES:
        base=len(p.verts)
        for j in range(17):
            for i in range(13):
                p.verts.append(pt(i/12,j/16)+V((0,.0008*side,0)))
                if i and j:
                    a=base+(j-1)*13+i-1
                    mat=PLUME if i in (1,12) or j in (1,15) else CLOTH
                    p.face([a,a+1,a+14,a+13][::side],mat,True)
        n=V((0,side,0))
        crest(p,pt(.5,.245)+n*.007,n,.064)
        for j in (1,14,15):
            tube(p,GOLD,[pt(i/12,j/16)+n*.001 for i in range(13)],.0023,5)
        for i in (1,6,11):
            tube(p,TRIM,[pt(i/12,j/16)+n*.001 for j in range(1 if i!=6 else 7,15)],.002,5)


def build():
    armor_material('siege','Castle gate • tile, black lacquer and gold')
    root=SiegePart('Root')
    j={}
    def joint(key,name,pivot,parent):
        p=j[key]=SiegePart(name,pivot,root if parent is None else j[parent])
        return p
    rook_carriage.build(joint)
    gatehouse(joint)
    rook_ram.build(joint)
    keep=joint('crown','Castle_keep',(0,0,.79),'chassis')
    storey(keep,.778,.24,.255,.189)
    roof(keep,.954,(.336,.344),(.177,.168),.105)
    storey(keep,1.043,.178,.17,.175)
    roof(keep,1.201,(.28,.252),(.16,.012),.149,True)
    nobori(joint('mast','Nobori',(-.328,-.36,.723),'joists'))
    root.finish()
    for p in j.values():
        p.finish()
        if p.mesh and p.mesh.validate():
            raise ValueError('Invalid geometry on '+p.obj.name)
    rook_motion.animate(j)
