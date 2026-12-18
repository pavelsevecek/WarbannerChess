"""Skinning, footwear and animated linen shared by light foot soldiers."""
from math import cos, sin, pi
from forge import V, TAU, SKIN, PLUME, HIDE, WOOD, TRIM, VOID, bind_layers
from soldier import SoldierPart, edge, shell, stud, tube
from eastern_head import dress as dress_face


def skin(parent,flex=False):
    name="Skin_"+parent.obj.name
    parent.skin=SoldierPart(name) if flex else SoldierPart(name,parent.pivot,parent)
    return parent.skin


def dress(j,prefix="Roman"):
    dress_face(j)
    dress_skin(j,prefix)


def dress_skin(j,prefix):
    for part in j.values():
        if not hasattr(part,"skin"):
            continue
        p=part.skin
        p.obj.name=p.mesh.name=prefix+p.obj.name
        # Sample a clear strip above the brow, away from the painted features.
        p.uvs=[(.03+.44*(4*u-1),.886+.106*(4*v-3)) for u,v in p.uvs]
        p.finish()
        p.mesh.materials[0]=j["head"].mesh.materials[0]


def arm(upper,fore,hand,s,sleeveless=False):
    a,b,c=upper.pivot,fore.pivot,hand.pivot
    # Round the inside and outside of the elbow with a single surface.
    along=(b-a).normalized()
    d=(c-b).normalized()
    x=d.cross(V((0,0,1))).normalized()
    def section(center,tangent,w,h):
        v=tangent.cross(x).normalized()
        u=v.cross(tangent)
        return [center+u*w*cos(k*TAU/24)+v*h*sin(k*TAU/24) for k in range(24)]
    def cuff(t,w,h):
        return section(b.lerp(c,t),d,w,h)
    rows=[section(b-along*off,along,w,h) for off,w,h in [
        (.123,.033,.038),(.084,.039,.043),(.062,.038,.042),(.046,.033,.037)]]
    if sleeveless:
        rows[:1]=[section(b-along*off,along,w,h) for off,w,h in [
            (.19,.021,.025),(.175,.04,.043),(.156,.044,.049),(.119,.04,.042)]]
    for k in range(1,9):
        t=k/8
        center=b+.046*(d*t*t-along*(1-t)**2)
        rows.append(section(center,along.lerp(d,t).normalized(),.032,.032))
    rows.extend([cuff(*p) for p in [(.44,.035,.032),(.7,.027,.023),
                                    (.94,.023,.019),(1.08,.02,.018)]])
    skin(upper,True).rings(rows,SKIN)
    # A narrow leather wrist wrap replaces the full-length vambrace.
    fore.rings([cuff(*p) for p in [(.68,.029,.026),(.74,.03,.026),
                (.92,.026,.022),(1.04,.026,.023)]],HIDE)
    for t,w,h in [(.69,.029,.026),(.96,.026,.022)]:
        edge(fore,cuff(t,w,h),.002,WOOD)
    for i in [0,6,12,18]:
        stud(fore,cuff(.83,.028,.024)[i],.003,TRIM)
    grip(hand,s)


def grip(hand,s,y=.181):
    # Fingers curl around the hilt, shield grip or staff.
    palm=skin(hand)
    center=V((s*.162,y,.584))
    palm.ball(SKIN,center+V((s*.008,-.012,0)),(.021,.026,.029))
    for i in range(4):
        dz=.021-i*.014
        dy=dz*(.33 if s==1 else 0.)
        path=[center+V((s*.018*cos(u),dy+.017*sin(u),dz)) for u in
              [-.58,-.17,.32,.87,1.26,1.68,2.1,2.55]]
        tube(palm,SKIN,path,.0079,9)
        palm.ball(SKIN,path[-1],(.0078,.0078,.0078),n=8,m=6)
    palm.ball(SKIN,center+V((-s*.014,-.006,.009)),(.011,.019,.021),(14,0,0))
    palm.ball(SKIN,center+V((-s*.018,.008,.016)),(.009,.015,.01),(-14,0,0))


def leg(thigh,shin,boot,s):
    a,b,c=thigh.pivot,shin.pivot,boot.pivot
    def bend(u,v,k):
        q=c if v.z<b.z else a
        pt=b.lerp(q,(v.z-b.z)/(q.z-b.z))
        return v+V((pt.x,pt.y,0))
    shell(thigh,PLUME,[(.394,.054,.057),(.436,.058,.065),(.515,.049,.055)],bend)
    def calf(u,v,k):
        # Fuller at the back, with a tapered Achilles tendon and a flat shin.
        bulge=sin(pi*max(0,min(1,(v.z-.09)/.19)))
        v.y-=.009*bulge
        v.x+=s*.004*bulge
        v.y+=.005*max(0,cos(u))**4*max(0,1-abs(v.z-.29)/.036)
        return bend(u,v,k)
    shell(skin(thigh,True),SKIN,[(.044,.023,.026),(.073,.024,.025),(.102,.023,.026),
            (.137,.027,.031),(.19,.038,.043),(.216,.04,.045),(.235,.039,.044),
            (.257,.034,.036),(.277,.034,.038),(.29,.037,.04),(.303,.038,.041),
            (.322,.04,.044),(.36,.046,.05),(.411,.053,.057)],calf,32)
    # Thongs cross over the ankle, secured above the heel.
    for z,w,h in [(.061,.027,.029),(.115,.026,.03)]:
        ring=shell(shin,HIDE,[(z,w,h),(z+.013,w+.001,h+.001)],calf,cap=False)
        edge(shin,ring[1],.0013,WOOD)
        stud(shin,calf(0,V((s*w,0,z+.007)),0),.004,TRIM)
    for side in (-1,1):
        path=[]
        for k in range(25):
            t=k/24
            u=side*(t-.5)*TAU
            path.append(calf(u,V((.026*sin(u),.029*cos(u),.068+.052*t)),0))
        tube(shin,WOOD,path,.0046,7)
    sandal(boot,s)


def sandal(boot,s):
    x,y=boot.pivot.xy
    shell(boot,VOID,[(0,.034,.079,x,y+.037),(.01,.036,.081,x,y+.037)])
    shell(boot,HIDE,[(.009,.036,.081,x,y+.037),(.016,.035,.08,x,y+.037)])
    foot=skin(boot)
    shell(foot,SKIN,[(.014,.032,.074,x,y+.036),(.029,.031,.071,x,y+.033),
            (.046,.027,.045,x,y+.013),(.067,.024,.028,x,y)])
    for i in range(5):
        r=.0078-.0006*i
        foot.ball(SKIN,(x+s*(.0125*i-.025),y+.101-.002*i,.023),(r,.012,r))
    for d,w,h in [(-.012,.029,.065),(.019,.031,.061),(.049,.033,.047),(.079,.03,.037)]:
        tube(boot,HIDE,[(x+w*sin(k*pi/16),y+d,.016+(h-.016)*cos(k*pi/16))
                       for k in range(-8,9)],.006,8)
    tube(boot,WOOD,[(x,y-.013,.067),(x,y+.022,.063),(x,y+.05,.05),(x,y+.082,.039)],.005,8)
    stud(boot,(x,y+.021,.067),.004,TRIM)


def bind(j,clips,tunic):
    # Reuse the solved leg and arm poses, blending across each unarmoured joint.
    # The two sides of the tunic follow their respective thighs through a lunge.
    pivots={"Waist":j["hips"].pivot}
    parts={"hips":j["hips"],"hem":SoldierPart("LinenTunic")}
    tunic(parts["hem"])
    parts["hem"].finish()
    def ease(t):
        t=max(0.,min(1.,t))
        return t*t*(3-2*t)
    def cloth(v):
        follow=.86*ease((.52-v.z)/.15)
        right=ease(.5+v.x/.14)
        return [("Waist",1-follow),("ThighL",follow*(1-right)),("ThighR",follow*right)]
    def blend(a,b,axis,width):
        def weights(v):
            w=ease(.5+(v-pivots[b]).dot(axis)/width)
            return [(a,1-w),(b,w)]
        return weights
    layers={"hem":cloth}
    for s,side in [(-1,"L"),(1,"R")]:
        for key in ("thigh","shin","upper","fore"):
            pivots[key.title()+side]=j[key,s].pivot
        parts["arm",s]=j["upper",s].skin
        axis=(j["fore",s].origin.normalized()+j["hand",s].origin.normalized()).normalized()
        layers["arm",s]=blend("Upper"+side,"Fore"+side,axis,.084)
        if hasattr(j["thigh",s],"skin"):
            parts["leg",s]=j["thigh",s].skin
            layers["leg",s]=blend("Thigh"+side,"Shin"+side,V((0,0,-1)),.074)

    def pose(parts,action,t,angles,offsets):
        waist=pivots["Waist"]+offsets["hips"]
        hips=angles["hips"]
        chest=waist+hips@j["chest"].origin
        torso=hips@angles["chest"]
        bones={"Waist":(waist,hips)}
        for s,side in [(-1,"L"),(1,"R")]:
            for start,q,keys in [(waist,hips,("thigh","shin")),(chest,torso,("upper","fore"))]:
                for key in keys:
                    start=start+q@j[key,s].origin
                    q=q@angles[key,s]
                    bones[key.title()+side]=(start,q)
        return bones
    bind_layers("Infantry",parts,clips,pivots,layers,pose)
