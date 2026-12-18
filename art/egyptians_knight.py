"""A mounted archer on a pacing dromedary. Z up, +Y towards the opponent."""
from math import cos, sin, degrees
import bpy
from forge import V, TAU
from soldier import armor_material
from soldier_motion import curve
from knight import MountedPart
import knight_motion as motion
import camel_coat
import camel_head
import camel_saddle
import egyptians
import egyptians_archer


def _camel(joint):
    saddle=joint("body","CamelSaddle",(0,-.038,.758))
    camel_saddle.build(saddle)
    joint("neck","Joint_Throat",(0,.315,.78),"body")
    camel_head.build(joint("poll","CamelHead",(0,.438,1.202),"neck"),joint)
    tail=joint("tail","CamelTail",(0,-.506,.825),"body")
    tuft=joint("switch","TailBrush",(0,-.568,.524),"tail")
    tail.loft(camel_coat.COAT,[(z,r,r,0,y) for z,y,r in [
        (.466,-.577,.012),(.55,-.565,.016),(.692,-.557,.02),
        (.755,-.542,.024),(.807,-.511,.032),(.834,-.497,.024)]])
    for i in range(23):
        a=TAU*i/23
        rows=[]
        for k in range(10):
            t=k/9
            w=.002+.008*sin(t*2.62)
            r=.014+.013*sin(t*3.8)
            rows.append((.302+.212*t+.043*(1-t)*sin(7*a),w,w,r*cos(a)+.012*sin(4*t),
                         -.617+.055*t+.014*sin(7*t)+r*sin(a)))
        tuft.loft(camel_coat.DARK,rows,6)
    fore=[(.1,.265,.756),(.105,.213,.574),(.105,.29,.33),(.105,.274,.1),(.105,.302,.052)]
    hind=[(.1,-.385,.772),(.111,-.288,.556),(.11,-.427,.355),(.11,-.413,.104),(.11,-.389,.052)]
    for s,label in [(-1,"Left"),(1,"Right")]:
        for chain,pivots in [(motion.FORE,fore),(motion.HIND,hind)]:
            parent="body"
            for name,(x,y,z) in zip(chain,pivots):
                pad=name==chain[-1]
                node=(("ForePad" if chain==motion.FORE else "HindPad") if pad else "Joint_"+name)
                part=joint((name,s),node+"_"+label,(s*x,y,z),parent)
                parent=name,s
            camel_coat.foot(part)


def _pace(t,side,front,action):
    # Same-side feet advance together, with the hind pad just ahead of the front.
    if action=="walk":
        return motion.foot(t+(0 if front else 12),side,front,action)
    if action=="attack":
        return motion.ZERO
    return motion.foot(t,side,front,action)


def _pose(t,action,phase):
    # The archer solves his arms independently of the mount's gait.
    pose=motion.pose_at(t,action)
    mount={k:pose[k] for k in ("body","shift","neck","poll","tail","switch",("ear",-1),("ear",1))}
    if action=="walk":
        mount["shift"]=(.029*sin(phase),.006*cos(phase*2),-.023+.013*cos(phase*2))
        mount["body"]=(1.3*sin(2*phase),3.4*sin(phase-.8),1.5*cos(phase))
        mount["neck"]=(-3+3*sin(phase*2),-2*sin(phase),-2*cos(phase))
        mount["poll"]=(2-2.6*sin(phase*2-.56),0,2*cos(phase))
    elif action=="attack":
        # Brace for the shot. Turn the head away from the bow arm.
        tilt,turn=curve(t,[(0,0,0),(9,-3,-4),(16,-6,-9),(22,-8,-10),(33,-2,-6),(48,0,0)])
        mount.update(shift=motion.ZERO,body=motion.ZERO,neck=(tilt,0,turn),
                     poll=(-tilt*.6,-2,turn*.5))
    elif action=="die":
        drop,=curve(t,[(17,0),(31,.079),(34,.067),(40,.078)])
        mount["shift"]=V(pose["shift"])-V((0,0,drop))
    elif action=="kneel":
        # Lower the taller mount farther to bring both knee pads to ground.
        drop,=curve(t,[(13,0),(31,.032)])
        mount["shift"]=V(pose["shift"])-V((0,0,drop))
    return mount


def _animate(j):
    for action,end in motion.FRAMES.items():
        tracks={}
        previous={}
        def key(k,q,offset=motion.ZERO,scale=None):
            e=q.to_euler('XYZ',previous[k]) if k in previous else q.to_euler()
            previous[k]=e
            tracks.setdefault(k,[]).append((t,tuple(map(degrees,e)),offset))
            if scale:
                obj=j[k].obj
                obj.scale=scale
                obj.keyframe_insert("scale",frame=t)

        for t in range(end+1):
            phase=TAU*t/end
            angles,offsets=motion.sample(j,t,action,_pose(t,action,phase),_pace)
            for name,q in angles.items():
                key(name,q,offsets.get(name,motion.ZERO))
            egyptians_archer.pose(j,key,action,t,phase)
        for k,frames in tracks.items():
            j[k].clip(action,frames)
            j[k].obj.scale=(1,1,1)


def build():
    armor_material()
    bpy.context.scene.frame_end=motion.FRAMES["idle"]
    root=MountedPart("Root")
    root.obj.location.z=-.003
    root.finish()
    j={}
    def joint(key,name,pivot,parent=None):
        part=MountedPart(name,pivot,j[parent] if parent else root)
        j[key]=part
        return part
    _camel(joint)
    egyptians_archer.build(joint)
    for part in j.values():
        part.finish()
    egyptians.dress(j)
    _animate(j)
    camel_coat.bind(j,camel_head.bit)
