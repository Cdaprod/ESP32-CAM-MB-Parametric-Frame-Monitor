"""V012: localized face-loadable steel M3 hex nut pocket in a 25 mm T-slot anchor.

The recovered 4040 profile is photo-derived and NOT dimensionally certified.
V011's longitudinal nut tunnel is deliberately replaced with a localized,
six-sided recess that opens toward the slot mouth (U=0), not from the rail end.

CRITICAL: A nut cannot be rear-loaded through the deep end of this recovered
profile: its 5.0 mm inner flat is narrower than the 5.5 mm M3 nut AF.
Instead, insert the nut from the accessible front/mouth side of the *loose*
anchor, then slide the combined anchor and nut axially into an open rail end.
The installed bracket prevents the nut from exiting the front opening.
"""
from __future__ import annotations

from functools import lru_cache
import math

import cadquery as cq

from . import parts as b4
from .primitives import v5_key
from .mount_v011 import (
    M, plate, nut_local, bolt_installed, washer_installed,
    base_thumbwheel, stationary_base_bolt, base_nut, base_washer,
)

# M3 hex metal insert (nominal 5.5 AF x 2.4 thick).
POCKET_AF_MM = M.m3_nut_af_mm + M.nut_pocket_clearance_mm
POCKET_BACK_U_MM = 4.45
NUT_FRONT_U_MM = 1.8
NUT_BACK_U_MM = NUT_FRONT_U_MM + M.m3_nut_height_mm
POCKET_FRONT_U_MM = -0.25


def pocket_tool():
    """An actual six-faced hex prism in the YZ plane, opening at the mouth.

    Keep the pointed corners along Z so the transverse Y width is only 5.7 mm.
    This is essential for passage through the nominal 5.84 mm printed mouth.
    The cut is ~6.58 mm long *locally*, never a longitudinal 25 mm tunnel.
    """
    radius = POCKET_AF_MM / math.sqrt(3)
    polygon = [
        (0, radius), (POCKET_AF_MM/2, radius/2),
        (POCKET_AF_MM/2, -radius/2), (0, -radius),
        (-POCKET_AF_MM/2, -radius/2), (-POCKET_AF_MM/2, radius/2),
    ]
    return (
        cq.Workplane("YZ")
        .polyline(polygon).close()
        .extrude(POCKET_BACK_U_MM - POCKET_FRONT_U_MM)
        .translate((POCKET_FRONT_U_MM, 0, 0))
        .val()
    )


@lru_cache(maxsize=1)
def anchor():
    """Solid-shouldered slide-in T-anchor with localized face-loaded hex recess.

    Nominal back ligament at screw center: approximately 6.62 - 4.45 = 2.17 mm,
    using the recovered photo-derived slot depth and 0.18 mm clearance.
    This does not establish worst-case wall thickness over the tapered profile.
    """
    s = b4.S
    from dataclasses import replace
    s = replace(s, slide_fit=M.anchor_slot_clearance_mm,
                tongue_recess=M.anchor_face_recess_mm)
    key = v5_key(s, M.anchor_length_mm)
    key = key.cut(pocket_tool())
    key = key.cut(cq.Solid.makeCylinder(
        M.m3_clearance_mm/2, s.slot_depth+2,
        cq.Vector(-1,0,0), cq.Vector(1,0,0)))
    return key.clean()


@lru_cache(maxsize=8)
def anchor_installed(z):
    return anchor().rotate((0,0,0),(0,0,1),180).translate((20,10,z))


@lru_cache(maxsize=8)
def nut_installed(z):
    # Steel nut is placed in the pocket before sliding anchor into rail.
    # The bracket closes the pocket's front entrance when assembled.
    return nut_local().rotate((0,0,0),(0,0,1),180).translate((20-NUT_FRONT_U_MM,10,z))
