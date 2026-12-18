"""The queen's two-handed cut. Author the blade path, then solve both arm chains."""
from math import cos, sin, sqrt, degrees, pi
from mathutils import Vector as V, Matrix
from soldier_motion import rotation, plant_legs, curve, DIE, KNEEL
from queen_face import blink

FRAMES={'idle':120,'walk':30,'attack':84,'die':46,'kneel':48}
IMPACT=38
ZERO=(0,0,0)
GUARD=V((.139,-.128,.837))
SHEATH=rotation((180,25,0))
PALM=rotation((-77,0,0))
HOLD=V((0,.036,0))
UP=V((0,0,1))
GRIP={1:.053,-1:.147}


def guard(t):
    w=2*pi*t/120
    sway=sin(w)
    breath=sin(w*2)
    glance,lift=curve(t,[(0,0,0),(17,0,0),(25,14,-2),(42,12,-1),
                        (52,1,2),(72,-11,1),(86,-10,-1),(101,0,0),(120,0,0)])
    return {'shift':(.011*sway,-.006*sway,-.012+.0025*breath),
            'hips':(1,.78*sway,-4-sway),'chest':(-2+1.7*breath,-1.5*sway,-7+1.9*sway),
            'head':(lift-.6-1.17*breath,.85*sway,11+glance-.75*sway)}


def march(t):
    w=2*pi*(t+5)/30
    lead=cos(w)
    sway=sin(w)
    step=cos(2*w-.62)
    return {'shift':(-.019*sway,0,-.017-.013*step),
            'hips':(0,-2.85*sway,-5*lead),'chest':(-5+1.41*step,3.7*sway,11*lead-2),
            'head':(4-step,-1.7*sway,2-5*lead)}


# From the back foot, turn the shoulders to present the hilt. The hips lead
# the downswing, the arms follow and the torso unwinds past contact.
ATTACK={
 'shift':[(10,.026,-.012,-.038),(19,.037,-.022,-.025),(29,.043,-.047,-.05),
          (33,.025,.023,-.037),(39,-.039,.136,-.085),(44,-.04,.126,-.08),
          (53,-.029,.068,-.041),(61,.032,-.014,-.024),(69,.025,-.012,-.033)],
 'hips':[(11,2,-3,-11),(21,0,-3,-5),(30,2,-4,-14),
         (34,-3,2,-7),(39,-6,1,6),(44,-4,4,12),(56,0,-1,-5),(66,2,-3,-9)],
 'chest':[(9,-3,-7,-15),(19,2,-6,-5),(29,4,5,-16),(33,2,-1,-9),
          (38,-12,-4,-1),(43,-18,-7,18),(48,-12,-6,13),(55,-3,3,-5),
          (62,1,-4,-10),(68,-4,-5,-15)],
 'head':[(10,-4,6,21),(17,-6,7,14),(27,-3,-3,23),(34,2,2,11),(38,13,3,-4),
         (44,18,8,-24),(52,11,1,-7),(63,-6,5,16),(70,-1,4,21)]
}


def body(j,action,t):
    if action=='idle':
        pose=guard(t)
    elif action=='walk':
        pose=march(t)
    else:
        pose=guard(0)
        for key,initial in pose.items():
            keys=[(0,*initial)]
            if action=='attack':
                keys.extend(ATTACK[key])
                keys.append((FRAMES[action],*initial))
            elif action=='kneel':
                # Bow a little earlier to lift the tip of the long scabbard.
                if key=='chest' and 'case' in j:
                    keys.extend([(10,-8,2,-6),(22,-13,-2,-3),(32,-23,0,0),(44,-25,0,0)])
                else:
                    keys.extend(KNEEL[key])
            else:
                keys.extend(DIE[key])
            pose[key]=curve(t,keys)
    stride=t
    if action=='attack':
        stride,=curve(t,[(0,0),(24,7),(33,15),(40,19),(48,25),(61,33)])
    plant_legs(j,pose,stride,action)
    shift=pose.pop('shift')
    if action=='die':
        # The back scabbard and the crossguard prop the right shoulder up.
        u,=curve(t,[(0,0),(8,0),(15,.046),(20,.059),(28,.055),(33,.048)])
        shift.z+=u
    return {key:rotation(a) for key,a in pose.items()},{'hips':shift}


def draw(length):
    return GUARD-SHEATH@UP*length


# Chest-local guard center, angle in the plane of the back, pitch and roll.
# The first .185 units of travel are strictly axial. Once the tip has left
# the closed chape, the sword rotates through the slot on the quillon side.
PATH=[
 (0,*GUARD,25,0,0),(10,*GUARD,25,0,0),
 (16,*draw(.185),25,0,0),
 (18,.246,-.128,1.007,16,0,0),
 (20,.286,-.128,.992,-12,0,0),
 (22,.341,-.083,.96,-58,0,-34),
 (24,.34,.028,1.001,-103,12,14),
 (26,.249,.129,1.034,-139,18,23),
 (29,.093,.157,1.062,-157,24,83),
 (32,.056,.179,1.099,-161,35,91),
 (34,.047,.244,1.083,-165,15,89),
 (36,.018,.328,.982,-171,-24,79),
 (38,.044,.371,.812,-175,-70,70),
 (40,-.024,.329,.706,-198,-105,59),
 (43,-.091,.247,.686,-231,-130,43),
 (47,-.078,.24,.686,-233,-132,36),
 (51,-.027,.323,.751,-206,-113,27),
 (53,-.006,.337,.82,-196,-75,25),
 (55,.056,.31,.887,-184,-37,23),
 (58,.164,.178,.973,-139,-4,11),
 (60,.282,.068,.999,-101,5,-37),
 (62,.34,-.066,.96,-56,0,-51),
 (64,.284,-.128,.993,-11,0,0),
 (66,.246,-.128,1.008,19,0,0),
 (67,*draw(.185),25,0,0),
 (72,*GUARD,25,0,0),(84,*GUARD,25,0,0)
]


def sword(t):
    for a,b in zip(PATH,PATH[1:]):
        if t<=b[0]:
            f=(t-a[0])/(b[0]-a[0])
            if b[0] in (16,72):
                f=f*f*(3-2*f)
            x,y,z,theta,pitch,roll=[u+f*(v-u) for u,v in zip(a[1:],b[1:])]
            q=rotation((pitch,0,0))@rotation((180,theta,0))@rotation((0,0,roll))
            return V((x,y,z)),q


def grip(center,q,s):
    return center-q@UP*GRIP[s]


def mix(t,start,end):
    u=min(1,max(0,(t-start)/(end-start)))
    return u*u*(3-2*u)


def palm(axis,s,t):
    # Wrist turns independently of the blade's edge as the thumb rotates up
    # from behind the shoulder and the second hand closes near the pommel.
    if s>0:
        across=curve(t,[(0,-1,-.67,.1),(17,-.29,-1,.14),(22,.21,-.9,.8),
                        (24,-.33,-.18,1),(27,-.65,1,.61),(33,-1,1,.39),(39,-1,.37,.14),
                        (46,-1,.33,1),(54,-1,.88,.5),(60,-.3,-.15,1),
                        (63,.21,-1,.5),(67,-.29,-1,.14),(72,-1,-.67,.1)])
    else:
        across=curve(t,[(0,.94,1,.41),(32,1,1,.51),(39,1,1,.27),
                        (46,1,.61,-.46),(54,.88,1,.16)])
    blade=axis@UP
    side=V(across).cross(blade).normalized()
    return Matrix((side,blade.cross(side),blade)).transposed().to_quaternion()


def free_hand(action,t,s):
    w=2*pi*t/120 if action=='idle' else 0.
    # Rest the sword hand against the belt, leaving the off hand low.
    if s>0:
        v=V((.098+.004*sin(w),.106+.005*sin(w*2),.562+.006*sin(w)))
        tilt,turn=-21,23
    else:
        v=V((-.164-.003*sin(w),.045+.007*sin(w*2),.454+.006*sin(w-.31)))
        tilt,turn=-67,9
    q=rotation((tilt+3*sin(w),-s*6,s*turn))
    if action=='walk':
        a=2*pi*(t+5)/30
        swing=s*cos(a)
        v=V((s*.166,.042+.108*swing,.458+.018*swing*swing+.008*sin(2*a)))
        q=rotation((-68+18*swing,-s*7,s*8))
    elif action=='kneel':
        # Bring the sword hand to the breastplate and the other to the
        # raised knee as the skirt opens.
        if s>0:
            keys=[(15,.12,.162,.61,-8,31),(29,.027,.153,.72,19,63)]
        else:
            keys=[(13,-.191,.138,.55,-41,13),(28,-.137,.193,.665,-14,17),
                  (40,-.123,.163,.715,-8,21)]
        x,y,z,tilt,turn=curve(t,[(0,*v,tilt,turn),*keys])
        v=V((x,y,z))
        q=rotation((tilt,-s*6,s*turn))
    elif action=='die':
        x,y,z,tilt,turn=curve(t,[(0,s*v.x,v.y,v.z,tilt,turn),(6,.199,.165,.574,-39,8),
                    (14,.32,.118,.674,-19,25),(21,.38,.033,.692,-51,38),
                    (27,.409,-.065,.634,-65,52),(33,.401,-.103,.611,-89,46),
                    (39,.395,-.108,.617,-82,42)])
        v=V((s*x,y,z))
        q=rotation((tilt,-s*6,s*turn))
    return v,q


def target(action,t,s,center,axis):
    v,q=free_hand(action,t,s)
    if action!='attack':
        return v,q
    g=grip(center,axis,s)
    hand=palm(axis,s,t)
    if s>0:
        if 10<=t<=72:
            return g,hand
        u=t if t<10 else (84-t)*10/12
        point=curve(u,[(0,*v),(3,.248,.162,.703),(6,.282,.074,.88),
                        (8,.207,-.046,.923),(10,*g)])
        return V(point),q.slerp(hand,mix(u,2,9))
    if 28<=t<=54:
        return g,hand
    if t<28:
        meet,angle=sword(28)
        point=curve(t,[(0,*v),(9,-.173,.112,.518),(18,-.154,.17,.666),
                       (23,-.128,.215,.825),(28,*grip(meet,angle,s))])
        return V(point),q.slerp(palm(angle,s,28),mix(t,9,28))
    meet,angle=sword(54)
    point=curve(t,[(54,*grip(meet,angle,s)),(58,-.125,.185,.752),
                   (65,-.19,.133,.564),(74,*v)])
    return V(point),palm(angle,s,54).slerp(q,mix(t,54,68))


def solve_arm(j,s,t,action,goal,q,offsets,pole=None):
    # Subtract the palm depth to solve for the actual wrist, with a little
    # clavicle travel when the gauntlet reaches beyond the shoulder's arc.
    arm=j['upper',s].pivot
    a=j['fore',s].origin
    b=j['hand',s].origin
    delta=goal-arm-q@HOLD
    reach=min(delta.length,a.length+b.length-.0001)
    unit=delta.normalized()
    offsets['upper',s]=delta-unit*reach
    if pole is None:
        pole=V((s*.56,-.77,-1))
        if action=='attack' and s>0:
            raised=mix(t,4,9)-mix(t,16,24)+mix(t,58,67)-mix(t,73,79)
            pole=pole.lerp(V((1,.66,.07)),raised)
            pole=pole.lerp(V((1.5,.12,-1.98)),mix(t,34,40)-mix(t,51,55))
        elif action=='die':
            pole=V((s*.35,-1,-.6))
    plane=(pole-unit*unit.dot(pole)).normalized()
    along=(a.length_squared-b.length_squared+reach*reach)/(2*reach)
    elbow=along*unit+sqrt(max(0,a.length_squared-along**2))*plane
    upper=a.rotation_difference(elbow)
    lower=upper@b.rotation_difference(upper.inverted()@(unit*reach-elbow))
    return {('upper',s):upper,('fore',s):upper.inverted()@lower,('hand',s):lower.inverted()@q@PALM.inverted()}


def sword_pose(j,action,t,angles,offsets):
    center,axis=sword(t if action=='attack' else 0)
    offsets['sword']=center-GUARD
    angles['sword']=axis@SHEATH.inverted()
    for s in (-1,1):
        target_pos,q=target(action,t,s,center,axis)
        angles.update(solve_arm(j,s,t,action,target_pos,q,offsets))


def frame(j,action,t,weapon_pose=sword_pose):
    angles,offsets=body(j,action,t)
    eye=0.
    if action=='idle':
        eye,=curve(t,[(0,0),(19,0),(21,-32),(24,0),(68,0),(70,-32),(73,0)])
    elif action=='attack':
        eye,=curve(t,[(0,0),(39,0),(41,-26),(43,0),(68,0),(70,-32),(73,0)])
    elif action=='kneel':
        eye,=curve(t,[(0,0),(22,0),(29,-32)])
    elif action=='die':
        eye,=curve(t,[(0,0),(4,-32),(10,-17),(17,-32)])
    for s in (-1,1):
        angles['lid',s]=rotation(blink(s,eye))
    weapon_pose(j,action,t,angles,offsets)
    return angles,offsets


def animate(j,weapon_pose=sword_pose):
    from queen_tresses import bind
    samples={}
    for action,end in FRAMES.items():
        tracks={}
        prev={}
        samples[action]=[]
        for t in range(end+1):
            angles,offsets=frame(j,action,t,weapon_pose)
            samples[action].append((angles,offsets))
            for key,q in angles.items():
                e=q.to_euler('XYZ',prev[key]) if key in prev else q.to_euler()
                prev[key]=e
                tracks.setdefault(key,[]).append((t,tuple(map(degrees,e)),offsets.get(key,ZERO)))
        for key,track in tracks.items():
            j[key].clip(action,track)
    bind(j,samples)

