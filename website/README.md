# Site: pool depth and nDCG′ in ARQMath-3 formula search

Static Vite site. `public/data.json` is written by `build/project_data.py` from the validated extension results and claims.json only; `build/check_projection.py` compares every projected field back.

- `npm ci` (or `npm install` the first time), then `npm run build` writes `dist/` with `index.html`, `404.html` and `data.json`.
- `npm run check` runs the projection check on `dist/data.json`.
- `python3 tools/check_export.py <card.json>` checks an exported run card against `data.json` and claims.json.
- The base path comes from `SITE_BASE` (default `./`).
