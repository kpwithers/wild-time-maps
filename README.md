# Wild Time map packs

Offline map and track packs for **Wild Time**, a non-commercial app of nature challenges for families in Aotearoa New Zealand. The app downloads a region's pack once (ideally on wifi), then the map, walking tracks and place names all work with no signal.

## What's in a pack

Each region is published as a [release](../../releases) named `<region>-<date>-<run>`, with five files:

| File | What it is |
|---|---|
| `basemap.pmtiles` | Vector map tiles (zoom 0–15), cut from the Protomaps OpenStreetMap build |
| `tracks.geojson` | Walking tracks from the Herenga ā Nuku National Tracks and Trails dataset |
| `areas.geojson` | Named parks, reserves and beaches from OpenStreetMap, used to turn a GPS position into a place name on the phone |
| `paths.geojson` | Walkable paths from OpenStreetMap (park paths, council walkways, bush tracks, steps), split at junctions, for families to build their own trails |
| `map_info.json` | Region, area, build dates, file sizes and credits |

[`packs.json`](packs.json) lists the newest pack for every region, with download links and sizes. The app reads it from `https://raw.githubusercontent.com/kpwithers/wild-time-maps/main/packs.json`.

## Regions

Regions live in [`regions.json`](regions.json). To add one, add its id, name, description and bounding box (west, south, east, north), then run **Actions → Build map packs** with that region id. Packs are rebuilt for every region every three months.

| Region | Covers |
|---|---|
| Auckland | The whole region, Te Hana to the Hunua Ranges, with Waiheke, Great Barrier, Little Barrier and the other Gulf islands |
| Coromandel | Cape Colville to Waihi, with the Mercury Islands and other offshore islands |

## Credits and licences

- Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors. The base map and named areas are derived from OpenStreetMap and are available under the [Open Database Licence (ODbL)](https://opendatacommons.org/licenses/odbl/).
- Base map tiles built by [Protomaps](https://protomaps.com/).
- Tracks: [Herenga ā Nuku Aotearoa Outdoor Access Commission](https://www.herengaanuku.govt.nz/), National Tracks and Trails dataset (pilot), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- The scripts in `tools/` and the workflow are MIT licensed.

Packs are cut from published builds rather than from openstreetmap.org's tile servers, and the Overpass and tracks services are called one region at a time with a clear user agent.

Map data can be out of date. Always check track status with DOC or the local council before heading out.
