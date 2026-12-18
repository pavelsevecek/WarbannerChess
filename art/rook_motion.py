"""Parallel suspension, wheel travel, recoil and a staged structural collapse."""
from math import cos, sin, pi, degrees
from soldier_motion import curve

ZERO=(0,0,0)
CLIPS={'idle':90,'walk':30,'attack':48,'die':48}


def pose(t,clip):
    # (degrees, offset) in the parent's rest axes. Stop the beam on frame
    # 21 before the tower takes the shock back through the axle beds.
    x=y=z=roll=rock=pitch=twist=0.
    w=2*pi*t/CLIPS[clip]
    if clip=='idle':
        swing=1.8*sin(2*w)+.43*sin(3*w)
        twist=.75*sin(2*w+.21)
    elif clip=='walk':
        roll=-360*t/30
        swing=-3.3*sin(w)+1.7*sin(2*w-.27)
        z=.0024*(1-cos(w*3))+.0013*(1-cos(w*7))
        rock=.43*sin(3*w)
        pitch=.75*sin(2*w)+.28*sin(5*w)
        twist=1.55*sin(w-.62)
    elif clip=='attack':
        swing,=curve(t,[(0,0),(4,-6),(12,-45),(14,-46),(15,-43),
                        (16,-36),(17,-23),(18,-3),(19,18),(20,37),
                        (21,51),(22,42),(24,21),(29,-14),(35,6),(41,-2.4),(48,0)])
        pitch,y=curve(t,[(0,0,0),(13,1.4,-.008),(19,-1.1,.009),
                         (21,-.25,0),(24,3.1,-.035),(30,-.9,.006),(37,.42,-.003),(45,0,0)])
        twist=.61*pitch
        roll=-degrees(y/.144)
    else:
        x,z,rock=curve(t,[(0,0,0,0),(4,-.061,.014,-4),(9,-.087,0,1),
                          (15,-.103,0,-.8),(22,-.113,0,0)])
        swing,=curve(t,[(0,0),(7,-5),(13,-22),(18,-42),(23,-52),(27,-48),(31,-51)])
    result={'chassis':((pitch,rock,0),(x,y,z)),
            'mast':((0,twist,0),ZERO),
            'ram':((-swing,0,0),ZERO)}
    for s in (-1,1):
        result['sling',s]=((swing,0,0),ZERO)
        for d in (-1,1):
            result['wheel',s,d]=((roll,0,0),ZERO)
    return result


def break_up(t,parts):
    def tip(key,keys):
        a,b,c,x,y,z=curve(t,[(0,0,0,0,0,0,0)]+keys)
        parts[key]=((a,b,c),(x,y,z))

    # The near front wheel sheds its pin and topples flat. The trestles
    # shear backwards at their feet, taking the gallery supports with them.
    tip(('wheel',1,1),[
        (5,-19,8,-5,.076,.022,.03),(11,-85,42,-21,.21,.132,.02),
        (17,-115,88,-34,.253,.18,-.082),(21,-126,74,-39,.265,.206,-.042),
        (26,-132,89,-41,.277,.218,-.086)])
    tip('ladder',[(5,2,0,0,0,0,0),(12,42,7,-12,-.018,-.014,.03),
                  (19,101,6,-17,-.043,-.018,-.036),(23,94,2,-19,-.06,-.01,-.025),
                  (27,99,3,-20,-.06,-.01,-.036)])
    tip('bridge',[(6,-8,-7,0,0,0,0),(16,-56,-9,8,-.06,.077,-.094),
                  (24,-122,1,13,-.066,.153,-.353),(29,-113,2,14,-.062,.161,-.36),
                  (34,-120,0,16,-.061,.162,-.37)])
    for s in (-1,1):
        tip(('truss',s),[(6,4,-6,0,0,0,0),
                           (13,24,9*s-6,-5*s,.014*s,.024,.028),
                           (22,65,29*s-12,5*s,.048*s,.062,.042),
                           (28,82,38*s-10,11*s-5,.079*s,.041,.069),
                           (32,76,37*s-10,12*s-6,.081*s,.036,.085),
                           (37,80,38*s-10,13*s-6,.086*s,.029,.071)])
        tip(('screen',s),[(10,0,0,0,0,0,0),(18,-39*s,0,0,0,0,-.092),
                           (27,-107*s,0,0,0,0,-.22),(33,-97*s,0,0,0,0,-.203)])
    # Both chain yokes descend by the same distance as the broken bearings.
    down,shift=curve(t,[(0,0,0),(10,0,0),(16,-.091,0),(23,-.204,-.027),
                         (27,-.18,-.029),(31,-.203,-.031)])
    parts['joists']=(ZERO,(0,shift,down))
    for s in (-1,1):
        parts['sling',s]=(parts['sling',s][0],(0,shift,down))
    tip('crown',[(6,1,-5,0,-.04,0,.012),(14,11,-15,7,-.09,-.024,-.045),
                 (21,14,-21,10,-.128,-.056,-.191),(27,12,-9,13,-.13,-.076,-.406),
                 (31,8,-5,16,-.145,-.092,-.363),(36,10,-9,17,-.152,-.099,-.421),
                 (40,10,-8,17,-.155,-.108,-.396),(44,10,-8,17,-.155,-.108,-.411)])
    tip('mast',[(14,0,2,1,0,0,0),(19,8,2,-3,0,0,.02),
                (27,51,-12,5,-.01,-.06,.144),(36,102,-9,10,-.027,-.16,.107),
                (40,91,-11,11,-.034,-.17,.101),(44,97,-10,12,-.038,-.18,.1)])


def animate(j,collapse=break_up):
    for name,end in CLIPS.items():
        frames={key:[] for key in j if key[0] not in ('flag','tire')}
        for t in range(end+1):
            parts=pose(t,name)
            if name=='die':
                collapse(t,parts)
            for key,track in frames.items():
                angles,offset=parts.get(key,(ZERO,ZERO))
                track.append((t,angles,offset))
        for key,track in frames.items():
            j[key].clip(name,track)

