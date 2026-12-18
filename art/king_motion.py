"""Poised guard, deliberate step, command of the scepter, fall and surrender."""
from math import sin,cos,pi,sqrt,degrees
from mathutils import Vector as V
from soldier_motion import rotation,plant_legs,curve,DIE,KNEEL
from king_face import blink
from king_robes import bind

FRAMES={'idle':120,'walk':30,'attack':48,'die':50,'kneel':48}
HOLD=V((0,.041,.002))
ZERO=(0,0,0)
COMMAND={
 'shift':[(9,.02,-.036,-.028),(16,.021,-.014,-.031),
          (22,-.024,.113,-.051),(27,-.03,.114,-.061),(37,.012,-.017,-.031)],
 'hips':[(10,1,-2,-8),(16,1,-2,-4),(22,-4,2,8),(29,-4,2,7),(36,0,0,0)],
 'chest':[(8,3,0,-12),(15,5,0,-13),(22,-9,-2,17),(28,-7,-2,15),(39,0,1,-8)],
 'head':[(7,-4,1,15),(14,4,2,13),(22,3,0,-22),(28,0,0,-21),(37,6,-2,3)]
}


def guard(t):
    w=2*pi*t/120
    rise=sin(w*2)
    sway=sin(w)
    turn,nod=curve(t,[(0,0,0),(16,0,0),(27,16,1),(42,15,-2),
                      (54,4,-1),(67,2,0),(79,-13,2),(90,-14,1),(107,0,-1),(120,0,0)])
    return {'shift':(.012*sway,.003*sway,-.011+.0026*rise),
            'hips':(0,.78*sway,-3-sway),
            'chest':(-1.3+1.21*rise,-1.46*sway,-4+1.55*sway),
            'head':(nod-.75*rise,.9*sway,7+turn-sway)}


def body(j,action,t):
    pose=guard(t if action=='idle' else 0)
    stride=t
    if action=='walk':
        w=2*pi*(t+5)/30
        sway=sin(w)
        step=cos(2*w-.55)
        pose={'shift':(-.018*sway,0,-.018-.01*step),
              'hips':(0,-2*sway,-5*cos(w)),
              'chest':(-3+.96*step,2.7*sway,9*cos(w)-2),
              'head':(2-.71*step,-1.36*sway,2-3.7*cos(w))}
    elif action in ('attack','die','kneel'):
        if action!='kneel':
            stride=t*.83
        accents={'attack':COMMAND,'die':DIE,'kneel':KNEEL}[action]
        for key,init in pose.items():
            keys=[(0,*init),*accents[key]]
            if action=='attack':
                keys.append((FRAMES[action],*init))
            pose[key]=curve(t if action=='attack' else stride,keys)
    plant_legs(j,pose,stride,action)
    shift=pose.pop('shift')
    if action=='die':
        shift.z+=curve(t,[(0,0),(14,0),(23,.022),(32,.04),(38,.038)])[0]
    return {k:rotation(v) for k,v in pose.items()},{'hips':shift}


def wrist(action,t,s):
    w=2*pi*t/120 if action=='idle' else 0
    if s>0:
        # Wrist goals and hand orientation in the frame of the chest.
        rest=(.141+.004*sin(w),.174+.005*sin(2*w),.642+.005*sin(w),-5+2*sin(w),8,-14)
    else:
        rest=(-.163-.005*sin(w),.117,.552+.006*sin(w),-37+2*sin(w),-8,-43)
    if action=='walk':
        a=2*pi*(t+5)/30
        swing=cos(a)
        if s>0:
            rest=(.151+.009*sin(a),.161+.038*swing,.637+.019*swing,-8-7*swing,9+4*sin(a),-11)
        else:
            rest=(-.174,.046-.117*swing,.49+.018*swing*swing,-73-16*swing,-5,-9)
    elif action=='attack':
        if s>0:
            # Keep the upper arm close, raising the orb before the decree.
            keys=[(8,.188,.153,.722,14,12,-18),(14,.209,.167,.869,13,14,-26),
                  (17,.196,.222,.875,-6,9,-16),(20,.167,.278,.82,-54,3,0),
                  (22,.111,.313,.75,-90,-9,-16),(26,.105,.304,.735,-93,-6,-17),
                  (32,.109,.264,.711,-65,4,-6),(39,.184,.17,.67,-1,9,-11)]
        else:
            keys=[(10,-.165,.166,.652,3,-14,-34),(17,-.19,.117,.583,-32,-6,-20),
                  (23,-.202,.014,.502,-71,-4,-2),(29,-.19,.024,.517,-71,-8,-7),
                  (38,-.156,.12,.562,-41,-10,-39)]
        rest=curve(t,[(0,*rest),*keys,(48,*rest)])
    elif action=='kneel':
        # Lower the scepter alongside the grounded knee, bracing the free
        # hand on the folds of the gown over the other knee.
        if s>0:
            keys=[(13,.181,.173,.619,-18,7,-10),(31,.208,.097,.529,-58,0,-15),
                  (42,.207,.084,.524,-72,0,-16)]
        else:
            keys=[(13,-.187,.14,.581,-26,-5,-27),(28,-.127,.174,.66,-6,-5,-19),
                  (40,-.129,.149,.683,1,-5,-16)]
        rest=curve(t,[(0,*rest),*keys])
    elif action=='die':
        rest=curve(t,[(0,*rest),(7,s*.191,.212,.735,4,s*15,-s*7),
                    (13,s*.278,.149,.659,-31,s*17,-s*15),
                    (20,s*.354,.05,.694,-71,s*36,-s*22),
                    (28,s*.411,.036,.686,-65,s*55,-s*41),
                    (33,s*.404,-.012,.663,-74,s*49,-s*36),
                    (39,s*.402,-.029,.664,-76,s*52,-s*42)])
    return V(rest[:3]),rotation(rest[3:])


def arm(j,s,action,t,a,o):
    wrist_pt,palm=wrist(action,t,s)
    if action=='attack' and s>0:
        # Point the insignia at the opponent independently of the torso turn.
        weight,=curve(t,[(15,0),(22,1),(26,1),(35,0)])
        torso=a['hips']@a['chest']
        base=j['hips'].pivot+o['hips']+a['hips']@j['chest'].origin
        height,pitch=curve(t,[(16,.86,-24),(20,.81,-59),(22,.754,-99),(27,.727,-101),(35,.71,-45)])
        goal=V((.043,.481,height))
        wrist_pt=wrist_pt.lerp(j['chest'].pivot+torso.inverted()@(goal-base),weight)
        # Let the thumb roll around the grip as the scepter tilts.
        palm=palm.slerp(torso.inverted()@rotation((pitch,0,1))@rotation((0,0,62)),weight)
    delta=wrist_pt-j['upper',s].pivot
    direction=delta.normalized()
    b=j['fore',s].origin
    c=j['hand',s].origin
    d=min(delta.length,b.length+c.length-.0015)
    o['upper',s]=delta-direction*d
    pole=V((s*.72,-.65,-1))
    if action=='die':
        pole=V((s*.33,-.14,-1))
    outward=(pole-direction*pole.dot(direction)).normalized()
    along=(d*d+b.length_squared-c.length_squared)/(2*d)
    elbow=direction*along+outward*sqrt(max(0.,b.length_squared-along*along))
    upper=b.rotation_difference(elbow)
    fore=c.rotation_difference(direction*d-elbow)
    a['upper',s]=upper
    a['fore',s]=upper.inverted()@fore
    a['hand',s]=fore.inverted()@palm
    return wrist_pt,palm


def frame(j,action,t,released):
    a,o=body(j,action,t)
    if action=='idle':
        eye,=curve(t,[(0,0),(17,0),(19,-31),(22,0),(68,0),(70,-31),(74,0)])
        flow=sin(4*pi*t/120)
    elif action=='walk':
        eye=0
        flow=sin(4*pi*(t-2)/30)
    elif action=='attack':
        eye,=curve(t,[(0,0),(28,0),(30,-31),(33,0)])
        flow,=curve(t,[(0,0),(10,1),(17,-1),(24,2),(31,-1),(41,0)])
    elif action=='kneel':
        eye,=curve(t,[(0,0),(19,0),(26,-31)])
        flow=0.
    else:
        eye,=curve(t,[(0,0),(4,-30),(11,-16),(19,-31)])
        flow=0.
    a['beard']=rotation((1.1*flow,.39*flow,0))
    for s in (-1,1):
        a['lid',s]=rotation(blink(s,eye))
        pt,q=arm(j,s,action,t,a,o)
    a['scepter']=rotation(ZERO)
    o['scepter']=V()
    if action=='die' and t>=8:
        chest=j['hips'].pivot+o['hips']+a['hips']@j['chest'].origin
        torso=a['hips']@a['chest']
        wrist_pos=chest+torso@(pt-j['chest'].pivot)
        hand=torso@q
        if t==8:
            released['start']=wrist_pos+hand@HOLD,hand
        start,initial=released['start']
        u=min(1.,(t-8)/16)
        pos=start.lerp(V((.353,.115,.029)),u)
        pos.z=start.z+(.029-start.z)*u*u
        end=rotation((-87,0,-22))
        rot=initial.slerp(end,u)
        if t>24:
            pos.z,tilt=curve(t,[(24,.029,-87),(27,.054,-83),(31,.029,-87),
                                (33,.036,-86),(36,.029,-87)])
            rot=rotation((tilt,0,-22))
        a['scepter']=hand.inverted()@rot
        o['scepter']=hand.inverted()@(pos-wrist_pos)-HOLD
    return a,o


def animate(j):
    samples={}
    for action,end in FRAMES.items():
        tracks={}
        prev={}
        released={}
        samples[action]=[]
        for t in range(end+1):
            angles,offsets=frame(j,action,t,released)
            samples[action].append((angles,offsets))
            for key,q in angles.items():
                e=q.to_euler('XYZ',prev[key]) if key in prev else q.to_euler()
                prev[key]=e
                tracks.setdefault(key,[]).append((t,tuple(map(degrees,e)),offsets.get(key,ZERO)))
        for key,track in tracks.items():
            j[key].clip(action,track)
    bind(j,samples)
