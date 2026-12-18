"""Bake the mounted fighter's clips. +Y is forward, distances are squares."""
from math import acos, cos, degrees, pi, sin, sqrt
from mathutils import Vector
from soldier_motion import curve, rotation

FRAMES = {"idle":120, "walk":24, "attack":48, "die":48, "kneel":48}  # 30 fps
STRIDE = 1.28
IMPACT = 24
FORE = ("shoulder","elbow","knee","fore_fetlock","fore_hoof")
HIND = ("hip","stifle","hock","hind_fetlock","hind_hoof")
ZERO = (0.,0.,0.)


def guard(t):
    phase = 2*pi*t/FRAMES["idle"]
    breath, sway = sin(phase), sin(phase-.6)
    bow,turn = curve(t,[(0,0,0),(19,-3,3),(34,-6,8),(53,1,2),
                          (77,2,-3),(98,-1,-3),(120,0,0)])
    glance, = curve(t,[(0,0),(22,0),(36,-14),(53,-12),(63,3),(91,6),(120,0)])
    flick, = curve(t,[(0,0),(42,-1),(53,16),(63,-24),(78,5),(94,-4),(120,0)])
    pose = {
        "shift": (.012*sway,-.006*sway,-.006+.002*breath),
        "body": (.42*breath,.52*sway,.8*sway),
        "neck": (bow*.61+.85*breath,1.3*sway,turn*.64),
        "poll": (bow*.6-.7*breath,-1.5*sway,turn*.43),
        "tail": (-4+1.7*breath,flick*.45+sway*4,0),
        "switch": (-3+1.4*sway,flick*.86+4*sin(phase-.9),0),
        "seat": (-1, -.8*sway,0),
        "chest": (-5+1.4*breath,1.2*sway,-6+sway),
        "head": (1-breath,.9*sway,6+glance),
        "cape": (-1+3*sway,1.7*breath,1.6*sway),
        ("upper",1): (6+breath,-9,-4),
        ("fore",1): (8+sway,4,2),
        ("hand",1): (2+2*sway,12+sway,0),
        ("upper",-1): (12-breath,10,0),
        ("fore",-1): (16+sway,-3,-18),
        ("hand",-1): (-14+breath,0,8),
    }
    for side in (-1,1):
        f=(t+(28 if side>0 else 0))%120
        angle,=curve(f,[(0,0),(18,0),(21,27),(28,20),(33,-5),(39,0),
                        (76,0),(79,12),(85,0),(120,0)])
        pose["ear",side]=(angle,side*angle*.35,-side*angle*.8)
    return pose


def trot(t):
    # The saddle drops under the rider during the two diagonal supports.
    phase = 2*pi*t/FRAMES["walk"]
    bounce = 2*phase-2*pi*4/12
    stride = sin(phase)
    return {
        "shift": (.009*stride,.004*cos(bounce),-.027-.018*cos(bounce)),
        "body": (-1.7*sin(bounce),1.1*stride,2.2*cos(phase)),
        "neck": (1.6*cos(bounce)-2,1.1*stride,-2.7*cos(phase)),
        "poll": (-3.8*sin(bounce-.8),-1.1*stride,1.4*sin(phase-.7)),
        "tail": (-14+2*cos(bounce),8*sin(phase-.6),-6*stride),
        "switch": (-12+4*sin(bounce),11*sin(phase-1.5),-3*stride),
        "rise": (0,-.004*cos(bounce),.008+.008*cos(bounce-.6)),
        "seat": (3*sin(bounce-.65)-2,-.86*stride,0),
        "chest": (-10+1.55*cos(bounce),.46*stride,-6-3*cos(phase)),
        "head": (9+1.4*sin(bounce-.6),-.9*stride,6+2*cos(phase)),
        "cape": (-17-4*sin(bounce-.6),3*stride,-4*stride),
        ("upper",1): (8+4*sin(bounce-.9),-11,-3),
        ("fore",1): (9+4*cos(bounce),3,1),
        ("hand",1): (3-5*cos(bounce-.3),14-2*stride,0),
        ("upper",-1): (13+2*sin(bounce),10,-1),
        ("fore",-1): (13+3*cos(bounce),-3,-18),
        ("hand",-1): (-8-2*sin(bounce),0,8),
    }


# Hindquarters take the weight. Forefeet reach down before the rider finishes
# the descending cut on the sword side, clear of the poll and the reins.
ATTACK = {
    "shift": [(6,.01,-.048,-.046),(14,0,-.103,.06),(17,.008,-.085,.074),
              (21,.014,.01,.003),(24,.021,.067,-.053),(29,.011,.054,-.038),
              (35,0,0,-.005),(41,0,-.013,-.016)],
    "body": [(5,-2,0,0),(14,21,-2,2),(17,23,-2,2),(22,1,1,0),
             (25,-5,2,-2),(33,1,0,0),(40,-1,0,0)],
    "neck": [(6,3,0,5),(13,-2,1,9),(18,-11,2,8),(23,-7,3,9),(29,3,2,7),(36,2,-2,2)],
    "poll": [(6,11,-1,6),(14,-7,1,5),(19,-10,1,2),(25,-3,0,4),(32,5,-2,0)],
    "tail": [(8,-15,5,0),(17,-18,-6,0),(26,-32,-9,0),(36,-3,9,0)],
    "switch": [(11,-9,-5,0),(18,-13,2,0),(30,-18,-12,0),(39,-4,8,0)],
    "seat": [(7,-4,2,-3),(16,-12,1,-3),(23,-6,6,3),(31,1,4,1),(40,-2,0,0)],
    "chest": [(7,-9,0,-18),(14,-19,6,-18),(19,-11,9,-9),
              (24,-14,16,10),(27,-11,17,15),(36,-6,5,-5)],
    "head": [(7,13,-1,14),(15,4,-5,18),(20,14,-7,9),(24,15,-10,-13),(29,5,-7,-9)],
    "cape": [(9,-29,-6,2),(18,-18,6,7),(25,-36,-4,8),(35,-6,2,3)],
    ("upper",1): [(7,-7,-22,-6),(15,41,-55,-15),(20,87,-41,-34),
                  (24,76,-19,-16),(29,16,-38,-32),(38,-5,-17,-3)],
    ("fore",1): [(7,14,7,0),(14,46,9,3),(20,3,2,6),(24,-46,3,-6),(29,-30,1,6),(36,7,3,0)],
    ("hand",1): [(9,13,18,-4),(15,18,26,2),(21,-9,21,0),(24,-72,-1,-4),
                 (28,-81,19,-3),(37,-21,14,-4)],
    ("upper",-1): [(10,6,16,0),(16,19,15,-3),(24,4,19,5),(32,8,12,0)],
    ("fore",-1): [(8,11,0,-14),(15,1,0,-17),(24,24,0,-9),(34,16,0,-15)],
    ("hand",-1): [(10,-9,2,6),(17,-3,0,9),(27,-21,2,7),(35,-11,0,7)],
}


# Shift back to free the forefeet, then settle on both knees. The rider
# braces in the saddle and lowers the sword before bowing over the reins.
KNEEL = {
    "shift": [(8,.009,-.055,-.027),(13,.013,-.075,-.045),(31,0,-.06,-.215)],
    "body": [(8,2,1,0),(13,0,2,0),(31,-20,0,0)],
    "neck": [(9,-6,0,2),(21,1,0,1),(36,-19,0,0),(44,-17,0,0)],
    "poll": [(12,-8,0,1),(25,2,0,0),(39,-10,0,0),(47,-8,0,0)],
    ("ear",-1): [(10,17,-5,4),(32,26,-10,7)],
    ("ear",1): [(12,12,4,-4),(35,24,10,-7)],
    "tail": [(13,-11,4,0),(30,4,-3,0),(43,1,0,0)],
    "switch": [(19,-10,7,0),(34,6,-5,0),(48,1,0,0)],
    "seat": [(13,-3,0,0),(30,8,0,0),(39,6,0,0)],
    "chest": [(10,-8,0,-5),(24,-3,0,-3),(38,-17,0,0),(45,-15,0,0)],
    "head": [(11,-9,0,5),(24,3,0,3),(41,-26,0,0),(48,-24,0,0)],
    "cape": [(13,-9,0,0),(31,5,2,0),(40,-5,0,0),(48,-2,0,0)],
    ("upper",1): [(13,9,-16,-4),(31,22,-19,0),(41,18,-17,0)],
    ("fore",1): [(18,-19,3,0),(35,-23,4,0)],
    ("hand",1): [(19,-42,13,0),(34,-69,9,0),(44,-65,9,0)],
    ("upper",-1): [(15,9,11,0),(34,22,12,0)],
    ("fore",-1): [(12,12,-3,-16),(32,10,-3,-13)],
    ("hand",-1): [(15,-10,0,7),(37,-8,0,6)],
}


# The forehand buckles first. The hind legs then fold, with a small bounce on
# the left shoulder and delayed settling of the weapons, tail and rider.
DIE = {
    "shift": [(5,-.02,-.05,-.019),(11,-.04,-.032,-.108),(17,-.035,.052,-.286),
              (21,.009,.091,-.254),(25,.057,.108,-.265),(28,.106,.112,-.377),
              (31,.15,.12,-.488),(34,.17,.126,-.463),(39,.185,.13,-.49)],
    "body": [(5,5,-3,0),(11,-9,-6,-3),(17,-18,-8,-4),(23,-11,-28,-5),
             (31,-1,-87,-5),(35,0,-80,-5),(41,0,-89,-5)],
    "neck": [(5,14,-2,4),(11,-8,-2,1),(18,-17,-8,-3),(24,-18,-9,-2),
             (30,-8,2,4),(38,-12,0,6)],
    "poll": [(6,12,0,-6),(14,-11,0,10),(18,8,-4,2),(26,4,0,14),(35,-13,0,-7),(42,-9,0,-4)],
    "tail": [(8,-11,4,0),(17,-16,-3,0),(25,-34,9,0),(35,-51,0,0)],
    "switch": [(13,-9,2,0),(22,-17,-4,0),(31,-32,3,0),(40,-21,1,0)],
    "seat": [(7,8,-4,0),(16,-10,6,0),(22,-10,7,-4),(30,5,-4,-7),(37,6,-3,-9)],
    "chest": [(4,17,-9,8),(11,-8,-15,1),(18,-21,-9,-4),(27,-9,-4,5),
              (33,8,-6,-9),(41,-3,-3,-4)],
    "head": [(5,22,8,10),(11,-14,6,7),(17,-17,5,13),(26,6,-12,4),(33,-11,-6,-16),(41,-7,0,-10)],
    "cape": [(9,-4,-5,3),(19,-34,7,-2),(29,-16,-5,-15),(40,-4,0,-4)],
    ("upper",1): [(5,22,-33,0),(14,2,-48,-5),(23,-9,-34,-18),(32,1,-21,9),(39,-15,-14,7)],
    ("fore",1): [(6,21,6,11),(18,-31,4,-14),(28,-65,0,-9),(40,-51,2,4)],
    ("hand",1): [(10,-27,22,13),(19,-56,15,6),(28,-47,12,7),(38,-49,8,8)],
    ("upper",-1): [(6,26,13,2),(16,30,15,-4),(24,32,5,-2),(32,27,-10,-3),(41,17,-9,-4)],
    ("fore",-1): [(9,7,0,-14),(18,4,-6,-8),(27,-24,0,-12),(38,-14,0,-10)],
    ("hand",-1): [(8,7,0,11),(19,-9,0,6),(26,-10,0,4),(37,-8,-3,7)],
}


def foot(t,side,front,action):
    """Horizontal excursion, lift and pitch around the heel or toe."""
    if action=="idle":
        # Shift the weight, unweight one hind hoof and replace it toe first.
        if not front and side==1:
            return curve(t,[(0,.034,0,-7),(48,.034,0,-7),(54,.014,.021,-12),
                            (61,-.019,0,1),(100,-.019,0,1),(106,.012,.028,-8),
                            (113,.034,0,-7),(120,.034,0,-7)])
        return (.037*side if front else 0,0,0)
    if action=="walk":
        phase=(t+(.6 if not front else 0)+(12 if (side==1)==front else 0))%24
        if phase<=9:
            pitch,=curve(phase,[(0,8),(2,0),(6,0),(9,-24)])
            return .24-STRIDE*phase/24,0,pitch
        h=.165 if front else .13
        return curve(phase,[(9,-.24,0,-24),(11,-.292,.046,-58),
                            (14,-.197,h*.79,-76 if front else -48),
                            (16.5,-.03,h,-50 if front else -31),
                            (19,.173,h*.79,-19),(21,.267,.094 if front else .077,5),
                            (23,.283,.033 if front else .023,12),(24,.24,0,8)])
    if action=="attack" and front:
        return curve(t,[(6,0,0,0),(9,-.019,.057,-17),(13,-.05+.04*side,.29,-52),
                        (16,.046+.061*side,.421-.024*side,-58),(19,.104,.267,-36),
                        (21,.071,.078,-9),(23,0,0,0)])
    return ZERO


def solve(j,root,body,chain,side,goal):
    """Use the available reach to constrain the upper arm or femur, then
    solve the lower pair of links for the carpus or hock bend."""
    parts=[j[k,side] for k in chain]
    sign=1 if chain==FORE else -1
    anchor=root+body@parts[0].origin
    a,b,c,d=(p.origin for p in parts[1:])
    y,z,pitch=goal
    hoof=rotation((pitch,0,0))
    sole=Vector((0,-.038 if pitch>=0 else .05,-.052))
    target=parts[4].pivot + Vector((0,y,z)) + sole-hoof@sole
    pastern=rotation((pitch*.66,0,0))
    span=target-pastern@d-anchor
    axis=span.normalized()
    pole=Vector((side*.048,sign,0))
    pole=(pole-axis*axis.dot(pole)).normalized()
    reach=b.length+c.length-.001
    limit=(span.length_squared+a.length_squared-reach**2)/(2*span.length*a.length)
    # Approach the angular limits gradually so the hock never snaps straight.
    bend=acos(min(1,max(-1,limit)))
    bend/=(1+(bend/(.425 if sign>0 else .65))**6)**(1/6)
    upper=a.length*(axis*cos(bend)-pole*sin(bend))
    distal=span-upper
    unit=distal.normalized()
    forward=(pole-unit*unit.dot(pole)).normalized()
    along=(b.length_squared-c.length_squared+distal.length_squared)/(2*distal.length)
    lower=unit*along+forward*sqrt(max(0,b.length_squared-along**2))
    joints=[a.rotation_difference(upper),b.rotation_difference(lower),
            c.rotation_difference(distal-lower),pastern,hoof]
    # If a limb is at full extension, let the shoulder girdle glide to
    # maintain ground contact rather than stretching the long bones.
    delta=body.inverted()@(distal-lower-joints[2]@c)
    return [parent.inverted()@child for parent,child in zip([body]+joints,joints)],delta


def pose_at(t,action):
    if action=="idle":
        pose=guard(t)
    elif action=="walk":
        pose=trot(t)
    else:
        rest=guard(0)
        pose={}
        for key,keys in {"attack":ATTACK,"die":DIE,"kneel":KNEEL}[action].items():
            accents=[(0,*rest[key]),*keys]
            if action=="attack":
                accents.append((FRAMES[action],*rest[key]))
            pose[key]=curve(t,accents)
    for side in (-1,1):
        if action=="walk":
            pose["ear",side]=(7+4*sin(t*pi/6),side*3,0)
        elif action=="die":
            pose["ear",side]=curve(t,[(0,0,0,0),(7,37,side*7,0),(21,10,0,0),(35,33,side*16,0)])
        elif action=="attack":
            pose["ear",side]=curve(t,[(0,0,0,0),(9,23,side*6,0),(24,36,side*8,0),(45,0,0,0)])
    return pose


def sample(j,t,action,pose=None,footwork=foot):
    if pose is None:
        pose=pose_at(t,action)
    offsets={"body":Vector(pose.pop("shift")),"seat":Vector(pose.pop("rise",ZERO))}
    if action=="die":
        offsets["seat"]=Vector(curve(t,[(20,0,0,0),(31,.069,.012,.017),(42,.066,.012,.022)]))
    angles={key:rotation(value) for key,value in pose.items() if key in j}
    # After the knees give way, the four legs move with the fallen trunk.
    # Blend from the last support pose into a loosely folded resting pose.
    if action=="die" and t>17:
        fallen=pose_at(17,action)
        base=rotation(fallen["body"])
        root=j["body"].pivot+Vector(fallen["shift"])
        weight,=curve(t,[(17,0),(28,.87),(37,1)])
    else:
        base=angles["body"]
        root=j["body"].pivot+offsets["body"]
        weight=0
    for chain in [FORE,HIND]:
        for side in [-1,1]:
            goal=footwork(0,side,chain==FORE,"idle") if action=="kneel" else footwork(t,side,chain==FORE,action)
            blend=weight
            folded=[-15,73,-119,23,-17] if chain==FORE else [31,-52,74,-38,8]
            if action=="kneel" and chain==FORE:
                # Lift one toe at a time and tuck the cannon bones under
                # the chest. The hind hooves stay planted through the bow.
                blend,lift=curve(t-5*side,[(10,0,0),(14,.33,.043),(20,.89,0),(26,1,0)])
                goal=(goal[0],lift,0)
                folded=[17,27,-111,-46,-5]
            rotations,offset=solve(j,root,base,chain,side,goal)
            offsets[chain[0],side]=offset*(1-blend)
            for i,(key,q) in enumerate(zip(chain,rotations)):
                if blend:
                    splay=side*4 if action=="die" else 0
                    q=q.slerp(rotation((folded[i]+splay,0,0)),blend)
                angles[key,side]=q
    return angles,offsets


def animate(j):
    for action,end in FRAMES.items():
        tracks={}
        previous={}
        for t in range(end+1):
            angles,offsets=sample(j,t,action)
            for key,q in angles.items():
                e=q.to_euler('XYZ',previous[key]) if key in previous else q.to_euler()
                previous[key]=e
                frame=(t,tuple(map(degrees,e)),offsets.get(key,ZERO))
                tracks.setdefault(key,[]).append(frame)
        for key,keys in tracks.items():
            j[key].clip(action,keys)
