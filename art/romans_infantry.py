"""Short sleeves and a tunic with three studded apron straps for the legionaries."""
from math import cos, sin
from forge import V, CLOTH, PLUME, HIDE, TRIM, GOLD
from soldier import edge, shell, stud
from light_infantry import leg, dress
import light_infantry


def tunic(p):
    def folds(a,v,k):
        r=.006*cos(14*a+.34*k)*(1-.15*k)
        return v+V((r*sin(a),r*cos(a),.009*sin(5*a)))
    hem=shell(p,CLOTH,[(.354,.153,.137),(.363,.154,.137),(.378,.152,.136),
             (.443,.148,.131),(.502,.138,.12),(.592,.113,.097)],folds,n=64)
    edge(p,hem[0],.003,TRIM)
    edge(p,hem[1],.002,GOLD)
    edge(p,hem[2],.002,PLUME)
    # Three narrow apron straps leave the tunic hem and sides free.
    for k in range(-1,2):
        x=k*.025
        tip=.392+.012*abs(k)
        line=[V((x,.116,.558)),V((x,.127,.503)),V((x,.138,.45)),V((x,.144,tip))]
        p.rings([[v+V((u,d,0)) for u,d in [(-.01,0),(.01,0),(.01,.008),(-.01,.008)]]
                 for v in reversed(line)],HIDE,False)
        for a,b in zip(line,line[1:]):
            for t in (.2,.6):
                stud(p,a.lerp(b,t)+V((0,.009,0)),.0057,TRIM)
        stud(p,line[-1]+V((0,.005,0)),.01,GOLD)


def arm(upper,fore,hand,s):
    a,b,c=upper.pivot,fore.pivot,hand.pivot
    def bend(u,v,k):
        pt=b.lerp(a,(v.z-b.z)/(a.z-b.z))
        return v+V((pt.x,pt.y,0))
    def folds(u,v,k):
        r=.0035*cos(9*u+.21*k)
        return bend(u,v,k)+V((r*sin(u),r*cos(u),.007*cos(u)))
    # The wide hems stand away from the biceps when the sword arm extends.
    sleeve=shell(upper,CLOTH,[(.688,.052,.054),(.697,.052,.054),
            (.707,.05,.052),(.746,.049,.054),(.784,.048,.05),
            (.8,.039,.043),(.812,.021,.027)],folds,36)
    edge(upper,sleeve[0],.0025,TRIM)
    edge(upper,sleeve[1],.003,PLUME)
    edge(upper,sleeve[2],.0017,GOLD)
    light_infantry.arm(upper,fore,hand,s)


def bind(j,clips):
    light_infantry.bind(j,clips,tunic)
