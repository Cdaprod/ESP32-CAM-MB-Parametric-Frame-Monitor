"""Render true CAD geometry rather than a synthetic illustration."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from . import vtk_renderer as renderer
from .assembly import components


def annotate(path,title,subtitle):
    im=Image.open(path).convert('RGB')
    draw=ImageDraw.Draw(im)
    font=renderer.font_path(False)
    bold=renderer.font_path(True)
    draw.rounded_rectangle((26,22,1720,143),radius=15,fill='#112838')
    draw.text((55,41),title,font=ImageFont.truetype(bold,28),fill='white')
    draw.text((55,103),subtitle,font=ImageFont.truetype(font,16),fill='#e2e9f0')
    draw.rounded_rectangle((26,1084,1730,1147),radius=11,fill='#162b3e')
    draw.text((55,1106),'V012 | HORIZONTAL 4040 | LEFT-SIDE MOUNT | FOUR COMPACT U-CLIPS | CAD REFERENCE ONLY',
              font=ImageFont.truetype(font,17),fill='white')
    im.save(path)


def render(root:Path):
    root=Path(root)
    target=root/'previews'
    target.mkdir(parents=True,exist_ok=True)
    renderer.annotate=annotate
    default=components()
    renderer.camera_scene(default,target/'v012_full_assembly.png',
        'V012 | UNIFIED FRAME-MONITOR ASSEMBLY',
        'Broad enclosure root, continuous wrist heel and gusseted pitch upright',
        (245,215,170),(22,65,19))
    renderer.camera_scene(default,target/'v012_cable_guides.png',
        'V012 | FOUR COMPACT OPEN U-CLIPS',
        'Alternating cable seats spaced 13 and 14 mm center-to-center',
        (162,230,124),(18,120,12),opacity={'4040_horizontal_reference':0})
    renderer.camera_scene(components(wrist=20),target/'v012_wrist_20_degrees.png',
        'V012 | INDEPENDENT WRIST YAW +20 DEGREES',
        'Wrist yaw preserved; cable follows the moving arm clips',
        (225,215,165),(20,72,19))

    # Isolated geometry-derived previews, not synthetic reference illustrations.
    from .geometry import first_arm,second_arm
    from . import parts as cad_parts,wrist as current_wrist,mount_v012
    from .primitives import cyl_y
    from .config import CONFIG as C
    arm1=first_arm()
    arm2=second_arm()
    c1=cyl_y(C.cable_diameter_mm/2,27,C.first_cable_x_mm,-47,C.first_cable_z_mm)
    c2=cyl_y(C.cable_diameter_mm/2,27,C.second_cable_x_mm,-82,C.second_cable_z_mm)
    renderer.camera_scene([('V010_first_arm',arm1,(.96,.51,.17),'printed'),
      ('USB_cable_reference',c1,(.07,.15,.24),'reference')],
      target/'v012_first_arm_isolated.png','V012 | FIRST ARM + U-CLIPS',
      'No long guide outriggers; cable beside moving arm',
      (78,-85,78),(-4,-34,15))
    renderer.camera_scene([('V010_second_arm',arm2,(.91,.54,.21),'printed'),
      ('USB_cable_reference',c2,(.07,.15,.24),'reference')],
      target/'v012_second_arm_isolated.png','V012 | SECOND ARM + U-CLIPS',
      'Maintains camera pitch axis; compact alternating retainers',
      (78,-115,78),(-4,-72,18))
    renderer.camera_scene([('V010_scalloped_thumbwheel',cad_parts.thumbwheel(),(.91,.65,.17),'printed')],
      target/'v012_thumbwheel.png','V012 | SCALLOPED HAND KNOB',
      'Original M4 captured nut and pivot datum retained',
      (45,-55,46),(0,0,3.5))
    renderer.camera_scene([('V010_relieved_camera_shell',current_wrist.shell(),(.13,.49,.61),'printed')],
      target/'v012_camera_shell.png','V012 | RELIEVED CAMERA SHELL',
      '14 mm leaf, deep rear-wall buttress and R1.5 root blend',
      (85,-190,90),(0,-105,25))
    renderer.camera_scene([('arm_1',arm1,(.95,.49,.19),'printed'),
      ('arm_2',arm2.translate((45,36,0)),(.91,.55,.24),'printed')],
      target/'v012_arm_pair.png','V012 | BOTH REVISED ARMS',
      'Rounded slots, continuous spine and four compact U-clips',
      (100,-115,80),(22,-48,13))

    # One inspection sheet follows the entire load path, with actual solids.
    import tempfile
    with tempfile.TemporaryDirectory() as temporary:
        panels=[('HOUSING ROOT',current_wrist.shell(),(85,-190,85),(4,-119,25)),
                ('WRIST HEEL',current_wrist.adapter(),(80,-170,55),(7,-111,-10)),
                ('PITCH UPRIGHT',arm2,(78,-115,78),(-4,-72,5)),
                ('EXTRUSION ROOT',mount_v012.plate(),(65,-85,55),(0,-10,0))]
        sheet=Image.new('RGB',(1760,1180),'white')
        for i,(title,shape,eye,look) in enumerate(panels):
            path=Path(temporary)/f'{i}.png'
            renderer.camera_scene([(title,shape,(.91,.49,.2),'printed')],path,
                'V012 | '+title,'Solid load-path reinforcement; physical load testing required',eye,look)
            with Image.open(path) as panel:
                sheet.paste(panel.resize((880,590)),((i%2)*880,(i//2)*590))
        sheet.save(target/'v012_load_path.png')

    # Dedicated true-CAD previews for the new serviceable mount.
    anchor=mount_v012.anchor()
    nut=mount_v012.nut_local().translate((mount_v012.NUT_FRONT_U_MM,0,0))
    renderer.camera_scene([
       ('V012_M3_printed_anchor',anchor,(.94,.60,.19),'printed'),
       ('M3_steel_hex_nut',nut,(.62,.67,.73),'hardware')],
       target/'v012_anchor_captive_nut.png',
       'V012 | M3 CAPTIVE-NUT SLIDING KEY',
       '25mm printed 4040 undercut anchor, localized front-loaded steel M3 hex pocket',
       (46,-65,49),(3,0,0))
    renderer.camera_scene([
       ('V011_extended_mount_plate',mount_v012.plate(),(.19,.30,.39),'printed')],
       target/'v012_extended_plate_rear.png',
       'V012 | EXTENDED PLATE | RAIL FACE',
       '80mm bracket | 60mm M3 station pitch | central 22mm guide',
       (82,72,100),(0,-7,0))
    renderer.camera_scene([
       ('V011_18mm_base_nut_thumbwheel',mount_v012.base_thumbwheel(),(.94,.64,.21),'printed'),
       ('M4_captive_nut',mount_v012.b4.m4_nut().translate((0,0,3)),(.72,.75,.77),'hardware')],
       target/'v012_base_nut_wheel.png',
       'V012 | 18MM BASE KNOB WITH M4 NUT',
       'The knob drives the steel nut; a captured stationary bolt cannot free-spin',
       (48,-55,46),(0,0,3.5))
    from . import wrist as installed
    from .validate import tool_envelopes
    assembly=components()
    access=[(f'M3_tool_access_{int(z)}',installed.install(cyl),(.09,.79,.37),'reference')
            for z,cyl in tool_envelopes().items()]
    renderer.camera_scene(assembly+access,target/'v012_tool_access_assembled.png',
       'V012 | OUTBOARD M3 TOOL ACCESS',
       'Real CAD geometry | screwdriver approach cylinders | 18mm base wheel',
       (245,215,170),(22,65,19),
       opacity={'4040_horizontal_reference':.20,**{n:.26 for n,*_ in access}})
