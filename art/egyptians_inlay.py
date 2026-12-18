"""Polished stones set into chased gold, with the shared silver tile for gloss."""
from forge import SILVER


class Inlay(int):
    def __new__(cls,r,g,b):
        tile=int.__new__(cls,SILVER)
        tile.tint=(r,g,b,1.)
        return tile


LAPIS=Inlay(.024,.106,.46)
TURQUOISE=Inlay(.026,.76,.77)
CARNELIAN=Inlay(.90,.086,.031)
