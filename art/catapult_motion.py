"""Catapult wind-up, free flight, recoil and collapse, sampled at 30 fps."""
from math import sin, radians
from forge import V, TAU, Matrix
from rook_motion import CLIPS, ZERO, pose
from soldier_motion import curve

AXLE = V((0,.081,.355))
SHOT = AXLE + V((0,.052,.722))
REST = 36.
RELEASE = 15
IMPACT = 21


def rotate(point,angle):
    return AXLE + Matrix.Rotation(radians(angle),3,'X') @ (point-AXLE)


def flight(t):
    # Match velocity to the rotating spoon at separation. At frame 21 the
    # leading edge of the shot has just crossed the defender's near side.
    start = rotate(SHOT,-6)
    end = V((0,.841,.61))
    dt = IMPACT-RELEASE
    speed = (end.y-start.y)/dt
    rise = -speed*(start.y-AXLE.y)/(start.z-AXLE.z)
    drop = (start.z+rise*dt-end.z)/dt**2
    f = t-RELEASE
    if t<=IMPACT:
        return start + V((0,speed*f,rise*f-drop*f*f))
    # The shot drops behind the defender and bounces once.
    y,z = curve(t,[(IMPACT,end.y,end.z),(23,.804,.53),(26,.695,.119),
                   (28,.639,.16),(30,.60,.119),(34,.579,.001)])
    return V((0,y,z))


def collapse(t,parts):
    def tip(key,*keys):
        a,b,c,x,y,z = curve(t,[(0,0,0,0,0,0,0),*keys])
        parts[key] = ((a,b,c),(x,y,z))
    tip(('wheel',1,1),(6,-17,21,-4,.077,.036,.009),
        (16,-79,89,-22,.192,.113,-.089),(20,-87,76,-34,.21,.135,-.045),
        (25,-98,90,-43,.236,.145,-.09))
    # The timber stop tears free, then the two cheeks shear apart.
    tip('stop',(5,4,0,0,-.018,0,.009),(13,-32,17,-13,-.094,.123,-.01),
        (24,-97,8,-31,-.126,.227,-.618),(30,-79,7,-35,-.13,.236,-.524),
        (36,-93,6,-40,-.142,.243,-.62))
    for s in (-1,1):
        tip(('cheek',s),(7,0,-4,0,0,0,0),
            (14,4,32*s-6,6*s,s*.051,.002,.031),
            (27,8,s*111,-7*s,.054*s,-.012,.01),
            (31,6,s*98,-10*s,.067*s,-.015,.009),
            (36,9,s*107,-9*s,.072*s,-.02,.006))
    tip('drum',(8,0,0,0,0,0,0),(18,83,-14,29,.05,-.21,-.035),
        (26,171,-6,35,.08,-.274,-.27),(31,199,3,39,.09,-.336,-.21),
        (37,231,0,42,.098,-.37,-.28))


def sample(t,clip):
    # Use the same chassis suspension and wheel travel as the siege tower.
    parts = pose(t,clip)
    w = TAU*t/CLIPS[clip]
    offset = ZERO
    if clip=='attack':
        angle, = curve(t,[(0,REST),(9,57),(11,58),(12,44),(13,23),(14,5),
                          (RELEASE,-6),(16,-14),(17,-20),(19,-13),(22,-19),
                          (26,-16),(29,-17),(40,60),(42,59),(48,REST)])
        flutter, = curve(t,[(0,0),(12,-7),(18,-34),(24,11),(31,-8),(39,5),(48,0)])
        if RELEASE<t<=34:
            shot = flight(t)
        else:
            shot = rotate(SHOT,angle)
    elif clip=='die':
        collapse(t,parts)
        angle,drop = curve(t,[(0,REST,0),(6,28,.012),(12,46,-.011),
                              (23,94,-.032),(28,86,-.017),(35,99,-.038)])
        offset = (0,0,drop)
        x,y,z = curve(t,[(0,*rotate(SHOT,REST)),(4,-.06,-.224,1.056),
                          (10,-.34,-.092,1.14),(16,-.506,.062,.869),
                          (22,-.647,.179,.119),(27,-.70,.253,.234),
                          (32,-.732,.29,.119),(35,-.749,.314,.147),(38,-.76,.339,.119)])
        shot = V((x,y,z))
        flutter, = curve(t,[(0,0),(12,24),(24,7),(32,1),(40,-5)])
    else:
        angle = REST + (.41*sin(2*w) if clip=='idle' else 1.3*sin(3*w))
        flutter = 3*sin(2*w)+1.7*sin(3*w) if clip=='idle' else 5+4*sin(3*w)
        shot = rotate(SHOT,angle)
    if clip!='die':
        parts['drum'] = (((angle-REST)*2.4,0,0),ZERO)
    parts['arm'] = ((angle-REST,0,0),offset)
    parts['shot'] = ((angle-REST,0,0),shot-rotate(SHOT,REST))
    parts['apron'] = ((flutter,0,0),ZERO)
    return parts


def animate(joints):
    for clip,end in CLIPS.items():
        poses = [sample(t,clip) for t in range(end+1)]
        for key,part in joints.items():
            if key[0]=='tire':
                continue
            if key=='shot' and clip=='attack':
                # Retire the spent shot on the ground. Scale in the fresh
                # round inside the cup as the winding drum sets the arm.
                for t,scale in [(0,1),(30,1),(34,.001),(36,.001),(43,1),(48,1)]:
                    part.obj.scale = (scale,)*3
                    part.obj.keyframe_insert('scale',frame=t)
            part.clip(clip,[(t,*pose.get(key,(ZERO,ZERO))) for t,pose in enumerate(poses)])
