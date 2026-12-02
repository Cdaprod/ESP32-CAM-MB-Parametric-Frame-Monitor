"""V011 active four-joint assembly with serviceable M3 rail clamping."""
from . import parts as b4
from . import wrist as legacy
from . import mount_v011 as mount
from .geometry import first_arm, second_arm
from .cable import cable_reference


def _install(shape, pose):
    routine = getattr(legacy, "installed", None) or legacy.install
    return routine(shape, pose)


def _rail_installed(shape):
    """Install a part already in the legacy 4040 rail reference frame."""
    return legacy.left_side(b4.horizontal(shape))


def components(base=30, elbow=-30, pitch=12, wrist=0, with_cable=True):
    previous=(b4.P.yaw_deg,b4.P.elbow_deg,b4.P.camera_pitch_deg)
    try:
        if 'base_deg' in legacy.components.__code__.co_varnames:
            parts=legacy.components(base_deg=base,elbow_deg=elbow,
                                    pitch_deg=pitch,wrist_deg=wrist,with_cable=with_cable)
        else:
            parts=legacy.components(base,elbow,pitch,wrist)
        for key,value in zip(('yaw_deg','elbow_deg','camera_pitch_deg'),(base,elbow,pitch)):
            object.__setattr__(b4.P,key,value)
        replacements={'V004_first_arm':('V010_first_arm',first_arm(),b4.pose_one),
                      'V004_second_arm':('V010_second_arm',second_arm(),b4.pose_two)}
        result=[]
        omitted={'V004_recessed_alignment_key',
                 'M5_metal_tnut_left','M5_metal_tnut_right',
                 'M5x8_fastener_1','M5x8_fastener_2'}
        for name,shape,color,kind in parts:
            if name in omitted:
                continue
            if name=='V004_mount_plate':
                name='V011_extended_mount_plate'
                shape=_install(mount.plate(),lambda s:s)
            if name=='M4_thumbwheel_base_roll':
                name='V011_M4_base_nut_thumbwheel'
                shape=_install(mount.base_thumbwheel().translate((0,-17,15.5)),lambda s:s)
            if name=='M4_bolt_base_roll':
                name='M4x25_base_captured_bolt'
                shape=_install(mount.stationary_base_bolt(),lambda s:s)
            if name=='M4_captive_hex_nut_base_roll':
                name='M4_captive_nut_in_base_wheel'
                shape=_install(mount.base_nut(),lambda s:s)
            if name=='V006_wrist_adapter':
                name='V010_wrist_adapter'
            if name=='V006_camera_shell':
                name='V010_relieved_camera_shell'
            if name=='V006_USB_outboard_cable_reference':
                shape=cable_reference(wrist)
            if name in replacements:
                name,local,pose=replacements[name]
                shape=_install(local,pose)
            result.append((name,shape,color,kind))
        result.append(('M4_base_thrust_washer',_install(mount.base_washer(),lambda s:s),
                       (.73,.74,.76),'hardware'))
        for suffix,z in (('negative',-mount.M.screw_pitch_mm/2),
                         ('positive',mount.M.screw_pitch_mm/2)):
            result.extend((
              (f'V011_M3_slide_anchor_{suffix}',_rail_installed(mount.anchor_installed(z)),
                 (.91,.60,.16),'printed'),
              (f'M3_captive_nut_{suffix}',_rail_installed(mount.nut_installed(z)),
                 (.75,.76,.78),'hardware'),
              (f'M3x10_mount_bolt_{suffix}',_rail_installed(mount.bolt_installed(z)),
                 (.72,.73,.76),'hardware'),
              (f'M3_mount_washer_{suffix}',_rail_installed(mount.washer_installed(z)),
                 (.77,.79,.82),'hardware'),
            ))
        return result
    finally:
        for key,value in zip(('yaw_deg','elbow_deg','camera_pitch_deg'),previous):
            object.__setattr__(b4.P,key,value)
