"""Bind loose locks at the nape and bake their lag across both shoulders."""
from math import sin,cos,pi
from mathutils import Vector as V
from soldier_motion import curve,rotation


# Across each row, the outer locks can stream out from the shoulder while
# the inner ones stay clear of the draw slot along the sword arm.
ROWS=[(.886,-.046,.046,-.047),(.846,-.074,.05,-.072),(.802,-.105,.047,-.091),
      (.741,-.128,.021,-.103),(.676,-.142,-.012,-.105),(.605,-.147,-.039,-.107),
      (.54,-.156,-.047,-.115)]


def pivot(row,col):
    z,lo,hi,y=ROWS[row]
    return V((lo+(hi-lo)*col*.5,y,z))


def name(row,col):
    return 'Lock_%d_%d'%(row,col)


def weights(pt):
    # Bilinear weights give the same smooth bend to all strands at a joint.
    row=0
    while row<len(ROWS)-2 and pt.z<ROWS[row+1][0]:
        row+=1
    z0,z1=ROWS[row][0],ROWS[row+1][0]
    t=max(0,min(1,(z0-pt.z)/(z0-z1)))
    for i,w in [(row,1-t),(row+1,t)]:
        _,lo,hi,_=ROWS[i]
        x=max(0,min(2,(pt.x-lo)*2/(hi-lo)))
        col=min(1,int(x))
        for k,f in [(col,1-(x-col)),(col+1,x-col)]:
            if f*w>1e-6:
                yield name(i,k),f*w


def flow(action,t,row,col):
    down=max(0,(.838-ROWS[row][0])/.298)
    side=col-1
    lag=t-4.3*down-.63*side
    swing=bow=lift=0.
    if action in ('idle','kneel'):
        w=2*pi*(lag-t if action=='kneel' else lag)/120
        swing=.006*sin(2*w-.8*row)+.003*cos(3*w+side)
        bow=.004+.003*sin(3*w+side)
        if action=='kneel':
            # The tips lag behind the step, then settle against the armor.
            swing,bow,lift=curve(min(t,lag),[(0,swing,bow,0),(12,-.009,.012,.005),
              (27,.004,.002,.018),(33,-.006,.019,.005),(41,0,0,0)])
    elif action=='walk':
        w=2*pi*lag/30
        swing=.016*sin(w+.32*side)-.005*cos(2*w)
        bow=.015+.009*sin(2*w-.25*row)+.003*cos(3*w)
        lift=.009*(1-cos(2*w))
    elif action=='attack':
        swing,bow,lift=curve(lag,[(0,0,0,0),(10,-.009,.005,.002),
          (19,-.022,.015,.006),(25,-.011,.008,.005),(32,.009,.004,0),
          (39,-.036,.041,.027),(44,-.031,.028,.016),(51,.008,.009,.005),
          (56,-.016,.014,.008),(63,-.026,.022,.011),(73,.008,.006,.003),(79,0,0,0)])
        bow*=1-.28*side
        swing*=1-.23*side
    elif action=='die':
        swing,bow,lift=curve(lag,[(0,0,0,0),(6,-.011,.016,.013),
          (14,-.017,.031,.018),(21,-.037,.024,.012),(27,-.06,.009,.017),
          (33,-.043,0,.006),(39,-.045,0,.004)])
        swing*=1-.52*side
    return down*V((swing,-bow,lift)),rotation((-100*bow*down,-125*swing*down,side*bow*down*84))


def pose(j,action,t,angles,offsets):
    center=j['hips'].pivot+offsets['hips']+angles['hips']@j['chest'].origin
    torso=angles['hips']@angles['chest']
    skull=torso@angles['head']
    neck=center+torso@j['head'].origin
    transforms={}
    for row in range(len(ROWS)):
        follow=(1.,.53,.09,0.,0.,0.,0.)[row]
        for col in range(3):
            pt=pivot(row,col)
            drift,q=flow(action,t,row,col)
            # The left arm brushes the outer locks back as it swings,
            # and spreads them across the ground during the fall.
            if action=='walk':
                back=max(0.,.5+.5*cos(2*pi*(t+4)/30))
                drift.y-=(1.-.5*col)*back**2*(0.,0.,.011,.032,.037,.019,.009)[row]
            elif action=='die':
                spread=min(1.,max(0.,(t-15)/8))
                drift.y-=(1.-.5*col)*spread*(0.,.012,.018,.012,.005,0.,0.)[row]
            at=center+torso@(pt-j['chest'].pivot+drift)
            at=at.lerp(neck+skull@(pt-j['head'].pivot),follow)
            rot=torso.slerp(skull,follow)@q
            if action=='die':
                at.z=max(at.z,.047 if row<4 else .038)
            transforms[name(row,col)]=at,rot
    return transforms


def bind(j,samples):
    from forge import bind_layers
    pivots={name(r,c):pivot(r,c) for r in range(len(ROWS)) for c in range(3)}
    bind_layers("Tresses",j,samples,pivots,{"tresses":weights},pose)

