#!/usr/bin/env python3
"""Export separate V012 test-only STEP/STL without replacing active V011 release.

Usage: python src/build_v012_anchor.py --out /tmp/frame-monitor-v012
This never moves axes, installs firmware, or prints anything.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import cadquery as cq
import trimesh
from frame_monitor.mount_v012 import anchor, M, POCKET_AF_MM, POCKET_BACK_U_MM

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=Path("v012-candidate"))
    args=parser.parse_args()
    out=args.out.resolve()
    for sub in ("step","stl","docs"):
        (out/sub).mkdir(parents=True,exist_ok=True)
    part=anchor()
    assert part.isValid() and len(part.Solids())==1
    name="V012_M3_captive_hex_anchor"
    step=out/"step"/(name+".step")
    stl=out/"stl"/(name+".stl")
    cq.exporters.export(part,str(step))
    cq.exporters.export(part,str(stl),tolerance=.08,angularTolerance=.12)
    mesh=trimesh.load(stl,force="mesh")
    assert mesh.is_watertight and mesh.is_volume and mesh.body_count==1
    assert abs(mesh.volume/part.Volume()-1)<.005
    report={"revision":"V012","status":"CAD CANDIDATE ONLY",
            "part":name,"volume_mm3":round(part.Volume(),3),
            "anchor_length_mm":M.anchor_length_mm,
            "hex_pocket_af_mm":POCKET_AF_MM,
            "pocket_back_U_mm":POCKET_BACK_U_MM,
            "physical_fit":"UNVERIFIED",
            "mechanical_strength":"UNVERIFIED"}
    (out/"docs"/"v012_candidate.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
