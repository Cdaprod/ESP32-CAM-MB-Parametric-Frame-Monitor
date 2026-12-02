"""V011: extended bracket and open-end-loaded M3 captive-nut T-slot anchor.

The recovered 4040 profile is a photo-derived reference, not a certified extrusion.
Steel nuts carry thread preload; FDM anchors distribute load against slot shoulders.
All hardware fits and safe clamping torque remain physically unverified.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
from functools import lru_cache
import math
import cadquery as cq
from . import parts as b4
from .primitives import block, cyl_y, cyl_z, v5_key

@dataclass(frozen=True)
class MountSpec:
    plate_length_mm: float = 80.0
    screw_pitch_mm: float = 60.0
    m3_clearance_mm: float = 3.4
    m3_nut_af_mm: float = 5.5
    nut_pocket_clearance_mm: float = .2
    m3_nut_height_mm: float = 2.4
    nut_pocket_height_mm: float = 2.6
    anchor_length_mm: float = 25.0
    anchor_slot_clearance_mm: float = .18
    anchor_face_recess_mm: float = .30
    counterbore_d_mm: float = 7.5
    counterbore_depth_mm: float = 2.0
    m3_bolt_length_mm: float = 10.0
    washer_od_mm: float = 7.0
    washer_thickness_mm: float = .8
    service_radius_mm: float = 5.5
    base_wheel_d_mm: float = 18.0

M=MountSpec()

@lru_cache(maxsize=1)
def anchor():
    """25mm T-head with an axial-loading M3 steel-nut tunnel.

    The nut slides in from the negative Z end *before* insertion into an
    open-ended rail. Its 5.5mm AF flats oppose a 5.7mm tunnel wall and prevent
    rotation about the M3 screw axis. The screw then captures nut axial travel.
    Unlike a blind internal hex recess this cavity is actually loadable.
    """
    s=replace(b4.S,slide_fit=M.anchor_slot_clearance_mm,
              tongue_recess=M.anchor_face_recess_mm)
    key=v5_key(s,M.anchor_length_mm)
    # X = slot depth; Y = transverse slot width; Z = track axis.
    # Place nut in wide undercut at U=1.7..4.3; >=1.1mm side stock
    # remains at the narrowest lip region. Slide tunnel opens at Z=-12.5.
    channel=block(1.7,-(M.m3_nut_af_mm+M.nut_pocket_clearance_mm)/2,
                  -M.anchor_length_mm/2-.1,
                  M.nut_pocket_height_mm,
                  M.m3_nut_af_mm+M.nut_pocket_clearance_mm,
                  M.anchor_length_mm/2+3.5)
    key=key.cut(channel)
    key=key.cut(cq.Solid.makeCylinder(M.m3_clearance_mm/2,s.slot_depth+2,
                  cq.Vector(-1,0,0),cq.Vector(1,0,0)))
    return key.clean()

@lru_cache(maxsize=1)
def plate():
    """80mm face-bearing bracket with M3 holes at +/-30mm and midpoint guide."""
    s=replace(b4.S,mount_height=M.plate_length_mm,
              mount_hole_pitch=M.screw_pitch_mm,
              mount_hole_d=M.m3_clearance_mm,
              mount_cbore_d=M.counterbore_d_mm,
              mount_cbore_depth=M.counterbore_depth_mm)
    v=b4.b.rail_base(s)
    v=v.cut(b4.hex_pocket(7.2,3.2,(0,b4.P.first_pivot_y,-6)))
    v=b4.finish_mount(v.clean())
    for x in (-8.5,5.5):
        rib=(cq.Workplane('YZ').polyline([(-22,-5),(-6,-12),
             (-5,-12),(-5,-5)]).close().extrude(3).val().translate((x,0,0)))
        v=v.fuse(rib)
    # Unlike V010's three fragmented ribs, this central 22mm tongue remains
    # between both independent 25mm anchors, +/-30mm center.
    width=s.slot_mouth-2*s.slide_fit
    v=v.fuse(block(-width/2,-.2,-11,width,1.2,22))
    v=v.cut(cyl_z(12,10,0,-17,14.5))
    return v.clean()

@lru_cache(maxsize=1)
def nut_local():
    """Schematic steel M3 nut, oriented with flats across Y to enter tunnel."""
    af=M.m3_nut_af_mm
    radius=af/math.sqrt(3)
    points=[(0,radius),(af/2,radius/2),(af/2,-radius/2),
            (0,-radius),(-af/2,-radius/2),(-af/2,radius/2)]
    sh=cq.Workplane('YZ').polyline(points).close().extrude(M.m3_nut_height_mm).val()
    sh=sh.cut(cq.Solid.makeCylinder(1.5,M.m3_nut_height_mm+.2,
                       cq.Vector(-.1,0,0),cq.Vector(1,0,0)))
    return sh.clean()

@lru_cache(maxsize=8)
def anchor_installed(z):
    """Local key U positive inward; installed X=20-U, Y=10-V."""
    return anchor().rotate((0,0,0),(0,0,1),180).translate((20,10,z))

@lru_cache(maxsize=8)
def nut_installed(z):
    # Nut occupies U=1.8..4.2 inside the axial-loading channel.
    return nut_local().rotate((0,0,0),(0,0,1),180).translate((18.2,10,z))

@lru_cache(maxsize=8)
def bolt_installed(z):
    # Washer spans X=24.2..25.0 inside the M3 counterbore.
    # M3x10 runs X=25.0 down to X=15.0 (slot cavity bottom X=13.2).
    return b4.b.socket_cap_screw(3,M.m3_bolt_length_mm,5.5,3.0,2.5,
                         (25.0,10,z),'-x')

@lru_cache(maxsize=8)
def washer_installed(z):
    outer=b4.cyl(M.washer_od_mm/2,M.washer_thickness_mm,(24.2,10,z),(1,0,0))
    inner=b4.cyl(M.m3_clearance_mm/2,M.washer_thickness_mm+.2,
                 (24.1,10,z),(1,0,0))
    return outer.cut(inner).clean()

@lru_cache(maxsize=1)
def base_thumbwheel():
    """18mm printed M4 handwheel with a positively captured *steel nut*.

    Current M4 base bolt is reversed, fixed by its 7mm AF head in the
    existing plate hex recess. This wheel rotates a matching M4 nut.
    """
    d=M.base_wheel_d_mm
    s=cq.Workplane('XY').polygon(12,d).extrude(7).val()
    s=s.cut(cyl_z(2.15,7.4,0,0,-.2))
    s=s.cut(b4.hex_pocket(7.2,4.0,(0,0,3.0)))
    return s.clean()

@lru_cache(maxsize=1)
def stationary_base_bolt():
    """M4x25 shaft points upward; captured hex head seats in base z=-6..-3."""
    return b4.m4_bolt(25).rotate((0,0,0),(1,0,0),180).translate((0,-17,-3))

@lru_cache(maxsize=1)
def base_nut():
    return b4.m4_nut().translate((0,-17,18.5))

@lru_cache(maxsize=1)
def base_washer():
    body=cyl_z(4.4,.5,0,-17,15)
    return body.cut(cyl_z(2.2,.7,0,-17,14.9)).clean()
