"""Write map_info.json (and a short report) for one built pack in the given folder."""

import argparse
import json
from pathlib import Path

ATTRIBUTION = [
    "Map data © OpenStreetMap contributors, available under the Open Database Licence (ODbL)",
    "Basemap tiles: Protomaps (built from OpenStreetMap)",
    "Tracks: Herenga ā Nuku Aotearoa Outdoor Access Commission, National Tracks and Trails dataset (pilot), CC BY 4.0",
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", required=True)
    p.add_argument("--region", required=True, help="region JSON from regions.json")
    p.add_argument("--max-zoom", type=int, required=True)
    p.add_argument("--basemap-build", default="")
    p.add_argument("--tag", required=True)
    a = p.parse_args()
    d = Path(a.dir)
    region = json.loads(a.region)
    tracks = len(json.loads((d / "tracks.geojson").read_text())["features"])
    areas = json.loads((d / "areas.geojson").read_text())["features"]
    paths_file = d / "paths.geojson"
    paths = len(json.loads(paths_file.read_text())["features"]) if paths_file.exists() else 0
    files = {f.name: f.stat().st_size for f in sorted(d.iterdir()) if f.suffix in (".pmtiles", ".geojson")}
    info = {
        "id": region["id"],
        "name": region["name"],
        "description": region.get("description", ""),
        "bbox": region["bbox"],
        "tag": a.tag,
        "max_zoom": a.max_zoom,
        "basemap_build": a.basemap_build,
        "files": files,
        "track_features": tracks,
        "named_areas": len(areas),
        "path_sections": paths,
        "attribution": ATTRIBUTION,
    }
    (d / "map_info.json").write_text(json.dumps(info, ensure_ascii=False, indent=1))
    lines = [f"# {region['name']} map pack", "", region.get("description", ""), "",
             f"Area {region['bbox']}, zoom 0–{a.max_zoom}. Basemap build {a.basemap_build}.", "",
             "| File | Size |", "|---|---|"]
    lines += [f"| {k} | {v / 1e6:.2f} MB |" for k, v in files.items()]
    lines += [f"| **Total** | **{sum(files.values()) / 1e6:.2f} MB** |", "",
              f"Track features: {tracks}. Named areas: {len(areas)}. Path sections: {paths}.", "", "## Credits", ""]
    lines += [f"- {x}" for x in ATTRIBUTION]
    (d / "report.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
