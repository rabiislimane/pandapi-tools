// City, state and provincial bid feeds published as official open data (Socrata / CKAN / OCDS), no API keys.
// Added 2026-12-13 for the small-contractor bid alerts: local bids are where small firms win work.
// Each source yields the same item shape as the national portals, plus buyerRegion (state/province code)
// and buyerCity, so alerts can be filtered by area.
import { fetchJson, cleanText, toIso, num } from '../common.js';

const today = (ctx) => new Date(ctx.now || Date.now()).toISOString().slice(0, 10);
// US Eastern/Pacific local times without an offset: close enough for "days left" (we never show the hour).
const local = (s, offset) => (s ? toIso(/[+-]\d{2}:\d{2}$|Z$/.test(s) ? s : `${String(s).replace(/\.\d+$/, '')}${offset}`) : null);
const oneLine = (t) => (t == null ? null : String(t).replace(/\s+/g, ' ').trim() || null);
const firstSentence = (t, max = 140) => {
    const s = cleanText(t) || '';
    const cut = s.split(/(?<=[.!?])\s|\n/)[0] || s;
    return cut.length > max ? `${cut.slice(0, max - 1).trimEnd()}…` : cut;
};
const soql = async (domain, dataset, params, ctx) => {
    const p = new URLSearchParams({ $limit: '2000', ...params });
    return fetchJson(`https://${domain}/resource/${dataset}.json?${p}`, {}, { log: ctx.log, timeoutMs: 60000 });
};
const wantsTenders = (ctx) => ctx.noticeTypes.has('tender');

// ---------- New York City: City Record Online (all city agencies, NYCHA, H+H, SCA) ----------
export const nyc = {
    id: 'nyc', name: 'NYC City Record (New York City)', countries: ['US'], local: true,
    async* fetchNotices(ctx) {
        if (!wantsTenders(ctx)) return;
        const rows = await soql('data.cityofnewyork.us', 'dg92-zbpx', {
            $where: `type_of_notice_description='Solicitation' AND start_date >= '${ctx.fromDate}' AND (due_date IS NULL OR due_date >= '${today(ctx)}')`,
            $order: 'start_date DESC',
        }, ctx);
        for (const r of rows) {
            yield {
                id: `nyc:${r.request_id}`, source: 'nyc', sourceName: nyc.name, noticeId: r.pin || r.request_id,
                title: cleanText(r.short_title), description: cleanText([r.additional_description_1, r.other_info_1].filter(Boolean).join('\n'), { maxLength: 3000 }),
                noticeType: 'tender', noticeTypeLabel: r.selection_method_description || null, category: r.category_description || null,
                buyerName: r.agency_name || null, buyerCity: 'New York', buyerRegion: 'NY', country: 'US',
                publishedAt: local(r.start_date, '-05:00'), deadline: local(r.due_date, '-05:00'),
                valueAmount: num(r.contract_amount), valueCurrency: num(r.contract_amount) ? 'USD' : null,
                url: `https://a856-cityrecord.nyc.gov/RequestDetail/${r.request_id}`,
            };
        }
    },
};

// ---------- Los Angeles: RAMP open bids (City of LA departments incl. DWP, Airports, Port, plus LA County) ----------
export const lacity = {
    id: 'lacity', name: 'LA RAMP (Los Angeles)', countries: ['US'], local: true,
    async* fetchNotices(ctx) {
        if (!wantsTenders(ctx)) return;
        const rows = await soql('data.lacity.org', 'hf3r-utnq', { $where: `stagename='Open' AND bidpost >= '${ctx.fromDate}'`, $order: 'bidpost DESC' }, ctx);
        for (const r of rows) {
            yield {
                id: `lacity:${r.rampid}`, source: 'lacity', sourceName: lacity.name, noticeId: r.rampid,
                title: cleanText(r.title), description: null, noticeType: 'tender', noticeTypeLabel: r.type || null, category: r.category || null,
                buyerName: r.department || null, buyerCity: 'Los Angeles', buyerRegion: 'CA', country: 'US',
                publishedAt: toIso(`${String(r.bidpost).replace(/\.\d+$/, '')}Z`), deadline: r.closedate ? toIso(`${String(r.closedate).replace(/\.\d+$/, '')}Z`) : null,
                valueAmount: null, valueCurrency: null, url: r.url?.url || 'https://www.rampla.org/s/',
            };
        }
    },
};

// ---------- Delaware: state Marketplace open bids (state agencies, school districts) ----------
export const delaware = {
    id: 'delaware', name: 'Delaware MMP (State of Delaware)', countries: ['US'], local: true,
    async* fetchNotices(ctx) {
        if (!wantsTenders(ctx)) return;
        const rows = await soql('data.delaware.gov', '2hnj-zwix', { $where: `opendate >= '${ctx.fromDate}'`, $order: 'opendate DESC' }, ctx);
        for (const r of rows) {
            yield {
                id: `delaware:${r.contractnumber}`, source: 'delaware', sourceName: delaware.name, noticeId: r.contractnumber,
                title: cleanText(r.contracttitle), description: null, noticeType: 'tender',
                buyerName: r.agencycode ? `State of Delaware (${r.agencycode})` : 'State of Delaware', buyerCity: null, buyerRegion: 'DE', country: 'US',
                publishedAt: local(r.opendate, '-05:00'), deadline: local(r.deadlinedate, '-05:00'), valueAmount: null, valueCurrency: null,
                unspscCodes: String(r.unspsc || '').split(';').map((x) => x.trim()).filter(Boolean),
                url: r.bidurl?.url || 'https://mmp.delaware.gov/Bids/',
            };
        }
    },
};

// ---------- Montgomery County, Maryland: active county solicitations ----------
export const montgomerymd = {
    id: 'montgomerymd', name: 'Montgomery County MD', countries: ['US'], local: true,
    async* fetchNotices(ctx) {
        if (!wantsTenders(ctx)) return;
        const rows = await soql('data.montgomerycountymd.gov', 'eeq6-nnwe', { $where: `status='Active' AND issuancedate >= '${ctx.fromDate}'`, $order: 'issuancedate DESC' }, ctx);
        for (const r of rows) {
            yield {
                id: `montgomerymd:${r.number}`, source: 'montgomerymd', sourceName: montgomerymd.name, noticeId: r.number,
                title: cleanText(r.description), description: null, noticeType: 'tender', noticeTypeLabel: r.type || null,
                category: r.construction === 'Y' ? 'works' : null, setAside: r.lsbrpindicator === 'Y' ? 'Local Small Business Reserve' : null,
                buyerName: r.department ? `Montgomery County MD, ${r.department}` : 'Montgomery County MD', buyerCity: 'Rockville', buyerRegion: 'MD', country: 'US',
                publishedAt: local(r.issuancedate, '-05:00'), deadline: local(r.closingdate, '-05:00'), valueAmount: null, valueCurrency: null,
                url: 'https://www.montgomerycountymd.gov/PRO/solicitations.html',
            };
        }
    },
};

// ---------- Baton Rouge / East Baton Rouge Parish: upcoming bid openings ----------
export const batonrouge = {
    id: 'batonrouge', name: 'Baton Rouge City-Parish', countries: ['US'], local: true,
    async* fetchNotices(ctx) {
        if (!wantsTenders(ctx)) return;
        const rows = await soql('data.brla.gov', 'u9zk-8nix', { $where: `bid_date >= '${today(ctx)}'`, $order: 'bid_date ASC' }, ctx);
        for (const r of rows) {
            const link = /https?:\/\/\S+/.exec(r.note || '')?.[0]?.replace(/[).,]+$/, '');
            const m = /^([A-Z]\d{2}-\d{3,5})\s*-?\s*(.*)$/.exec(r.description || '');
            yield {
                id: `batonrouge:${r.unique_id}`, source: 'batonrouge', sourceName: batonrouge.name, noticeId: m?.[1] || r.unique_id,
                title: oneLine(m ? m[2] : r.description), description: cleanText(r.note), noticeType: 'tender',
                buyerName: r.department_name ? `City of Baton Rouge, ${r.department_name.toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase())}` : 'City of Baton Rouge',
                buyerCity: 'Baton Rouge', buyerRegion: 'LA', country: 'US',
                publishedAt: null, deadline: local(r.bid_date, '-06:00'), valueAmount: null, valueCurrency: null,
                url: link || 'https://www.brla.gov/253/Purchasing',
            };
        }
    },
};

// ---------- US schools and libraries: E-Rate FCC Form 470 (requests for internet, Wi-Fi, network gear) ----------
// A certified Form 470 opens a 28-day competitive bidding window; any provider with a SPIN can bid.
export const erate = {
    id: 'erate', name: 'E-Rate Form 470 (US schools and libraries)', countries: ['US'], local: true,
    async* fetchNotices(ctx) {
        if (!wantsTenders(ctx)) return;
        const rows = [];
        for (let page = 0; page < 5; page++) {
            const batch = await soql('datahub.usac.org', 'jp7a-89nd', {
                $select: 'application_number,form_nickname,f470_number,funding_year,allowable_contract_date,certified_datetime,billed_entity_name,applicant_type,billed_entity_city,billed_entity_state,category_one_description,category_two_description,state_or_local_restrictions_description,rfp_identifier',
                $where: `f470_status='Certified' AND certified_datetime >= '${ctx.fromDate}' AND allowable_contract_date >= '${today(ctx)}'`,
                $order: 'certified_datetime DESC, application_number', $offset: String(page * 2000),
            }, ctx);
            rows.push(...batch);
            if (batch.length < 2000) break;
        }
        // What each form asks for (internet access, Wi-Fi access points, switches...), from the services table.
        const services = new Map();
        for (let i = 0; i < rows.length; i += 150) {
            const ids = rows.slice(i, i + 150).map((r) => `'${r.application_number}'`).join(',');
            try {
                const svc = await soql('datahub.usac.org', '39tn-hjzv', { $select: 'application_number,service_type,function,manufacturer', $where: `application_number in (${ids})`, $limit: '5000' }, ctx);
                for (const x of svc) {
                    const s0 = services.get(x.application_number) || { fn: new Set(), mf: new Set() };
                    const fn = (x.function || x.service_type || '').replace(/^Data Transmission and\/or Internet Access$/i, 'Internet access');
                    if (fn) s0.fn.add(fn.toLowerCase());
                    if (x.manufacturer && !/^(other|n\/a|none)$/i.test(x.manufacturer)) s0.mf.add(x.manufacturer);
                    services.set(x.application_number, s0);
                }
            } catch (e) { ctx.log?.debug?.(`E-Rate services lookup failed: ${e.message}`); }
        }
        for (const r of rows) {
            const need = cleanText([r.category_one_description, r.category_two_description].filter(Boolean).join(' / '));
            const sv = services.get(r.application_number);
            const fns = sv ? [...sv.fn].slice(0, 4) : [];
            const what = fns.length ? `${fns.join(', ')}${sv.mf.size ? ` (${[...sv.mf].slice(0, 2).join(', ')})` : ''}` : null;
            yield {
                id: `erate:${r.application_number}`, source: 'erate', sourceName: erate.name, noticeId: r.application_number,
                title: oneLine(`E-Rate: ${what || firstSentence(need || r.form_nickname || 'services request', 110).toLowerCase()}`.replace(/^E-Rate: (\w)/, (m, c) => `E-Rate: ${c.toUpperCase()}`)).slice(0, 150),
                description: cleanText([need, r.state_or_local_restrictions_description].filter(Boolean).join('\n'), { maxLength: 2000 }),
                noticeType: 'tender', noticeTypeLabel: 'FCC Form 470', category: 'services',
                buyerName: r.billed_entity_name || null, buyerParent: r.applicant_type || null,
                buyerCity: r.billed_entity_city ? r.billed_entity_city.toLowerCase().replace(/\b\w/g, (c) => c.toUpperCase()) : null,
                buyerRegion: r.billed_entity_state || null, country: 'US',
                publishedAt: toIso(`${String(r.certified_datetime).replace(/\.\d+$/, '')}-05:00`),
                // The allowable contract date is the earliest day the applicant may sign: bids must be in before it.
                deadline: local(r.allowable_contract_date, '-05:00'), valueAmount: null, valueCurrency: null,
                url: r.f470_number?.url || `https://opendata.usac.org/E-Rate/E-Rate-Form-470-Tool/`,
            };
        }
    },
};

// ---------- City of Toronto: open solicitations (Toronto Bids Portal) ----------
/** A short title from a Toronto description, which often opens with RFx boilerplate. */
export function torontoTitle(desc, type) {
    const d = oneLine(desc) || '';
    const pats = [
        /(?:submit (?:bids|quotations|proposals) for|invitation[^.]*? for)\s+(?:the\s+)?(?:non-exclusive\s+)?(?:supply (?:and delivery )?of (?:all )?)?(.+?)(?:,? as further (?:described|explained)|,? in accordance|\.\s|$)/i,
        /^\s*(?:Negotiated\s+)?Requests? (?:of|for) (?:Proposals?|Quotations?|Tenders?|Tender)\s*(?:\(n?RFP\)\s*)?for\s+(?:the\s+)?(?:non-exclusive\s+)?(.+?)(?:\.\s|\s{2}|$)/i,
        /^\s*(?:For the Provision of|For:)\s*(.+?)(?:\.\s|$)/i,
        /scope of this RF\w+ (?:includes? )?(?:the )?(?:provision|supply|non-exclusive supply) of (?:all )?(?:labour, )?(.+?)(?:\.\s|$)/i,
        /(?:upcoming [^)]*\)?\s*for the|to provide|requires)\s+(.+?)(?:\.\s|$)/i,
    ];
    let t = null;
    for (const re of pats) { const m = re.exec(d); if (m && m[1] && m[1].length > 8) { t = m[1]; break; } }
    if (!t) t = firstSentence(d.replace(/^(The Works? includes?,? but (is )?not limited to,? the following:?\s*)+/i, '').replace(/^(Project works may include[^:]*:)\s*/i, ''));
    t = t.replace(/^(all |the )/i, '').replace(/^\w/, (c) => c.toUpperCase());
    if (t.length > 130) t = `${t.slice(0, 129).trimEnd()}…`;
    return type ? `${type}: ${t}` : t;
}
const TORONTO_PORTAL = 'https://www.toronto.ca/business-economy/doing-business-with-the-city/searching-bidding-on-city-contracts/toronto-bids-portal/';
export const toronto = {
    id: 'toronto', name: 'City of Toronto (Toronto Bids)', countries: ['CA'], local: true,
    async* fetchNotices(ctx) {
        if (!wantsTenders(ctx)) return;
        const data = await fetchJson('https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/datastore_search?resource_id=f676f46c-de76-4e94-bba7-0a3951aa0603&limit=5000', {}, { log: ctx.log, timeoutMs: 90000 });
        const rows = (data?.result?.records || []).filter((r) => (r['Issue Date'] || '') >= ctx.fromDate && (r['Submission Deadline'] || '9999') >= today(ctx));
        rows.sort((a, b) => (b['Issue Date'] || '').localeCompare(a['Issue Date'] || ''));
        for (const r of rows) {
            const desc = cleanText(r['Solicitation Document Description']);
            yield {
                id: `toronto:${r['Document Number']}`, source: 'toronto', sourceName: toronto.name, noticeId: r['Document Number'],
                title: torontoTitle(desc, r['RFx (Solicitation) Type']),
                description: desc, noticeType: 'tender', noticeTypeLabel: r['RFx (Solicitation) Type'] || null, category: r['High Level Category'] || null,
                buyerName: r.Division ? `City of Toronto, ${r.Division}` : 'City of Toronto', buyerCity: 'Toronto', buyerRegion: 'ON', country: 'CA',
                publishedAt: toIso(`${r['Issue Date']}T09:00:00-05:00`), deadline: r['Submission Deadline'] ? toIso(`${r['Submission Deadline']}T12:00:00-05:00`) : null,
                valueAmount: null, valueCurrency: null, url: `${TORONTO_PORTAL}#${encodeURIComponent(r['Document Number'])}`,
            };
        }
    },
};

// ---------- Quebec: SEAO open data (every Quebec public body: ministries, cities, school boards, health) ----------
// Weekly OCDS files (Monday for the past week). We read the two newest weekly files.
export const quebec = {
    id: 'quebec', name: 'SEAO (Quebec public bodies)', countries: ['CA'], local: true,
    async* fetchNotices(ctx) {
        if (!wantsTenders(ctx)) return;
        const pkg = await fetchJson('https://www.donneesquebec.ca/recherche/api/3/action/package_show?id=systeme-electronique-dappel-doffres-seao', {}, { log: ctx.log });
        const files = (pkg?.result?.resources || []).filter((r) => /^hebdo_\d{8}_\d{8}\.json$/.test(r.name || '')).sort((a, b) => b.name.localeCompare(a.name)).slice(0, 2);
        const byOcid = new Map();
        for (const f of files) {
            const data = await fetchJson(f.url, {}, { log: ctx.log, timeoutMs: 180000 });
            for (const r of data?.releases || []) {
                if (!(r.tag || []).some((t) => t === 'tender' || t === 'tenderUpdate')) continue;
                const prev = byOcid.get(r.ocid);
                if (!prev || (r.date || '') > (prev.date || '')) byOcid.set(r.ocid, r);
            }
        }
        const out = [];
        for (const r of byOcid.values()) {
            const t = r.tender || {};
            if (t.status && t.status !== 'active') continue;
            const start = toIso(t.tenderPeriod?.startDate);
            const end = toIso(t.tenderPeriod?.endDate);
            if (!start || start.slice(0, 10) < ctx.fromDate || (end && end.slice(0, 10) < today(ctx))) continue;
            const buyer = (r.parties || []).find((p) => (p.roles || []).includes('buyer')) || {};
            const items = t.items || [];
            out.push({
                id: `quebec:${r.ocid}`, source: 'quebec', sourceName: quebec.name, noticeId: t.id || r.ocid,
                title: cleanText(t.title), description: cleanText(items.map((i) => i.classification?.description || i.description).filter(Boolean).join('\n')),
                noticeType: 'tender', noticeTypeLabel: t.procurementMethodDetails || null, category: t.mainProcurementCategory || null,
                buyerName: r.buyer?.name || buyer.name || null, buyerCity: buyer.address?.locality || null, buyerRegion: 'QC', country: 'CA',
                buyerParent: buyer.details?.municipal === '1' ? 'Municipal' : null,
                publishedAt: start, deadline: end, valueAmount: null, valueCurrency: null,
                unspscCodes: items.flatMap((i) => [i.classification, ...(i.additionalClassifications || [])]).filter((c) => c?.scheme === 'UNSPSC').map((c) => c.id),
                url: t.documents?.[0]?.url || 'https://seao.gouv.qc.ca/',
                language: r.language || 'fr',
            });
        }
        out.sort((a, b) => (b.publishedAt || '').localeCompare(a.publishedAt || ''));
        yield* out;
    },
};

export const LOCAL_SOURCES = { nyc, lacity, delaware, montgomerymd, batonrouge, erate, toronto, quebec };
