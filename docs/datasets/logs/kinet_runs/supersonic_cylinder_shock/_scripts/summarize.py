"""One table row per (run, frame) from the JSON files of bow_shock_check.py (prototype).

Columns: the detector's largest two-neighbour pressure ratio at the front on rows 0, 30, 40, 60,
80 and 100 off the axis (mean of the rows above and below), the flagged reach off the axis (the
contiguous run of flagged front rows through the axis), the normal Mach number (front geometry)
where it ends, the flagged cells in the dataset's window, the stand-off, the nose pressure over
the pitot value and the max-slope thickness of pressure on the axis, in stored cells.

Usage: python summarize.py NAME=JSON ...
"""
import json
import sys

OFFS = (0, 30, 40, 60, 80, 100)
print("| run | frame | " + " | ".join(f"ratio {o}" for o in OFFS)
      + " | reach | Mn at end | flagged (window) | stand-off | nose/pitot | width |")
print("|" + "---|" * (len(OFFS) + 8))
for spec in sys.argv[1:]:
    name, path = spec.split("=", 1)
    for fr, r in json.load(open(path)).items():
        rows = r["rows"]
        def ratio(o):
            v = [rows[str(150 + s)]["rmax"] for s in {o, -o} if str(150 + s) in rows]
            return f"{sum(v) / len(v):.3f}" if v else "-"
        reach = r.get("reach_off_axis")
        mn = r.get("mn_geom_at_ends")
        print(f"| {name} | {fr} | " + " | ".join(ratio(o) for o in OFFS)
              + f" | {reach if reach else 'none'} | "
              + (f"{min(mn):.2f}" if mn else "-")
              + f" | {r['flagged_cells_window']} | {r['standoff_cells']:.1f} | "
              f"{r['nose_pressure'] / r['pitot']:.3f} | {r['max_slope_width_p']:.2f} |")
