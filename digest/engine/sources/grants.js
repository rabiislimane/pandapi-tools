// Grants.gov (United States federal grants and cooperative agreements). Uses the public Grants.gov
// API (search2 + fetchOpportunity, no API key, no login). Open grants map to "tender" (you can apply
// now) and forecasts to "pre-notice" (announced, applications not open yet). Award size, number of
// awards, who may apply and the full synopsis come from the detail call, made only for grants that
// survive the filters. Only searched when the user picks it: it is a grant feed, not procurement.
import { fetchJson, cleanText, num, mapLimit } from '../common.js';

export const id = 'grants';
export const name = 'Grants.gov (US federal grants)';
export const countries = ['US'];
// Grants.gov keyword search also matches long synopsis text, so results are re-checked after enrich().
export const looseKeywordSearch = true;

const SEARCH = 'https://api.grants.gov/v1/api/search2';
const DETAIL = 'https://api.grants.gov/v1/api/fetchOpportunity';
const ROWS = 100;

const STATUS = { tender: 'posted', 'pre-notice': 'forecasted' };

// Who may apply: friendly groups -> Grants.gov eligibility codes. "Unrestricted" (99) grants are
// always included, because anyone may apply to them.
export const ELIGIBILITY = {
    nonprofits: ['12', '13'],
    'small-businesses': ['23'],
    'for-profits': ['22', '23'],
    'higher-education': ['06', '20'],
    'local-governments': ['01', '02', '04', '05', '08'],
    'state-governments': ['00'],
    tribes: ['07', '11'],
    individuals: ['21'],
};

export function eligibilityCodes(groups = []) {
    const codes = new Set();
    for (const g of groups) for (const c of ELIGIBILITY[String(g).toLowerCase()] || []) codes.add(c);
    if (codes.size) codes.add('99');
    return [...codes];
}

/** "11/30/2026" (Grants.gov search) or "2026-12-30-00-00-00" (detail) -> ISO date, or null. */
export function gDate(s) {
    if (!s) return null;
    let m = String(s).match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
    if (m) return new Date(Date.UTC(+m[3], +m[1] - 1, +m[2])).toISOString();
    m = String(s).match(/^(\d{4})-(\d{2})-(\d{2})-(\d{2})-(\d{2})-(\d{2})$/);
    if (m) {
        // Grants.gov dates are US Eastern; a due date "at 00:00" means the whole day, so we keep the date
        // and set 23:59 Eastern (04:59 UTC the next day) for midnight due dates.
        const midnight = m[4] === '00' && m[5] === '00';
        const t = Date.UTC(+m[1], +m[2] - 1, +m[3], midnight ? 28 : +m[4] + 5, midnight ? 59 : +m[5]);
        return new Date(t).toISOString();
    }
    return null;
}

export async function* fetchNotices(ctx) {
    const statuses = [...ctx.noticeTypes].map((t) => STATUS[t]).filter(Boolean);
    if (!statuses.length) return;
    const queries = ctx.keywords.length ? ctx.keywords : [null];
    const elig = eligibilityCodes(ctx.grantEligibility);
    const seen = new Set();
    for (const q of queries) {
        for (let page = 0; page < 50; page++) {
            const body = { oppStatuses: statuses.join('|'), rows: ROWS, startRecordNum: page * ROWS, sortBy: 'openDate|desc' };
            if (q) body.keyword = q;
            if (elig.length) body.eligibilities = elig.join('|');
            const data = await fetchJson(SEARCH, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) }, { log: ctx.log });
            if (data?.errorcode && data.errorcode !== 0) throw new Error(`Grants.gov search: ${data.msg || data.errorcode}`);
            const rows = data?.data?.oppHits || [];
            let older = 0;
            for (const r of rows) {
                const it = normalize(r, q);
                if (it.publishedAt && it.publishedAt.slice(0, 10) < ctx.fromDate) { older++; continue; }
                if (seen.has(r.id)) continue;
                seen.add(r.id);
                yield it;
            }
            // Sorted newest first: once a whole page is older than the window, we're done.
            if (rows.length < ROWS || older === rows.length) break;
        }
    }
}

// Some agencies (NSF) accept proposals any time and put a placeholder close date decades away.
const ROLLING_AFTER_DAYS = 5 * 366;

export function normalize(r, keyword, now = Date.now()) {
    const forecast = r.oppStatus === 'forecasted';
    let deadline = r.closeDate ? new Date(Date.parse(gDate(r.closeDate)) + 28 * 3600000 + 59 * 60000).toISOString() : null;
    const rolling = deadline != null && Date.parse(deadline) - now > ROLLING_AFTER_DAYS * 86400000;
    if (rolling) deadline = null;
    return {
        id: `grants:${r.id}`,
        source: id,
        sourceName: name,
        noticeId: r.number || String(r.id),
        title: cleanText(r.title),
        description: null,
        noticeType: forecast ? 'pre-notice' : 'tender',
        noticeTypeLabel: forecast ? 'Grant forecast (applications not open yet)' : 'Grant opportunity (open for applications)',
        status: r.oppStatus || null,
        buyerName: cleanText(r.agency) || r.agencyCode || null,
        buyerParent: null,
        buyerCity: null,
        country: 'US',
        publishedAt: gDate(r.openDate),
        // Closing dates are a whole day in US Eastern time: due "12/30/2026" = until 23:59 ET.
        deadline,
        ...(rolling ? { acceptedAnyTime: true } : {}),
        valueAmount: null,
        valueCurrency: null,
        category: null,
        assistanceListings: r.cfdaList || [],
        url: `https://www.grants.gov/search-results-detail/${r.id}`,
        documentsUrl: null,
        _grantId: r.id,
        _serverKeyword: keyword || null,
    };
}

/** Add synopsis, funding, award size, who may apply and contact from the public detail endpoint. */
export async function enrich(items, ctx) {
    await mapLimit(items, 4, async (it) => {
        try {
            const d = await fetchJson(DETAIL, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ opportunityId: Number(it._grantId) }) }, { tries: 3, log: ctx.log });
            applyDetail(it, d?.data);
        } catch (e) {
            ctx.log.debug(`Grants.gov detail failed for ${it._grantId}: ${e.message}`);
        }
    });
}

export function applyDetail(it, x) {
    if (!x) return;
    const s = x.synopsis || x.forecast || {};
    const desc = cleanText(s.synopsisDesc || s.forecastDesc);
    if (desc) it.description = desc;
    if (x.topAgencyDetails?.agencyName && x.topAgencyDetails.agencyName !== it.buyerName) it.buyerParent = x.topAgencyDetails.agencyName;
    const total = num(s.estimatedFunding);
    if (total) { it.valueAmount = total; it.valueCurrency = 'USD'; }
    const ceiling = num(s.awardCeiling); const floor = num(s.awardFloor); const awards = num(s.numberOfAwards);
    it.awardCeilingUsd = ceiling || null;
    it.awardFloorUsd = floor || null;
    it.expectedAwards = awards || null;
    it.costSharing = typeof s.costSharing === 'boolean' ? s.costSharing : null;
    it.eligibleApplicants = (s.applicantTypes || []).map((a) => a.description).filter(Boolean);
    if (s.applicantEligibilityDesc) it.eligibilityNotes = cleanText(s.applicantEligibilityDesc, { maxLength: 1500 });
    it.fundingInstrument = (s.fundingInstruments || []).map((f) => f.description).filter(Boolean).join(', ') || null;
    it.category = (s.fundingActivityCategories || []).map((f) => f.description).filter(Boolean).join(', ') || null;
    if (x.forecast && !x.synopsis) {
        const due = gDate(s.estApplicationResponseDateStr);
        if (due && !it.deadline) { it.deadline = due; it.deadlineEstimated = true; }
        if (s.estSynopsisPostingDateStr) it.expectedOpenDate = gDate(s.estSynopsisPostingDateStr)?.slice(0, 10) || null;
    }
    if (s.agencyContactEmail || s.agencyContactName) {
        it._contact = { name: cleanText(s.agencyContactName)?.split('\n')[0] || null, email: s.agencyContactEmail || null, phone: s.agencyContactPhone || null };
    }
}
