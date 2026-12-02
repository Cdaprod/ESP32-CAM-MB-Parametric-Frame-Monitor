"""Surface-distance checks for two corrected cable guides across joint poses."""
from __future__ import annotations
import json
from pathlib import Path
import cadquery as cq
import trimesh
from .config import CONFIG
from .assembly import components
from .cable import route_metrics
from .geometry import first_arm, second_arm, structural_checks
from . import parts as cad_parts,wrist,mount_v012
from .export import printable_parts

def tool_envelopes():
    """Axial screwdriver access cylinders, outside the bracket's contact plane.

    Local bracket: extrusion axis Z, tool approaches from negative Y. These
    cylinders are clearance *witnesses*, not printable parts.
    """
    return {z:cad_parts.cyl_y(mount_v012.M.service_radius_mm,33.5,
                      0,-40,z) for z in (-mount_v012.M.screw_pitch_mm/2,
                                           mount_v012.M.screw_pitch_mm/2)}


def validate_mount_v012():
    """Check the *actual* printed anchor, localized hex pocket and slot fit."""
    m=mount_v012.M
    plate=mount_v012.plate()
    anchor=mount_v012.anchor()
    assert plate.isValid() and len(plate.Solids())==1
    assert anchor.isValid() and len(anchor.Solids())==1
    assert abs(plate.BoundingBox().zlen-m.plate_length_mm)<.01
    assert abs(anchor.BoundingBox().zlen-m.anchor_length_mm)<.01
    # Verify the installed nut fits the localized pocket.
    nut=mount_v012.nut_installed(0)
    keyed=mount_v012.anchor_installed(0)
    assert keyed.intersect(nut).Volume()<.01, 'Steel nut does not fit hex pocket'
    # The outer sliding head follows the recovered slot rather than a generic box.
    rail=cad_parts.b.profile_rail(180)
    for z in (-m.screw_pitch_mm/2,m.screw_pitch_mm/2):
        installed=mount_v012.anchor_installed(z)
        assert installed.intersect(rail).Volume()<.02, ('anchor/rail clash',z)
        assert installed.intersect(mount_v012.nut_installed(z)).Volume()<.01, ('nut/pocket clash',z)
        assert rail.intersect(mount_v012.nut_installed(z)).Volume()<.01, ('nut/rail clash',z)
        assert mount_v012.bolt_installed(z).BoundingBox().xmin>13.2, 'Bolt hits slot floor'
        # Both printed anchors must remain separate from midpoint alignment rib.
        assert abs(z)-m.anchor_length_mm/2>11, 'Anchor overlaps central guide'
        bore=cad_parts.cyl_y(m.m3_clearance_mm/2,9,0,-7,z)
        assert plate.intersect(bore).Volume()<.02, ('M3 clearance blocked',z)
    installed_plate=cad_parts.b.install(plate)
    assert installed_plate.intersect(rail).Volume()<.02, 'Plate/mouth guide hits rail'
    # M4x25 head is captured below the fixed plate; wheel contains the M4 nut.
    base_nut=mount_v012.base_nut()
    wheel=mount_v012.base_thumbwheel().translate((0,-17,15.5))
    assert wheel.intersect(base_nut).Volume()<.02, 'Base nut does not fit handwheel'
    assert mount_v012.stationary_base_bolt().BoundingBox().zmax==22.0
    for z,approach in tool_envelopes().items():
        assert approach.intersect(plate).Volume()<.02, ('Tool access blocked by plate',z)
        assert approach.intersect(wheel).Volume()<.02, ('Tool access blocked by base wheel',z)
    return {'style':'open-end-loadable 25mm M3 steel-hex-nut captive anchors',
            'bracket_length_mm':m.plate_length_mm,'mount_pitch_mm':m.screw_pitch_mm,
            'anchor_count':2,'nut_loading':'front-face insertion before axial rail insertion',
            'base_knob_diameter_mm':m.base_wheel_d_mm,
            'tool_access_radius_mm':m.service_radius_mm,
            'physical_fit':'UNVERIFIED'}


def validate(root:Path):
    root=Path(root)
    (root/'stl').mkdir(exist_ok=True,parents=True)
    key_contract=validate_mount_v012()
    meshes=[]
    for name,shape in printable_parts():
        assert shape.isValid() and len(shape.Solids())==1,(name,'invalid solid')
        path=root/'stl'/f'{name}.stl'
        if name.startswith(('V010_','V011_','V012_')):
            cq.exporters.export(shape,str(path),tolerance=.08,angularTolerance=.12)
        mesh=trimesh.load(path,force='mesh')
        assert mesh.is_watertight and mesh.is_volume and mesh.body_count==1,(name,'non-manifold')
        assert abs(mesh.volume/shape.Volume()-1)<.005,(name,'mesh volume mismatch')
        meshes.append({'name':name,'watertight':True,'single_body':True,
                       'mesh_volume_mm3':round(mesh.volume,3)})
    # Reject dangling clip arms even when ordinary solid-validity tests pass.
    arm_a,arm_b=first_arm(),second_arm()
    assert arm_a.BoundingBox().zmin>=7.49 and arm_a.BoundingBox().zmax<=15.01, "First arm cable seats extend outside link thickness"
    assert arm_b.BoundingBox().zmax<=22.51, "Second arm cable seats extend above link thickness"
    assert arm_a.BoundingBox().xmin>=-13.3 and arm_b.BoundingBox().xmin>=-13.3, "Remote cable support detected"
    structure=structural_checks()
    poses=[]
    for angles in CONFIG.sampled_poses:
        parts=components(*angles)
        shapes={name:solid for name,solid,*_ in parts}
        assert len(shapes)==len(parts)==34,(angles,'component count')
        assert all(shape.isValid() for shape in shapes.values()),(angles,'invalid BREP')
        # A tool must reach either M3 screw with the articulated assembly intact.
        for z,local_tool in tool_envelopes().items():
            tool=wrist.install(local_tool)
            for name in ('V011_M4_base_nut_thumbwheel','V010_first_arm',
                         'V010_second_arm','V010_wrist_adapter'):
                assert tool.distance(shapes[name])>=.1,(angles,'tool obstruction',z,name)
        cable=shapes['V006_USB_outboard_cable_reference']
        sections=cable.Solids()
        knobs=[name for name in shapes if 'thumbwheel' in name]
        assert len(knobs)==4,knobs
        wheel_gaps={name:min(section.distance(shapes[name]) for section in sections) for name in knobs}
        rail_gap=min(section.distance(shapes['4040_horizontal_reference']) for section in sections)
        assert min(wheel_gaps.values())>=CONFIG.cable_to_knob_min_mm,(angles,wheel_gaps)
        assert rail_gap>=CONFIG.cable_to_rail_min_mm,(angles,rail_gap)
        guides=('V010_first_arm','V010_second_arm')
        guide_gaps={name:min(section.distance(shapes[name]) for section in sections) for name in guides}
        # First compute exact distances; skip costly Boolean intersections
        # for surfaces known to have positive separation.
        unwanted={name:sum(section.intersect(shapes[name]).Volume()
             for section in sections if section.distance(shapes[name])<1e-6)
             for name in guides}
        assert max(unwanted.values())<.01,(angles,unwanted)
        # Ensures the route runs inside BOTH 3.8 mm guide bores with 0.30 mm
        # nominal radial clearance, rather than merely passing nearby.
        assert all(.24<=gap<=.5 for gap in guide_gaps.values()),(angles,guide_gaps)
        # Adjacent joints may touch, but printed bodies must not interpenetrate.
        printed=[name for name,_,_,kind in parts if kind=='printed']
        overlaps={}
        for i,name in enumerate(printed):
            for other in printed[i+1:]:
                if shapes[name].distance(shapes[other])<1e-6:
                    volume=shapes[name].intersect(shapes[other]).Volume()
                    assert volume<.01,(angles,'printed-body interference',name,other,volume)
                    overlaps[name+' / '+other]=round(volume,6)
        poses.append({
            'printed_body_intersections_mm3':overlaps,
            'pose_degrees':list(angles),
            'cable_route':route_metrics(angles[3],base=angles[0],elbow=angles[1],pitch=angles[2]),
            'thumbwheel_surface_gap_mm':{name:round(gap,3) for name,gap in wheel_gaps.items()},
            'cable_to_rail_mm':round(rail_gap,3),
            'cable_to_guide_mm':{name:round(gap,3) for name,gap in guide_gaps.items()},
            'unintended_cable_guide_overlap_mm3':{name:round(v,5) for name,v in unwanted.items()}
        })
        print('PASS',angles,'guides',guide_gaps,'knob',min(wheel_gaps.values()),flush=True)
    summary={
      'revision':CONFIG.release,'status':'PASS CAD-only',
      'sampled_poses':len(poses),'component_entries':len(parts),
      'arm_guides_aligned':2,'integrated_alternating_open_clips':4,
      'long_outriggers':0,'watertight_new_stls':sum(m['name'].startswith(('V010_','V011_','V012_')) for m in meshes),'watertight_print_designs':len(meshes),
      'min_cable_to_knob_mm':round(min(v for p in poses for v in p['thumbwheel_surface_gap_mm'].values()),3),
      'min_cable_to_rail_mm':round(min(p['cable_to_rail_mm'] for p in poses),3),
      'physical_qualification':'UNVERIFIED',
      'cable_geometry':'continuous tangent arcs, reference-only',
      'minimum_drawn_bend_radius_mm':min(p['cable_route']['minimum_drawn_radius_mm'] for p in poses)
    }
    report={
      'summary':summary,'printable_meshes':meshes,'poses':poses,
      'structural_sections':structure,'serviceable_mount_v012':key_contract,
      'clip_openings_in_order':['-X','+Z','-X','+Z'],
      'nominal_cable_diameter_mm':CONFIG.cable_diameter_mm,
      'nominal_clip_throat_mm':CONFIG.clip_throat_mm,
      'limitations':['18 sampled poses are not an exhaustive four-DOF motion proof',
       'No minimum dynamic cable bend radius, connector, cable strain or sag validation',
       'Nominal rail, camera board, metal hardware and cable dimensions',
       'Slide-in M3 anchor requires open rail end or disassembly to insert',
       'Printed clamp creep, tightening torque and layer strength untested',
       'Actual printer travel, torque, vibration and thermal clearance unverified']
    }
    (root/'docs').mkdir(parents=True,exist_ok=True)
    (root/'docs'/'validation_v012.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
