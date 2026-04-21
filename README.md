# Website Extraction + Local Live Preview

This repository contains a small toolkit to:

1. Attempt to mirror a public website into local static files.
2. Serve the mirrored files locally for live preview.

## Usage

```bash
python3 scripts/mirror_site.py --url "https://qvr7housw4ko6.ok.kimi.link/" --out extracted_site
python3 -m http.server 4173 --directory extracted_site
```

Open: `http://localhost:4173`

## Notes

- In this environment, direct network access to the provided domain returns `403 Forbidden` during proxy tunneling.
- The mirror script is included so extraction can be run in an environment that has direct access.
