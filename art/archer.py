"""Longbow infantry. Author in squares, facing +Y, at 30 frames per second."""
from math import cos, sin, degrees, sqrt
import bpy
from forge import V, TAU
from soldier import infantry
from soldier_motion import rotation, curve, plant_legs, bend_joint, stance, KNEEL, DIE
import longbow


FRAMES={"idle":120,"walk":30,"attack":68,"die":44,"kneel":48}
RELEASE,IMPACT=25,34
PALM=V((0,.031,.002))
ANCHOR=V((.078,.065,.868))
FORWARD=V((0,1,0))
ZERO=(0,0,0)
REST={"shift":(0,0,-.021),"hips":(0,0,-6),"chest":(-4,0,-12),"head":(3,0,18)}


def footwork(t,side,action):
    if action!="attack":
        return stance(t,side,action)
    # Step across the line of aim and keep both feet flat through release.
    rest=stance(0,side,"idle")
    if side<0:
        return curve(t,[(6,*rest),(9,-.084,.125,.027,-5,-6),
                        (13,-.08,.177,0,0,-23),(45,-.08,.177,0,0,-23),
                        (48,-.079,.116,.026,-5,-9),(54,*rest)])
    return curve(t,[(0,*rest),(3,.092,-.095,.018,-3,-32),
                    (6,.104,-.101,0,0,-51),(37,.104,-.101,0,0,-51),
                    (41,.092,-.095,.018,-3,-32),(45,*rest)])


def body(j,action,t,phase):
    # Keep the shared heel strikes and planted knee, with the shoulders free
    # to turn side-on for the shot. Hold the step throughout the follow-through.
    breath=sin(phase)
    if action=="idle":
        glance,nod=curve(t,[(0,0,0),(22,0,0),(38,14,-2),(59,9,0),
                            (81,-12,-4),(96,-8,-2),(117,0,0)])
        pose={"shift":(.009*breath,0,-.021+.004*sin(2*phase)),
              "hips":(0,breath,-6),"chest":(-4+1.6*breath,0,-12+2*breath),
              "head":(3+nod-breath,0,18+glance)}
    elif action=="walk":
        swing=cos(phase+TAU/6)
        sway=sin(phase+TAU/6)
        rebound=cos(2*phase+TAU/3-.55)
        pose={"shift":(-.022*sway,0,-.022-.014*rebound),"hips":(0,-2.7*sway,-5*swing),
              "chest":(-7+rebound,3*sway,-14+10*swing),"head":(6-rebound,-2*sway,14-5*swing)}
    else:
        if action=="attack":
            accents={
                "shift":[(8,-.018,.021,-.042),(17,-.012,.047,-.023),(27,-.013,.049,-.026),
                         (37,.001,.035,-.036),(48,.018,.017,-.038),(58,0,0,-.026)],
                "hips":[(8,0,-3,-16),(19,0,1,-22),(27,0,1,-22),(42,-2,-2,-9),(52,0,3,3)],
                "chest":[(7,-7,0,-18),(20,-2,1,-39),(25,-2,1,-39),(29,1,0,-43),
                         (36,-2,-1,-34),(45,-7,1,-10),(51,-3,-2,9),(59,-7,0,-5)],
                "head":[(8,5,2,35),(20,-2,6,62),(28,-2,6,64),(36,0,3,46),
                        (45,1,-2,16),(53,-5,1,-5),(59,-14,0,24)]}
        else:
            accents=KNEEL if action=="kneel" else DIE
        pose={}
        for k,rest in REST.items():
            keys=[(0,*rest),*accents[k]]
            if action=="attack":
                keys.append((FRAMES[action],*rest))
            pose[k]=curve(t,keys)
    plant_legs(j,pose,t,action,footwork)
    shift=pose.pop("shift")
    return {k:rotation(v) for k,v in pose.items()},{"hips":shift}


def arm(j,angles,offsets,side,shoulder,torso,hand,goal,pole):
    # Solve the elbow between the shoulder and the wrist. The hand's
    # orientation can change without letting go of the nock or the grip.
    a,b=j["fore",side].origin,j["hand",side].origin
    span=goal-hand@PALM-shoulder
    reach=span.normalized()*min(span.length,a.length+b.length-.001)
    elbow=bend_joint(a,b,reach,pole)
    upper=a.rotation_difference(elbow)
    fore=b.rotation_difference(reach-elbow)
    angles["upper",side]=torso.inverted()@upper
    angles["fore",side]=upper.inverted()@fore
    angles["hand",side]=fore.inverted()@hand
    offsets["upper",side]=torso.inverted()@(span-reach)


def trajectory(t):
    # One diagonal in the exported clip. Stage adds the extra travel for
    # longer captures. The tip, not the tail, meets the breastplate.
    u=(t-RELEASE)/(IMPACT-RELEASE)
    target=V((0,sqrt(2),.69))
    rise=V((0,0,.036))
    finish=target-.52*(target-ANCHOR-rise).normalized()
    tangent=finish-ANCHOR+(1-2*u)*rise
    q=FORWARD.rotation_difference(tangent)
    return ANCHOR.lerp(finish,u)+u*(1-u)*rise,q


def shot(t,grip,bow):
    raise_bow,draw=curve(t,[(0,0,0),(7,.38,.02),(15,.86,.65),(20,1,1),(25,1,1),
                            (27,1,-.048),(29,.97,.028),(32,.96,0),(38,.66,0),
                            (46,.09,0),(53,0,0)])
    aim=trajectory(RELEASE)[1]@rotation((0,9,0))
    grip=grip.lerp(ANCHOR-aim@longbow.nock(1.),raise_bow)
    bow=bow.slerp(aim,raise_bow)
    # As the arrow clears the rest the stave dips and rocks in the hand.
    dip,roll=curve(t,[(25,0,0),(28,-5,4),(33,-1,1),(40,-6,0),(53,0,-11),(64,0,0)])
    return grip,bow@rotation((dip,roll,0)),draw,raise_bow


def reload(t,chest,torso,nock,bow):
    # Follow the string back past the ear, then take the next arrow over
    # the right shoulder and settle it across the rest.
    quiver=chest+torso@(longbow.MOUTH+.155*longbow.SLANT-V((0,0,.606)))
    hand=V(curve(t,[(25,*ANCHOR),(29,.122,-.072,.884),(34,.14,-.106,.88),
                     (42,*quiver),(45,*quiver),(50,.229,.016,1.054),
                     (54,.309,.165,.88),(58,.172,.236,.734),(64,*nock)]))
    orientation=rotation(curve(t,[(43,-58,0,100),(50,-67,0,-14),
                                  (54,-31,0,-9),(58,-17,0,20)]))
    settle,=curve(t,[(58,0),(64,1)])
    return hand,orientation.slerp(bow,settle)


def sample(j,action,t,released):
    phase=TAU*t/FRAMES[action]
    angles,offsets=body(j,action,t,phase)
    chest=j["hips"].pivot+offsets["hips"]+angles["hips"]@j["chest"].origin
    torso=angles["hips"]@angles["chest"]
    grip=V((-.192,.249,.628))
    bow=rotation((-15,0,40))@rotation((0,20,0))
    draw=aim=0.
    if action=="attack":
        grip,bow,draw,aim=shot(t,grip,bow)
    elif action=="idle":
        grip+=V((-.008*sin(phase),.009*sin(phase),.009*sin(2*phase)))
        bow=bow@rotation((2*sin(phase),3*sin(phase),0))
    elif action=="walk":
        grip+=V((-.016*sin(phase),.026*cos(phase),.015*sin(2*phase)))
        bow=bow@rotation((-4+3*sin(phase),3*cos(phase),4*sin(phase)))
    elif action=="kneel":
        lower,=curve(t,[(0,0),(10,.1),(22,.45),(33,.94),(45,1)])
        grip=grip.lerp(V((-.195,.245,.355)),lower)
        bow=bow.slerp(rotation((-25,0,22))@rotation((0,48,0)),lower)
    elif action=="die":
        grip=V(curve(t,[(0,*grip),(5,-.214,.201,.673),(10,-.267,.131,.577),
                         (16,-.309,.028,.303),(21,-.35,-.062,.028),
                         (24,-.359,-.083,.056),(29,-.367,-.097,.025)]))
        fall,=curve(t,[(5,0),(21,1)])
        bow=bow.slerp(rotation((0,90,76)),fall)

    nock=grip+bow@longbow.nock(draw)
    fingers=tail=nock
    arrow=bow
    scale=1.
    if action=="attack" and RELEASE<t<64:
        fingers,arrow=reload(t,chest,torso,nock,bow)
        tail=fingers
        if t<=IMPACT+1:
            tail,arrow=trajectory(min(t,IMPACT))
        if IMPACT<t<45:
            scale=.001
    elif action=="die" and t>7:
        tail=V(curve(t,[(7,*released["tail"]),(13,.116,.247,.476),(21,.218,.252,.023),
                        (24,.229,.252,.047),(28,.232,.25,.022)]))
        arrow=bow.slerp(rotation((0,0,53)),curve(t,[(7,0),(21,1)])[0])

    for s in (-1,1):
        if action=="die" and t>7:
            for part in ("upper","fore","hand"):
                name=part,s
                previous=released[name]
                target=rotation(curve(t,DIE[name]))
                weight,=curve(t,[(7,0),(18,1)])
                angles[name]=previous.slerp(target,weight)
            continue
        shoulder=chest+torso@j["upper",s].origin
        hand=bow
        if s==1:
            hand=rotation((0,0,49*aim))@bow
            if action=="attack" and RELEASE<t<64:
                reach,=curve(t,[(25,0),(33,1),(49,1),(56,.5),(64,0)])
                hand=hand.slerp(rotation((35,0,10)),reach)
        pole=V((-1,0,-.74)) if s<0 else V((1,-.32-.95*aim,-1.1+1.27*aim))
        arm(j,angles,offsets,s,shoulder,torso,hand,grip if s<0 else fingers,pole)
    if action=="die" and t==7:
        released.update(angles,tail=tail)
    angles.update(bow=bow,arrow=arrow)
    offsets.update(bow=grip,arrow=tail)
    return angles,offsets,draw,scale


def build(kit):
    bpy.context.scene.frame_end=FRAMES["idle"]
    j=infantry(kit,archer=True)
    clips={}
    for action,end in FRAMES.items():
        clips[action]=[]
        tracks={}
        previous={}
        released={}
        def key(k,q,offset=ZERO,scale=None):
            e=q.to_euler("XYZ",previous[k]) if k in previous else q.to_euler()
            previous[k]=e
            tracks.setdefault(k,[]).append((t,tuple(map(degrees,e)),offset))
            if scale:
                j[k].obj.scale=scale
                j[k].obj.keyframe_insert("scale",frame=t)
        for t in range(end+1):
            angles,offsets,draw,scale=sample(j,action,t,released)
            clips[action].append((angles,offsets))
            for k,q in angles.items():
                key(k,q,offsets.get(k,ZERO),(scale,)*3 if k=="arrow" else None)
            longbow.bend(j,key,draw)
            if action=="die":
                longbow.fall(j,key,t,angles,offsets)
            else:
                key("quiver",rotation(ZERO))
        for k,frames in tracks.items():
            j[k].clip(action,frames)
            j[k].obj.scale=(1,1,1)
    if hasattr(kit,"bind_pawn"):
        kit.bind_pawn(j,clips)
