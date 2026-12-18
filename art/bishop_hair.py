"""Short, swept hair under the mitre. Lock coordinates in thousandths of a square."""
from math import sin, cos
from forge import HORSE, WOOD
from queen_hair import _lock


def hair(p):
    # The lower layer follows the occiput, then turns in toward the neck.
    # Offset the finer locks to break up the hairline above the collar.
    for layer,count in enumerate((16,12)):
        for i in range(count):
            u=2*i/(count-1)-1
            angle=1.24*u
            phase=2.4*i+1.3*layer
            end=864+14*u*u+3*sin(phase)+4*layer
            path=[]
            for z,w,d,width in [(954,43,49,4),(942,46,52,6.2),(926,47,53,6.4),
                                (908,46,51,6.3),(893,44,46,6),(end+6,40,39,4.7),
                                (end,39,36,.32)]:
                t=(954-z)/90
                a=angle+.059*sin(phase+7*t)*t+.044*cos(t*6)
                lift=layer*4.6*sin(3*t)
                x=(w+lift)*sin(a)
                y=3-(d+lift)*cos(a)+1.6*sin(phase+9*t)
                path.append((x,y,z,width*(1-.55*layer)))
            _lock(p,path,i+layer*23,.68,7,2,HORSE if not layer and i%4==0 else WOOD)

    for side in (-1,1):
        def strand(path,seed,mat=WOOD):
            _lock(p,[(side*x,y,z,w) for x,y,z,w in path],seed+side*7,.68,7,2,mat)
        # Comb back around the upper rim of the ear.
        for i in range(4):
            f=i/3
            strand([(27+9*f,42-17*f,954,2.5),(38+5*f,31-11*f,947+3*f,4.2),
                    (45+2*f,16-18*f,937+6*f,4.8),(48-3*f,-5-14*f,932+3*f,5.2),
                    (45-5*f,-14-15*f,920,5.6),(44-6*f,-17-13*f,902,4.7),
                    (43-7*f,-15-13*f,884+3*sin(i+side),.34)],41+i)
        # Taper the sideburns just in front of the tragus.
        for i in range(4):
            f=i/3
            strand([(39+5*f,27-9*f,946,2.7),(41+4*f,23-11*f,936,3.3),
                    (42+3*f,20-9*f,924,2.9),(43+1.5*f,17-6*f,914,2.3),
                    (42+2*f,18-7*f,908-6*f+sin(i+side),.24)],
                   47+i,HORSE if i==1 else WOOD)
