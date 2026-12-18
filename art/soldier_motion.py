"""In-place, +Y-forward animation for the foot soldier. Units are squares and frames at 30 fps."""
from math import cos, degrees, pi, radians, sin, sqrt
from mathutils import Euler, Vector


def rotation(angles):
    return Euler(tuple(map(radians, angles))).to_quaternion()


def curve(t, keys):
    """Smooth a list of timed pose accents, keeping the contact frames exact."""
    for i, (start, *a) in enumerate(keys[:-1]):
        end, *b = keys[i+1]
        if t <= end:
            u = max(0, (t-start)/(end-start))
            w = u*u*(3-2*u)
            return tuple(x+(y-x)*w for x,y in zip(a,b))
    return keys[-1][1:]


def walk_foot(t, side):
    # Heel strike through toe-off. Subtract the game's root travel while in
    # stance to pin the point of contact, including the double support phase.
    f = (t+(5 if side < 0 else 20)) % 30
    if f <= 18:
        y = .20-.80*f/30
        lift = 0.
        pitch, = curve(f, [(0,13),(3,0),(10,0),(13,-8),(15,-20),(18,-46)])
    else:
        y, lift, pitch = curve(f, [
            (18,-.28,0,-46), (20,-.26,.024,-53), (23,-.096,.048,-30),
            (26,.12,.036,0), (28,.19,.02,14), (29,.208,.009,16), (30,.20,0,13)])
    return side*(.047+.012*sin(pi*max(0,f-18)/12)), y, lift, pitch, -side*5


def stance(t, side, action):
    """Ankle goal, clearance, pitch and turnout for the non-cyclic footwork."""
    if action == "kneel":
        if side < 0:
            return curve(t, [
                (16,-.078,.07,0,0,10), (20,-.091,.132,.025,4,8),
                (24,-.092,.19,0,0,6)])
        # Step back onto the ball of the foot. Keep the toe planted as
        # the knee comes down and the heel lifts clear of the ground.
        return curve(t, [
            (4,.078,-.07,0,0,-14), (10,.094,-.187,.027,-25,-9),
            (17,.104,-.325,0,-42,-4), (32,.104,-.325,0,-68,-4)])
    if action == "attack":
        if side < 0:
            return curve(t, [
                (0,-.078,.07,0,0,10), (7,-.078,.07,0,0,10),
                (10,-.092,.119,.039,-10,8), (14,-.115,.237,.015,9,6),
                (16,-.115,.237,0,0,6), (25,-.115,.237,0,0,6),
                (29,-.098,.175,.032,-11,8), (33,-.078,.07,0,0,10)])
        pitch, = curve(t, [(0,0),(11,0),(18,-25),(21,-20),(28,0)])
        return .078, -.07, 0, pitch, -14
    if action == "die":
        # As the hips drop, one foot slips and the other drags then rolls onto its heel.
        if side < 0:
            return curve(t, [
                (0,-.078,.07,0,0,10), (10,-.078,.07,0,0,10),
                (16,-.108,.118,0,14,12), (24,-.142,.242,.007,46,21),
                (29,-.154,.267,0,59,24), (34,-.158,.267,0,54,29)])
        return curve(t, [
            (0,.078,-.07,0,0,-14), (12,.078,-.07,0,0,-14),
            (17,.123,-.01,0,15,-24), (25,.202,.104,0,32,-31),
            (34,.222,.138,0,27,-36)])
    return .078*side, -.07*side, 0, 0, -14 if side>0 else 10


def bend_joint(a, b, span, pole):
    """Locate a knee or elbow between its root and the planted extremity."""
    axis = span.normalized()
    forward = (pole-axis*axis.dot(pole)).normalized()
    along = (a.length_squared-b.length_squared+span.length_squared)/(2*span.length)
    return axis*along + forward*sqrt(max(0,a.length_squared-along**2))


def plant_legs(j, pose, t, action, footwork=stance):
    """Solve the two leg chains in world space, then bake their local joint angles."""
    pivot = j["hips"].pivot
    offset = Vector(pose.pop("shift"))
    if action=="kneel" and hasattr(j["thigh",1],"skin"):
        # Bare knees need to travel farther than armored poleyns.
        offset.z -= curve(t,[(22,0),(32,.027)])[0]
    pelvis = rotation(pose["hips"])
    chains = []
    for side in (-1,1):
        x, y, lift, pitch, yaw = (walk_foot(t,side) if action=="walk" else footwork(t,side,action))
        boot = rotation((pitch,0,yaw))
        sole = Vector((0, -.04 if pitch>=0 else .114, -.047))
        target = Vector((x,y,.047+lift)) + rotation((0,0,yaw)) @ sole - boot @ sole
        hip = pivot + pelvis @ j["thigh",side].origin
        a = j["shin",side].origin
        b = j["foot",side].origin
        # Lower the pelvis if either ankle is just outside reach. Keep a slight
        # bend at full extension so the knees never flip across a straight leg.
        reach = a.length+b.length-.0015
        horizontal = (hip+offset-target).xy.length_squared
        offset.z = min(offset.z, target.z+sqrt(max(0,reach**2-horizontal))-hip.z)
        chains.append((side,hip,a,b,target,boot))

    pose["shift"] = offset
    for side,hip,a,b,target,boot in chains:
        span = target-hip-offset
        pole = Vector((side*(.35 if action=="die" else .13),1,.87))
        if action=="kneel" and side>0:
            # Follow the back knee down so the bend stays forward even
            # when the ankle passes above it.
            pole.z, = curve(t, [(4,.87),(26,-.6)])
        knee = bend_joint(a,b,span,pole)
        thigh = a.rotation_difference(knee)
        shin = b.rotation_difference(span-knee)
        for key, q in [("thigh",pelvis.inverted()@thigh), ("shin",thigh.inverted()@shin),
                       ("foot",shin.inverted()@boot)]:
            pose[key,side] = tuple(map(degrees,q.to_euler()))


def guard(t):
    # A steady breathing cycle, a slow shift onto the rear leg, then a glance
    # past the shield. Head, hands and cloth settle at slightly different times.
    phase = 2*pi*t/90
    breath = sin(phase)
    sway = sin(phase-.5)
    glance, nod = curve(t, [(0,0,0),(15,0,0),(23,11,-3),(37,9,-1),
                            (46,-4,2),(59,-8,0),(73,0,0),(90,0,0)])
    return {
        "shift": (.015*sway, -.012*sway, -.021+.003*breath),
        "hips": (0, .75*sway, -3-sway),
        "chest": (-5+1.7*breath, -1.5*sway, -8+2*sway),
        "head": (1+nod-breath, sway, 11+glance-sway),
        "cape": (-4+2*sin(phase-.35), 2*sway, sin(phase*3)*2),
        ("upper",1): (4-2*breath,-4,-3),
        ("fore",1): (-6+3*sway,4,10),
        ("hand",1): (-9+sin(phase-.8)*3, 6+sway,0),
        ("upper",-1): (9-2*breath,5,3),
        ("fore",-1): (13+2*breath,-2,-10),
        ("hand",-1): (-11,-2,9),
    }


def walk(t):
    phase = 2*pi*(t+5)/30
    swing = cos(phase)
    sway = sin(phase)
    rebound = cos(2*phase-.55)
    return {
        "shift": (-.023*sway, 0, -.022-.014*rebound),
        "hips": (0,-2.7*sway,-5*swing),
        "chest": (-8+1.6*rebound, 4*sway, 11*swing-5),
        "head": (7-rebound,-1.5*sway,5-5*swing),
        "cape": (-14-4*rebound,4*sin(phase-.6),-5*swing),
        ("upper",1): (2+19*swing,-7,0),
        ("fore",1): (1-5*swing,3,7),
        ("hand",1): (1-8*cos(phase-.3),8,0),
        ("upper",-1): (8-11*swing,6,2),
        ("fore",-1): (11+3*swing,-2,-10),
        ("hand",-1): (-4+4*swing,0,7),
    }


# The sword shoulder pulls back, the leading foot plants, then the chest,
# elbow and wrist rotate through the cut in succession. Contact at frame 18.
ATTACK = {
    "shift": [(6,.036,-.046,-.042),(11,.048,-.027,-.026),(15,.008,.063,-.052),
              (19,-.04,.136,-.074),(23,-.038,.114,-.067),(29,.01,-.006,-.032)],
    "hips": [(9,2,-4,-11),(15,-3,1,-3),(19,-6,2,5),(24,-4,1,8),(31,1,-1,-5)],
    "chest": [(5,-8,1,-19),(11,6,5,-25),(15,-9,0,-6),(19,-15,-6,10),
              (22,-12,-5,18),(29,0,1,-9)],
    "head": [(9,-4,-2,29),(14,8,0,9),(18,16,5,-9),(22,9,5,-22),(31,5,0,9)],
    "cape": [(9,-7,-5,3),(16,-24,7,-12),(22,-9,4,-8),(30,2,-5,7)],
    ("upper",1): [(5,-15,-19,-6),(10,36,-41,6),(14,78,-25,10),
                  (18,72,-9,1),(22,41,-7,11),(28,6,-8,5)],
    ("fore",1): [(5,11,8,0),(11,35,7,5),(14,-10,0,4),(18,-51,2,-6),
                 (22,-39,0,4),(29,-9,2,0)],
    ("hand",1): [(7,9,18,-4),(12,17,8,2),(15,9,0,0),(18,-68,2,0),
                 (22,-69,-14,0),(27,-38,8,-5),(33,5,10,0)],
    ("upper",-1): [(8,31,10,0),(12,21,8,0),(18,-13,21,0),(23,-9,16,0),(30,12,6,0)],
    ("fore",-1): [(8,5,0,-8),(19,28,0,-5),(24,25,0,-3),(32,12,0,-6)],
    ("hand",-1): [(8,-25,0,23),(18,-3,0,-14),(24,-3,0,-11),(30,-9,0,8)],
}


# Shared footwork and bow for the standing pieces. Shift weight over each
# supporting foot in turn, settle onto the right knee, then lower the head.
KNEEL = {
    "shift": [(7,-.029,.012,-.028),(17,.018,-.062,-.081),
              (22,.021,-.078,-.138),(32,0,-.045,-.25)],
    "hips": [(9,0,-3,-6),(20,-6,3,-4),(32,-3,0,0)],
    "chest": [(10,-8,2,-6),(24,-11,-2,-3),(34,-16,0,0),(44,-20,0,0)],
    "head": [(8,-7,0,4),(24,-3,1,2),(39,-30,0,0),(46,-28,0,0)],
}

SURRENDER = {
    **KNEEL,
    "cape": [(13,-11,-4,2),(28,-5,4,0),(36,9,1,0),(47,5,0,0)],
    ("upper",1): [(12,0,-10,-4),(25,6,-13,-5),(37,4,-10,-4)],
    ("fore",1): [(17,-12,2,7),(34,-28,2,-4)],
    ("hand",1): [(10,-18,8,0),(29,-49,4,-11),(42,-47,2,-10)],
    ("upper",-1): [(11,12,9,2),(26,41,13,2),(42,49,12,0)],
    ("fore",-1): [(14,8,-3,-6),(31,-36,-6,0),(42,-39,-6,0)],
    ("hand",-1): [(17,-2,-3,8),(33,13,-6,6)],
}


# Recoil, loss of support, hip impact, shoulder impact, then the helmet settles.
DIE = {
    "shift": [(4,.01,-.04,-.023),(10,.026,-.084,-.115),(15,.043,-.111,-.235),
              (20,.05,-.155,-.412),(23,.055,-.164,-.397),(27,.055,-.167,-.417)],
    "hips": [(4,4,-4,-6),(11,19,4,-8),(18,47,1,-7),(23,72,-2,-3),(28,90,0,0)],
    "chest": [(5,24,-4,14),(12,-13,5,9),(17,-11,10,1),
              (24,20,3,-2),(27,4,2,-1),(32,0,0,0)],
    "head": [(4,18,6,-4),(10,-20,1,-14),(20,-23,-7,-16),
             (25,6,-2,-21),(28,-16,0,-28),(33,-5,0,-30)],
    "cape": [(6,-13,6,9),(17,-14,-4,1),(23,1,0,0),(29,8,0,0)],
    ("upper",1): [(6,33,-22,4),(15,24,-46,-4),(22,2,-67,3),(29,-9,-67,0)],
    ("fore",1): [(7,11,15,3),(16,-28,0,-14),(23,-59,0,-8),(30,-72,1,0)],
    ("hand",1): [(8,-13,28,0),(17,-44,29,-10),(26,-74,22,-3),(32,-82,6,0)],
    ("upper",-1): [(5,24,19,-5),(13,6,45,7),(21,-7,55,3),(29,-6,52,0)],
    ("fore",-1): [(6,14,-8,-16),(15,6,0,-16),(24,-26,0,-8),(32,-38,0,-7)],
    ("hand",-1): [(10,-7,0,1),(18,-16,4,12),(26,18,-24,18),(33,29,-23,9)],
}


def animate(j,weapon_pose=None,bind=None):
    rest = guard(0)
    clips = {}
    for action, end in [("idle",90), ("walk",30), ("attack",38), ("die",38), ("kneel",48)]:
        tracks = {}
        clips[action] = []
        for t in range(end+1):
            if action == "idle":
                pose = guard(t)
            elif action == "walk":
                pose = walk(t)
            else:
                accents = {"attack":ATTACK, "die":DIE, "kneel":SURRENDER}[action]
                pose = {}
                for key, keys in accents.items():
                    values = [(0,*rest[key]),*keys]
                    if action=="attack":
                        values.append((end,*rest[key]))
                    pose[key] = curve(t, values)
            plant_legs(j,pose,t,action)
            if weapon_pose:
                weapon_pose(j,pose,t,action)
            shift = pose.pop("shift")
            if bind:
                clips[action].append(({k:rotation(v) for k,v in pose.items()},{"hips":shift}))
            for key, angles in pose.items():
                sample = (t,angles,shift) if key=="hips" else (t,angles)
                tracks.setdefault(key,[]).append(sample)
        for key, samples in tracks.items():
            j[key].clip(action,samples)
    if bind:
        bind(j,clips)
