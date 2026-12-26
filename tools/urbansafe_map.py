"""Draw img/urbansafe-map.svg from the UrbanSafe crime data.

Usage: python3 tools/urbansafe_map.py path/to/updated_crime_data.csv
(The CSV is in github.com/svazirani/MadData-25-Urban-Safe-.)
Each dot is a grid cell; bigger and brighter where there were more reports.
"""
import collections, csv, math, sys

pts = []
for r in csv.DictReader(open(sys.argv[1])):
    try:
        lo, la = float(r["Longitude"]), float(r["Latitude"])
    except ValueError:
        continue
    if -88.0 < lo < -87.5 and 41.6 < la < 42.05:
        pts.append((lo, la))

step = 0.0055                      # degrees of latitude per cell
k = math.cos(math.radians(41.84))  # shrink longitude so the map isn't stretched
lomin = min(p[0] for p in pts)
lamax = max(p[1] for p in pts)
cnt = collections.Counter((int((lo - lomin) * k / step), int((lamax - la) / step)) for lo, la in pts)
W = max(i for i, _ in cnt) + 1
H = max(j for _, j in cnt) + 1
s = 6
cap = sorted(cnt.values())[int(len(cnt) * 0.98)]

out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W*s} {H*s}">'
       '<rect width="100%" height="100%" fill="#1f2458"/><g fill="#f6c453">']
for (i, j), c in sorted(cnt.items()):
    v = min(1, c / cap)
    out.append(f'<circle cx="{i*s+s//2}" cy="{j*s+s//2}" r="{0.6+2.3*math.sqrt(v):.1f}" opacity="{0.22+0.78*v:.2f}"/>')
out.append("</g></svg>")
open("img/urbansafe-map.svg", "w").write("".join(out))
print(f"{len(pts)} points, {len(cnt)} cells")
