# V011 — M3 captive-nut T-slot anchoring and serviceability

**Status:** CAD prototype. Actual extrusion fit, steel-nut retention, M3 bolt preload and FDM anchor strength are **unverified**. Nominal recovered 4040 cavity is not a certified extrusion drawing. Verify actual profile, insertion, FDM process direction, nut fit, M3 bolt engagement, clamping torque, and full printer clearance before use.

## Reason for revision

V010's M5 stations at Z=±15 mm intersected the usable tool envelope around the first M4 thumbwheel. A fixed 49 mm integral locating key prevented translation but did not replace metal T-nut clamps. V011 retains the articulation kinematics and instead moves both fastener stations outboard to Z=±30 mm along an 80 mm-long bracket.

## V011 constraints

| Feature | Value |
|---|---:|
| Rail profile | Photo-derived 4040, 6.20 mm mouth, 10.50 mm undercut head |
| Plate length | 80 mm along rail |
| Hole pitch | 60 mm, symmetric about original pivot datum |
| M3 clamp clearance holes | 3.4 mm |
| Counterbore diameter / depth | 7.5 / 2.0 mm |
| Midpoint locating tongue | 22 mm long, 1.0 mm nominal projection |
| Printed sliding anchor | 25 mm long, slot-matched undercut section |
| Steel M3 nut | 5.5 mm nominal across flats, 2.4 mm thick |
| Nut tunnel | 5.7 mm width, 2.6 mm depth, opens at one axial end |
| M3 fastener | M3x10 socket head plus steel washer |
| First M4 knob | 18 mm nominal OD |
| Base M4 bolt | M4x25 reversed; head fixed in the bracket's hex pocket |
| Rotating base knob | Hex pocket captures M4 steel nut, not free-turning bolt |

## Fastening mechanism

Each sliding anchor is printed as a single T-head with a transverse metal nut tunnel. The tunnel opens through one **axial end** of the anchor, not through the narrow outer slot mouth. Slide a standard steel M3 nut down the channel until aligned with the screw cross-hole. The nut's flats resist rotation, and the M3 bolt retains it axially. The printed anchor reacts clamp force against the two undercut slot shoulders, with the external washer bearing in the bracket counterbore.

**This configuration is end-loading, not a roll-in or drop-in T-nut.** It requires access to an extrusion end, or removal of the extrusion end cap, to install into the slot. The anchors must not be mistaken for metal T-nuts or used as certified structural machine restraints.

At the base articulation, the stationary M4 bolt head is held in the bracket's existing hex recess; the new 18 mm thumbwheel captures and directly rotates a steel M4 nut. Therefore the handwheel cannot turn independently of its driven steel nut without a mechanical fracture or loss of engagement. The other three legacy knobs retain their hex-head-driven bolts.

## Tool access

Two virtual screwdriver approach cylinders, radius 5.5 mm and 33.5 mm axial reach, begin outside the bracket outer face. Checks reject overlap with the compact base wheel, both articulated links and the wrist. The 60 mm pitch was chosen to create independent access regions on either side of the central pivot. The tool-envelope checks are **sampled static accessibility tests** and do not establish fingers/Allen-key access in every conceivable pose.

## Print setup and qualification

The active print BOM contains **12 objects and nine unique printed geometries**: two links, three original knobs, one new small knob, the camera shell, bezel, wrist, plate, and two sliding anchors. The Orca builder consumes the V011 STLs but does not run automatically without OrcaSlicer and the installed presets.

FDM slot anchors can creep, crack at layer interfaces or crush around the steel nut. Use a washer, conservative manual tightening and a separate camera safety tether for trials. PETG or a mechanically qualified filament is preferable to brittle PLA for load-bearing printed clamping, but **no material has been qualified here**. The M3 threaded nut supplies thread strength; it does not make the printed slot shoulders as strong as steel.

Retain V010 archival STEP/STL and 3MF assets. The new V011 components are accessible as individual STEP/STL plus the V011 assembly viewer and dedicated mechanical preview images.
