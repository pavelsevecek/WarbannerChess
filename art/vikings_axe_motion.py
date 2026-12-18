"""The shieldmaiden carries her axe at the ready, with both hands on the haft."""
from math import sin,cos,pi
from mathutils import Vector as V, Matrix
from soldier_motion import rotation, curve
from queen_motion import UP, solve_arm, free_hand, mix
import vikings_axe


def equip(joint):
    # The haft runs up local Z. The bevel faces +X. A root-space joint
    # lets the weapon fall free of the hands when the queen is captured.
    axe=joint('axe','BattleAxe',(.15,.14,.58))
    vikings_axe.build(axe)
    axe.verts=[axe.pivot+v for v in axe.verts]


# Chest-local center, forward pitch, sideways lean, and turn of the edge.
# The lead hand slides toward the other as the weight of the head comes over.
READY=(.073,.19,.69,-7,26,19)
CUT=[
    (0,*READY),(7,.063,.19,.664,-4,28,24),
    (16,.076,.217,.756,-6,34,46),(24,.113,.198,.94,-13,23,65),
    (30,.071,.18,1.025,-34,15,82),(33,.053,.203,1.052,-25,12,88),
    (35,.034,.284,1.002,-4,9,89),(37,.03,.344,.883,32,7,90),
    (38,.044,.368,.812,56,5,90),(40,-.01,.33,.734,92,-5,93),
    (44,-.062,.263,.732,105,-16,105),(48,-.066,.26,.709,105,-19,108),
    (54,-.04,.311,.724,79,-17,103),(61,.04,.269,.808,24,9,78),
    (70,.075,.213,.747,-4,31,39),(78,.073,.19,.677,-6,27,21),(84,*READY)]


def carry(action,t):
    x,y,z,pitch,tilt,roll=READY
    if action=='attack':
        # Interpolate through contact without pausing at the impact key.
        for a,b in zip(CUT,CUT[1:]):
            if t<=b[0]:
                f=(t-a[0])/(b[0]-a[0])
                if b[0]<=30 or a[0]>=44:
                    f=f*f*(3-2*f)
                x,y,z,pitch,tilt,roll=[v+f*(w-v) for v,w in zip(a[1:],b[1:])]
                break
    elif action=='walk':
        step=2*pi*(t+5)/30
        x+=.015*sin(step)
        z+=.01*sin(2*step)
        tilt-=3*sin(step)
        pitch+=4*cos(step)
    elif action=='idle':
        breath=2*pi*t/120
        z+=.006*sin(2*breath)
        roll+=3*sin(breath)
        tilt+=1.4*sin(breath)
    elif action=='kneel':
        # Ease the weight onto the right hand as the left lets go.
        x,y,z,pitch,tilt,roll=curve(t,[(0,*READY),(6,*READY),
            (18,.178,.213,.639,-3,21,33),(34,.219,.201,.603,-5,10,49)])
    axis=rotation((-pitch,0,0))@rotation((0,tilt,0))@rotation((0,0,roll))
    return V((x,y,z)),axis


def drop(t):
    # The head pulls the haft over onto its side, then the ferrule bounces.
    x,y,z,pitch,tilt,roll=curve(t,[
        (4,.115,.188,.705,0,27,16),(9,.231,.173,.53,31,23,12),
        (15,.311,.164,.109,82,10,2),(17,.324,.163,.05,90,8,0),
        (20,.334,.16,.078,93,6,0),(25,.34,.16,.049,90,6,0)])
    return V((x,y,z)),rotation((pitch,0,0))@rotation((0,tilt,0))@rotation((0,0,roll))


def pose(j,action,t,angles,offsets):
    center,q=carry(action,t)
    shoulder=j['hips'].pivot+offsets['hips']+angles['hips']@j['chest'].origin
    torso=angles['hips']@angles['chest']
    at=shoulder+torso@(center-j['chest'].pivot)
    axis=torso@q
    release=0.
    if action=='die':
        release=mix(t,3,10)
        land,turn=drop(t)
        u=mix(t,2,7)
        at,axis=at.lerp(land,u),axis.slerp(turn,u)
    offsets['axe']=at-j['axe'].pivot
    angles['axe']=axis
    slide=(mix(t,30,38)-mix(t,47,64)) if action=='attack' else 0.
    shaft=q@UP
    for s in (-1,1):
        hold=center+shaft*(.078-.137*slide if s==1 else -.158)
        # Rotate the wrists around the shaft, independently of the axe edge.
        side=V((-s*.83,1,.32)).cross(shaft).normalized()
        palm=Matrix((side,shaft.cross(side),shaft)).transposed().to_quaternion()
        if action=='kneel':
            release=mix(t,1,11) if s<0 else 0.
        if release:
            loose,wrist=free_hand(action,t,s)
            hold,palm=hold.lerp(loose,release),palm.slerp(wrist,release)
        pole=V((s*.98,-.47,-1))
        angles.update(solve_arm(j,s,t,action,hold,palm,offsets,pole))
