"""Velvet pile, cut damask and winter ermine for the king's court dress."""
import numpy as np
from forge import TAU, field, PLATE, PLUME, CLOTH
from queen_surfaces import paint_court
from king_face import paint as portrait


def ermine(x,y,grain,cloud):
    # The nap runs down the pale pelts. Dark tail tips are modeled separately.
    w=x+.009*field(6)+.002*field(19)
    tuft=.053*field(26,151)+.056*field(48,305)
    hairs=.06*np.sin(173*TAU*w+field(46,53)*1.93)
    return 1+tuft+hairs+.044*cloud+.035*grain,.096*grain+tuft*1.8+hairs*1.4


def damask(x,y,grain,cloud):
    # Alternating palmettes inside ogee arches. The woven highlights and
    # subtle relief use the same register on the sleeves and undergown.
    u,v=x*6,y*7
    a=np.abs((u+.5*np.floor(v))%1-.5)
    b=v%1
    d=a-.414*np.sin(b*np.pi)**1.75
    line=lambda t: np.exp(-((t/.018)**2))
    outline=line(d)+.58*line(d+.048)
    bloom=line(np.hypot((a-.126)*.92,(b-.49)*.83)-.112)
    curl=line(np.hypot(a,(b-.68)*.68)-.071)
    stem=line(a)*np.clip((.83-b)*18,0,1)*np.clip((b-.18)*18,0,1)
    motif=np.clip(outline+bloom+stem+curl,0,1)
    weave=np.sin(TAU*(164*x+19*y))*np.cos(TAU*(193*y-18*x))
    return 1+.40*motif+.076*weave+.054*grain+.052*cloud,.18*motif+.102*weave+.038*grain


def velvet(x,y,grain,cloud):
    pile=field(126,271)+.8*field(93,187)
    nap=np.cos(TAU*(y*128+x*37))*.036
    return 1+nap+.071*pile+.053*grain+.063*cloud,.087*grain+.069*pile+.08*nap


def paint_king():
    day=['c78f71','e3b092','eae6df','fff3dc',
         'f4ebd9','b17a31','c9d0d6','452518',
         'e5e5e0','403431','201411','e8e1d2',
         '8d8881','c89175','dce9f1','efb946']
    night=day.copy()
    night[CLOTH]='203952'
    night[PLUME]='163459'
    night[7]='2b1e18'
    night[14]='1441a4'
    rough=[.55,.44,.53,.34,.84,.37,.69,.6,.86,.75,.85,.25,.57,.565,.18,.269]
    metal=[0,0,0,.11,0,.77,0,0,0,.1,0,.79,0,0,.23,.79]
    paint_court('sovereign',1317,day,night,rough,metal,portrait,
                {PLATE:ermine,PLUME:velvet,CLOTH:damask})
