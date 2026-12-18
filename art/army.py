"""Dispatch Blender piece generators without loading unrelated sculpt modules."""
from importlib import import_module

ARMIES = ("eastern","japanese","vikings","romans","egyptians","celts")
ARCHERS = ("vikings","celts","japanese")


def build(role):
    army,sep,piece=role.partition("_")
    if sep and army in ARMIES:
        role=piece
        if role=="rook":
            return import_module("catapult" if army=="eastern" else army+"_rook").build()
        if role in ("king","queen"):
            return import_module(army+"_royals").build(role)
        if army=="egyptians" and role=="knight":
            return import_module("egyptians_knight").build()
        if role=="bishop" and army in ARCHERS:
            return import_module("archer").build(import_module(army))
        module="soldier" if role=="pawn" else role
        return import_module(module).build(import_module(army))
    module={"pawn":"soldier","knight":"knight","bishop":"bishop",
            "rook":"rook","queen":"queen","king":"king"}[role]
    import_module(module).build()


