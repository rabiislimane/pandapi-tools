"""Shopify Price History tool page (thread "Build Shopify price history page", 2026-12-09).

Search demand: Google autocomplete "shopify price history", "shopify price history app" (ops/signals.md, 2026-12-07).
Competitor study: ops/competitors/tool-shopify-price-history.md.
The free tool (shopify-price-history/core.js + app.js) reads a product's public .js/.json files from the visitor's browser
and keeps the history in that browser (localStorage). The paid path is the Competitor Price Monitor outcome page
(shopify-products-price-monitor writes PRICE_HISTORY.csv every monitoring run since 1.0.14).

The "real example" section uses ONLY real numbers: the Black Friday sample runs in samples_data/ (run ids on the page) and
one read of each product's public .js file on 2026-12-09 (no Apify run). build() asserts the sample numbers against
samples_data so a typo can't slip in.
"""
import html
import json
import os

E = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
DATES = [("2026-11-25", "25 Nov", "before Black Friday"), ("2026-11-27", "27 Nov", "Black Friday"),
         ("2026-11-30", "30 Nov", "Cyber Monday"), ("2026-12-09", "9 Dec", "two weeks later")]
# (store, product, link, prices per DATES; None = not recorded that day)
EXAMPLES = [
    ("Rothy's", "The Cozy Clog, ReVelvet Cream Herringbone", "https://rothys.com/products/womens-cozy-clog-revelvet-cream-herringbone", [119, 99, 119, 170]),
    ("Kylie Cosmetics", "Plumping Matte Lip Kit", "https://kyliecosmetics.com/products/plumping-lip-kit", [35, 24.5, 28, 35]),
    ("Kylie Cosmetics", "Supple Glaze Hydrating Primer", "https://kyliecosmetics.com/products/supple-glaze-hydrating-primer", [29, 20.3, 23.2, 29]),
    ("Allbirds", "Women's Wool Cruiser, Port", "https://www.allbirds.com/products/womens-wool-cruiser-port-port-sole", [None, 120, 72, 84]),
]
RUNS = "Sample runs: apparel ZzxHjohCkQbkbLrLl, AjuzoIwqz4ND0DFe5, goCVvfwYUXDNWNNd7; beauty jccWvPlqee2QAVa6P, eHxVRcjll7YmXybW7, grmtWgLJJDPDzGca1"


def _check_against_samples():
    """Every Black Friday / Cyber Monday number above must match a row in samples_data."""
    rows = {}
    for key in ("apparel", "beauty"):
        for suf, idx in (("bf", 1), ("cm", 2)):
            with open(os.path.join(HERE, "samples_data", f"{key}-{suf}.json")) as f:
                for s in json.load(f)["stores"]:
                    for x in s["topDrops"]:
                        rows.setdefault(x["url"], {})[(idx - 1, "old")] = x["old"]
                        rows[x["url"]][(idx, "new")] = x["new"]
                    for x in s.get("priceUps", []):
                        rows.setdefault(x["url"], {})[(idx, "up")] = x["price"]
    for _, _, url, p in EXAMPLES:
        seen = rows.get(url, {})
        for (i, _kind), v in seen.items():
            assert p[i] == v, f"{url}: day {i} is {p[i]} on the page but {v} in samples_data"
        assert seen, f"{url} not found in samples_data"


def money(v):
    return "not recorded" if v is None else (f"${v:,.2f}".replace(".00", ""))


def chart(prices, w=360, h=118):
    """One small step chart per product (one series, so no legend; values labelled, native hover titles)."""
    pts = [(i, v) for i, v in enumerate(prices) if v is not None]
    lo, hi = min(v for _, v in pts), max(v for _, v in pts)
    pad_x, top, bot = 30, 22, 40
    x = lambda i: pad_x + i * (w - 2 * pad_x) / (len(DATES) - 1)
    y = lambda v: top + (hi - v) / ((hi - lo) or 1) * (h - top - bot)
    d = f"M{x(pts[0][0]):.1f} {y(pts[0][1]):.1f}" + "".join(f" H{x(i):.1f} V{y(v):.1f}" for i, v in pts[1:])
    out = [f'<svg class="ph-ex-chart" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Price by date: '
           + E("; ".join(f"{DATES[i][1]} {money(v)}" for i, v in pts)) + '">',
           f'<line x1="{pad_x - 8}" x2="{w - pad_x + 8}" y1="{h - 14}" y2="{h - 14}" class="ph-ex-axis"/>',
           f'<path d="{d}" class="ph-ex-line"/>']
    prev = None
    for i, v in pts:
        ly = y(v) + 19 if prev is not None and v < prev else y(v) - 9   # drops are labelled under the dot, so the line never crosses the label
        prev = v
        out.append(f'<g><title>{E(DATES[i][1])} ({E(DATES[i][2])}): {E(money(v))}</title><circle cx="{x(i):.1f}" cy="{y(v):.1f}" r="5" class="ph-ex-dot"/>'
                   f'<text x="{x(i):.1f}" y="{ly:.1f}" text-anchor="middle">{E(money(v))}</text></g>')
    for i, (_, short, _) in enumerate(DATES):
        out.append(f'<text x="{x(i):.1f}" y="{h - 2}" text-anchor="middle" class="ph-ex-date">{E(short)}</text>')
    out.append("</svg>")
    return "".join(out)


def example_section():
    _check_against_samples()
    cards = "".join(f'<figure class="card ph-ex"><figcaption><b>{E(p)}</b><span class="meta">{E(s)}</span></figcaption>{chart(prices)}</figure>'
                    for s, p, _, prices in EXAMPLES)
    head = "".join(f'<th scope="col">{E(short)}<br><span class="meta">{E(lab)}</span></th>' for _, short, lab in DATES)
    body = "".join(f'<tr><th scope="row"><a href="{E(u)}" rel="nofollow">{E(p)}</a><br><span class="meta">{E(s)}</span></th>'
                   + "".join(f'<td class="num">{E(money(v))}</td>' for v in prices) + "</tr>" for s, p, u, prices in EXAMPLES)
    return f"""
<style>
.ph-ex-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:12px;margin:12px 0}}
.ph-ex{{margin:0;padding:12px}}.ph-ex figcaption{{display:flex;flex-direction:column;margin-bottom:4px}}
.ph-ex-chart{{display:block;max-width:100%;height:auto;color:var(--accent);overflow:visible}}
.ph-ex-chart text{{font-size:12px;fill:var(--text);font-variant-numeric:tabular-nums}}.ph-ex-chart .ph-ex-date{{fill:var(--muted);font-size:11px}}
.ph-ex-line{{fill:none;stroke:currentColor;stroke-width:2;stroke-linejoin:round}}.ph-ex-dot{{fill:currentColor;stroke:var(--surface);stroke-width:2}}
.ph-ex-axis{{stroke:var(--border);stroke-width:1}}
</style>
<section class="content" id="real-example">
<h2>A real Shopify price history: Black Friday 2026</h2>
<p>We watched a few public Shopify stores through Black Friday with our price monitor, then read the same product pages again on 9 December. Here is what four prices actually did:</p>
<div class="ph-ex-grid">{cards}</div>
<div class="table-wrap"><table class="preview" aria-label="Prices by date"><thead><tr><th scope="col">Product</th>{head}</tr></thead><tbody>{body}</tbody></table></div>
<ul>
<li><b>Deals reverse fast.</b> Kylie's lip kit went from $35 to $24.50 on Black Friday, back up to $28 on Cyber Monday and to $35 by 9 December. Cyber Monday was not the better day to buy it.</li>
<li><b>"Back to full price" can mean higher than before.</b> Rothy's clog was $119 on 25 November, $99 on Black Friday, $119 again on Cyber Monday and $170 on 9 December.</li>
<li><b>Not every store discounts on Black Friday.</b> Allbirds held this shoe at $120 on Black Friday, cut it 40% to $72 on Cyber Monday, and on 9 December sold it at $84 while showing $120 as the "was" price.</li>
</ul>
<p>None of this is visible on the product page itself: on 9 December you only see today's price, plus the "was" price if the store sets one. You need a history.</p>
<p class="note">Prices are the lowest variant's list price in the store's own currency (US dollars here). Discount codes given at checkout don't show in product data. {E(RUNS)}; 9 December values read from each product's public product file. "Not recorded": the Black Friday run only kept changed prices, and this one didn't change before Black Friday.</p>
</section>
"""


TOOL = {
    "slug": "shopify-price-history",
    "name": "Shopify Price History",
    "title": "Shopify Price History: Check a Product's Past Prices (free tracker)",
    "h1": "Shopify price history: check a product's price and track it over time",
    "description": "Paste any Shopify product link to see its price, the store's \"was\" price, stock per variant and when the store last changed it. Save it and this page builds a price history in your browser. Free, no sign-up, no extension.",
    "lede": "Paste a product link from any Shopify store. You see its <b>price right now</b>, the <b>\"was\" price</b> the store shows, <b>stock for every size or color</b> and the <b>date the store last changed it</b>. Press <b>Track</b> and every time you come back, the page re-checks the price and draws its <b>price history</b>. No account, no extension, nothing sent to us.",
    "badges": ["Any Shopify store", "Price history chart", "Was price and real discount", "Stock per variant", "CSV for Excel", "No extension, no sign-up"],
    "icon": "tool-shopify-price-history.png",
    "connect": "https:",
    "scripts": ["core.js", "app.js"],
    "upsell_icon": "shopify-products-price-monitor.png",
    "upsell": "This page checks when <b>you</b> open it. For prices checked <b>every day without you</b>, our Competitor Price Monitor reads whole stores each morning, emails you only what changed (price cuts and rises, new products, sold out) and keeps a <b>price history spreadsheet</b> for every product: one column per day, ready for Excel or Google Sheets. Unchanged products are free, so watching 3 stores daily costs about $0.30 a month.",
    "upsell_url": "../competitor-price-monitoring/",
    "upsell_cta": "Get daily price history for whole stores",
    "tool": """
<style>
.ph-form{display:flex;gap:8px;flex-wrap:wrap}.ph-form input{flex:1 1 260px;min-width:0;font-size:16px}
.ph-head{display:flex;gap:14px;align-items:flex-start;margin-top:8px}.ph-head>div{min-width:0}
.ph-img{width:80px;height:80px;object-fit:cover;border-radius:10px;background:var(--surface-2);flex:none}
.ph-title{margin:0;font-size:20px;overflow-wrap:anywhere}.ph-price{margin:6px 0 0;font-size:20px}.ph-price s{color:var(--muted);font-size:16px}
.ph-stock{display:block;font-size:14px;margin-top:2px}.ph-off{background:var(--accent-soft);border-radius:999px;padding:1px 8px;font-size:14px;font-weight:700}
.ph-verdict{margin:10px 0;padding:10px 12px;background:var(--surface-2);border:1px solid var(--border);border-radius:12px}.ph-verdict p{margin:4px 0}
.ph-variants{margin-top:12px}td.num{font-variant-numeric:tabular-nums}
#ph-saved{margin-top:20px}#ph-saved h2{font-size:20px;margin:0 0 4px}
.ph-list{list-style:none;margin:8px 0;padding:0}
.ph-list li{display:grid;grid-template-columns:1fr auto auto auto;gap:12px;align-items:center;padding:8px 0;border-bottom:1px solid var(--border)}
.ph-row-main{display:flex;flex-direction:column;min-width:0}.ph-row-main a{overflow-wrap:anywhere}
.ph-spark{color:var(--accent);line-height:0}.ph-now{display:flex;flex-direction:column;text-align:right;white-space:nowrap}
.ph-low{color:var(--ok);font-weight:700}
@media (max-width:620px){.ph-list li{grid-template-columns:1fr auto}.ph-spark{grid-column:1}.ph-acts{grid-column:2;text-align:right}}
</style>
<div class="tool single">
  <div class="pane card">
    <form class="ph-form" id="ph-form" autocomplete="off">
      <label class="sr-only" for="ph-in">Product link</label>
      <input type="text" id="ph-in" inputmode="url" placeholder="Product link, e.g. allbirds.com/products/..." spellcheck="false" autocapitalize="off">
      <button type="submit">Check price</button>
    </form>
    <p class="meta">Try: <button type="button" class="linklike" data-try="https://www.allbirds.com/products/womens-wool-cruiser-port-port-sole">an Allbirds shoe</button> · <button type="button" class="linklike" data-try="https://kyliecosmetics.com/products/plumping-lip-kit">a Kylie lip kit</button> · <button type="button" class="linklike" data-try="https://rothys.com/products/womens-cozy-clog-revelvet-cream-herringbone">a Rothy's clog</button></p>
    <p class="status" id="ph-status" role="status" aria-live="polite"></p>
    <div id="ph-result" hidden></div>
    <div id="ph-saved" hidden>
      <h2>Your price history</h2>
      <p class="meta">Saved only in this browser. Open this page any day: products not checked in the last 6 hours are re-checked, and every price change is added.</p>
      <ul class="ph-list" id="ph-list"></ul>
      <div class="row"><button type="button" class="secondary" id="ph-recheck">Check all now</button><button type="button" class="secondary" id="ph-csv">Download history (CSV)</button></div>
      <p class="status" id="ph-saved-status" role="status" aria-live="polite"></p>
    </div>
  </div>
</div>
""",
    "after": None,  # filled in below (needs the sample data)
    "howto": [
        "Open the product in the Shopify store, copy the address from your browser's address bar (it contains <b>/products/</b>), paste it here and press <b>Check price</b>.",
        "Read the result: today's price, the \"was\" price if the store shows one, stock for every variant and when the store last changed the product. The Wayback Machine button opens archived copies of the page, which sometimes show older prices.",
        "Press <b>Track this price in my browser</b>. Come back whenever you like: the page re-checks every saved product, draws each price history and shows the lowest price you have seen. Download it all as a CSV for Excel or Google Sheets.",
    ],
    "faq": [
        ("Can I see the price history of any Shopify product?", "Not from the past, from anywhere: Shopify doesn't publish old prices. A store's public product data shows only today's price, the \"was\" (compare-at) price the store chooses to show, and the date the product last changed. A history starts the day someone begins recording it. This page records it for you from the first check, and archived copies on the Wayback Machine sometimes fill in older dates."),
        ("Is the \"was\" price a real discount?", "Not necessarily. The compare-at price is a number the store types in; Shopify doesn't check that the product ever sold at it. A saved history is how you tell: in our Black Friday example, one shoe showed a $120 was price two weeks after selling at $72."),
        ("Is there a Shopify price history app?", "For your own store, yes: apps in the Shopify App Store, such as Simple Price History and Arki Price History - Omnibus, record your prices and can show a chart or the lowest price of the last 30 days on your product pages (useful for the EU rule on announcing discounts). For other stores' prices, like a competitor's or a shop you buy from, you need a tracker that reads the store from the outside, like this page or our price monitor."),
        ("Does the store know I'm checking?", "Your browser reads the same public product file the store's own pages use, like opening the product page. Nothing goes to us. Your saved list lives only in this browser; clearing your browser data deletes it."),
        ("Why is the price different from what I see in the store?", "The page shows the store's list price for its default country and currency. Prices at checkout can differ with discount codes, automatic cart discounts, or another country's prices."),
        ("How do I get price history without opening this page?", "Use our Competitor Price Monitor. It reads whole Shopify or WooCommerce stores every morning, emails you only the changes and keeps a price history spreadsheet with one column per day for every product."),
    ],
    "related": ["shopify-store-analyzer", "compare-shopify-stores"],
}
TOOL["after"] = example_section()
