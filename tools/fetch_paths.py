"""Walkable paths from OpenStreetMap (park paths, council walkways, bush tracks, steps), for
families to build their own trails in the app by tapping along them.

Ways are split wherever two paths meet, so every line in the output runs from one junction (or
dead end) to the next. The app joins lines that share an end point into a network and finds the
way between the points a family taps."""

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

from shapely.geometry import LineString

OVERPASS = "https://overpass-api.de/api/interpreter"
USER_AGENT = "WildTimeMaps/1.0 (non-commercial family nature app; https://github.com/kpwithers/wild-time-maps)"

# Path kinds people walk on. Footpaths beside roads (sidewalks, crossings) are left out.
KINDS = "path|footway|track|steps|bridleway|pedestrian"
SKIP_FOOTWAY = "sidewalk|crossing|traffic_island|access_aisle"


def overpass(query):
    body = urllib.parse.urlencode({"data": query}).encode()
    request = urllib.request.Request(OVERPASS, data=body, headers={"User-Agent": USER_AGENT})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=600) as response:
                return json.load(response)
        except Exception as error:  # noqa: BLE001
            print(f"  retry {attempt + 1}: {error}", file=sys.stderr)
            time.sleep(20 * (attempt + 1))
    raise RuntimeError("Overpass request failed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bbox", required=True, help="west,south,east,north")
    parser.add_argument("--out", default="paths.geojson")
    parser.add_argument("--simplify-m", type=float, default=1.5, help="simplify tolerance in metres")
    args = parser.parse_args()
    west, south, east, north = (float(v) for v in args.bbox.split(","))
    box = f"{south},{west},{north},{east}"

    query = f"""
    [out:json][timeout:500][maxsize:1073741824];
    way["highway"~"^({KINDS})$"]["area"!="yes"]["access"!~"^(private|no)$"]["footway"!~"^({SKIP_FOOTWAY})$"]({box});
    out body geom;
    """
    data = overpass(query)
    ways = [e for e in data.get("elements", []) if e.get("type") == "way" and e.get("geometry")]
    print(f"{len(ways)} ways from OpenStreetMap")

    # A node used by more than one way, or twice by one way, is a junction.
    uses = Counter()
    for w in ways:
        uses.update(w["nodes"])

    tol = args.simplify_m / 111_000  # degrees, roughly
    features = []
    for w in ways:
        tags = w.get("tags", {})
        name = tags.get("name", "")
        kind = tags.get("highway", "path")
        nodes, geom = w["nodes"], w["geometry"]
        start = 0
        for i in range(1, len(nodes)):
            if i == len(nodes) - 1 or uses[nodes[i]] > 1:
                points = [(g["lon"], g["lat"]) for g in geom[start:i + 1]]
                if len(points) >= 2:
                    line = LineString(points).simplify(tol)  # keeps both end points
                    coords = [[round(x, 6), round(y, 6)] for x, y in line.coords]
                    props = {"k": kind}
                    if name:
                        props["n"] = name
                    features.append({"type": "Feature", "properties": props,
                                     "geometry": {"type": "LineString", "coordinates": coords}})
                start = i

    out = Path(args.out)
    out.write_text(json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False,
                              separators=(",", ":")), encoding="utf-8")
    named = sum(1 for f in features if "n" in f["properties"])
    print(f"Saved {len(features)} path sections ({named} named, {out.stat().st_size / 1e6:.2f} MB) to {out}")


if __name__ == "__main__":
    main()
