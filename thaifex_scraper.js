// =============================================================
// THAIFEX 2026 Exhibitor Scraper
// HOW TO USE:
//   1. Go to https://webapp.thaifex-anuga.com/meet/s/companies
//   2. Open DevTools → Network tab
//   3. Grab an x-session-key from a populating request (might have to reload page)
//   4. Open DevTools → Console tab
//.  5. Type: window._sk = 'YOUR X SESSION KEY'; and press Enter
//   6. Paste this entire script and press Enter
//   7. Wait for "DONE" message, then it auto-downloads the CSV
// =============================================================

(async () => {

  // ── Config ──────────────────────────────────────────────────
  const BASE         = 'https://e.jublia.com/THAIFEXANUGA2026';
  const ROWS         = 25;       // companies per page (match what the app uses)
  const DELAY_MS     = 500;      // ms between requests — don't lower below 300
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const stripHtml = html => html ? html.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim() : ''; // handles html format as text in description
  // ────────────────────────────────────────────────────────────

  const HEADERS = {
    'Content-Type':  'application/json',
    'Accept':        'application/json, text/plain, */*',
    'x-session-key': window._sk,
  };

  const bodyBase = {
    type:'company', in:'', attribute_ids:{}, free_texts:[],
    sched_date:'', AZ:'', map_marker:'', is_exact_search:false,
    person_group_id:'', search_id:'', row:ROWS,
  };

  const getPref = (prefs, attrName) => {
    const found = prefs.find(p => p.attribute === attrName);
    return found ? found.list.map(x => x.value).join('; ') : '';
  };

  // ── Step 1: paginate until empty page ─────────────────────
  let allCompanies = [], page = 1;

  while (true) {
    let data;
    try {
      const res = await fetch(`${BASE}/company/populate_list/${page}`, {
        method:'POST', headers:HEADERS, credentials:'include',
        body: JSON.stringify({...bodyBase, page}),
      });
      if (!res.ok) { console.error(`[scraper] Page ${page}: HTTP ${res.status}`); break; }
      data = await res.json();
    } catch(e) { console.error('[scraper] fetch error:', e.message); break; }

    const companies = data.data ?? [];
    if (!companies.length) { console.log(`[scraper] Page ${page}: empty — done.`); break; }

    for (const c of companies) {
      allCompanies.push({
        id_object:   c.id_object ?? '',
        name:        c.company_name ?? c.name ?? '',
        description: stripHtml(c.description ?? ''),
        booth:       (c.booths ?? []).join('; '),
        country:'', hall:'', segment:'', distribution_channels:'',
        trend_topics:'', trade_show:'', website:'',
        instagram:'', linkedin:'', facebook:'', all_categories:'',
      });
    }

    console.log(`[scraper] Page ${page}: +${companies.length} → ${allCompanies.length} total`);

    // stop if we got fewer than a full page
    if (companies.length < ROWS) { console.log('[scraper] Last page reached.'); break; }
    page++;
    await sleep(DELAY_MS);
  }

  console.log(`[scraper] List done: ${allCompanies.length} companies. Fetching profiles...`);

  // ── Step 2: full profile per company ──────────────────────
  let done = 0, errs = 0;
  const metaAttrs = new Set(['Country/Region','Hall Name','Segment','Distribution Channel','Trend Topics','Trade Show']);

  for (const c of allCompanies) {
    if (!c.id_object) { errs++; continue; }
    try {
      const res = await fetch(`${BASE}/profile/company/${c.id_object}`, {
        method:'GET', headers:HEADERS, credentials:'include',
      });
      if (res.ok) {
        const p = await res.json();
        const prefs = p.my_preference_matches ?? [];
        c.website     = p.company_url ?? '';
        c.instagram   = p.company_instagram ?? '';
        c.linkedin    = p.company_linkedin ?? '';
        c.facebook    = p.company_facebook ?? '';
        c.booth       = (p.booths ?? []).join('; ') || c.booth;
        c.description = stripHtml(p.description ?? '') || c.description;
        c.country               = getPref(prefs, 'Country/Region');
        c.hall                  = getPref(prefs, 'Hall Name');
        c.segment               = getPref(prefs, 'Segment');
        c.distribution_channels = getPref(prefs, 'Distribution Channel');
        c.trend_topics          = getPref(prefs, 'Trend Topics');
        c.trade_show            = getPref(prefs, 'Trade Show');
        c.all_categories = prefs
          .filter(p => !metaAttrs.has(p.attribute))
          .map(p => `${p.attribute}: ${p.list.map(x => x.value).join(', ')}`)
          .join(' | ');
        done++;
      } else errs++;
    } catch(e) { errs++; }

    if ((done + errs) % 50 === 0)
      console.log(`[scraper] Profiles: ${done} ok, ${errs} err / ${allCompanies.length}`);
    await sleep(DELAY_MS);
  }

  console.log(`[scraper] Profiles done: ${done} ok, ${errs} errors`);

  // ── Step 3: CSV export ─────────────────────────────────────
  const cols = ['name','country','booth','hall','segment','trade_show',
                'distribution_channels','trend_topics','all_categories',
                'description','website','instagram','linkedin','facebook','id_object'];
  const esc  = v => '"' + String(v ?? '').replace(/"/g, '""') + '"';
  const csv  = [cols.join(','), ...allCompanies.map(c => cols.map(k => esc(c[k])).join(','))].join('\n');

  const a = Object.assign(document.createElement('a'), {
    href: URL.createObjectURL(new Blob([csv], {type:'text/csv;charset=utf-8;'})),
    download: 'thaifex_exhibitors_2026.csv'
  });
  document.body.appendChild(a); a.click(); document.body.removeChild(a);

  window._thaifexData = allCompanies;
  console.log(`%c[scraper] DONE — ${allCompanies.length} companies exported!`,
    'color:green;font-weight:bold;font-size:14px');
})();