"""Check that the attribute rules in data/stormwater.gdb fire as designed.

Copies the geodatabase to a temporary folder, tries to save valid and invalid
inlets there, and checks which saves the rules accept, refuse or fill in. The
repo's geodatabase is never edited. Run after build_gdb.py:

    propy scripts/test_rules.py
"""

import os
import shutil
import sys
import tempfile
from pathlib import Path

import arcpy

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "stormwater.gdb"

# A point near the middle of the study area (WGS84)
LON, LAT = -92.02925, 30.20915

FIELDS = ["SHAPE@", "INLETTYPE", "CONDITION", "DEBRIS", "STANDINGWATER",
          "DEFECT", "OWNER", "LIDLABEL"]

# (description, INLETTYPE, CONDITION, LIDLABEL, should save)
CASES = [
    ("curb opening, all fields", 1, 1, None, True),
    ("grate inlet, all fields", 2, 2, None, True),
    ("condition missing", 1, None, None, False),
    ("manhole without lid label", 4, 1, None, False),
    ("curb opening with lid label", 1, 1, 1, False),
    ("manhole with lid label", 4, 1, 1, True),
]


def try_insert(gdb, fc, row):
    try:
        with arcpy.da.Editor(gdb):
            with arcpy.da.InsertCursor(fc, FIELDS) as cur:
                cur.insertRow(row)
        return True
    except Exception as e:  # noqa: BLE001
        if "constraint rule" not in str(e):
            raise
        return False


def main():
    tmp = Path(tempfile.mkdtemp())
    gdb = str(tmp / SOURCE.name)
    shutil.copytree(SOURCE, gdb)
    fc = gdb + "/StormInlet"
    pt = arcpy.PointGeometry(arcpy.Point(LON, LAT),
                             arcpy.SpatialReference(4326))
    pt = pt.projectAs(arcpy.SpatialReference(3452))

    failures = 0
    for desc, itype, cond, lid, expected in CASES:
        saved = try_insert(gdb, fc, [pt, itype, cond, 0, 0, 0, 1, lid])
        ok = saved == expected
        failures += not ok
        verb = "saved" if saved else "refused"
        print(f"  {'ok  ' if ok else 'FAIL'} {desc}: {verb}")

    rows = list(arcpy.da.SearchCursor(fc, ["FACILITYID", "STREETNAME"]))
    for fid, street in rows:
        ok = fid.startswith("INL-") and len(fid) == 8 and bool(street)
        failures += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {fid} on {street}")
    ids = [fid for fid, _ in rows]
    if len(set(ids)) != len(ids):
        failures += 1
        print("  FAIL duplicate FACILITYID")

    shutil.rmtree(tmp, ignore_errors=True)
    print("All rule checks passed" if not failures
          else f"{failures} rule check(s) failed")
    return failures


if __name__ == "__main__":
    code = main()
    sys.stdout.flush()
    os._exit(1 if code else 0)  # arcpy can hang on interpreter exit
