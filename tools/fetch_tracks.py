"""Download walking tracks inside the bounding box from the Herenga ā Nuku National Tracks
and Trails dataset (pilot), via its public ArcGIS FeatureServer, as one GeoJSON file."""

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

SERVICE = "https://services2.arcgis.com/b5ADKIcWivL5vNaV/ArcGIS/rest/services/National_Tracks_Dataset_Pilot/FeatureServer"
USER_AGENT = "WildTimeMaps/1.0 (non-commercial family nature app; https://github.com/kpwithers/wild-time-maps)"
PAGE = 1000


def get_json(url, params):
    full = f"{url}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(full, headers={"User-Agent": USER_AGENT})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return json.load(response)
        except Exception as error:  # noqa: BLE001
            print(f"  retry {attempt + 1}: {error}", file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"Request failed: {full}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bbox", required=True, help="west,south,east,north")
    parser.add_argument("--out", default="tracks.geojson")
    args = parser.parse_args()
    west, south, east, north = (float(v) for v in args.bbox.split(","))

    service = get_json(SERVICE, {"f": "json"})
    layers = service.get("layers", [])
    print("Layers:", [(layer["id"], layer["name"]) for layer in layers])

    features = []
    for layer in layers:
        offset = 0
        while True:
            data = get_json(f"{SERVICE}/{layer['id']}/query", {
                "where": "1=1",
                "geometry": f"{west},{south},{east},{north}",
                "geometryType": "esriGeometryEnvelope",
                "inSR": 4326,
                "spatialRel": "esriSpatialRelIntersects",
                "outFields": "*",
                "outSR": 4326,
                "returnGeometry": "true",
                "resultOffset": offset,
                "resultRecordCount": PAGE,
                "f": "geojson",
            })
            batch = data.get("features", [])
            for feature in batch:
                feature.setdefault("properties", {})["source_layer"] = layer["name"]
            features += batch
            print(f"  layer {layer['name']}: +{len(batch)}")
            if len(batch) < PAGE:
                break
            offset += PAGE

    lines = [f for f in features if (f.get("geometry") or {}).get("type") in ("LineString", "MultiLineString")]
    if features:
        print("Example properties:", json.dumps(features[0].get("properties", {}))[:600])
    out = Path(args.out)
    out.write_text(json.dumps({"type": "FeatureCollection", "features": lines}), encoding="utf-8")
    print(f"Saved {len(lines)} track features ({out.stat().st_size / 1e6:.2f} MB) to {out}")


if __name__ == "__main__":
    main()
