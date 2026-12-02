# V012 — Localized front-loaded M3 hex pocket

**Status: current CAD design, physical qualification pending.** This design
corrects the V011 printed anchor's long longitudinal nut-entry tunnel. Actual
printer 4040 dimensions, wall thickness, printer-load safety and clamp preload
have **not** been physically qualified.

## Reason and critical geometry constraint

The V011 anchor uses a rectangular tunnel extending from the end of the
25 mm extrusion key into the bolt station, reducing continuous FDM material.
The V012 candidate uses a short six-sided recess around the cross-bolt station,
preserving the material toward both axial ends.

The earlier concept of loading a standard M3 nut from the **deep rear face**
cannot work with the existing recovered 4040 slot section: the nominal inner
flat is 5.0 mm, less than the nut's 5.5 mm AF. The present implementation
instead uses the **slot-mouth/front face**, with the narrow nut flats oriented
across Y and the hex corners along the extrusion Z axis.

| Variable | Nominal mm |
|---|---:|
| Anchor length | 25.0 |
| Steel M3 hex nut AF | 5.5 |
| Pocket AF | 5.7 |
| Pocket corner diameter | 6.58 |
| Steel nut thickness in U | 2.4 |
| Nut station in U | 1.8 to 4.2 |
| Pocket depth from front U | -0.25 to 4.45 |
| Slot depth, photo-derived | 6.8 |
| Key profile offset | 0.18 |
| Nominal residual *centerline* back ligament | 2.17 |
| M3 clearance hole | 3.4 |

The back ligament is a centerline estimate, **not** a measured minimum wall
thickness along the angled faces. Do not claim the entire anchor satisfies a
2.0 mm minimum wall requirement until a full geometric thickness audit passes.

## Assembly

1. With the anchor **outside the rail**, orient the steel hex nut with its
   opposed flats across the slot width. Push the nut from the *mouth-facing*
   surface into the hexagonal recess until its center lies under the M3 bore.
2. Keep the nut seated while inserting the complete anchor from an **open
   extrusion end**. This is not a drop-in / roll-in anchor.
3. Align the nut with the bracket's M3 hole, secure the plate and washer with
   an appropriately engaged M3 bolt, and verify it clamps without binding.
4. With the bracket installed, its inner face closes the entry aperture.
   The hex recess resists nut rotation and the printed shoulders bear preload.

**Physical gate**: measure the actual extrusion, nut AF and nut thickness with
calipers. Print a coupon and qualify sliding fit, nut insertion, clamping load,
thread engagement, layer orientation, bending, creep and machine vibration.
Prefer steel T-nuts for any safety-relevant attachment. Use a camera tether.

## Regression strategy

Run `python tests/test_v012_anchor_geometry.py` after installing
`requirements.txt`. It checks BREP solidity, actual nut/anchor intersections,
a stepped nut insertion sweep, restored axial stock, centerline back stock
and nominal rail interferences. It does **not** prove minimum wall thickness,
service torque, layer adhesion or mechanical strength.

V011 source and artifacts remain historical. V012 uses the inherited 80 mm bracket and 18 mm wheel. Do not label this prototype as physically qualified.

## Inherited assembly interfaces

The 80 mm bracket retains the 60 mm M3 screw pitch and 18 mm M4 base wheel. Physical fit, preload, fatigue and printed strength remain unverified.
