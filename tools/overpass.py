"""Shared Overpass helper: tries a few public Overpass servers, backs off politely when they're
busy, and splits big areas into tiles so no single request is too heavy."""

import json
import math
import sys
import time
import urllib.parse
import urllib.request

SERVERS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
USER_AGENT = "WildTimeMaps/1.0 (non-commercial family nature app; https://github.com/kpwithers/wild-time-maps)"


def query(text, timeout=600, attempts=8):
    body = urllib.parse.urlencode({"data": text}).encode()
    for attempt in range(attempts):
        server = SERVERS[attempt % len(SERVERS)]
        request = urllib.request.Request(server, data=body, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.load(response)
        except Exception as error:  # noqa: BLE001
            wait = min(30 * (attempt + 1), 180)
            print(f"  {server.split('/')[2]} failed ({error}); waiting {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError("Overpass request failed on every server")


def tiles(west, south, east, north, size):
    """Split a bbox into tiles of at most `size` degrees a side, as Overpass 'south,west,north,east' boxes."""
    cols = max(1, math.ceil((east - west) / size))
    rows = max(1, math.ceil((north - south) / size))
    dx, dy = (east - west) / cols, (north - south) / rows
    for r in range(rows):
        for c in range(cols):
            w, s = west + c * dx, south + r * dy
            yield f"{s:.5f},{w:.5f},{s + dy:.5f},{w + dx:.5f}"


def elements(template, west, south, east, north, size, pause=5):
    """Run a query (with {box} in it) over each tile and merge the results, each element once."""
    seen, out = set(), []
    boxes = list(tiles(west, south, east, north, size))
    for i, box in enumerate(boxes, 1):
        data = query(template.format(box=box))
        new = 0
        for e in data.get("elements", []):
            key = (e.get("type"), e.get("id"))
            if key in seen:
                continue
            seen.add(key)
            out.append(e)
            new += 1
        print(f"  tile {i}/{len(boxes)}: {new} new")
        if i < len(boxes):
            time.sleep(pause)
    return {"elements": out}
