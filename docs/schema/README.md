# Schema export

`stormwater_schema.xml` is an Esri XML workspace document holding the
geodatabase design with no features: domains, feature classes, subtypes,
attachments, the relationship class and the attribute rules. It is
regenerated with `propy scripts/export_schema.py` after `build_gdb.py`.

To recreate the empty geodatabase in ArcGIS Pro without running the scripts:
create a file geodatabase, then **Import XML Workspace Document** with
"Schema only". The XML format does not store database sequences, so create
`seq_inlet`, `seq_outfall` and `seq_channel` (start 1, increment 1) with
**Create Database Sequence** before adding features. `build_gdb.py` does
all of this in one step.
