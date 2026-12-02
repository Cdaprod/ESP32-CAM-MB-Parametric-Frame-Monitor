"""CAD-only V012 localized captive nut test. Does not qualify printed strength."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import cadquery as cq
from frame_monitor import mount_v011 as old
from frame_monitor import mount_v012 as new


def approximate_volume(solid):
    return round(solid.Volume(), 3)


anchor = new.anchor()
nut = new.nut_local().translate((new.NUT_FRONT_U_MM, 0, 0))
assert anchor.isValid() and len(anchor.Solids()) == 1
assert abs(anchor.BoundingBox().zlen - new.M.anchor_length_mm) < .01
assert new.POCKET_AF_MM == 5.7
assert new.POCKET_BACK_U_MM - new.NUT_BACK_U_MM >= .2

# Exact nut solid must fit into the localized recess.
assert anchor.intersect(nut).Volume() < .01, "Hex steel nut overlaps printed anchor"

# Along the actual insertion path, nut passes from U<0 through the mouth.
for x in (-3, -2, -1, 0, .5, 1, 1.4, new.NUT_FRONT_U_MM):
    inserted = new.nut_local().translate((x, 0, 0))
    assert anchor.intersect(inserted).Volume() < .01, (
        "Nut face-insertion sweep is blocked", x)

# Recess must terminate locally; do not weaken the whole length as in V011.
for z in (-10, -7, 7, 10):
    assert anchor.isInside(cq.Vector(2.6, 0, z), 1e-5), (
        "Uncut shoulder stock missing", z)

# The centerline is intentionally drilled; sample solid material adjacent to the bore.\n# A back ligament remains from U=4.45 towards the slot floor.
for x in (4.65, 5.0, 5.5, 6.0):
    assert anchor.isInside(cq.Vector(x, 2.0, 0), 1e-5), (
        "Back load-bearing ligament missing", x)

# Material is restored relative to the V011 axial loading channel.
assert anchor.Volume() > old.anchor().Volume() + 15, (
    "Anchor volume was not increased", approximate_volume(anchor),
    approximate_volume(old.anchor()))

# Keep both load paths and installed nut/rail interference checks.
rail = old.b4.b.profile_rail(180)
for z in (-new.M.screw_pitch_mm / 2, new.M.screw_pitch_mm / 2):
    installed = new.anchor_installed(z)
    installed_nut = new.nut_installed(z)
    assert installed.intersect(rail).Volume() < .02, ("Rail clash", z)
    assert installed.intersect(installed_nut).Volume() < .01, ("Nut clash", z)
    assert installed_nut.intersect(rail).Volume() < .01, ("Nut-to-rail clash", z)

print("PASS V012 localized 6-sided hex pocket; axial stock restored; nominal rail clearance")
print("V011 mm3:", approximate_volume(old.anchor()), "V012 mm3:", approximate_volume(anchor))
