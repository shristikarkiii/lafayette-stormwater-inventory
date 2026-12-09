"""Attribute rules for the inventory geodatabase (Arcade).

Calculation rules fill automatic fields when a feature is saved; constraint
rules refuse a save that breaks the data dictionary. build_gdb.py adds them.
Attribute rules live in the file geodatabase; ArcGIS Online hosted layers do
not run them, so the field form enforces the same requirements separately.
"""

# Database sequences: name -> start value
SEQUENCES = {"seq_inlet": 1, "seq_outfall": 1, "seq_channel": 1}

_FACILITYID = """
if (!IsEmpty($feature.FACILITYID)) {{ return $feature.FACILITYID; }}
return "{prefix}-" + Text(NextSequenceValue("{seq}"), "{fmt}");
"""

_STREETNAME = """
var streets = FeatureSetByName($datastore, "StreetCenterline",
                               ["FULL_STR_NAME"], true);
var near = Intersects(streets, Buffer($feature, 150, "feet"));
var best = null;
var bestDist = 1e9;
for (var s in near) {
    var d = Distance($feature, s, "feet");
    if (d < bestDist) { bestDist = d; best = s.FULL_STR_NAME; }
}
return best;
"""


def _required(fields):
    tests = " && ".join(f"!IsEmpty($feature.{f})" for f in fields)
    return f"return {tests};"


# (feature class, rule name, type, field or None, Arcade, triggers,
#  error number, error message)
RULES = [
    ("StormInlet", "Inlet ID", "CALCULATION", "FACILITYID",
     _FACILITYID.format(prefix="INL", seq="seq_inlet", fmt="0000"),
     "INSERT", None, None),
    ("StormOutfall", "Outfall ID", "CALCULATION", "FACILITYID",
     _FACILITYID.format(prefix="OUT", seq="seq_outfall", fmt="000"),
     "INSERT", None, None),
    ("OpenChannel", "Channel ID", "CALCULATION", "FACILITYID",
     _FACILITYID.format(prefix="CH", seq="seq_channel", fmt="000"),
     "INSERT", None, None),
    ("StormInlet", "Nearest street", "CALCULATION", "STREETNAME",
     _STREETNAME, "INSERT;UPDATE", None, None),
    ("StormInlet", "Inlet required fields", "CONSTRAINT", None,
     _required(["CONDITION", "DEBRIS", "STANDINGWATER", "DEFECT", "OWNER"]),
     "INSERT;UPDATE", 101,
     "Condition, debris, standing water, defect and owner are required."),
    ("StormInlet", "Lid label only for manholes", "CONSTRAINT", None,
     "if ($feature.INLETTYPE == 4) { return !IsEmpty($feature.LIDLABEL); }\n"
     "return IsEmpty($feature.LIDLABEL);",
     "INSERT;UPDATE", 102,
     "Manholes need a lid label; other inlet types must leave it empty."),
    ("StormOutfall", "Outfall required fields", "CONSTRAINT", None,
     _required(["MATERIAL", "CONDITION", "FLOW"]),
     "INSERT;UPDATE", 201, "Material, condition and flow are required."),
    ("OpenChannel", "Channel required fields", "CONSTRAINT", None,
     _required(["CHANNELTYPE", "CONDITION", "DEBRIS"]),
     "INSERT;UPDATE", 301, "Channel type, condition and debris are required."),
]
