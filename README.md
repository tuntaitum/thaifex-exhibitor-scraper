# THAIFEX–Anuga Asia 2026 Exhibitor Scraper

A browser-based scraper that extracts the full exhibitor directory from [THAIFEX–Anuga Asia 2026](https://webapp.thaifex-anuga.com/meet/s/companies) — including company profiles, product categories, target markets, distribution channels, and social links — and exports everything as a clean CSV.

## Background

The THAIFEX exhibitor directory is a JavaScript single-page app powered by [Jublia](https://jublia.com/), a matchmaking platform for trade shows. There is no public API or downloadable list. This scraper reverse-engineers the Jublia API by running directly inside the browser's DevTools console — which sidesteps CORS restrictions, since requests originate from the correct origin (`webapp.thaifex-anuga.com`).

**Dataset:** 1,373 exhibiting companies from 47 countries across all halls and segments.

---

## How It Works

### API Discovery (via DevTools)

By inspecting the Network tab, three key endpoints were identified:

| Endpoint | Method | Purpose |
|---|---|---|
| `POST /THAIFEXANUGA2026/company/populate_list/{page}` | POST | Paginated company list |
| `GET /THAIFEXANUGA2026/profile/company/{id}` | GET | Full company profile, tags, social links |
| `GET /THAIFEXANUGA2026/profile/company/{id}/products` | GET | Listed products per company |

The list endpoint returns 25 companies per page. The scraper paginates until it receives an empty page, then fetches each company's full profile to retrieve detailed attributes stored in a `my_preference_matches` array.

### CORS Constraint

The Jublia API sets `Access-Control-Allow-Origin: https://webapp.thaifex-anuga.com`, so requests must originate from that domain. The scraper runs as a console script directly on the webapp page — no proxy or backend needed.

---

## Usage

### Step 1 — Open the webapp and get your session key

1. Go to [https://webapp.thaifex-anuga.com/meet/s/companies](https://webapp.thaifex-anuga.com/meet/s/companies)
2. Open DevTools (`F12`) → **Network** tab
3. Filter by `jublia` — click any request and copy the `x-session-key` value from the request headers

### Step 2 — Set the session key in the Console

Open the **Console** tab and run:

```javascript
window._sk = 'YOUR_SESSION_KEY_HERE';
```

### Step 3 — Paste and run the scraper

Copy the full contents of [`scraper.js`](./scraper.js), paste into the Console, and press **Enter**.

The scraper will log progress as it pages through the company list and fetches each profile:

```
[scraper] 1374 companies → 55 pages
[scraper] Page 1/55: +25 → 25 total
[scraper] Page 2/55: +25 → 50 total
...
[scraper] Profiles: 500 ok, 0 err / 1374
...
[scraper] DONE — 1374 companies exported!
```

A CSV file (`thaifex_exhibitors_2026.csv`) will automatically download when complete.

### Step 4 (optional) — Clean and restructure the data

Use [`clean_categories.py`](./clean_categories.py) to split the `all_categories` column into structured columns:

```bash
pip install pandas openpyxl
python clean_categories.py thaifex_exhibitors_2026.csv
```

This outputs `thaifex_exhibitors_2026_final.xlsx` with:
- Separated continent, country, product category, and food technology columns
- Excel data validation dropdowns on all multi-value columns
- Auto-filter and frozen header row

---

## Output Schema

See [`DATA_DICTIONARY.md`](./DATA_DICTIONARY.md) for full column descriptions.

**Quick overview:**

| Column | Example |
|---|---|
| `name` | Bangkok Ranch Public Company Limited |
| `country` | Thailand |
| `booth` | 1-TT15 |
| `hall` | 1 |
| `segment` | Meat |
| `trade_show` | Meat |
| `distribution_channels` | Manufacturers; Importer |
| `trend_topics` | Alternative Meat Proteins; Halal Food |
| `continents` | AFRICA; AMERICA; EUROPE; OCEANIA; ASIA |
| `target_countries` | South East Asia; China; Japan; Western Europe |
| `product_categories_l1` | Meat |
| `product_categories_l2` | Meat (unprocessed) > Poultry; Meat products > Smoked sausage |
| `food_technology` | Food Preparation Equipment and Accessories |
| `description` | Plain text company description |
| `website` | https://www.br-brgroup.com |
| `instagram` | — |
| `linkedin` | — |
| `facebook` | — |
| `id_object` | 02414dd3477d48b9b153 |

---

## Technical Notes

- **Rate limiting:** The scraper waits 500ms between requests to avoid triggering Cloudflare rate limits. Do not lower this below 300ms.
- **Session key expiry:** The `x-session-key` is tied to a guest session and may expire. If you get 403 errors, reload the page and grab a fresh key.
- **Guest vs logged-in:** A guest session is sufficient for all read operations. No account registration is required.
- **Runtime:** ~30–40 minutes for a full scrape of all 1,374 companies with profiles (list pages ~1 min + profile fetches ~30 min).
- **Re-running:** The script is stateless. Run it again any time for a fresh snapshot. Intermediate data is available at `window._thaifexData` in the console.

---

## Ethics & Disclaimer

- This scraper is built for **personal research and portfolio purposes only**
- It accesses only publicly visible data (the same data a guest visitor sees in the browser)
- Rate limiting (500ms delay) is intentional to minimise server impact
- All data belongs to the respective exhibiting companies and THAIFEX / Koelnmesse

---

## Files

```
thaifex-exhibitor-scraper/
├── README.md               ← You are here
├── scraper.js              ← Browser console script
├── clean_categories.py     ← Python post-processing script
├── DATA_DICTIONARY.md      ← Column-by-column reference
└── sample_output.csv       ← First 20 rows of output
```
