"""Free Shopify Theme Detector page (2026-12-09, thread "Build Shopify theme detector page").

The page reads a store's home page through Jina Reader (r.jina.ai: free, no key, CORS-enabled, about 20 pages a minute
per visitor) because browsers can't read another site's HTML. Shopify's own public /meta.json (CORS *) is read
directly. The Shopify.theme object on the page names the theme; shopify-theme-detector/theme-db.js matches it to the
Theme Store list (built by shopify-theme-detector/refresh_themes.py from themes.shopify.com's sitemap and theme
pages, which robots.txt allows). Upsell: /shopify-app-install-alerts/ (website-tech-stack-detector monitor).
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape

with open(os.path.join(HERE, "shopify-theme-detector", "themes.json"), encoding="utf-8") as f:
    _DB = json.load(f)
THEMES = _DB["themes"]          # rows: [id, name, handle, price, designer, positive%, reviews, latest, date, examples]
UPDATED = _DB["updated"]


def _price(p):
    return "Free" if not p or p.lower() == "free" else p


def _table(rows, caption):
    body = "".join(
        f'<tr><td><a href="https://themes.shopify.com/themes/{E(r[2])}" rel="noopener">{E(r[1])}</a></td><td>{E(r[4] or "")}</td>'
        f'<td>{E(_price(r[3]))}</td><td>{(str(r[5]) + "% of " + format(r[6], ",")) if r[6] else "No reviews yet"}</td><td>{E(r[7] or "")}</td></tr>'
        for r in rows)
    return (f'<div class="table-wrap td-static"><table class="preview" aria-label="{E(caption)}"><thead><tr><th>Theme</th><th>Made by</th>'
            f'<th>Price</th><th>Positive reviews</th><th>Newest version</th></tr></thead><tbody>{body}</tbody></table></div>')


_by_reviews = sorted((r for r in THEMES if r[6]), key=lambda r: -r[6])
_free = [r for r in _by_reviews if _price(r[3]) == "Free"]
_paid_prices = sorted(int(r[3].strip("$").replace(",", "")) for r in THEMES if r[3] and r[3].startswith("$"))
_median_price = _paid_prices[len(_paid_prices) // 2] if _paid_prices else 0

POPULAR = f"""
<section class="content">
<h2>The most reviewed Shopify themes</h2>
<p>The Shopify Theme Store lists <b>{len(THEMES)} themes</b>: {len([r for r in THEMES if _price(r[3]) == "Free"])} free ones made by Shopify and {len(_paid_prices)} paid ones, which cost <b>${_paid_prices[0] if _paid_prices else 0} to ${_paid_prices[-1] if _paid_prices else 0}</b> once (half cost ${_median_price} or less). Reviews come from merchants who use the theme, so the review count is a good sign of how widely it is used. The detector above uses this same list to name a store's theme and check its version.</p>
{_table(_by_reviews[:20], "The 20 most reviewed Shopify themes")}
<h3>The free Shopify themes</h3>
{_table(_free, "Free Shopify themes")}
<p class="sources">Source: the Shopify Theme Store, checked {E(UPDATED)}. Prices are one-time, in US dollars.</p>
</section>
"""

TOOL = {
    "slug": "shopify-theme-detector",
    "name": "Shopify Theme Detector",
    "title": "Shopify Theme Detector: What Theme Is This Store Using? (free)",
    "h1": "Shopify theme detector: see which theme any store uses",
    "description": "Type any Shopify store and see its theme, who made it, what it costs, if the store runs the newest version, and the apps on its home page. Check 10 stores at once. Free, no sign-up, no extension.",
    "lede": "Type a store, like <b>beardbrand.com</b>. In about 5 seconds you see <b>which theme it uses</b>, who made it, what it costs, whether the store runs the <b>newest version</b>, and the <b>apps</b> you can see on its home page. It also works on custom themes: you see the theme they were built from. Check up to 10 stores at once and download the list.",
    "badges": ["Any Shopify store", "Theme Store and custom themes", "Version check", "Apps on the page", "10 stores at once, CSV", "No extension, no sign-up"],
    "icon": "tool-shopify-theme-detector.png",
    "connect": "https:",
    "scripts": ["../shopify-store-analyzer/inspect.js", "theme-db.js", "detect.js", "app.js"],
    "upsell_icon": "api/website-tech-stack-detector.png",
    "upsell": "This page shows a store's theme <b>today</b>. To hear when a competitor <b>switches theme</b>, or <b>adds or drops an app</b>, let our monitor check your list of stores every week and email you only what changed. Quiet weeks send nothing, and watching 50 stores costs well under $1 a month.",
    "upsell_url": "../shopify-app-install-alerts/",
    "upsell_cta": "Get theme and app change alerts",
    "tool": """
<style>
.td-form{display:flex;gap:8px;flex-wrap:wrap}.td-form input{flex:1 1 240px;min-width:0;font-size:16px}
.td-title{margin:4px 0 6px}.td-theme{color:var(--accent)}
.td-facts{display:grid;grid-template-columns:max-content 1fr;gap:6px 16px;margin:10px 0}.td-facts dt{color:var(--muted)}.td-facts dd{margin:0;overflow-wrap:anywhere}
.td-ok,.td-warn{display:inline-block;font-size:13px;font-weight:700;border-radius:999px;padding:1px 8px;margin-left:4px}
.td-ok{background:color-mix(in srgb,var(--ok) 15%,transparent);color:var(--ok)}.td-warn{background:color-mix(in srgb,var(--danger) 13%,transparent);color:var(--danger)}
.td-apps{display:flex;flex-wrap:wrap;gap:6px;list-style:none;margin:6px 0;padding:0}.td-apps li{background:var(--surface-2);border:1px solid var(--border);border-radius:999px;padding:2px 10px;font-size:14px}
#td-result{margin-top:10px}.watch{margin-top:14px}
details.td-more{margin-top:14px;border-top:1px solid var(--border);padding-top:10px}details.td-more summary{cursor:pointer;font-weight:600}
details.td-more textarea{width:100%;min-height:120px;font-size:14px;margin:8px 0}
@media (max-width:520px){.td-facts{grid-template-columns:1fr}.td-facts dt{margin-top:6px}}
</style>
<div class="tool single">
  <div class="pane card">
    <form class="td-form" id="td-form" autocomplete="off">
      <label class="sr-only" for="td-in">Store address</label>
      <input type="text" id="td-in" inputmode="url" placeholder="Store address, e.g. beardbrand.com" spellcheck="false" autocapitalize="off">
      <button type="submit">Find the theme</button>
    </form>
    <p class="meta">Try: <button type="button" class="linklike" data-store="www.beardbrand.com">beardbrand.com</button> · <button type="button" class="linklike" data-store="www.deathwishcoffee.com">deathwishcoffee.com</button> · <button type="button" class="linklike" data-store="kith.com">kith.com</button></p>
    <p class="status" id="status" role="status" aria-live="polite"></p>
    <div id="td-result" hidden></div>
    <details class="td-more" id="td-many">
      <summary>Check up to 10 stores at once</summary>
      <label class="sr-only" for="td-list">Store addresses, one per line</label>
      <textarea id="td-list" placeholder="allbirds.com&#10;beardbrand.com&#10;kith.com" spellcheck="false"></textarea>
      <div class="row"><button type="button" id="td-many-go">Check these stores</button><button type="button" class="secondary" id="td-csv" disabled>Download CSV</button></div>
      <p class="status" id="td-many-status" role="status" aria-live="polite"></p>
      <div class="table-wrap"><table class="preview" id="td-table" aria-label="Themes of several stores"></table></div>
    </details>
    <details class="td-more" id="td-paste">
      <summary>Or paste the store's page source</summary>
      <p class="meta">If a store can't be read from here: open it, press <b>Ctrl+U</b> (Mac: <b>Cmd+Option+U</b>), press <b>Ctrl+A</b> then <b>Ctrl+C</b>, and paste below. This is read only in your browser.</p>
      <label class="sr-only" for="td-src">Page source</label>
      <textarea id="td-src" placeholder="&lt;!doctype html&gt;..." spellcheck="false"></textarea>
      <div class="row"><button type="button" id="td-paste-go">Find the theme in this source</button></div>
    </details>
  </div>
</div>
""" + POPULAR,
    "howto": [
        "Type the store's address (beardbrand.com, a product link from the store, or name.myshopify.com) and press <b>Find the theme</b>.",
        "Read the result: the theme's name, whether it comes from the Shopify Theme Store or is custom, who made it, its price and reviews, and whether the store runs the newest version. You also see the store's own name for its copy of the theme, and the apps that load on its home page.",
        "To check a list of competitors, open <b>Check up to 10 stores at once</b>, paste the addresses and download the table as a CSV file for Excel or Google Sheets.",
        "To hear when a store switches theme or adds an app, set up our free-to-try <a href=\"../shopify-app-install-alerts/\">weekly change alerts</a>.",
    ],
    "faq": [
        ("How do I find out what theme a Shopify store is using?", "Type the store's address above. To check by hand: open the store, press Ctrl+U to see the page source, press Ctrl+F and search for Shopify.theme. The schema_name value is the theme it was built from (like Dawn or Impulse), schema_version is its version, and a theme_store_id number means it was installed from the Shopify Theme Store. The name value is only the store's own label for its copy."),
        ("Why is the theme name different from what the store calls it?", "Stores rename their copy of a theme (for example \"Holiday 2026 - live\"). That label means nothing outside the store. The detector reads the theme's real name, which stays the same however the copy is renamed, and shows the store's label separately."),
        ("What does \"custom theme\" mean?", "The theme isn't in the Shopify Theme Store. Either a developer built it for the store, or it was bought from a seller outside the Theme Store. Its name is the one its developer gave it, so you can't buy it, but you can find a Theme Store theme with similar features."),
        ("What does \"installed from a file\" mean?", "The store runs a Theme Store theme (for example Dawn), but it was uploaded as a file or connected from GitHub, usually by a developer or agency who changed the code. Such copies don't get Shopify's one-click theme updates, so they are often several versions behind."),
        ("How accurate is it?", "The theme's name and version come from the store's own page, so they are exact, not a guess from the page's look. Prices, reviews and the newest version come from the Shopify Theme Store list, refreshed when we update this page (date at the bottom). A heavily changed theme still shows the theme it was built from."),
        ("Why doesn't it work on some stores?", "Some big brands use Shopify only behind the scenes and build their shop pages with their own code (a \"headless\" store), so there is no theme to find; the page tells you when that happens. Stores behind a password or a country check may also hide their theme. For those, use the page source option."),
        ("Is my search sent anywhere?", "Browsers can't read another website's page directly, so the store's address is read through Jina Reader, a free public page-reading service. Only the store's address is sent; nothing about you. The store's basic details (name, Shopify address) are read straight from the store. Pasted page source never leaves your browser."),
        ("Can I get told when a competitor changes theme?", "Yes. Our Shopify app install alerts read your list of stores every week and email you only when a store switches theme or adds or removes an app. You set it up in about 3 minutes with a free Apify account."),
    ],
    "related": ["shopify-store-analyzer", "compare-shopify-stores"],
}
