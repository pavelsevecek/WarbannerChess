"""Bake the warrior bishop in square units, +Y forward, at 30 frames per second."""
from math import cos, degrees, pi, sin, sqrt
from mathutils import Vector as V
from soldier_motion import rotation, curve, plant_legs


FRAMES={"idle":120, "walk":30, "attack":42, "die":44}
IMPACT=18
ZERO=(0,0,0)
STAFF_LENGTH=.566  # ferrule to glove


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
        ("upper",1):(-7-1.3*breath,-6,-5),
        ("fore",1):(-7+1.9*sway,6,14),
        ("hand",1):(-6+2*sin(phase-.72),8+sway,0),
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
        ("upper",1):(-5+17*swing,-9,-4),
        ("fore",1):(-7-5*swing,6,12),
        ("hand",1):(-8-7*cos(phase-.42),10+2*sway,1),
    }


# Brace with the staff and step forwards. The head of the mace lags the
# elbow on the upswing, then the arm straightens into the descending blow.
ATTACK={
    "shift":[(6,.035,-.042,-.046),(12,.044,-.024,-.031),
             (16,.013,.068,-.056),(20,-.037,.137,-.078),
             (24,-.039,.117,-.074),(31,.01,-.005,-.036)],
    "hips":[(9,2,-4,-11),(16,-3,1,-3),(20,-6,2,5),(24,-4,1,8),(33,1,-1,-5)],
    "chest":[(5,-6,1,-18),(12,6,5,-26),(16,-9,0,-6),(20,-15,-6,10),
             (23,-12,-6,17),(31,0,1,-9)],
    "head":[(9,-4,-2,29),(15,7,0,11),(19,14,5,-9),(23,9,5,-22),(32,5,0,9)],
    ("upper",1):[(5,-17,-22,-6),(11,36,-44,6),(15,80,-25,10),
                 (19,72,-9,1),(23,35,-8,10),(31,-3,-13,1)],
    ("fore",1):[(5,8,8,1),(12,37,7,7),(15,-9,0,4),(19,-51,2,-6),
                (23,-42,0,4),(32,-8,2,1)],
    ("hand",1):[(7,11,20,-4),(13,20,36,2),(16,10,35,1),(19,-68,2,0),
                (23,-74,-11,0),(28,-41,8,-5),(36,3,9,0)],
}


# The right knee folds first. Drop the crozier, lose the mace as the body
# rolls onto its back, then let the head and arms settle after the torso.
DIE={
    "shift":[(4,.01,-.048,-.027),(11,.025,-.081,-.11),(16,.046,-.119,-.227),
             (22,.055,-.165,-.406),(25,.057,-.167,-.399),(30,.055,-.171,-.416)],
    "hips":[(5,5,-2,-5),(12,20,6,-9),(19,48,3,-8),(25,73,-2,-4),(31,90,0,0)],
    "chest":[(5,25,-6,11),(12,-14,4,9),(18,-10,10,1),
             (25,14,1,-3),(30,1,2,-1),(35,-2,0,0)],
    "head":[(4,14,6,-5),(11,-19,0,-12),(22,-24,-8,-16),
            (27,3,-1,-12),(31,-17,0,-26),(38,-9,0,-22)],
    ("upper",1):[(5,27,-21,12),(13,16,-50,4),(24,2,-59,3),(32,-7,-61,0)],
    ("fore",1):[(6,13,17,2),(16,-27,0,-14),(24,-56,0,-7),(33,-66,1,0)],
    ("hand",1):[(8,-21,32,0),(16,-49,27,-10),(27,-61,17,-3),(34,-72,6,0)],
    ("upper",-1):[(16,10,32,4),(23,3,45,6),(30,-6,52,2)],
    ("fore",-1):[(16,8,0,-15),(24,-37,0,-8),(34,-75,0,-6)],
    ("hand",-1):[(18,-7,3,0),(26,14,-22,13),(35,26,-20,3)],
}


def staff(t,action):
    """Position the crozier by the end that touches the ground."""
    foot=V((-.234,.198,.006))
    tilt=(2,-1,-5)
    if action=="idle":
        phase=2*pi*t/120
        tilt=(2+.7*sin(phase),-1+sin(phase),-5+.8*sin(phase*2))
    elif action=="walk":
        # Plant in phase with the right foot, pivot over the ferrule, then
        # swing the bottom of the staff ahead for the next ground contact.
        f=(t+20)%30
        if f<=12:
            y,lift=.338-.8*f/30,0
        else:
            y,lift=curve(f,[(12,.018,0),(14,-.004,.02),(19,.078,.075),
                        (23,.26,.085),(27,.355,.05),(29,.36,.015),(30,.338,0)])
        foot=V((-.240,y,.006+lift))
        tilt=((y-.17)*64.,-2.5+sin(2*pi*f/30),-7)
    elif action=="attack":
        x,y,z,tx,ty,tz=curve(t,[(0,*foot,*tilt),(7,-.22,.215,.057,0,4,13),
                    (13,-.227,.257,.105,-2,7,26),(18,-.271,.184,.045,-5,-1,2),
                    (22,-.267,.093,.036,-6,-3,-13),(28,-.251,.094,.05,-7,-2,-9),
                    (36,*foot,*tilt)])
        foot,tilt=V((x,y,z)),(tx,ty,tz)
    elif action=="die":
        # The foot skids as the crozier tips over, taking its first bounce
        # at the rim of the crook before the brass ferrule falls flat.
        x,y,z,tx,ty,tz=curve(t,[(0,*foot,*tilt),(5,-.223,.149,.008,7,-4,-4),
                   (10,-.233,.112,.006,10,-7,-6),(15,-.277,.128,.006,18,-11,-6),
                   (20,-.308,.231,.006,46,-8,-5),(24,-.325,.373,.014,89,0,-4),
                   (27,-.339,.386,.023,83,0,-4),(31,-.354,.393,.014,89,0,-4),
                   (34,-.354,.393,.014,87,0,-4),(37,-.354,.393,.014,89,0,-4)])
        foot,tilt=V((x,y,z)),(tx,ty,tz)
    q=rotation(tilt)
    return foot+q@V((0,0,STAFF_LENGTH)),q


def local_aim(j,goal,axis,shoulder,torso):
    """Two-link IK keeps the left palm wrapped around the staff grip."""
    a,b=(j[key,-1].origin for key in ("fore","hand"))
    wrist=goal-axis@j["crozier"].origin
    reach=wrist-shoulder
    unit=reach.normalized()
    pole=V((-.6,-.35,-1))
    elbow=(pole-unit*pole.dot(unit)).normalized()
    along=(reach.length_squared+a.length_squared-b.length_squared)/(2*reach.length)
    upper=unit*along+elbow*sqrt(max(0,a.length_squared-along*along))
    q=a.rotation_difference(upper)
    r=b.rotation_difference(reach-upper)
    return {("upper",-1):torso.inverted()@q,("fore",-1):q.inverted()@r,
            ("hand",-1):r.inverted()@axis}


def arm_end(j,angles,chest,torso,s):
    parent=torso
    point=chest.copy()
    for key in ("upper","fore","hand"):
        point+=parent@j[key,s].origin
        parent=parent@angles[key,s]
    return point,parent


def frame(j,action,t,released):
    if action=="idle":
        pose=guard(t)
    elif action=="walk":
        pose=walk(t)
    else:
        rest=guard(0)
        pose={}
        for key,keys in (ATTACK if action=="attack" else DIE).items():
            if key not in rest:
                continue
            accents=[(0,*rest[key]),*keys]
            if action=="attack":
                accents.append((FRAMES[action],*rest[key]))
            pose[key]=curve(t,accents)
    plant_legs(j,pose,t,action)
    offsets={"hips":pose.pop("shift")}
    angles={key:rotation(values) for key,values in pose.items()}
    chest=j["hips"].pivot+offsets["hips"]+angles["hips"]@j["chest"].origin
    torso=angles["hips"]@angles["chest"]
    goal,axis=staff(t,action)
    shoulder=chest+torso@j["upper",-1].origin
    if action!="die" or t<=10:
        angles.update(local_aim(j,goal,axis,shoulder,torso))
        if action=="die" and t==10:
            for key in ("upper","fore","hand"):
                released[key]=tuple(map(degrees,angles[key,-1].to_euler()))
    else:
        for key in ("upper","fore","hand"):
            angles[key,-1]=rotation(curve(t,[(10,*released[key]),*DIE[key,-1]]))
    point,hand=arm_end(j,angles,chest,torso,-1)
    angles["crozier"]=hand.inverted()@axis
    offsets["crozier"]=hand.inverted()@(goal-point)-j["crozier"].origin
    angles["mace"]=rotation(ZERO)
    offsets["mace"]=V()
    if action=="die":
        point,hand=arm_end(j,angles,chest,torso,1)
        if t==13:
            released["mace"]=(point+hand@j["mace"].origin,hand)
        if t>13:
            initial,orientation=released["mace"]
            # Fall under gravity, then rock once on the flanges.
            u=min(1.,(t-13)/14)
            target=V((.40,.087,.031))
            goal=initial.lerp(target,u)
            goal.z=initial.z+(target.z-initial.z)*u*u
            axis=orientation.slerp(rotation((-67,0,-9)),u)
            if t>27:
                z,pitch=curve(t,[(27,.031,-67),(30,.054,-69),(33,.03,-66),(36,.03,-66)])
                goal.z=z
                axis=rotation((pitch,0,-9))
            angles["mace"]=hand.inverted()@axis
            offsets["mace"]=hand.inverted()@(goal-point)-j["mace"].origin
    return angles,offsets


def animate(j):
    for action,end in FRAMES.items():
        tracks={}
        previous={}
        released={}
        for t in range(end+1):
            angles,offsets=frame(j,action,t,released)
            for key,q in angles.items():
                e=q.to_euler("XYZ",previous[key]) if key in previous else q.to_euler()
                previous[key]=e
                sample=(t,tuple(map(degrees,e)),offsets.get(key,ZERO))
                tracks.setdefault(key,[]).append(sample)
        for key,samples in tracks.items():
            j[key].clip(action,samples)
