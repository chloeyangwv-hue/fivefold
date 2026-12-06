# Fivefold

A Spring 2027 schedule planner for the Claremont Colleges (CMC, Pomona, Pitzer, Scripps, Harvey Mudd).

## How it works

The site is two static files, with no server and no build step:

- `index.html`: the whole app (HTML, CSS and JavaScript in one file).
- `data.json`: every course section, professor rating and major requirement the app uses. The page loads it when it opens.

The "backend" is the data pipeline in `pipeline/`, which builds `data.json` from public sources.

| Source | What it gives | Script |
| --- | --- | --- |
| Hyperschedule API (`banana.hyperschedule.io/v4`) | Sections, times, seats, descriptions, GE tags | downloaded with `curl` (below) |
| RateMyProfessors (unofficial GraphQL endpoint) | Professor ratings | `pipeline/rmp.py` |
| College catalogs (2026-27) | Major, minor and sequence requirements | browser scrapers in `pipeline/scrapers/`, saved to `pipeline/catalog/` |

Requirement parsing:

- `pipeline/reqs.py` reads catalog text into requirement groups ("Core: all 4", "Pick 1 of these", "Electives") plus dual-major waivers.
- `pipeline/overrides.py` holds hand-checked corrections, read from the catalog pages, for programs the parser gets wrong.
- `pipeline/check_reqs.py` prints the parsed requirements for one school so you can check them.

## Rebuild the data

Run from the repo folder:

```
mkdir -p pipeline/hs pipeline/rmp
for t in SP2027 FA2026 SP2026 FA2025; do curl -s -o pipeline/hs/$t.json https://banana.hyperschedule.io/v4/sections/$t; done
python3 pipeline/rmp.py pipeline/rmp/teachers.json
python3 pipeline/build_data.py pipeline/hs pipeline/rmp/teachers.json pipeline/catalog data.json
```

Check one school's requirements, for example CMC Economics:

```
python3 pipeline/check_reqs.py CM "Economics Major"
```

`pipeline/hs` and `pipeline/rmp` are downloads, so they are not committed.

## Re-scraping the catalogs

The catalog sites block plain scripts, so the scrapers run inside a real browser tab:

- `scrapers/acalog.js`: CMC, Pitzer, Scripps and Mudd.
- `scrapers/po_a.js` and `scrapers/po_b.js`: Pomona.
- `scrapers/ge.js`: the general education pages.

Open the school's catalog "Majors and Minors" page, run the script in the browser console, and save the result into `pipeline/catalog/`.

## Deploy

Vercel serves `index.html` and `data.json` straight from `main`. Every push redeploys. `.vercelignore` keeps the `pipeline/` folder off the live site.
