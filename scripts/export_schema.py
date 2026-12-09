"""Export the geodatabase schema (no data) to docs/schema as an XML workspace
document, so the design can be inspected or imported without running arcpy.

    propy scripts/export_schema.py
"""

import os
import sys
from pathlib import Path

import arcpy

ROOT = Path(__file__).resolve().parents[1]
GDB = ROOT / "data" / "stormwater.gdb"
OUT = ROOT / "docs" / "schema" / "stormwater_schema.xml"

if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    arcpy.management.ExportXMLWorkspaceDocument(
        str(GDB), str(OUT), "SCHEMA_ONLY", "BINARY", "METADATA")
    print(f"Wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")
    sys.stdout.flush()
    os._exit(0)  # arcpy can hang on interpreter exit
