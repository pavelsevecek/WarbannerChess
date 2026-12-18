"""A timber belfry on a wheeled carriage. +Y leads the attack and Z is up."""
from math import degrees
from random import Random
from forge import *
from soldier import tube
from soldier_surfaces import armor_material
import rook_carriage
import rook_ram
import rook_pennon

SIDES=(-1,1)
OAK=(WOOD,SKIN,HORSE)


class SiegePart(Part):
    """Give each stave its own cut through the timber atlas, including end grain."""
    def __init__(self, name, *args):
        super().__init__(name,*args)
        self.rng=Random(name)

    def box(self,mat,center,dims,bevel=0,rot=(0,0,0),planar=None):
        if mat not in OAK or planar:
            return super().box(mat,center,dims,bevel,rot,planar)
        # Put the longest local dimension along the grain. Cycle the other
        # axes to preserve handedness even when the board is on a diagonal.
        matrix=Euler(tuple(map(radians,rot))).to_matrix()
        k=max(range(3),key=lambda i:dims[i])
        i,j=(k+1)%3,(k+2)%3
        axis=matrix.col[k]
        u,v=matrix.col[i],matrix.col[j]
        a,b,h=dims[i]*.5,dims[j]*.5,dims[k]*.5
        center=V(center)
        bevel=min(bevel,a*.82,b*.82)
        z_scale=min(.455/h,self.rng.uniform(1.14,1.57))
        cross_scale=min(3.8,.445/(a+b))
        offset=self.rng.uniform(.04+(a+b)*cross_scale,.96-(a+b)*cross_scale)
        mid=.5+self.rng.uniform(-1,1)*(.465-h*z_scale)
        def project(pt):
            delta=pt-center
            return offset+(u+v).dot(delta)*cross_scale,mid+axis.dot(delta)*z_scale
        def sawn(pt):
            delta=pt-center
            return .5+u.dot(delta)*.46/a,.5+v.dot(delta)*.46/b
        # A shallow, uneven arris catches highlights at the edge of rough planks.
        corners=[(1,-1),(1,1),(-1,1),(-1,-1)]
        count=8 if bevel else 4
        base=len(self.verts)
        for end in SIDES:
            for dx,dy in corners:
                chip=self.rng.uniform(.7,1.18)*bevel
                pt=center+u*(a*dx)+v*(b*dy)+axis*(end*h)
                if bevel:
                    edge1,edge2=(v*dy,u*dx) if dx==dy else (u*dx,v*dy)
                    self.verts.extend([pt-chip*edge1,pt-chip*edge2])
                else:
                    self.verts.append(pt)
        self.face(list(range(base+count-1,base-1,-1)),STONE,False,sawn)
        self.face(list(range(base+count,base+count*2)),STONE,False,sawn)
        for k in range(count):
            m,n=base+k,base+(k+1)%count
            self.face([m,n,n+count,m+count],mat,False,project)

    def beam(self,mat,start,end,width,depth,bevel=.002):
        a,b=V(start),V(end)
        rot=(b-a).to_track_quat('Z','Y').to_euler()
        self.box(mat,(a+b)*.5,(width,depth,(b-a).length),bevel,tuple(map(degrees,rot)))


def bolt(p,pt,normal,rad=.006,mat=IRON):
    # The heads of the square-shank spikes spread as they are driven home.
    v,n=V(pt),V(normal)
    p.rod(mat,v-n*.001,v+n*(rad*.49),rad,rad*.73,7,False)


def sidewall(joint,s):
    """A splayed trestle carrying the upper gallery and the ram bearings."""
    wall=joint(('truss',s),'Trestle_'+str(s),(s*.21,0,.235),'chassis')
    for d in SIDES:
        # Taper from the wheelbase to the gallery.
        wall.box(WOOD,(s*.1955,d*.25,.641),(.062,.059,.832),.004,(4.83*d,-2.41*s,0))
        # Square mortise plates and paired through-bolts.
        for z in (.316,.674,.989):
            x=.213-(z-.227)*.042
            y=.285-(z-.227)*.0845
            wall.box(IRON,(s*(x+.031),d*y,z),(.007,.069,.064),.002,(4.8*d,-s*2.4,0))
            for dz in (-.018,.018):
                bolt(wall,(s*(x+.035-dz*.042),d*(y-.0845*dz),z+dz),(s,0,0),.007,PLATE)
            wall.box(IRON,(s*x,d*(y+.03),z),(.062,.007,.061),.0015,(4.83*d,-2.41*s,0))
            bolt(wall,(s*x,d*(y+.034),z),(0,d,0),.009,TRIM)
        # Four turns of twisted hemp secure the knee to the post.
        for k in range(4):
            z=.565+k*.0092
            x=s*(.213-(z-.227)*.042)
            y=d*(.285-(z-.227)*.0845)
            wrap=[(x+dx*.036,y+dy*.034,z+(.002*dx-.002*dy)) for dx,dy in
                  [(1,.8),(.8,1),(-.8,1),(-1,.8),(-1,-.8),(-.8,-1),(.8,-1),(1,-.8)]]
            tube(wall,JADE,wrap,.0049,6,True)
        tube(wall,HIDE,[(x-s*.022,y+d*.030,.551),(x-s*.017,y+d*.04,.569),
                        (x+s*.012,y+d*.041,.591),(x+s*.014,y+d*.029,.606)],.005,6)
        # Knee braces from each corner up to the overhanging balcony.
        wall.beam(HORSE,(s*.18,d*.21,.879),(s*.264,d*.286,1.044),.034,.039,.003)
        wall.beam(SKIN,(s*.189,d*.20,.793),(s*.217,d*.31,1.041),.029,.038)
    # Split the low sides into kick boards and an open truss. The motion
    # of the suspension is visible through the lower windows.
    for i in range(3):
        z=.258+i*.053
        wall.box((SKIN,WOOD,WOOD)[i],(.189*s,0,z),(.027,.53,.051),.002)
    for z,x in [(.405,.191),(.711,.192),(.965,.181)]:
        wall.box(SKIN,(x*s,0,z),(.048,.55,.036),.003)
    for i in range(4):
        z=.781+i*.056
        wall.box((WOOD,HORSE,WOOD,WOOD)[i],(.159*s,0,z),(.022,.459,.053),.002)
    for d in SIDES:
        wall.beam(HORSE if d<0 else WOOD,(.213*s,-.254*d,.347),(.203*s,.259*d,.694),.038,.031)
        wall.beam(WOOD,(s*.195,0,.739),(s*.191,d*.208,.99),.035,.023)
    # The X brace is half-lapped. Clamp the shoulders under one central bolt.
    wall.box(IRON,(.227*s,0,.522),(.008,.066,.066),.002,(45,0,0))
    bolt(wall,(s*.231,0,.521),(s,0,0),.012,TRIM)
    for d in SIDES:
        bolt(wall,(s*.228,d*.171,.405),(s,0,0),.005)
        bolt(wall,(s*.224,d*.19,.65),(s,0,0),.006)
    return wall


def banner(p,at,normal,w,h):
    """Pinned, pleated gonfalon. The painted chevrons follow the pointed hem."""
    z=V((0,0,1))
    n=V(normal)
    right=z.cross(n)
    at=V(at)
    p.rod(IRON,at-right*w*.61,at+right*w*.61,.008,n=10)
    for d in SIDES:
        e=at+right*d*w*.577
        p.rod(TRIM,e,e+right*d*.012,.013,.009,10)
        p.rod(IRON,e,e-n*.049,.0065,n=8)
    for i in range(5):
        c=at+(i-2)*w*.215*right
        p.rod(HIDE,c-right*.012,c+right*.012,.011,n=9)
        bolt(p,c+n*.01,(n.x,n.y,0),.004,TRIM)
    count=24
    segments=20
    base=len(p.verts)
    uv=[]
    for r in range(segments+1):
        f=r/segments
        for i in range(count+1):
            u=i/count
            v=.96-f*(.856-.48*abs(.926*(u-.5)))
            fold=sin(TAU*(u*3+.077*f))+.38*sin(TAU*(5*u-f*.52))
            bulge=.008+(.005+.007*f)*fold+.005*sin(f*TAU+u*6)
            p.verts.append(at+(u-.5)*w*right+n*bulge+z*((v-.96)*h/.856))
            uv.append(((GEM%4+.037+.926*u)/4,(GEM//4+v)/4))
    front=p.verts[base:]
    p.verts.extend(pt-n*.001 for pt in front)
    for r in range(segments):
        for i in range(count):
            a=r*(count+1)+i
            face=[a,a+count+1,a+count+2,a+1]
            for start,order in [(base,face),(base+len(front),face[::-1])]:
                p.faces.append([start+k for k in order])
                p.uvs.extend(uv[k] for k in order)
                p.smooth.append(True)


def hoist(p):
    """An iron-bound windlass and two falls of hemp to the assault bridge."""
    y,z=.026,1.167
    p.rod(WOOD,(-.229,y,z),(.229,y,z),.027,n=14)
    for s in SIDES:
        p.box(SKIN,(s*.183,y,1.136),(.036,.043,.109),.002)
        p.rod(IRON,(s*.162,y,z),(s*.198,y,z),.037,n=14)
        p.rod(TRIM,(s*.202,y,z),(s*.213,y,z),.031,n=14)
        for k in range(6):
            a=s*(.103+k*.009)
            p.rod(JADE,(a,y,z),(a+s*.009,y,z),.033,.031,n=16)
        for i in range(2):
            a=TAU*i/4+.64
            offset=V((0,.073*cos(a),.073*sin(a)))
            middle=V((s*.217,y,z))
            p.rod(HORSE,middle-offset,middle+offset,.0065,n=8)
        tube(p,JADE,[(s*.153,y,1.197),(s*.198,.142,1.228),(s*.233,.267,1.295),
                     (s*.233,.296,1.295),(s*.17,.347,1.127)],.0055)
        p.rod(IRON,(s*.210,.277,1.271),(s*.25,.277,1.271),.025,n=12)
        p.rod(TRIM,(s*.249,.277,1.271),(s*.255,.277,1.271),.009,n=10)


def parapet(joint):
    deck=joint('crown','Fighting_top',(0,0,1.055),'chassis')
    # The projecting floor has two sets of joists and an open rear hatch.
    for s in SIDES:
        deck.box(SKIN,(s*.188,0,1.019),(.062,.627,.056),.005)
        deck.box(WOOD,(0,s*.225,1.041),(.567,.058,.048),.003)
    for i in range(-5,6):
        cut=-4<=i<=-2
        deck.box(HORSE if i%3==0 else WOOD,(i*.052,.075 if cut else 0,1.073),
                 (.050,.477 if cut else .627,.022),.0015)
    hoist(deck)
    # Four separate runs of mantlets fastened into iron corner shoes.
    for side in range(4):
        yaw=side*90
        matrix=Euler((0,0,radians(yaw))).to_matrix()
        def place(x,y,z):
            return matrix@V((x,y,z))
        def box(mat,pt,dims,b=.002):
            deck.box(mat,place(*pt),dims,b,(0,0,yaw))
        w,l=(.288,.295) if side%2==0 else (.316,.267)
        out=place(0,1,0)
        box(SKIN,(0,l,1.057),(2*w,.047,.047),.004)
        box(IRON,(0,l+.024,1.048),(w*2,.007,.024))
        box(WOOD,(0,l,1.119),(2*w-.027,.027,.085))
        box(CLOTH,(0,l+.016,1.112),(2*w-.028,.008,.055))
        for z in (1.085,1.14):
            box(TRIM,(0,l+.021,z),(w*2-.021,.005,.006),.001)
        box(SKIN,(0,l,1.17),(2*w-.022,.038,.028))
        for i in range(-1,2):
            x=i*(w-.071)
            # Wooden crenels, each with two vertical boards and an iron cap.
            for k in SIDES:
                box(HORSE if (side+i+k)%4==1 else WOOD,(x+k*.029,l,1.244),(.056,.036,.133))
                box(IRON,(x+k*.051,l+.019,1.239),(.013,.008,.127))
                for z in (1.207,1.277):
                    bolt(deck,place(x+k*.051,l+.023,z),out,.005,TRIM)
            box(PLATE,(x,l,1.3),(.126,.046,.027),.003)
            box(IRON,(x,l,1.314),(.129,.05,.007),.001)
            for z in (1.05,1.171):
                bolt(deck,place(x,l+.028 if z<1.1 else l+.018,z),out,.006,PLATE)
    for s in SIDES:
        for d in SIDES:
            deck.box(SKIN,(s*.255,d*.282,1.175),(.044,.043,.243),.004)
            deck.box(IRON,(s*.258,d*.286,1.173),(.047,.049,.032),.002)
    return deck


def bridge(joint):
    gate=joint('bridge','Assault_bridge',(0,.314,.717),'chassis')
    for i in range(-3,4):
        z=1.188+.009*cos(3.3*i)
        gate.box(HORSE if i in (-2,1) else WOOD,(i*.052,.338,(.714+z)/2),(.05,.029,z-.714),.002)
    for z in (.745,.962,1.158):
        gate.box(SKIN,(0,.354,z),(.377,.022,.037),.002)
        gate.box(IRON,(0,.367,z),(.38,.007,.023))
        for i in range(-3,4):
            bolt(gate,(i*.052,.37,z),(0,1,0),.006,PLATE)
    for s in SIDES:
        x=.152*s
        gate.box(IRON,(x,.367,.823),(.028,.012,.228))
        for z in (.791,.855,.918):
            bolt(gate,(x,.373,z),(0,1,0),.006,PLATE)
        gate.rod(IRON,(x-.036,.346,.718),(x+.036,.346,.718),.023,n=12)
        gate.rod(TRIM,(x-.039,.346,.718),(x+.039,.346,.718),.012,n=12)
        gate.box(IRON,(s*.169,.36,1.11),(.025,.016,.067))
        bolt(gate,(s*.17,.37,1.126),(0,1,0),.009,TRIM)
    banner(gate,(0,.38,1.146),(0,1,0),.24,.38)


def story(joint):
    bay=joint('joists','Sling_bearings',(0,0,.715),'chassis')
    for s in SIDES:
        bay.box(WOOD,(0,s*.193,.715),(.481,.048,.048),.003)
        bay.box(SKIN,(0,s*.263,.702),(.473,.051,.067),.004)
        for t in SIDES:
            # The curved outline of the portal is worked in two separate knees.
            bay.beam(HORSE,(.141*t,.27*s,.677),(.199*t,.279*s,.574),.029,.039)
            bay.box(IRON,(t*.189,s*.29,.707),(.054,.01,.083))
            for dz in SIDES:
                bolt(bay,(t*.189,s*.296,.707+dz*.024),(0,s,0),.007,SILVER)
        bay.box(IRON,(0,s*.291,.704),(.348,.006,.026))
        for i in range(-2,3):
            bolt(bay,(.063*i,.295*s,.704),(0,s,0),.006,TRIM)
    for i in range(-4,5):
        bay.box(WOOD,(0,.059*i,.748),(.375,.057,.018),.002)
    # These screens are hinged at the intermediate floor.
    for d in SIDES:
        screen=joint(('screen',d),'Mantlet_'+str(d),(0,d*.218,.755),'chassis')
        for x in (-.149,.149):
            screen.box(SKIN,(x,d*.231,.872),(.029,.022,.234),.002)
            for z in (.786,.963):
                bolt(screen,(x,d*.242,z),(0,d,0),.006)
        for i in range(4):
            if i!=2 or d<0:
                screen.box(WOOD,(0,d*.218,.786+i*.059),(.358,.022,.056),.002)
        if d<0:
            screen.box(WOOD,(.101,-.269,1.006),(.251,.10,.042),.003)
            banner(screen,(.112,-.327,1.024),(0,-1,0),.212,.337)
    for d in SIDES:
        bay.box(WOOD,(0,.263+d*.039,.708),(.32,.05,.036))
    ladder=joint('ladder','Scaling_ladder',(-.12,-.335,.243),'chassis')
    for x in (-.193,-.059):
        ladder.beam(HORSE,(x,-.361,.233),(x,-.330,1.157),.024,.023,.003)
        for z in (.274,.704,1.12):
            y=-.361+(z-.233)*.034
            ladder.box(IRON,(x,y,z),(.028,.03,.032))
            ladder.rod(IRON,(x,y,z),(x,-.237,z),.008,n=8)
            bolt(ladder,(x,y-.015,z),(0,-1,0),.006,SILVER)
    for i in range(10):
        z=.301+i*.092
        y=-.361+(z-.233)*.034
        ladder.rod(WOOD,(-.214,y,z),(-.039,y,z),.010,n=9)
        for x in (-.193,-.059):
            bolt(ladder,(x,y-.012,z),(0,-1,0),.004)


def build():
    armor_material('siege','Belfry • seasoned oak and wrought iron')
    root=SiegePart("Root")
    j={}
    def joint(key,name,pivot,parent):
        p=j[key]=SiegePart(name,pivot,root if parent is None else j[parent])
        return p
    rook_carriage.build(joint)
    for s in SIDES:
        wall=sidewall(joint,s)
        banner(wall,(s*.279,.001,1.029),(s,0,0),.245,.39)
    story(joint)
    bridge(joint)
    parapet(joint)
    rook_ram.build(joint)
    rook_pennon.build(joint)
    root.finish()
    for p in j.values():
        p.finish()
        if p.mesh and p.mesh.validate():
            raise ValueError("Invalid geometry on "+p.obj.name)
    rook_pennon.animate(j)
    from rook_motion import animate
    animate(j)


