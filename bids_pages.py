"""Bid alerts for small contractors (2026-12-13, thread "Win paying contractors for tender alerts").

Pages:
  bid-alerts/                 the offer: free weekly bid alerts for your trade and area, daily Pro, sign-up form
  bids/                       hub: open bids by trade, refreshed daily
  bids/<trade>/               every open bid for one trade (all areas)
  bids/<trade>/<area>/        one trade in one state, province or the UK, when 5+ bids are open there
Data: bids/data/feed.json, written every morning by `node bids/build_feed.mjs` on GitHub Actions
(.github/workflows/bids-daily.yml), which then runs `python3 bids_pages.py` and commits. Costs $0.
Sign-ups post to the Pandapi Bid Alerts Google Apps Script web app (ops/bid-alerts/apps-script/Code.gs in the project files, kept out of this public repo; URL in bids/config.json),
which stores subscribers in a private Google Sheet and sends the emails from the Pandapi Gmail.
"""
import html
import json
import os
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone

E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
FEED = os.path.join(HERE, "bids", "data", "feed.json")
TRADES = json.load(open(os.path.join(HERE, "bids", "trades.json"), encoding="utf-8"))["trades"]
CONFIG = json.load(open(os.path.join(HERE, "bids", "config.json"), encoding="utf-8"))
BY_TRADE = {t["slug"]: t for t in TRADES}
MIN_AREA = 5  # open bids needed for a trade + area page
PRO_PRICE = CONFIG.get("proPrice", "US$9 a month")

US = {"AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware",
      "DC": "Washington DC", "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
      "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi",
      "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
      "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island",
      "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
      "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming", "PR": "Puerto Rico"}
CA = {"AB": "Alberta", "BC": "British Columbia", "MB": "Manitoba", "NB": "New Brunswick", "NL": "Newfoundland and Labrador", "NS": "Nova Scotia",
      "ON": "Ontario", "PE": "Prince Edward Island", "QC": "Quebec", "SK": "Saskatchewan", "YT": "Yukon", "NT": "Northwest Territories", "NU": "Nunavut"}
COUNTRY = {"US": "United States", "CA": "Canada", "GB": "United Kingdom"}
SOURCES = {
    "sam": ("SAM.gov", "US federal agencies, every state"), "erate": ("E-Rate Form 470", "US schools and libraries asking for internet, Wi-Fi and network gear"),
    "nyc": ("NYC City Record", "New York City agencies, NYCHA, H+H, School Construction Authority"), "lacity": ("LA RAMP", "City of Los Angeles departments, DWP, LA County"),
    "delaware": ("Delaware Marketplace", "State of Delaware agencies and school districts"), "montgomerymd": ("Montgomery County MD", "County government"),
    "batonrouge": ("Baton Rouge City-Parish", "City-Parish departments"), "canadabuys": ("CanadaBuys", "Government of Canada, every province"),
    "toronto": ("City of Toronto", "Toronto Bids Portal"), "quebec": ("SEAO", "Every Quebec public body: ministries, cities, school service centres, health"),
    "uk-cf": ("Contracts Finder", "UK central government, councils, NHS, schools"),
}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


AREAS = {}  # code -> (country, region, name, slug)
for k, v in US.items():
    AREAS[f"US-{k}"] = ("US", k, v, slug(v))
for k, v in CA.items():
    AREAS[f"CA-{k}"] = ("CA", k, v, slug(v))
AREAS["GB"] = ("GB", None, "the United Kingdom", "united-kingdom")
AREA_BY_SLUG = {v[3]: k for k, v in AREAS.items()}


def load():
    if not os.path.exists(FEED):
        return None
    with open(FEED, encoding="utf-8") as f:
        return json.load(f)


def nice(iso):
    if not iso:
        return "see notice"
    d = datetime.fromisoformat(iso[:10])
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def days_left(iso, today):
    if not iso:
        return None
    return (datetime.fromisoformat(iso[:10]) - datetime.fromisoformat(today)).days


def where(it):
    regs = [r for r in it["r"] if r != "*"]
    names = [US.get(r) if it["c"] == "US" else CA.get(r, r) if it["c"] == "CA" else r for r in regs]
    bits = [b for b in [it.get("y"), ", ".join(n for n in names[:2] if n)] if b]
    return ", ".join(bits) or COUNTRY.get(it["c"], it["c"])


def in_area(it, code):
    c, r = AREAS[code][0], AREAS[code][1]
    return it["c"] == c and (r is None or r in it["r"])


def area_counts(items):
    cnt = Counter()
    for it in items:
        if it["c"] == "GB":
            cnt["GB"] += 1
            continue
        for r in it["r"]:
            code = f"{it['c']}-{r}"
            if code in AREAS:
                cnt[code] += 1
    return cnt


# ---------- shared blocks ----------
def area_options(selected=None):
    out = ['<option value="">Everywhere we cover</option>']
    for c, regions in (("US", US), ("CA", CA)):
        out.append(f'<optgroup label="{COUNTRY[c]}"><option value="{c}"{" selected" if selected == c else ""}>All of {COUNTRY[c]}</option>')
        for k, v in sorted(regions.items(), key=lambda x: x[1]):
            code = f"{c}-{k}"
            out.append(f'<option value="{code}"{" selected" if selected == code else ""}>{E(v)}</option>')
        out.append("</optgroup>")
    out.append(f'<option value="GB"{" selected" if selected == "GB" else ""}>United Kingdom</option>')
    return "".join(out)


def signup(trade=None, area=None, src="bid-alerts", heading="Get these bids by email, free"):
    url = CONFIG.get("execUrl") or ""
    opts = "".join(f'<option value="{t["slug"]}"{" selected" if t["slug"] == trade else ""}>{E(t["name"])}</option>' for t in TRADES)
    return f"""<section class="card signup" id="signup" aria-labelledby="signup-h">
<h2 id="signup-h">{E(heading)}</h2>
<p>Pick your trade and area. Every Monday you get the new public bids that fit, with the deadline and a link to the official notice. Free, no card, unsubscribe in one click.</p>
<form class="bid-form" method="post" action="{E(url)}" data-exec="{E(url)}">
<label for="f-trade-{src}">Your trade</label>
<select id="f-trade-{src}" name="trades" required>{opts}</select>
<label for="f-area-{src}">Where you work</label>
<select id="f-area-{src}" name="areas">{area_options(area)}</select>
<label for="f-email-{src}">Your email</label>
<input id="f-email-{src}" name="email" type="email" autocomplete="email" required placeholder="you@yourcompany.com">
<input type="hidden" name="src" value="{E(src)}">
<div class="hp" aria-hidden="true"><label>Leave empty <input name="website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn" type="submit">Send me free bid alerts</button>
<p class="form-msg" role="status" aria-live="polite"></p>
</form>
</section>"""


FORM_JS = """<script>
document.querySelectorAll('form.bid-form').forEach(function (f) {
  f.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var msg = f.querySelector('.form-msg'), btn = f.querySelector('button');
    var url = f.getAttribute('data-exec');
    if (!url) { msg.textContent = 'Sign-up opens in a few minutes. Please try again shortly.'; return; }
    btn.disabled = true; msg.textContent = 'Sending...';
    fetch(url, { method: 'POST', mode: 'no-cors', body: new URLSearchParams(new FormData(f)) })
      .then(function () { msg.innerHTML = '<b>Almost done.</b> Check your inbox and open the email called <b>Confirm your bid alerts</b>. It also lists open bids for you right now.'; f.reset(); })
      .catch(function () { msg.textContent = 'Something went wrong. Please try again in a minute.'; })
      .finally(function () { btn.disabled = false; });
  });
});
</script>"""

CSS = """<style>
.signup{border:2px solid #84cc16;background:#f7fee7;margin:1.5rem 0;padding:1.2rem 1.4rem}
.bid-form label{display:block;font-weight:600;margin:.7rem 0 .25rem}
.bid-form select,.bid-form input[type=email]{width:100%;max-width:440px;padding:.6rem;font-size:1rem;border:1px solid #a3a3a3;border-radius:6px;background:#fff}
.bid-form .btn{margin-top:1rem;font-size:1.05rem}
.bid-form .hp{position:absolute;left:-9999px}
.form-msg{margin-top:.8rem;font-size:1rem}
.bids td,.bids th{vertical-align:top}
.bids .tag{display:inline-block;background:#ecfccb;color:#365314;border-radius:4px;padding:0 .35rem;font-size:.82rem;margin-top:.2rem}
.tradegrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:.6rem;padding:0;list-style:none}
.tradegrid li a{display:block;border:1px solid #d4d4d4;border-radius:8px;padding:.7rem .9rem;text-decoration:none}
.tradegrid li a b{display:block}
.price{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem;margin:1rem 0}
.price .card{margin:0}
.price .big{font-size:1.6rem;font-weight:700;color:#3f6212}
</style>"""


def table(items, today, limit=400):
    rows = []
    for it in items[:limit]:
        dl = days_left(it.get("d"), today)
        left = f'<br><span class="muted">{dl} days left</span>' if dl is not None else ""
        tags = []
        if it.get("a"):
            tags.append(it["a"])
        if it.get("k") == "p":
            tags.append("early notice")
        tag_html = "".join(f' <span class="tag">{E(t)}</span>' for t in tags)
        src = SOURCES.get(it["s"], (it["s"],))[0]
        rows.append(f'<tr><th scope="row">{nice(it.get("d"))}{left}</th>'
                    f'<td><a href="{E(it["u"])}" rel="nofollow noopener">{E(it["t"] or "Untitled bid")}</a>{tag_html}</td>'
                    f'<td>{E(it.get("b") or "")}</td><td>{E(where(it))}</td><td>{E(src)}</td></tr>')
    more = f'<p class="muted">Showing {limit} of {len(items)} open bids. The email alert sends every bid that fits you.</p>' if len(items) > limit else ""
    return ('<div class="table-scroll"><table class="cmp bids"><thead><tr><th scope="col">Closes</th><th scope="col">Bid</th>'
            '<th scope="col">Buyer</th><th scope="col">Where</th><th scope="col">Source</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>{more}')


def ld_json(objs):
    return "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in objs)


def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faq]}


def fix_head(h):
    """Our pages post the sign-up form to the Apps Script web app: allow that one host."""
    hosts = "https://script.google.com https://script.googleusercontent.com"
    return h.replace("form-action 'none'", f"form-action {hosts}").replace("connect-src 'self' blob: data:", f"connect-src 'self' blob: data: {hosts}")


def sources_list():
    return "<ul>" + "".join(f"<li><b>{E(n)}</b>: {E(d)}</li>" for n, d in SOURCES.values()) + "</ul>"


# ---------- pages ----------
LANDING_FAQ = [
    ("Is it really free?", "Yes. The free plan emails you once a week (Mondays) with every new bid for your trade and area. No card, no trial that turns into a bill."),
    ("What does Pro add?", f"A daily email instead of weekly, so you see each bid up to 6 days sooner, plus more trades and areas and deadline reminders. Founding price {PRO_PRICE}, month to month, cancel in one click."),
    ("Where do the bids come from?", "Only official public sources: SAM.gov, E-Rate Form 470, NYC City Record, Los Angeles RAMP, the State of Delaware, Montgomery County MD, Baton Rouge, CanadaBuys, the City of Toronto, Quebec's SEAO and UK Contracts Finder. Each bid links to the official notice, where you get the documents and submit."),
    ("Do you cover my city or county?", "Maybe not yet. We cover US federal bids in every state, schools' E-Rate requests in every state, and the cities and states listed above. Most county and city portals (BidNet, DemandStar, Bonfire, PlanetBids members) are not in our feed. Tell us yours by replying to any alert, and we add the ones people ask for first."),
    ("How do I change my trade or area?", "Sign up again with the same email and the new trade or area; we update your choice. Every alert also has one-click links to unsubscribe or delete your data."),
    ("Do you share or sell my email?", "No. Your email is used only to send the alerts you asked for. See the <a href=\"../privacy/\">privacy policy</a>."),
]


def landing(d, head, foot, site_url):
    path = "bid-alerts/"
    items = d["items"]
    today = d["today"]
    by_src = Counter(it["s"] for it in items)
    new_week = sum(1 for it in items if it.get("f", "") >= d["generatedAt"][:10] or (it.get("p") or "") >= today[:8])
    counts = d["byTrade"]
    trade_links = "".join(
        f'<li><a href="../bids/{t["slug"]}/"><b>{E(t["name"])}</b><span class="muted">{counts.get(t["slug"], 0)} open bids</span></a></li>' for t in TRADES)
    title = "Free government bid alerts for small contractors (cleaning, IT, construction)"
    desc = f"Free weekly email with new public bids for your trade and area: {len(items):,} open bids today from SAM.gov, cities, states, schools, Canada and the UK. Daily alerts {PRO_PRICE}."
    comp = [
        ("Pandapi Bid Alerts", "Free weekly; daily " + PRO_PRICE, "Yes, free", "Month to month, cancel in one click"),
        ("GovernmentBids (State and Federal Bids)", "US$45-55 a month, US$420 a year", "No", "Paid plans"),
        ("BidNet Direct", "about US$395 a year, priced per state", "Free plan has no email alerts", "Yearly, auto-renews"),
        ("DemandStar", "free for 1 agency; US$35+ a year per county, US$2,599 a year national", "1 agency only", "Yearly"),
        ("BidPrime", "about US$1,500-3,000 a year (regional)", "No", "Yearly"),
        ("HigherGov", "US$500 a year (starter)", "No", "Yearly"),
    ]
    comp_rows = "".join(f"<tr><th scope='row'>{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td><td>{E(e)}</td></tr>" for a, b, c, e in comp)
    extra = '<link rel="stylesheet" href="../assets/guides.css">\n' + CSS + "\n" + ld_json([
        {"@context": "https://schema.org", "@type": "Service", "name": "Pandapi Bid Alerts", "serviceType": "Government bid alerts",
         "description": desc, "areaServed": ["US", "CA", "GB"], "provider": {"@type": "Organization", "name": "Pandapi"},
         "offers": [{"@type": "Offer", "name": "Free weekly alerts", "price": "0", "priceCurrency": "USD"}]},
        faq_ld(LANDING_FAQ)])
    body = f"""<main><div class="wrap article outcome">
<nav class="crumbs" aria-label="Breadcrumb"><a href="../">Pandapi Tools</a> › <span>Bid alerts</span></nav>
<h1>Government bids for your trade, in your inbox. Free.</h1>
<p class="lede">Small cleaning, landscaping, IT, construction and trade companies win public contracts every week, but the bids are spread over dozens of websites. We read the official ones every morning and email you only the bids that fit your trade and your area. <b>{len(items):,} bids are open today.</b></p>
{signup(src="bid-alerts")}
<section class="content prose">
<h2>How it works</h2>
<ol class="steps">
<li><b>Pick your trade and area</b> above and enter your email.</li>
<li><b>Confirm</b> with one click in the email we send. It already lists the open bids for you.</li>
<li><b>Every Monday</b> you get the new bids: what is being bought, who is buying, where, the deadline and the link to the official notice.</li>
</ol>
<h2>Free or Pro</h2>
<div class="price">
<div class="card"><h3>Free</h3><p class="big">US$0</p><ul><li>Weekly email (Monday)</li><li>1 trade, 1 area</li><li>Every source we cover</li><li>No card</li></ul></div>
<div class="card"><h3>Pro (founding price)</h3><p class="big">{E(PRO_PRICE)}</p><ul><li>Daily email: see bids up to 6 days sooner</li><li>All the trades and areas you want</li><li>Deadline reminders</li><li>Month to month, cancel in one click</li></ul><p class="muted">Start free; every alert has a link to switch to daily.</p></div>
</div>
<h2>Open bids by trade, today</h2>
<ul class="tradegrid">{trade_links}</ul>
<h2>Where the bids come from</h2>
<p>Official public sources only, read every morning ({', '.join(f'{SOURCES[k][0]} {v}' for k, v in by_src.most_common() if k in SOURCES)} open bids today):</p>
{sources_list()}
<p><b>What we don't cover yet:</b> most county, city and school district portals in the US (the members of BidNet, DemandStar, Bonfire and PlanetBids), and Canadian provinces outside Quebec and Toronto. If you need those today, BidNet and DemandStar are better for you. Reply to any alert to tell us your portals.</p>
<h2>Compared with paid bid services</h2>
<div class="table-scroll"><table class="cmp"><thead><tr><th scope="col">Service</th><th scope="col">Price</th><th scope="col">Free email alerts</th><th scope="col">Contract</th></tr></thead><tbody>{comp_rows}</tbody></table></div>
<p class="sources">Prices from each company's own pages or public listings, checked 13 Dec 2026. They change; check before you buy.</p>
<h2>Questions</h2>
{''.join(f'<details><summary>{E(q)}</summary><p>{a}</p></details>' for q, a in LANDING_FAQ)}
<h2>Guides</h2>
<ul>
<li><a href="../find-government-cleaning-contracts/">How to find government cleaning contracts to bid on</a></li>
<li><a href="../sam-gov-email-alerts/">How to set up SAM.gov email alerts</a></li>
<li><a href="../govspend-alternative/">GovSpend alternatives for small firms</a></li>
<li><a href="../bids/">All open bids by trade</a></li>
<li><a href="../alertes-appels-d-offres/" hreflang="fr" lang="fr">Au Québec? Alertes d'appels d'offres en français</a></li>
</ul>
</section>
<p class="byline">Updated {nice(d['today'])} · by the Pandapi team</p>
</div></main>
{FORM_JS}
"""
    return fix_head(head(title, desc[:158], path, "api/public-tenders-feed.png", extra)) + body + foot("../")


def trade_page(d, t, head, foot, site_url, area=None):
    today = d["today"]
    items = [it for it in d["items"] if t["slug"] in it["tr"]]
    if area:
        items = [it for it in items if in_area(it, area)]
    items.sort(key=lambda it: (it.get("d") or "9999"))
    depth = "../../../" if area else "../../"
    aname = AREAS[area][2] if area else None
    path = f"bids/{t['slug']}/" + (f"{AREAS[area][3]}/" if area else "")
    where_txt = f" in {aname}" if area else ""
    title = f"{t['name']} bids{where_txt}: {len(items)} open government contracts (updated daily)"
    if len(title) > 70:
        title = f"{t['name']} bids{where_txt} ({len(items)} open, updated daily)"
    srcs = Counter(SOURCES.get(it["s"], (it["s"],))[0] for it in items)
    desc = (f"{len(items)} open public bids for {t['short']}{where_txt} from {', '.join(s for s, _ in srcs.most_common(4))}. "
            f"Deadlines, buyers and links to the official notices. Free weekly email alert.")[:158]
    sub_areas = ""
    if not area:
        ac = area_counts(items)
        links = [f'<a href="{AREAS[c][3]}/">{E(AREAS[c][2])} ({n})</a>' for c, n in sorted(ac.items(), key=lambda x: -x[1]) if n >= MIN_AREA]
        if links:
            sub_areas = f"<p><b>By area:</b> {' · '.join(links)}</p>"
    else:
        sub_areas = f'<p><a href="../">All {E(t["short"])} bids</a> · <a href="{depth}bid-alerts/">Free bid alerts</a></p>'
    erate_note = ""
    if t["slug"] == "it-services":
        erate_note = ("<p><b>E-Rate:</b> many of these are FCC Form 470 requests from schools and libraries for internet, Wi-Fi, switches and firewalls. "
                      "Any IT company can bid; to be paid through E-Rate you need a free SPIN (service provider number) from USAC. "
                      "Bids are due before the allowable contract date shown as the closing date.</p>")
    crumbs = (f'<a href="{depth}">Pandapi Tools</a> › <a href="{depth}bids/">Open bids</a> › '
              + (f'<a href="../">{E(t["name"])}</a> › <span>{E(aname)}</span>' if area else f'<span>{E(t["name"])}</span>'))
    faq = [
        (f"How do I bid on these {t['short']} contracts?", "Open the bid, read the documents on the official site, and register there if needed (SAM.gov registration for US federal bids, a free SPIN for E-Rate, the agency's portal for city bids). Submit before the closing date."),
        ("How often is this list updated?", f"Every morning. It lists open bids only, soonest deadline first. Last update: {nice(today)}."),
        (f"Can I get new {t['short']} bids by email?", "Yes, free: pick your trade and area in the form on this page and you get the new bids every Monday. Daily alerts are part of Pro."),
    ]
    extra = f'<link rel="stylesheet" href="{depth}assets/guides.css">\n' + CSS + "\n" + ld_json([
        {"@context": "https://schema.org", "@type": "Dataset", "name": title, "description": desc, "isAccessibleForFree": True,
         "dateModified": today, "creator": {"@type": "Organization", "name": "Pandapi"}, **({"url": f"{site_url}/{path}"} if site_url else {})},
        faq_ld(faq)])
    lede = (f"<b>{len(items)} open bids</b> for {E(t['short'])}{E(where_txt)}, soonest deadline first, from official public sources. "
            f"Updated every morning.")
    body = f"""<main><div class="wrap article outcome">
<nav class="crumbs" aria-label="Breadcrumb">{crumbs}</nav>
<h1>Open {E(t['name'].lower())} bids{E(where_txt)}</h1>
<p class="lede">{lede}</p>
{sub_areas}
{signup(trade=t['slug'], area=area, src=path.strip('/').replace('/', '_'), heading=f"Get new {t['short']} bids by email, free")}
<section class="content prose">
<h2>Open now</h2>
{erate_note}
{table(items, today) if items else '<p>No open bids right now. New bids are posted every day: sign up above and we email you when one fits.</p>'}
<h2>Questions</h2>
{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faq)}
</section>
<p class="byline">Updated {nice(today)} · by the Pandapi team · <a href="{depth}bid-alerts/">About Pandapi Bid Alerts</a></p>
</div></main>
{FORM_JS}
"""
    return fix_head(head(title, desc, path, "api/public-tenders-feed.png", extra)) + body + foot(depth)


def hub(d, head, foot, site_url):
    path = "bids/"
    counts = d["byTrade"]
    title = f"Open government bids by trade ({d['total']:,} open, updated daily)"
    desc = f"{d['total']:,} open public bids for small contractors, sorted into {len(TRADES)} trades: cleaning, landscaping, IT, construction, HVAC and more. Updated every morning."[:158]
    trade_links = "".join(
        f'<li><a href="{t["slug"]}/"><b>{E(t["name"])}</b><span class="muted">{counts.get(t["slug"], 0)} open bids</span></a></li>' for t in TRADES)
    extra = '<link rel="stylesheet" href="../assets/guides.css">\n' + CSS
    body = f"""<main><div class="wrap article outcome">
<nav class="crumbs" aria-label="Breadcrumb"><a href="../">Pandapi Tools</a> › <span>Open bids</span></nav>
<h1>Open government bids by trade</h1>
<p class="lede"><b>{d['total']:,} open bids</b> from SAM.gov, schools (E-Rate), New York City, Los Angeles, Delaware, Montgomery County MD, Baton Rouge, CanadaBuys, Toronto, Quebec and the UK. Updated every morning ({nice(d['today'])}).</p>
<ul class="tradegrid">{trade_links}</ul>
{signup(src="bids-hub")}
</div></main>
{FORM_JS}
"""
    return fix_head(head(title, desc, path, "api/public-tenders-feed.png", extra)) + body + foot("../")


def render_all(head, foot, site_url, write):
    """Write every bid page and bids/offer.json. Returns [(path, lastmod)] for the sitemap, or [] without data."""
    d = load()
    if not d:
        return []
    out = []
    write("bid-alerts/index.html", landing(d, head, foot, site_url))
    out.append(("bid-alerts/", d["today"]))
    write("bids/index.html", hub(d, head, foot, site_url))
    out.append(("bids/", d["today"]))
    for t in TRADES:
        write(f"bids/{t['slug']}/index.html", trade_page(d, t, head, foot, site_url))
        out.append((f"bids/{t['slug']}/", d["today"]))
        ac = area_counts([it for it in d["items"] if t["slug"] in it["tr"]])
        for code, n in ac.items():
            if n >= MIN_AREA:
                write(f"bids/{t['slug']}/{AREAS[code][3]}/index.html", trade_page(d, t, head, foot, site_url, area=code))
                out.append((f"bids/{t['slug']}/{AREAS[code][3]}/", d["today"]))
    import bids_fr  # French pages for Quebec contractors
    out += bids_fr.render_fr(d, head, foot, write)
    prune_stale({p for p, _ in out})
    write("bids/offer.json", json.dumps({k: v for k, v in CONFIG.items() if k.startswith("pro")}, ensure_ascii=False) + "\n")
    return out


def prune_stale(live):
    """Delete generated bid pages whose trade or area no longer has enough open bids (they would show stale bids)."""
    import shutil
    for top in ("bids", "appels-d-offres"):
        base = os.path.join(HERE, top)
        for dirpath, dirnames, filenames in os.walk(base, topdown=False):
            rel = os.path.relpath(dirpath, HERE).replace(os.sep, "/") + "/"
            if rel in (f"{top}/", "bids/data/") or rel.startswith("bids/data/"):
                continue
            if "index.html" in filenames and rel not in live and not any(p.startswith(rel) for p in live):
                shutil.rmtree(dirpath, ignore_errors=True)


# Pages Google already shows for tender searches: send their readers to the free bid alerts.
PROMOTE = {
    "find-government-cleaning-contracts": ("cleaning", "Free alert: new cleaning and janitorial bids by email every week"),
    "government-tender-alerts": (None, "New: free weekly bid alerts for small contractors, no account needed"),
    "govspend-alternative": (None, "Small firm? Get free weekly bid alerts for your trade and area"),
    "govwin-alternative": (None, "Small firm? Get free weekly bid alerts for your trade and area"),
    "sam-gov-email-alerts": (None, "Easier: one free weekly email with SAM.gov plus city, state, school and Canada bids for your trade"),
    "government-tenders-api": (None, "Not a developer? Get free weekly bid alerts by email instead"),
    "ted-tenders-api": (None, "Not a developer? Get free weekly bid alerts by email instead"),
    "contracts-finder-api": (None, "Not a developer? Get free weekly bid alerts by email instead"),
    "sam-gov-api-alternative": (None, "Not a developer? Get free weekly bid alerts by email instead"),
    "government-it-tenders": ("it-services", "Free alert: IT, network and E-Rate bids for your state, by email every week"),
}
MARK = "<!-- bid-alerts-promo -->"


def promote(write_root):
    """Insert a short bid-alerts box after the lede of each PROMOTE page (idempotent; run after the pages are built)."""
    done = 0
    for slug_, (trade, text) in PROMOTE.items():
        f = os.path.join(write_root, slug_, "index.html")
        if not os.path.exists(f):
            continue
        h = open(f, encoding="utf-8").read()
        if MARK in h:
            continue
        href = f"../bids/{trade}/" if trade else "../bid-alerts/"
        box = (f'{MARK}<div class="card cta" style="border:2px solid #84cc16;background:#f7fee7"><p><b>{E(text)}.</b> '
               f'Pick your trade and area; we email you the new public bids with deadlines and links. Free, unsubscribe in one click. '
               f'<a class="btn" href="{href}#signup">Get free bid alerts</a></p></div>')
        m = re.search(r'<p class="lede">.*?</p>', h, flags=re.S)
        if not m:
            continue
        h = h[:m.end()] + "\n" + box + h[m.end():]
        with open(f, "w", encoding="utf-8") as out:
            out.write(h)
        done += 1
    return done


def update_sitemap(site_url, pages):
    """Replace the bid pages in sitemap.xml (pages come and go as bids open and close)."""
    sm = os.path.join(HERE, "sitemap.xml")
    with open(sm, encoding="utf-8") as f:
        s = f.read()
    s = re.sub(r"<url><loc>" + re.escape(site_url) + r"/(?:bids/[^<]*|bid-alerts/|appels-d-offres/[^<]*|alertes-appels-d-offres/)</loc><lastmod>[0-9-]+</lastmod></url>\n?", "", s)
    add = "".join(f"<url><loc>{site_url}/{p}</loc><lastmod>{m}</lastmod></url>\n" for p, m in pages)
    s = s.replace("</urlset>", add + "</urlset>")
    with open(sm, "w", encoding="utf-8") as f:
        f.write(s)


if __name__ == "__main__":
    import build  # head/foot/SITE_URL/write; build.py only writes files under its __main__ guard

    pages = render_all(build.head, build.foot, build.SITE_URL, build.write)
    if pages and build.SITE_URL:
        update_sitemap(build.SITE_URL, pages)
    print("bid pages:", len(pages), "promo boxes added:", promote(HERE))
