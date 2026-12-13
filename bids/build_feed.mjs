// Daily open-bids feed for small-contractor alerts (2026-12-13). Runs free on GitHub Actions: official open
// data only (SAM.gov, CanadaBuys, Contracts Finder, NYC, Los Angeles, Delaware, Montgomery County MD, Baton Rouge,
// E-Rate Form 470, City of Toronto, Quebec SEAO), no API keys, no Apify credit, no contact names or emails.
// Each notice is sorted into trades (bids/trades.json) and areas (state/province codes). Notices stay in the feed
// while they are open, so pages list every open bid and alerts send each bid once (by its first-seen time).
// Usage: node bids/build_feed.mjs            (daily: last 3 days of SAM.gov + all open local bids)
//        BOOTSTRAP_DAYS=21 node bids/build_feed.mjs   (first run)
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { fetchJson, loadFxRates, convert, keywordMatchers, matchKeywords, mapLimit } from '../digest/engine/common.js';
import { buildContext } from '../digest/engine/pipeline.js';
import * as sam from '../digest/engine/sources/sam.js';
import * as canadabuys from '../digest/engine/sources/canadabuys.js';
import { cf } from '../digest/engine/sources/uk.js';
import { LOCAL_SOURCES } from '../digest/engine/sources/local.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = join(HERE, 'data', 'feed.json');
const NOW = new Date();
const TODAY = NOW.toISOString().slice(0, 10);
const log = { info: (m) => console.log(m), warning: (m) => console.warn('WARN', m), debug: () => {} };
const TRADES = JSON.parse(readFileSync(join(HERE, 'trades.json'), 'utf8')).trades;

// ---------- trade classification ----------
// Multi-word phrases may match in the description; single words ("paint", "lawn", "generator") only in the title,
// because a 600-character description mentions many trades in passing.
const words = (t) => [...t.kw, ...(t.fr || [])];
const COMPILED = TRADES.map((t) => ({
    ...t,
    phrase: keywordMatchers(words(t).filter((k) => /[\s-]/.test(k.trim()))),
    single: keywordMatchers(words(t).filter((k) => !/[\s-]/.test(k.trim()))),
    x: keywordMatchers(t.not || []),
}));
const digits = (c) => String(c || '').replace(/[^0-9A-Z]/gi, '').toUpperCase();
const pre = (codes, prefixes) => (codes || []).some((c) => (prefixes || []).some((p) => digits(c).startsWith(p.toUpperCase())));
const PSC_IN_TITLE = /^([A-Z0-9]{1,4})--/;

/** Trades for one notice. Goods buys on SAM.gov (numeric PSC) only count for IT. */
export function classify(it) {
    const psc = it.pscCode || PSC_IN_TITLE.exec(it.title || '')?.[1] || null;
    const goods = it.source === 'sam' && psc && /^\d/.test(psc);
    if (it.source === 'erate') return ['it-services']; // E-Rate forms are always IT/network requests
    const title = it.title || '';
    const text = `${title}\n${String(it.description || '').slice(0, 600)}`;
    const out = [];
    for (const t of COMPILED) {
        if (goods && t.slug !== 'it-services') continue;
        const byCode = (psc && pre([psc], t.psc)) || pre(it.naicsCodes, t.naics) || pre(it.unspscCodes, t.unspsc);
        const byKw = matchKeywords(t.phrase, text).length > 0 || matchKeywords(t.single, title).length > 0;
        if (!byCode && !byKw) continue;
        if (matchKeywords(t.x, text).length) continue;
        out.push(t.slug);
    }
    return out;
}

// ---------- areas ----------
const US = 'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR GU VI'.split(' ');
const CA_PROV = { alberta: 'AB', 'british columbia': 'BC', manitoba: 'MB', 'new brunswick': 'NB', 'newfoundland': 'NL', 'nova scotia': 'NS', ontario: 'ON', 'prince edward island': 'PE', quebec: 'QC', 'québec': 'QC', saskatchewan: 'SK', yukon: 'YT', 'northwest territories': 'NT', nunavut: 'NU' };
function caRegions(list, fallback) {
    const out = new Set();
    for (const raw of list || []) {
        const s = raw.toLowerCase();
        if (s.includes('national capital region')) { out.add('ON'); out.add('QC'); continue; }
        if (/^(canada|world|foreign)/.test(s)) return ['*'];
        for (const [k, v] of Object.entries(CA_PROV)) if (s.startsWith(k)) out.add(v);
    }
    if (!out.size && fallback) { const f = CA_PROV[fallback.toLowerCase()] || (fallback.length === 2 ? fallback.toUpperCase() : null); if (f) out.add(f); }
    return out.size ? [...out] : ['*'];
}
const US_NAMES = { alabama: 'AL', alaska: 'AK', arizona: 'AZ', arkansas: 'AR', california: 'CA', colorado: 'CO', connecticut: 'CT', delaware: 'DE', 'district of columbia': 'DC', florida: 'FL', georgia: 'GA', hawaii: 'HI', idaho: 'ID', illinois: 'IL', indiana: 'IN', iowa: 'IA', kansas: 'KS', kentucky: 'KY', louisiana: 'LA', maine: 'ME', maryland: 'MD', massachusetts: 'MA', michigan: 'MI', minnesota: 'MN', mississippi: 'MS', missouri: 'MO', montana: 'MT', nebraska: 'NE', nevada: 'NV', 'new hampshire': 'NH', 'new jersey': 'NJ', 'new mexico': 'NM', 'new york': 'NY', 'north carolina': 'NC', 'north dakota': 'ND', ohio: 'OH', oklahoma: 'OK', oregon: 'OR', pennsylvania: 'PA', 'rhode island': 'RI', 'south carolina': 'SC', 'south dakota': 'SD', tennessee: 'TN', texas: 'TX', utah: 'UT', vermont: 'VT', virginia: 'VA', washington: 'WA', 'west virginia': 'WV', wisconsin: 'WI', wyoming: 'WY', 'puerto rico': 'PR', guam: 'GU', 'virgin islands': 'VI' };
function samRegion(it) {
    // Place of performance ("City, ST, zip, USA" or a full state name with no code) beats the contracting office's state.
    for (const part of String(it.placeOfPerformance || '').split(',').map((x) => x.trim())) {
        if (US.includes(part)) return [part];
        const code = US_NAMES[part.toLowerCase()];
        if (code) return [code];
    }
    if (it.placeOfPerformance && /,\s*(?!USA?$)[A-Z]{2,3}$/.test(it.placeOfPerformance) && !/USA?$/.test(it.placeOfPerformance)) return ['*'];
    // No place of performance: a state named in the title ("NWS Goodland KS", "VA Oklahoma City"), then the office's state.
    const title = it.title || '';
    const names = Object.keys(US_NAMES).sort((a, b) => b.length - a.length);
    for (const n of names) if (n.length > 4 && new RegExp(`\\b${n}\\b`, 'i').test(title)) return [US_NAMES[n]];
    const m = /(?:^|[\s,(\/-])(AL|AK|AZ|AR|CA|CT|DC|FL|GA|IL|IA|KS|KY|MI|MN|MS|MT|NE|NV|NH|NJ|NM|NY|NC|ND|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|PR)(?=$|[\s,)\/-])/.exec(title.replace(/^[A-Z0-9]{1,4}--/, ''));
    if (m && !(m[1] === 'VA' && /\bVA\b.*(medical|health|hospital|clinic|veteran|VAMC|VISN|CBOC)/i.test(title))) return [m[1]];
    return it.buyerRegion && US.includes(it.buyerRegion) ? [it.buyerRegion] : ['*'];
}
/** City for display: SAM.gov's office city is not where the work is, so use the place of performance only. */
function cityOf(it) {
    if (it.source !== 'sam') return it.buyerCity || null;
    const first = String(it.placeOfPerformance || '').split(',')[0].trim();
    if (!first || US.includes(first) || US_NAMES[first.toLowerCase()] || /\d|^USA?$/.test(first)) return null;
    return first.toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase());
}
function regionsOf(it) {
    if (it.source === 'sam') return samRegion(it);
    if (it.source === 'canadabuys') return caRegions(it.regionsOfDelivery, it.buyerRegion);
    if (it.country === 'GB') return ['*'];
    return it.buyerRegion ? [it.buyerRegion] : ['*'];
}

// ---------- fetch ----------
async function collect(src, ctx) {
    const items = [];
    for await (const it of src.fetchNotices(ctx)) items.push(it);
    return items;
}

/** SAM.gov: every solicitation and pre-notice posted in the window, one day at a time (search caps at 10,000). */
async function fetchSam(days) {
    const out = [];
    const seen = new Set();
    for (let d = 0; d < days; d++) {
        const day = new Date(Date.UTC(NOW.getUTCFullYear(), NOW.getUTCMonth(), NOW.getUTCDate()) - d * 86400000).toISOString().slice(0, 10);
        for (let page = 0; page < 60; page++) {
            const p = new URLSearchParams({ index: 'opp', mode: 'search', sort: '-modifiedDate', is_active: 'true', page: String(page), size: '100', notice_type: 'o,k,p,r',
                'publish_date.from': `${day}T00:00:00-00:00`, 'publish_date.to': `${day}T23:59:59-00:00` });
            const data = await fetchJson(`https://sam.gov/api/prod/sgs/v1/search/?${p}`, {}, { log });
            const rows = data?._embedded?.results || [];
            for (const r of rows) if (!seen.has(r._id)) { seen.add(r._id); out.push(sam.normalize(r)); }
            const pg = data?.page || {};
            if (!rows.length || page + 1 >= (pg.totalPages || 0)) break;
        }
    }
    return out;
}

const prev = existsSync(OUT) ? JSON.parse(readFileSync(OUT, 'utf8')) : { items: [] };
const known = new Map(prev.items.map((x) => [x.i, x]));
const samDays = Number(process.env.BOOTSTRAP_DAYS || (prev.items.length ? 3 : 21));
const fx = await loadFxRates(log);
const stats = {};
const raw = [];

async function run(id, fn) {
    const t0 = Date.now();
    try {
        const items = await fn();
        raw.push(...items);
        stats[id] = { ok: true, fetched: items.length, seconds: Math.round((Date.now() - t0) / 1000) };
    } catch (e) {
        stats[id] = { ok: false, error: String(e.message).slice(0, 200) };
        console.warn('WARN', id, e.message);
    }
}

const ctx30 = buildContext({ postedWithinDays: 30, noticeTypes: ['tender', 'pre-notice'] }, NOW); ctx30.log = log;
const ctx4 = buildContext({ postedWithinDays: Math.max(4, samDays), noticeTypes: ['tender'] }, NOW); ctx4.log = log;

await Promise.all([
    run('sam', () => fetchSam(samDays)),
    run('canadabuys', () => collect(canadabuys, ctx30)),
    run('uk-cf', () => collect(cf, ctx4)),
    ...Object.entries(LOCAL_SOURCES).map(([id, s]) => run(id, () => collect(s, ctx30))),
]);

// Classify first (cheap), then fetch SAM.gov details only for new trade matches (place of performance, codes, set-aside).
const fresh = [];
for (const it of raw) {
    if (known.has(it.id)) continue;
    if (it.deadline && it.deadline.slice(0, 10) < TODAY) continue;
    it._tr = classify(it);
    if (it._tr.length) fresh.push(it);
}
const samNew = fresh.filter((x) => x.source === 'sam');
const samCap = Number(process.env.SAM_DETAIL_CAP || 1500);
await mapLimit(samNew.slice(0, samCap), 4, async (it) => {
    try { sam.applyDetail(it, await fetchJson(`https://sam.gov/api/prod/opps/v2/opportunities/${it._samId}`, {}, { tries: 2, log })); } catch { /* keep the search data */ }
    it._tr = classify(it);
});
stats.samDetails = Math.min(samNew.length, samCap);

const SET_ASIDE = { SBA: 'Small business set-aside', SBP: 'Partial small business set-aside', '8A': '8(a) set-aside', '8AN': '8(a) sole source',
    HZC: 'HUBZone set-aside', HZS: 'HUBZone sole source', SDVOSBC: 'Veteran-owned (SDVOSB) set-aside', SDVOSBS: 'SDVOSB sole source',
    WOSB: 'Women-owned set-aside', WOSBSS: 'Women-owned sole source', EDWOSB: 'Women-owned (EDWOSB) set-aside', EDWOSBSS: 'EDWOSB sole source',
    VSA: 'Veteran-owned set-aside', VSS: 'Veteran-owned sole source', ISBEE: 'Indian small business set-aside', IEE: 'Indian economic enterprise set-aside' };
const short = (s, n) => (s && s.length > n ? `${s.slice(0, n - 1).trimEnd()}…` : s || null);
const firstSeen = NOW.toISOString();
const items = [];
// SAM.gov posts the same buy several times (amendments, one per site); one row per title, buyer and deadline.
const dupKey = (x) => `${x.s}|${(x.t || '').toLowerCase()}|${x.b || ''}|${x.d || ''}`;
const seenKeys = new Set(prev.items.map(dupKey));
for (const it of fresh) {
    if (!it._tr.length) continue;
    const v = convert(it.valueAmount, it.valueCurrency, fx).valueUsd;
    items.push({
        i: it.id, s: it.source, t: short(it.title, 160), b: short(it.buyerName, 90), c: it.country, r: regionsOf(it), y: cityOf(it),
        d: it.deadline ? it.deadline.slice(0, 10) : null, p: it.publishedAt ? it.publishedAt.slice(0, 10) : null, f: firstSeen,
        u: it.url, v: v ? Math.round(v) : null, k: it.noticeType === 'pre-notice' ? 'p' : 't', a: SET_ASIDE[it.setAside] || it.setAside || null, tr: it._tr,
    });
    const key = dupKey(items[items.length - 1]);
    if (seenKeys.has(key)) items.pop(); else seenKeys.add(key);
}
// Keep earlier notices while still open (no deadline: keep 30 days after first seen).
const cutoff = new Date(NOW.getTime() - 30 * 86400000).toISOString();
for (const x of prev.items) {
    if (x.d ? x.d >= TODAY : x.f >= cutoff) items.push(x);
}
items.sort((a, b) => (b.f || '').localeCompare(a.f || '') || (a.d || '9999').localeCompare(b.d || '9999'));

const byTrade = Object.fromEntries(TRADES.map((t) => [t.slug, items.filter((x) => x.tr.includes(t.slug)).length]));
const out = { generatedAt: NOW.toISOString(), today: TODAY, sources: stats, newToday: items.filter((x) => x.f === firstSeen).length, total: items.length, byTrade, items };
mkdirSync(join(HERE, 'data'), { recursive: true });
writeFileSync(OUT, JSON.stringify(out));
console.log('feed', out.total, 'open bids,', out.newToday, 'new;', JSON.stringify(byTrade));
console.log(JSON.stringify(stats));
if (Object.values(stats).filter((s) => s && s.ok === false).length > 6) { console.error('Most sources failed'); process.exitCode = 1; }
