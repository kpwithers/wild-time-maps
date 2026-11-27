"""Rebuild packs.json, the list of the newest pack for each region, from this repo's releases.
The app reads packs.json from raw.githubusercontent.com to offer downloads."""

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

REPO = "kpwithers/wild-time-maps"
FILES = ["basemap.pmtiles", "tracks.geojson", "areas.geojson", "map_info.json"]
OPTIONAL = ["paths.geojson"]  # Packs built before 28 Nov 2026 have no paths.


def all_releases():
    out = subprocess.run(["gh", "api", "--paginate", f"repos/{REPO}/releases?per_page=100", "--jq", ".[]"],
                         check=True, capture_output=True, text=True).stdout
    return [json.loads(line) for line in out.splitlines() if line.strip()]


def main():
    regions = json.loads(Path("regions.json").read_text())["regions"]
    releases = all_releases()
    packs = []
    for region in regions:
        mine = [r for r in releases if r["tag_name"].startswith(region["id"] + "-") and not r["draft"]]
        if not mine:
            continue
        newest = max(mine, key=lambda r: r["created_at"])
        assets = {a["name"]: a for a in newest["assets"]}
        if not all(f in assets for f in FILES):
            print(f"{newest['tag_name']} is missing files, skipping")
            continue
        names = FILES + [f for f in OPTIONAL if f in assets]
        files = [{"name": f, "url": assets[f]["browser_download_url"], "bytes": assets[f]["size"]} for f in names]
        packs.append({
            "id": region["id"],
            "name": region["name"],
            "description": region.get("description", ""),
            "bbox": region["bbox"],
            "tag": newest["tag_name"],
            "built": newest["created_at"],
            "total_bytes": sum(f["bytes"] for f in files),
            "files": files,
        })
    catalogue = {
        "version": 1,
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "packs": packs,
    }
    Path("packs.json").write_text(json.dumps(catalogue, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(catalogue, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
