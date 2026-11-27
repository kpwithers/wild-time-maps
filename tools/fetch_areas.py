"""Named area outlines (parks, reserves, protected areas, beaches) from OpenStreetMap via the
Overpass API. The app uses these to turn a GPS position into an area name on the phone,
so exact coordinates never need to be stored."""

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import osm2geojson
from shapely.geometry import mapping, shape

OVERPASS = "https://overpass-api.de/api/interpreter"
USER_AGENT = "WildTimeMaps/1.0 (non-commercial family nature app; https://github.com/kpwithers/wild-time-maps)"


def overpass(query):
    body = urllib.parse.urlencode({"data": query}).encode()
    request = urllib.request.Request(OVERPASS, data=body, headers={"User-Agent": USER_AGENT})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                return json.load(response)
        except Exception as error:  # noqa: BLE001
            print(f"  retry {attempt + 1}: {error}", file=sys.stderr)
            time.sleep(15 * (attempt + 1))
    raise RuntimeError("Overpass request failed")


def kind_of(tags):
    if tags.get("natural") == "beach":
        return "beach"
    if tags.get("boundary") == "protected_area" or tags.get("leisure") == "nature_reserve":
        return "reserve"
    return "park"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bbox", required=True, help="west,south,east,north")
    parser.add_argument("--out", default="areas.geojson")
    args = parser.parse_args()
    west, south, east, north = (float(v) for v in args.bbox.split(","))
    box = f"{south},{west},{north},{east}"

    query = f"""
    [out:json][timeout:240];
    (
      way["leisure"~"^(park|nature_reserve)$"]["name"]({box});
      relation["leisure"~"^(park|nature_reserve)$"]["name"]({box});
      way["boundary"="protected_area"]["name"]({box});
      relation["boundary"="protected_area"]["name"]({box});
      way["natural"="beach"]["name"]({box});
      relation["natural"="beach"]["name"]({box});
    );
    out geom;
    """
    data = overpass(query)
    collection = osm2geojson.json2geojson(data)

    areas = {}
    for feature in collection.get("features", []):
        geometry = feature.get("geometry") or {}
        if geometry.get("type") not in ("Polygon", "MultiPolygon"):
            continue
        tags = (feature.get("properties") or {}).get("tags", {})
        name = tags.get("name")
        if not name:
            continue
        geom = shape(geometry).buffer(0).simplify(0.00005, preserve_topology=True)
        if geom.is_empty:
            continue
        key = (name, kind_of(tags))
        # Keep the larger outline if OSM has more than one with the same name and kind.
        if key not in areas or geom.area > areas[key].area:
            areas[key] = geom

    features = []
    for (name, kind), geom in sorted(areas.items(), key=lambda kv: kv[1].area):
        features.append({
            "type": "Feature",
            "properties": {"name": name, "kind": kind, "size": round(geom.area * 1e6, 3)},
            "geometry": mapping(geom),
        })
    out = Path(args.out)
    out.write_text(json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False),
                   encoding="utf-8")
    print(f"Saved {len(features)} named areas ({out.stat().st_size / 1e6:.2f} MB) to {out}")
    print("Largest:", ", ".join(f["properties"]["name"] for f in features[-8:]))


if __name__ == "__main__":
    main()
