"""Bake the warrior bishop in square units, +Y forward, at 30 frames per second."""
from math import cos, degrees, pi, sin, sqrt
from mathutils import Matrix, Vector as V
from soldier_motion import KNEEL, rotation, curve, plant_legs
from king_face import blink


FRAMES={"idle":120, "walk":30, "attack":42, "die":44, "kneel":48}
IMPACT=18
REST=V((.01,.226,.664))
READY=V((.42,.01,.907))
HOLD=V((0,.041,.002))
EYELIDS={
    "idle":[(14,0),(16,-31),(20,0),(65,0),(67,-31),(71,0)],
    "attack":[(10,0),(17,-5),(22,-6),(28,0)],
    "die":[(0,0),(3,-32),(10,-17),(16,-32)],
    "kneel":[(0,0),(14,-4),(27,-7),(36,-32),(48,-32)],
}


def guard(t):
    phase=2*pi*t/FRAMES["idle"]
    breath=sin(phase)
    sway=sin(phase-.56)
    glance,nod=curve(t,[(0,0,0),(13,0,0),(26,15,-3),(42,12,-5),
                        (55,2,1),(72,-10,0),(86,-11,-1),(103,1,2),(120,0,0)])
    return {
        "shift":(.014*sway,-.007*sway,-.012+.003*breath),
        "hips":(0,.73*sway,-3-sway),
        "chest":(-1.5+1.4*breath,-1.4*sway,-4+1.8*sway),
        "head":(nod-1-.94*breath,.84*sway,7+glance-sway),
    }


def walk(t):
    phase=2*pi*(t+5)/30
    swing=cos(phase)
    sway=sin(phase)
    step=cos(2*phase-.61)
    return {
        "shift":(-.021*sway,0,-.019-.013*step),
        "hips":(0,-2.3*sway,-5*swing),
        "chest":(-4+1.25*step,3*sway,10*swing-3),
        "head":(3-step,-1.4*sway,3-4*swing),
    }


# Coil the shoulders, plant the leading foot, then drive the staff forward.
ATTACK={
    "shift":[(6,.035,-.042,-.046),(12,.044,-.024,-.031),
             (16,.001,.086,-.056),(20,-.037,.137,-.078),
             (24,-.039,.117,-.074),(31,.01,.016,-.036)],
    "hips":[(9,2,-4,-11),(16,-3,1,-3),(20,-6,2,5),(24,-4,1,8),(33,1,-1,-5)],
    "chest":[(5,-6,1,-18),(12,6,5,-26),(16,-9,0,2),(20,-15,-6,16),
             (23,-12,-6,17),(31,0,1,1)],
    "head":[(9,-4,-2,29),(15,7,0,11),(19,14,5,-9),(23,9,5,-22),(32,5,0,9)],
}


# The right knee folds first as the body rolls onto the back.
DIE={
    "shift":[(4,.01,-.048,-.027),(11,.025,-.081,-.11),(16,.046,-.119,-.227),
             (22,.055,-.165,-.406),(25,.057,-.167,-.399),(30,.055,-.171,-.416)],
    "hips":[(5,5,-2,-5),(12,20,6,-9),(19,48,3,-8),(25,73,-2,-4),(31,90,0,0)],
    "chest":[(5,25,-6,11),(12,-14,4,9),(18,-10,10,1),
             (25,14,1,-3),(30,1,2,-1),(35,-2,0,0)],
    "head":[(4,14,6,-5),(11,-19,0,-12),(22,-24,-8,-16),
            (27,3,-1,-12),(31,-17,0,-26),(38,-9,0,-22)],
    ("upper",1):[(13,16,-50,4),(24,2,-59,3),(32,-7,-61,0)],
    ("fore",1):[(16,-27,0,-14),(24,-56,0,-7),(33,-66,1,0)],
    ("hand",1):[(16,-49,27,-10),(27,-61,17,-3),(34,-72,6,0)],
    ("upper",-1):[(16,10,32,4),(23,3,45,6),(30,-6,52,2)],
    ("fore",-1):[(16,8,0,-15),(24,-37,0,-8),(34,-75,0,-6)],
    ("hand",-1):[(18,-7,3,0),(26,14,-22,13),(35,26,-20,3)],
}


# Staff center and direction, in board space relative to the feet.
# The front hand leads the head through a diagonal arc. The rear hand
# pulls the ferrule wide of the left hip and brakes the follow-through.
SWEEP=[
    (0,*REST,*READY),
    (6,.052,.199,.698,.57,-.18,.81),
    (11,.07,.184,.826,.72,-.27,.64),
    (13,.022,.252,.84,.74,.03,.67),
    (15,-.065,.304,.792,.65,.61,.45),
    (17,-.155,.345,.742,.46,.875,.13),
    (18,-.197,.348,.695,.28,.96,-.049),
    (21,-.245,.33,.595,.21,.93,-.30),
    (24,-.236,.322,.59,.24,.93,-.284),
    (27,-.161,.305,.665,.45,.89,-.09),
    (31,-.082,.271,.697,.744,.49,.46),
    (37,.017,.233,.66,.54,.01,.842),
    (42,*REST,*READY)]


def staff(t,action):
    if action=='attack':
        values=curve(t,SWEEP)
    elif action=='kneel':
        # Plant the iron shoe, then pivot about it as the bishop bows.
        axis=V(curve(t,[(0,*READY),(12,.18,-.108,.978),
                        (33,.413,-.012,.911),(43,.39,-.02,.92)])).normalized()
        shoe=V(curve(t,[(0,*(REST-.645*READY.normalized())),(12,-.12,.332,.008)]))
        return shoe+.645*axis,V((0,0,1)).rotation_difference(axis)
    elif action=='die':
        # Fingers release on the recoil. The steel shoe taps down first,
        # followed by the heavier head and a small, damped rebound.
        values=curve(t,[(0,*REST,*READY),
                   (5,.014,.145,.695,.58,-.14,.8),
                   (8,.033,.167,.701,.698,-.11,.71),
                   (12,.053,.334,.577,.84,-.095,.53),
                   (17,.068,.407,.231,.96,-.074,.268),
                   (20,.072,.42,.060,.99,-.07,.054),
                   (23,.074,.426,.093,.99,-.062,.076),
                   (26,.075,.435,.060,.99,-.05,.054),
                   (28,.075,.437,.068,.99,-.05,.06),
                   (30,.075,.438,.060,.99,-.05,.054)])
    else:
        walk=action=='walk'
        w=2*pi*t/FRAMES[action]
        sway=sin(w)
        bob=cos(2*w+1.13)
        if walk:
            values=(.01-.022*sin(w+.6),.251+.01*sway,.702-.013*bob,
                    .536+.044*sin(w-.37),.008+.061*cos(w+.71),.852)
        else:
            values=(REST.x+.009*sway,REST.y+.005*sin(2*w),REST.z+.005*sin(w),
                    READY.x+.014*sin(w),READY.y+.012*sin(2*w),READY.z)
    axis=V(values[3:]).normalized()
    return V(values[:3]),V((0,0,1)).rotation_difference(axis)


def grip(j,s,shoulder,torso,center,shaft,angles,offsets,action,t):
    axis=shaft@V((0,0,1))
    attack=t if action=="attack" else 0
    slide=0
    if action=="kneel":
        # The palms slip down the leather grip as the right knee touches down.
        slide,=curve(t,[(15,0),(33,.102 if s>0 else .047)])
    goal=center+axis*(s*.113-slide)
    # Each gauntlet can roll around the haft. Keep the thumb along the
    # wood and let the wrist lead back towards its own elbow.
    a,b=(j[key,s].origin for key in ("fore","hand"))
    pole=V((.92*s,-.62,-1))
    if s<0 and attack:
        turn,=curve(attack,[(10,0),(14,1),(27,1),(35,0)])
        pole=pole.lerp(V((-.25,-1.12,-1.23)),turn)
    d=goal-shoulder
    direction=d.normalized()
    outward=(pole-direction*pole.dot(direction)).normalized()
    along=(d.length_squared+a.length_squared-(b.length+HOLD.y)**2)/(2*d.length)
    hint=d-direction*along-outward*sqrt(max(0,a.length_squared-along**2))
    x=hint.cross(axis).normalized()
    palm=Matrix((x,axis.cross(x),axis)).transposed().to_quaternion()
    if s<0 and attack:
        # Begin rotating the rear wrist before the shaft passes the elbow.
        roll,weight=curve(attack,[(10,0,0),(12,32,1),(16,128,1),(18,157,0),
                                  (26,133,0),(27,123,1),(31,30,1),(34,0,0)])
        palm=palm.slerp(shaft@rotation((0,0,roll)),weight)
    span=goal-palm@HOLD-shoulder
    direction=span.normalized()
    reach=min(span.length,a.length+b.length-.001)
    offsets["upper",s]=torso.inverted()@(span-direction*reach)
    outward=(pole-direction*pole.dot(direction)).normalized()
    along=(reach**2+a.length_squared-b.length_squared)/(2*reach)
    elbow=direction*along+outward*sqrt(max(0,a.length_squared-along**2))
    upper=a.rotation_difference(elbow)
    fore=b.rotation_difference(direction*reach-elbow)
    angles["upper",s]=torso.inverted()@upper
    angles["fore",s]=upper.inverted()@fore
    angles["hand",s]=fore.inverted()@palm


def frame(j,action,t,released):
    if action=="idle":
        pose=guard(t)
    elif action=="walk":
        pose=walk(t)
    else:
        pose=guard(0)
        accents={"attack":ATTACK,"die":DIE,"kneel":KNEEL}[action]
        for key,initial in pose.items():
            keys=[(0,*initial),*accents[key]]
            if action=="attack":
                keys.append((FRAMES[action],*initial))
            pose[key]=curve(t,keys)
    plant_legs(j,pose,t,action)
    offsets={"hips":pose.pop("shift")}
    angles={key:rotation(values) for key,values in pose.items()}
    chest=j["hips"].pivot+offsets["hips"]+angles["hips"]@j["chest"].origin
    torso=angles["hips"]@angles["chest"]
    center,shaft=staff(t,action)
    angles["staff"]=shaft
    offsets["staff"]=center-j["staff"].pivot
    eyelid,=curve(t,EYELIDS[action]) if action in EYELIDS else (0.,)
    for s in (-1,1):
        angles["lid",s]=rotation(blink(s,eyelid))
        if action!="die" or t<=7:
            shoulder=chest+torso@j["upper",s].origin
            grip(j,s,shoulder,torso,center,shaft,angles,offsets,action,t)
            if action=="die" and t==7:
                released.update(angles)
        else:
            for joint in ("upper","fore","hand"):
                key=(joint,s)
                keys=DIE[key]
                if t<=keys[0][0]:
                    u=(t-7)/(keys[0][0]-7)
                    angles[key]=released[key].slerp(rotation(keys[0][1:]),u*u*(3-2*u))
                else:
                    angles[key]=rotation(curve(t,keys))
    return angles,offsets


def animate(j,drop_roll=0):
    for action,end in FRAMES.items():
        tracks={}
        previous={}
        released={}
        for t in range(end+1):
            angles,offsets=frame(j,action,t,released)
            if action=="die" and drop_roll:
                # Roll a broad standard flat once both hands release the pole.
                turn,=curve(t,[(8,0),(18,drop_roll)])
                angles["staff"]=angles["staff"]@rotation((0,0,turn))
            for key,q in angles.items():
                e=q.to_euler("XYZ",previous[key]) if key in previous else q.to_euler()
                previous[key]=e
                sample=(t,tuple(map(degrees,e)),offsets.get(key,(0,0,0)))
                tracks.setdefault(key,[]).append(sample)
        for key,samples in tracks.items():
            j[key].clip(action,samples)
