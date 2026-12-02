"""V011 serviceable 4040 mount: printable M3 captive-nut sliding anchors.

All measurements are nominal reference geometry from the existing V5 4040
cavity, not a manufacturer-qualified extrusion or tested printed clamp.
The thread is provided by an ordinary steel ISO M3 hex nut.
"""
from __future__ import annotations
from dataclasses import dataclass
import math
import cadquery as cq
from . import parts as legacy
from .primitives import block, cyl_y

@dataclass(frozen=True)
class MountSpec:
    plate_length_mm: float = 80.0
    screw_pitch_mm: float = 60.0
    m3_clearance_mm: float = 3.4
    m3_nut_af_mm: float = 5.5
    nut_pocket_clearance_mm: float = .2
    m3_nut_height_mm: float = 2.4
    nut_pocket_depth_mm: float = 2.6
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

def anchor():
    """Positive captive hex pocket in inward-facing end of 25 mm slide.

    The M3 nut is inserted from an *axial end* of the slot key after printing:
    the hex pocket is recessed from the inward face along the bolt axis, and
    remains enclosed by the undercut T-head when installed. Verify that the
    real extrusion cavity admits this hardware before printing.
    """
    s=legacy.S
    if M.anchor_length_mm>=M.screw_pitch_mm-M.anchor_length_mm:
        # Adjacent sliders never touch at the nominal pitch.
        pass
    # Recovered V5 key, centered on axis, recessed 0.3 mm from the rail face.
    # V5 head follows slot undercuts; it is a *sliding* fastener, not a locating rib.
    from dataclasses import replace
    from .primitives import v5_key
    spec=replace(s,slide_fit=M.anchor_slot_clearance_mm,
                 tongue_recess=M.anchor_face_recess_mm)
    key=v5_key(spec,M.anchor_length_mm)
    # V5's local U is depth into rail. A screw passes along U. Hex pocket
    # on the inward (-U) side is kept as a blind seat so the nut cannot rotate.
    # The opening is on the rail-side (+U) to allow hex-nut insertion from
    # the open rail cavity before the key is slid into the channel.
    af=M.m3_nut_af_mm+M.nut_pocket_clearance_mm
    hex_radius=af/math.sqrt(3)
    pocket=cq.Workplane('YZ').polygon(6,hex_radius*2).extrude(M.nut_pocket_depth_mm).val()
    pocket=pocket.translate((s.slot_depth-M.anchor_slot_clearance_mm-M.nut_pocket_depth_mm,0,0))
    key=key.cut(pocket)
    key=key.cut(cq.Solid.makeCylinder(M.m3_clearance_mm/2,s.slot_depth+2,
                cq.Vector(-1,0,0),cq.Vector(1,0,0)))
    return key.clean()

def plate():
    """Extended rail-bearing base, central pivot unaffected."""
    s=legacy.S
    # Existing V010 mount root, with old M5 stations surgically patched by
    # rebuilding from the original rail base before finishing, not filling holes.
    from dataclasses import replace
    v=legacy.b.rail_base(replace(s,mount_height=M.plate_length_mm,
                               mount_hole_pitch=M.screw_pitch_mm,
                               mount_hole_d=M.m3_clearance_mm,
                               mount_cbore_d=M.counterbore_d_mm,
                               mount_cbore_depth=M.counterbore_depth_mm))
    v=v.cut(legacy.hex_pocket(7.2,3.2,(0,legacy.P.first_pivot_y,-6)))
    # Central root reinforcement from V010, preserved without the old integral
    # locating ribs, which would interfere with independently sliding anchors.
    for x in (-8.5,5.5):
        rib=(cq.Workplane('YZ').polyline([(-22,-5),(-6,-12),
                 (-5,-12),(-5,-5)]).close().extrude(3).val().translate((x,0,0)))
        v=v.fuse(rib)
    # Add a narrow mouth-locating tongue between the two independent anchors.
    # This shallow guide never replaces the load-bearing steel M3 nuts.
    width=s.slot_mouth-2*s.slide_fit
    v=v.fuse(block(-width/2,-.2,-11,width,1.2,22))
    v=v.cut(legacy.cyl_z(12,10,0,-17,14.5))
    return v.clean()

def bolt(station):
    """M3 socket screw nominally oriented toward extrusion."""
    z=station
    return legacy.b.socket_cap_screw(3,M.m3_bolt_length_mm,5.5,3.0,2.5,
            (23.8,10,z),'-x')

def washer(station):
    # Contact plane at X=24.0; washer under M3 head on outside of bracket.
    z=station
    shell=legacy.cyl(M.washer_od_mm/2,M.washer_thickness_mm,
                  (24.0,10,z),(1,0,0))
    bore=legacy.cyl(M.m3_clearance_mm/2,M.washer_thickness_mm+.2,
                  (23.9,10,z),(1,0,0))
    return shell.cut(bore).clean()

def nut(station):
    af=M.m3_nut_af_mm
    shape=cq.Workplane('YZ').polygon(6,2*af/math.sqrt(3)).extrude(M.m3_nut_height_mm).val()
    shape=shape.cut(cq.Solid.makeCylinder(1.5,M.m3_nut_height_mm+.2,
                                        cq.Vector(-.1,0,0),cq.Vector(1,0,0)))
    # V5 anchor U + inward transforms to global -X; pocket is near x=14.
    return shape.translate((14,10,station)).clean()

def anchor_installed(station):
    # Legacy v5 transform maps positive local U toward negative global X.
    return anchor().rotate((0,0,0),(0,0,1),180).translate((20,10,station))
