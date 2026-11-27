# wild-time-maps – context for Claude

Public repo of offline map packs for the Wild Time app (the app itself is in the private repo kpwithers/Wild_Time).

- The workflow `.github/workflows/build-packs.yml` builds packs in GitHub Actions and publishes them as releases, then refreshes `packs.json`. Nothing is built locally.
- Never commit pack files (`*.pmtiles`, `*.geojson`): they go in releases only.
- Keep `packs.json`'s format stable: the app reads it. If it must change, bump `version` and keep the app reading the old one.
- Respect data licences: credit OpenStreetMap (ODbL), Protomaps and Herenga ā Nuku (CC BY). Don't pull tiles from openstreetmap.org. Keep Overpass and ArcGIS calls light.
- This repo is public. Never put tokens, personal data or exact home locations in it.
