"""Outcome pages for the Pandapi Tools site (strategy v3, 2026-11-25).

One page per outcome a non-technical buyer pays for ("get an alert when a competitor changes prices"),
not per API. Each page has: an H1 in the buyer's search words, a REAL sample report copied from an
existing run dataset (dataset id noted next to it, never invented), the monthly price in plain money,
a "Set it up in 3 minutes" button that opens a published Apify example task (prefilled input), a
step-by-step no-code setup (account, inputs + email, start, schedule, Slack), the free custom sample report offer, an
honest comparison with the SaaS buyers would otherwise pay for, links to the tutorial/alternative
pages, and a small "for developers" box at the bottom.

Rendered by build.py: `<slug>/index.html`, listed on the home page, the /guides/ hub and sitemap.xml.
Add a page: append to PAGES, add its meta line to META, and publish its Apify task first
(ops/competitors/outcome-*.md has the study for each page).
"""
import html
import json
from urllib.parse import quote

E = html.escape
APIFY = "https://apify.com/blueberry_rainstorm/"
UPDATED = "2026-11-25"
UPDATED_TEXT = "25 November 2026"
EXAMPLES_REPO = "https://github.com/rabroubx-coder/pandapi-examples"
X_PROFILE = "https://x.com/PandapiDev"


def utm(url, actor, slug):
    sep = "&amp;" if "?" in url else "?"
    return f"{url}{sep}utm_source=pandapi-tools&amp;utm_medium=outcome&amp;utm_campaign={actor}&amp;utm_content={slug}"


def table(headers, rows, cls="cmp"):
    head = "".join(f'<th scope="col">{h}</th>' for h in headers)
    body = "".join("<tr>" + "".join((f'<th scope="row">{c}</th>' if i == 0 else f"<td>{c}</td>") for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="table-scroll"><table class="{cls}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def link(url, label):
    return f'<a href="{url}">{label}</a>'


COMPARE_APP_ALERTS = table(["", "Pandapi app install alerts", "Koala Inspector", "BuiltWith"], [
    ["Price", "<b>$1.50 per 1,000 stores</b>, no subscription", "free; Premium $22 a month", "lists from $295 a month"],
    ["Which apps and theme a store uses", "✅ for your whole list at once", "✅ one store at a time (browser extension)", "✅ paid"],
    ["Email when a store adds or removes an app you watch", "✅", "not stated (Premium tracks up to 50 shops)", "✅ paid"],
    ["Names unknown apps from their Shopify app files", "✅", "not stated", "❌"],
    ["Find every store that uses an app", "❌ (bring your list)", "❌", "✅"],
]) + '<p>Koala Inspector is the better pick for looking at one store at a time in your browser, and BuiltWith if you need to find every store that runs an app. If you already have a list of stores and want an email when they add or drop an app, this costs cents.</p><p class="sources">Koala Inspector: koala-apps.io/pricing ("Free Forever + $22/mo Premium"), checked 2 December 2026. BuiltWith plans $295, $495 and $995 a month (builtwith.com/plans, checked 26 November 2026).</p>'


# ---------------------------------------------------------------- pages

PAGES = [
    dict(
        slug="competitor-price-monitoring",
        actor="shopify-products-price-monitor",
        task_id="Zhd4WMwiEeWgKkVXT",
        task_name="competitor-price-alerts",
        short="Competitor price alerts",
        title="Competitor price monitoring for Shopify stores: daily alerts",
        meta="Get an alert when a competitor store changes a price, adds a product or runs out of stock. Shopify and WooCommerce, no code, about $0.30 a month.",
        h1="Competitor price monitoring: get an alert when a competitor changes prices",
        lede="Paste a competitor's Shopify or WooCommerce store. Every morning you get a short list of what changed: <b>price drops and increases</b> (old price, new price, % change), <b>new products</b>, <b>removed products</b> and <b>out of stock or back in stock</b>. Unchanged products cost nothing.",
        price_line="<b>About $0.30 a month</b> to watch 3 competitor stores of 100 products every day. Apify's free plan gives you $5 of credit every month, so this runs free.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from our run on 24 November 2026 on <b>Death Wish Coffee</b> (deathwishcoffee.com), a Shopify store, limited to its 3 newest products for the demo. The first run saves this baseline; you'd normally watch the whole catalog.</p>"
            + table(["Product", "Price", "On sale", "In stock", "Published"], [
                ['<a href="https://www.deathwishcoffee.com/products/triple-threat-chocolate-bark-bundle">Triple Threat Chocolate Bark Bundle</a>', "$45.00", "No", "Yes", "18 Nov 2026"],
                ['<a href="https://www.deathwishcoffee.com/products/brewed-for-battle-klean-kanteen-bundle">Valhalla Java Brewed for Battle Klean Kanteen Bundle</a>', "$50.99", "No", "Yes", "17 Nov 2026"],
                ['<a href="https://www.deathwishcoffee.com/products/valhalla-java-dark-chocolate-bark">Valhalla Java Dark Chocolate Bark</a>', "$15.00", "No", "Yes", "11 Nov 2026"],
            ])
            + "<p><b>Store summary from the same run (free):</b> the store reports 155 products; prices in this sample run from $15 to $50.99 (median $45); 0% on sale; 0% out of stock; top product types Chocolate (2) and Bundle (1).</p>"
            + '<p class="sources">Source: Apify run YnwsOzPcmLKFfdzez, dataset IdTUVVed9yyaFq6in, 24 Nov 2026. Nothing on this page is made up.</p>'
        ),
        alert_title="What the daily alert tells you",
        alert=[
            "<b>Price drop</b> or <b>price increase</b>: product, variant, old price, new price and the % change.",
            "<b>New product</b>: the full product row (title, price, stock, link, image), the day it appears.",
            "<b>Removed product</b>: a product that's no longer in the store.",
            "<b>Out of stock</b> and <b>back in stock</b>, per variant (size, colour).",
            "<b>New variant</b>: a new size or colour on an existing product.",
            "<b>Your prices next to theirs</b> (optional): add your own store and the email starts with the products a competitor sells for less than you. Products are matched by SKU, or by brand and name, with no matching by hand (<a href=\"../pricefy-alternative/\">real example</a>).",
            "A free <b>summary</b> per store: number of each change and the biggest price drops, so the email reads like \"3 prices dropped, 1 product out of stock\".",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task already attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.<br><img class=\"shot\" src=\"../assets/setup/signup-price-alerts.webp\" alt=\"Apify sign-up screen showing: Start with Get alerts when a competitor changes prices\" width=\"560\" height=\"620\" loading=\"lazy\">",
            "<b>Fill in two things.</b> The task opens with an example filled in. Replace the example store with your competitors' store links, one per line (up to 10). Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> About a minute later the first report is in your inbox. It lists the products it saved as the starting point; from then on you only hear about changes: price drops, price increases, out of stock, back in stock, new and removed products.",
            "<b>Make it run every morning.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Daily</b> and a time, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line (\"Allbirds: 3 prices dropped, 1 item out of stock\"). Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["Product rows (first run, and any full run)", "$0.50 per 1,000 products"],
            ["Change rows (each daily alert)", "$1 per 1,000 changes"],
            ["Unchanged products, store summary", "Free"],
            ["Example: 3 stores x 100 products, daily, about 5 changes a day", "<b>about $0.30 a month</b>"],
            ["Example: 10 stores, 30 changes a day", "about $0.90 a month after the first run"],
        ],
        offer_what="your competitor's store link",
        compare=table(["", "Pandapi price alerts", "Prisync", "Price2Spy"], [
            ["Price", "<b>about $0.30 a month</b> for 3 stores x 100 products", "from $99 a month (100 products)", "about $40 to $158 a month by plan"],
            ["Setup", "paste store links, whole catalog watched", "add each product URL", "add each product URL"],
            ["New products from a competitor", "✅ seen the day they appear", "only products you added", "only products you added"],
            ["Price, stock, new and removed alerts", "✅", "✅", "✅"],
            ["Any website, Amazon, big retailers", "❌ Shopify and WooCommerce stores only", "✅", "✅"],
            ["Dashboard, repricing, MAP monitoring", "❌ (email, Slack, Google Drive)", "✅", "✅"],
        ]) + '<p>Prisync and Price2Spy are the better pick if you need Amazon or big retailers, repricing rules or a dashboard for a team. If your competitors are Shopify or WooCommerce stores and you want the changes in your inbox, this costs a few cents.</p><p class="sources">Prices: Prisync plans listed at $99, $199 and $399 a month; Price2Spy figures differ between sources, so check their pricing page. Checked 24 November 2026.</p>',
        learn=[
            ("../track-competitor-prices-shopify-free/", "Tutorial: track competitor prices on Shopify for free"),
            ("../pricefy-alternative/", "Compare your prices with competitors on the products you both sell (Pricefy alternative)"),
            ("../free-price-monitoring-software/", "Free competitor price monitoring software: what each free plan covers"),
            ("../shopify-store-best-sellers/", "See a Shopify store's best sellers, and get told when a new one climbs"),
            ("../shopify-monitor-discord/", "Post new products, restocks and price drops to your Discord channel"),
            ("../see-shopify-store-sales/", "Tutorial: how to see another Shopify store's sales (what you can and can't see)"),
            ("../shopify-restock-alerts-free/", "Tutorial: get restock alerts from any Shopify store, for free"),
            (APIFY + "shopify-products-price-monitor", "Full guide and all options on Apify (best sellers, collections, WooCommerce)"),
        ],
        faq=[
            ("Which stores can I watch?", "Any public Shopify or WooCommerce store. Paste the store's home page link; the platform is detected for you. Most direct-to-consumer brands run on Shopify."),
            ("How much does it cost?", "About $0.30 a month for 3 stores of 100 products checked daily. You pay $0.50 per 1,000 products on the first run and $1 per 1,000 changes after that. Apify's free plan includes $5 of credit every month."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste store links, type your email and add a daily schedule. Everything is buttons."),
            ("Will I get an email when nothing changed?", "No. By default the email comes only when a price, stock or product changed (set \"Send the email\" to \"After every run\" if you want one every day). A day with no changes costs nothing."),
            ("Can I see the price history?", "Yes. Each change row carries the product's price history (every price change the monitor has seen, up to 200) plus the lowest and highest price seen. Download any run as Excel or CSV to open it in Google Sheets."),
            ("Is this allowed?", "The tool reads the public product catalog every Shopify and WooCommerce store publishes for browsers and search engines, at a polite rate, without logging in."),
        ],
    ),
    dict(
        slug="map-price-monitoring",
        actor="shopify-products-price-monitor",
        task_id="yf6TwbViy8HxY2Xbo",
        task_name="map-price-monitoring",
        updated=("2026-12-01", "1 December 2026"),
        short="MAP monitoring",
        title="MAP price monitoring: get an email when a reseller sells below your price",
        meta="For brands selling through Shopify and WooCommerce resellers: an email when a reseller prices a product below your minimum advertised price, with the link as proof. Cents a month.",
        h1="MAP monitoring: get an email when a reseller sells below your minimum price",
        lede="You sell through other online stores and you have a <b>minimum advertised price (MAP)</b>. List your products with their minimums once, add your resellers' <b>Shopify or WooCommerce</b> stores, and every morning we check their prices. When one goes below, you get an email with the <b>store, product, price, how far below</b> and the <b>link</b>, ready to forward to the reseller.",
        price_line="<b>Cents a month.</b> The first check costs $0.50 per 1,000 products; after that only changes are charged. Five reseller stores checked daily come to about $1 in the first month and less after. Apify's free plan gives you $5 of credit every month.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from a test run on 30 November 2026 on a real coffee brand's own Shopify store, with <b>example minimum prices we made up</b>. Nobody broke a real MAP policy here; it shows exactly what you'd get.</p>"
            + table(["Store", "Product", "Price now", "Your minimum", "Result"], [
                ["Death Wish Coffee", '<a href="https://www.deathwishcoffee.com/products/friend-or-foe-mug">Friend or Foe Mug</a>', "$38.00", "$40.00", "<b>5% under your minimum</b>"],
                ["Death Wish Coffee", '<a href="https://www.deathwishcoffee.com/products/peppermint-mocha-ornament">Peppermint Mocha Ornament</a>', "$7.00", "$9.00", "<b>22.2% under your minimum</b>"],
                ["Death Wish Coffee", '<a href="https://www.deathwishcoffee.com/products/valhalla-java-dark-chocolate-bark">Valhalla Java Dark Chocolate Bark</a>', "$15.00", "$18.00", "<b>16.7% under your minimum</b>"],
            ])
            + "<p>The email for the first row started like this:</p><pre>1 product below your minimum price at Death Wish Coffee; 5 products read from 1 store.\n\nBelow your minimum price (1):\n- Death Wish Coffee: Friend or Foe Mug at $38.00, 5% under your minimum of $40.00\n  https://www.deathwishcoffee.com/products/friend-or-foe-mug</pre>"
            + '<p class="sources">Source: Apify run ztGMXKzN9CL7FCK1s, dataset kWeK9OnT377i4wNDR, 30 Nov 2026 (first row), and a local run of the same code (other two rows). Prices are read from each store\'s public product feed.</p>'
        ),
        alert_title="What the MAP report tells you",
        alert=[
            "Every product <b>below its minimum</b>, with the store, the price, the percentage under, your minimum and the product link: proof you can forward.",
            "Match products by <b>name words</b> (\"Tree Runner = 98\" matches every product whose title has both words) or by <b>exact SKU</b> (\"SKU TR-001 = 98\").",
            "With <b>Only changes since my last run</b> on, you're emailed when a product <b>newly</b> goes below its minimum. Products that stay below are listed but don't send another email, and unchanged products cost nothing.",
            "Works on any <b>Shopify</b> store and most <b>WooCommerce</b> stores, read from their own public product feed, so no login or app install.",
            "It doesn't check Amazon or eBay, and it doesn't find resellers you don't know about: you list the stores to watch.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in three things.</b> In <b>Stores</b>, put your resellers' store addresses, one per line. In <b>Minimum prices to enforce (MAP)</b>, write one product per line with its minimum, like <code>Tree Runner = 98</code> or <code>SKU TR-001 = 98</code>. Then type the email address you signed up with in <b>Email me the report at</b>.",
            "<b>Click Save &amp; Start.</b> A minute or two later you have the first report: every product that's already below its minimum, by store.",
            "<b>Make it run every day.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Daily</b>, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>. Days with no new violation send nothing.",
            "<b>Optional: Slack or Google Sheets.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> with the message <code>{{resource.statusMessage}}</code>, or <b>Google Sheets</b> to keep a log of every violation. Apify's guide: <a href=\"https://docs.apify.com/platform/integrations\">Integrations</a>.",
        ],
        costs=[
            ["Product rows (first run, and any full run)", "$0.50 per 1,000 products"],
            ["Change rows (each daily check)", "$1 per 1,000 changes"],
            ["Unchanged products, store summary, the report", "Free"],
            ["Example: 5 reseller stores x 250 products, daily", "<b>about $1 the first month</b>, cents after"],
            ["Example: 20 reseller stores, a few changes a day each", "about $2 a month after the first run"],
        ],
        offer_what="your resellers' stores and your minimum prices",
        compare=table(["", "Pandapi MAP alerts", "Shopify price and MAP apps", "Enterprise MAP vendors", "Marketplace MAP checker on Apify"], [
            ["Price", "<b>cents a month</b>, no plan", "from about $15 to $99 a month", "demo and quote only", "per product plus per offer, needs your own AI key"],
            ["Independent Shopify and WooCommerce resellers", "✅", "varies", "✅", "❌ Amazon, eBay, Best Buy, Newegg"],
            ["Email with price, % under and link", "✅", "varies", "✅", "webhook or Telegram"],
            ["Only new violations, unchanged products free", "✅", "❌ flat monthly", "n/a", "❌"],
            ["Finds sellers you don't know about", "❌", "❌", "✅", "✅ on marketplaces"],
            ["Nothing to install, no keys", "✅", "❌ app install", "sales call", "❌"],
        ]) + '<p>If your products sell mostly on Amazon and eBay, or you need someone to find unknown sellers and send the takedowns, an enterprise MAP vendor is the better pick. If your resellers are independent online stores you already know, this checks them every day for cents.</p><p class="sources">Shopify app prices from their App Store listings (PricingDefense from $14.99 a month, PriceMole from $99 a month), searched 1 December 2026. Marketplace checker: fayoussef/map-violation-monitor on the Apify Store, 1 December 2026. Enterprise vendors such as TrackStreet, Wiser, PriceSpider and Red Points list no public prices.</p>',
        learn=[
            ("../competitor-price-monitoring/", "Competitor price alerts (the same monitor, set up to watch competitors)"),
            ("../price2spy-alternative/", "Price2Spy alternative compared"),
            (APIFY + "shopify-products-price-monitor", "Full guide and all options on Apify (MAP lines, SKUs, WooCommerce, price history)"),
        ],
        faq=[
            ("What is MAP monitoring?", "MAP is the minimum advertised price a brand asks its resellers to respect. MAP monitoring checks resellers' prices and flags every product advertised below it, so you can contact the reseller."),
            ("How do I match my products?", "Write one line per product: the words in its name and the minimum, like \"Tree Runner = 98\", or an exact SKU, like \"SKU TR-001 = 98\". A name line matches every product whose brand and title contain all the words."),
            ("How much does it cost?", "$0.50 per 1,000 products on the first check, then only changes are charged at $1 per 1,000. Five reseller stores checked daily cost about $1 the first month and cents after."),
            ("Does it check Amazon or eBay?", "No. It reads independent Shopify and WooCommerce stores, which marketplace tools often miss. You list the stores to watch."),
            ("Will the reseller know I'm checking?", "It reads the same public product pages any shopper sees. It doesn't log in, buy anything or contact the store."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste the stores and your minimum prices, type your email and add a daily schedule."),
        ],
    ),
    dict(
        slug="government-tender-alerts",
        actor="public-tenders-feed",
        task_id="hdv8OVr0yH8q0Oqhg",
        task_name="daily-government-tender-alerts",
        presets=[
            ("Janitorial and cleaning contracts", "vL3c6D3WuwjOmD4PU", "janitorial-cleaning-contract-alerts", "janitorial, custodial and office cleaning contracts"),
            ("Landscaping and grounds maintenance", "lY3kzKNsOEGf4PAKF", "landscaping-grounds-contract-alerts", "landscaping, lawn care, mowing and tree services"),
            ("Construction and building works", "XrXAzDcvuHGgesSBi", "construction-tender-alerts", "construction, building works, refurbishment and renovation"),
            ("Cybersecurity", "v3HjsW4O1fD38CeY1", "cybersecurity-tender-alerts", "penetration testing, SOC and security services"),
            ("Translation and interpreting", "9dQcmkWBdrpl3ErOY", "translation-tender-alerts", "translation and interpreting services"),
            ("Medical equipment and devices", "S0VfX2hSTT5Ue2Gv1", "medical-equipment-tender-alerts", "medical equipment, medical devices and hospital equipment"),
            ("Security guard services", "hWyG8q3h8m6rtaa0D", "security-guard-contract-alerts", "security guards and manned guarding (cyber notices left out)"),
            ("Digital marketing and advertising", "B1zx6pCwodJQ6NWRC", "digital-marketing-tender-alerts", "digital marketing, social media, advertising and website design"),
        ],
        short="Tender alerts",
        title="Government tender alerts on your keywords: US, EU, UK, Canada",
        meta="Daily government tender alerts on your keywords from SAM.gov, TED, Contracts Finder, Find a Tender, CanadaBuys and the World Bank. No code, under $1 a month.",
        h1="Government tender alerts: new tenders on your keywords every morning",
        lede="Tell us your keywords once. Every morning you get the <b>new public tenders</b> that match, from <b>SAM.gov</b> (US), <b>TED</b> (EU), <b>Contracts Finder</b> and <b>Find a Tender</b> (UK), <b>CanadaBuys</b> and the <b>World Bank</b>, in one list with buyer, deadline, days left and value. You never get the same notice twice.",
        price_line="<b>About $0.60 a month</b> for a daily alert that finds about 10 new tenders a day. Apify's free plan gives you $5 of credit every month, so this runs free.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from our run on 19 November 2026 across all six portals (notices from the last 7 days). We picked the software and IT notices, the way an alert on \"software\", \"cloud\" and \"IT services\" would.</p>"
            + table(["Tender", "Buyer", "Where", "Deadline", "Value"], [
                ['<a href="https://sam.gov/opp/68cdbc02972e4a4699f4f486d18dddb2/view">GeoJobe Software with Training and Support</a>', "NOAA, Dept of Commerce", "US · SAM.gov", "2 Dec 2026", "not published"],
                ['<a href="https://www.find-tender.service.gov.uk/Notice/109754-2026">Invest NI: Global Spirits Database</a>', "Invest Northern Ireland", "UK · Find a Tender", "17 Dec 2026", "£170,000 (about $223,864)"],
                ['<a href="https://www.find-tender.service.gov.uk/Notice/109643-2026">Statistical Process Control (SPC) Data Management Software System</a>', "NHS Blood and Transplant, Bristol", "UK · Find a Tender", "see notice", "not published"],
                ['<a href="https://ted.europa.eu/en/notice/-/detail/807268-2026">Microsoft 365 A3 subscription licences for 1,700 staff and 68,000 students</a> (title in Polish)', "Uniwersytet Szczeciński", "Poland · TED", "18 Dec 2026", "not published"],
                ['<a href="https://ted.europa.eu/en/notice/-/detail/807273-2026">Renewal of office and server software licences for 3 years</a> (title in Slovenian)', "Radiotelevizija Slovenija", "Slovenia · TED", "22 Dec 2026", "not published"],
                ['<a href="https://projects.worldbank.org/en/projects-operations/procurement-detail/OP00482050">Integrated Security Monitoring and Cloud Licensing Solution</a>', "MSME Development Agency", "Egypt · World Bank", "1 Dec 2026", "not published"],
            ])
            + "<p>Every row also has the notice type, days left, published date, CPV/NAICS codes, the buyer's city and a description. The same run returned 300 notices in total, 50 from each portal.</p>"
            + '<p class="sources">Source: Apify run fsMMdAf5AutLai7At, dataset cM9iRYSlW5VYi7JI7, 19 Nov 2026. The Polish and Slovenian titles are shown in English here; the alert gives the original title.</p>'
        ),
        alert_title="What the daily alert tells you",
        alert=[
            "<b>Only new notices</b>: alert mode remembers every notice it sent you under your alert name.",
            "<b>Title, buyer, country and portal</b>, with a link to the official notice.",
            "<b>Deadline and days left</b>; tenders that already closed are hidden.",
            "<b>Value</b> in the original currency and converted to US dollars and euros, where the buyer published it.",
            "Filters you can add: <b>exclude words</b>, <b>countries</b>, <b>CPV or NAICS codes</b>, <b>minimum value</b>, tenders only or pre-notices too.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task already attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.<br><img class=\"shot\" src=\"../assets/setup/signup-tender-alerts.webp\" alt=\"Apify sign-up screen showing: Start with Daily government tender alerts on your keywords\" width=\"560\" height=\"620\" loading=\"lazy\">",
            "<b>Fill in two things.</b> The task opens with an example filled in. Put your own words in <b>Keywords</b> (for example \"cleaning services\" or \"cybersecurity\") and give the alert a name. Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> About a minute later the first report is in your inbox. It lists the matching tenders, soonest deadline first, with buyer, value and link; from then on you only get tenders you haven't seen.",
            "<b>Make it run every morning.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Daily</b> and a time, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line (\"4 new tenders on your keywords (US 3, GB 1)\"). Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["Each notice returned", "$2 per 1,000 ($0.002 each)"],
            ["Notices filtered out, or already sent", "Free"],
            ["Example: daily alert, about 10 new notices a day", "<b>about $0.60 a month</b>"],
            ["Example: broad alert, about 40 new notices a day", "about $2.40 a month"],
        ],
        offer_what="your keywords and countries",
        compare=table(["", "Pandapi tender alerts", "US bid alert services", "GovSpend, GovWin"], [
            ["Price", "<b>about $0.60 a month</b>", "$49 to $199 a month and up", "custom quote (GovWin $5k to $25k a year)"],
            ["US federal (SAM.gov)", "✅", "✅", "✅"],
            ["EU (TED), UK, Canada, World Bank", "✅ all in one list", "❌", "❌"],
            ["US state and local bids", "❌", "some", "✅"],
            ["Only new notices, daily email", "✅", "✅", "✅"],
            ["Bid management, contract history", "❌", "some", "✅"],
        ]) + '<p>GovSpend and GovWin are the better pick if you sell to US state and local government or need contract history and buyer intelligence. If you bid on federal, European, UK, Canadian or World Bank work and want a daily list on your keywords, this costs cents.</p><p class="sources">US alert services compared: GovContractFinder ($49 to $99 a month), SamSearch (from $199 a month), BidPrime (sources differ). Checked 13 and 24 November 2026.</p>',
        learn=[
            ("https://rabroubx.hashnode.dev/how-to-get-government-tender-alerts-by-email-for-free-2026", "Tutorial on our blog: government tender alerts by email for free"),
            ("../government-tenders-api/", "Guide: government tenders from 6 portals in one feed"),
            ("../sam-gov-api-alternative/", "SAM.gov alternatives compared"),
            ("../ted-tenders-api/", "TED tenders: the free way and the daily feed"),
            ("../contracts-finder-api/", "UK Contracts Finder: the free way and the daily feed"),
            ("../find-tenders-uk/", "Tutorial: how to find government tenders in the UK for free"),
            ("../find-construction-bids/", "Tutorial: how to find construction bids in your area for free"),
            ("../snow-removal-contracts/", "Tutorial: how to get snow removal contracts from the government"),
            ("../government-it-tenders/", "Free weekly list: government IT tenders this week"),
            ("../find-government-cleaning-contracts/", "Tutorial: how to find government cleaning contracts to bid on, for free"),
        ],
        faq=[
            ("Which portals are covered?", "SAM.gov (US federal), TED (EU and EEA), Contracts Finder and Find a Tender (UK), CanadaBuys and World Bank procurement. All official, public sources."),
            ("How much does it cost?", "$2 per 1,000 notices returned and nothing for notices filtered out. A daily alert with about 10 new tenders costs about $0.60 a month, inside Apify's free $5 monthly credit."),
            ("Will I get the same tender twice?", "No. Alert mode remembers what it sent under your alert name and returns only new notices on the next run."),
            ("Do I need to know how to code?", "No. You open the ready-made task, type your keywords and your email, and add a daily schedule."),
            ("Can I filter by country or category code?", "Yes: countries (ISO codes like US, GB, DE), CPV codes for Europe, NAICS codes for the US, a minimum value, and words to exclude."),
            ("Does it include US state and local tenders?", "Not yet. In the US it covers federal notices from SAM.gov."),
        ],
    ),
    dict(
        slug="nonprofit-grant-alerts",
        actor="public-tenders-feed",
        task_id="pYbii1VORmXCGlOk2",
        task_name="nonprofit-grant-alerts",
        updated=("2026-12-02", "2 December 2026"),
        short="Grant alerts for nonprofits",
        title="Grant alerts for nonprofits: new federal grants by email",
        meta="Get an email when a new US federal grant your nonprofit can apply for is posted on Grants.gov: award size, due date, eligibility and forecasts. About $0.12 a month.",
        h1="Grant alerts for nonprofits: new federal grants in your inbox every morning",
        lede="Tell us the words your work is about once (<b>youth</b>, <b>housing</b>, <b>community health</b>...). Every morning you get the <b>new US federal grants</b> from <b>Grants.gov</b> that match <b>and that nonprofits may apply for</b>, with the <b>award size</b>, the <b>due date</b> and days left, and <b>forecasts</b> of grants that open soon, so you can start writing early. You never get the same grant twice.",
        price_line="<b>About $0.12 a month</b> for a daily alert that finds about 2 new grants a day. Apify's free plan gives you $5 of credit every month, so this runs free.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from our run on 2 December 2026: grants posted on Grants.gov in the last 14 days that nonprofits may apply for, on the words \"health\", \"education\", \"community\" and \"research\". The run found 11; here are 6.</p>"
            + table(["Grant", "Agency", "Due", "Award size"], [
                ['<a href="https://www.grants.gov/search-results-detail/363419">FY 2027 Health Center Program Service Area Competition (SAC)</a>', "Health Resources and Services Administration", "30 Dec 2026", "up to $19.2M each, 84 awards"],
                ['<a href="https://www.grants.gov/search-results-detail/364299">FY 2027 Service Area Competition (SAC), single service area</a>', "Health Resources and Services Administration", "30 Dec 2026", "$6.7M, 1 award"],
                ['<a href="https://www.grants.gov/search-results-detail/364313">American Indian Alaska Native Head Start Grants in Multiple States</a> (forecast)', "Administration for Children and Families", "opens about 31 Dec 2026, due about 2 Mar 2027", "up to $2.7M each, 5 awards"],
                ['<a href="https://www.grants.gov/search-results-detail/364314">Strengthening U.S. Public Health Infrastructure Through Tailored Support</a> (forecast)', "Centers for Disease Control and Prevention", "opens about 11 Jan 2027, due about 11 Mar 2027", "$140M in total, 3 awards"],
                ['<a href="https://www.grants.gov/search-results-detail/361815">HIV/AIDS Clinical Trials Network Leadership and Operations Centers</a>', "National Institutes of Health", "9 Mar 2027", "$48M in total, 4 awards"],
                ['<a href="https://www.grants.gov/search-results-detail/364294">Foundational Research in Robotics (FRR)</a>', "U.S. National Science Foundation", "accepted any time", "$20M in total, about 30 awards"],
            ])
            + "<p>Every row also has who may apply (for example \"Nonprofits having a 501(c)(3) status\", \"City or township governments\"), the funding category, cost sharing, the agency contact and the full synopsis.</p>"
            + '<p class="sources">Source: a run of the same code as the Apify actor (public-tenders-feed 1.0.28, source Grants.gov, applicant type Nonprofits), 2 Dec 2026. Titles shortened.</p>'
        ),
        alert_title="What the daily alert tells you",
        alert=[
            "<b>Only new grants</b>: alert mode remembers every grant it sent you under your alert name.",
            "<b>Only grants you can apply for</b>: pick <b>Nonprofits</b> (or small businesses, colleges, local governments, tribes...) and grants for other applicants are left out. Grants open to anyone are always kept.",
            "<b>Award size</b> (largest and smallest award, number of awards, total funding) and the <b>due date with days left</b>.",
            "<b>Forecasts</b>: grants an agency has announced but not opened yet, with the expected opening and due dates.",
            "<b>Agency, funding category and contact</b>, with a link to the official Grants.gov page.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made grant alert already attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Replace the example words in <b>Keywords</b> with the words your work is about (for example \"food security\", \"after school\" or \"substance use\"). Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> About a minute later the first report is in your inbox: the matching grants, soonest due date first. From then on you only get grants you haven't seen.",
            "<b>Make it run every morning.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Daily</b> and a time, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>.",
            "<b>Optional: Google Sheets or Slack.</b> On your task's <b>Integrations</b> tab, add Google Drive to keep every grant in a sheet, or Slack with the message <code>{{resource.statusMessage}}</code> (\"2 new grants on your keywords (US 2)\").",
        ],
        costs=[
            ["Each new grant returned", "$2 per 1,000 ($0.002 each)"],
            ["Grants filtered out, or already sent", "Free"],
            ["Example: daily alert, about 2 new grants a day", "<b>about $0.12 a month</b>"],
            ["Example: broad alert, about 10 new grants a day", "about $0.60 a month"],
        ],
        offer_what="your keywords and the kind of organization you are",
        compare=table(["", "Pandapi grant alerts", "Grants.gov email alerts", "GrantWatch", "Instrumentl"], [
            ["Price", "<b>about $0.12 a month</b>", "free", "$49 a month or $249 a year", "$299 to $999 a month (yearly plans)"],
            ["US federal grants", "✅", "✅", "✅", "✅"],
            ["Foundation and corporate grants", "❌", "❌", "✅", "✅"],
            ["Award size, days left and forecast dates in the email", "✅ in every line", "❌ a list of links", "some", "✅"],
            ["Only grants your type of organization may apply for", "✅", "✅ (saved search)", "✅", "✅"],
            ["Government tenders in the same alert (US, EU, UK, Canada)", "✅", "❌", "❌", "❌"],
            ["Export to Google Sheets, CSV or an API", "✅", "❌", "❌", "some"],
        ]) + '<p>If you also want <b>foundation and corporate grants</b>, a paid database like GrantWatch or Instrumentl covers far more funders. If federal grants are what you apply for, Grants.gov\'s own saved-search email is free but needs a Grants.gov account and sends every posted or changed grant as a list of links; this alert sends only new grants, with the award size and due date in each line, for cents a month.</p><p class="sources">Checked 2 December 2026: Grants.gov help "Subscribe to Saved Searches"; Instrumentl prices from GrantWatch\'s comparison page (reviewed October 2026) and Grantsights (June 2026); GrantWatch prices from Grantsights (April 2026) and an AI tools review (July 2026). Prices change, so check each site.</p>',
        learn=[
            ("../government-tender-alerts/", "Government tender alerts on your keywords (same engine)"),
            ("../sam-gov-email-alerts/", "SAM.gov email alerts: the free way and the daily list"),
            ("https://www.grants.gov/help/connect/subscribe-to-saved-searches", "Grants.gov's own saved-search emails (free, needs an account)"),
        ],
        faq=[
            ("Which grants are covered?", "US federal grants and cooperative agreements published on Grants.gov, including forecasts of grants that are not open yet. Private foundation and corporate grants are not included."),
            ("How much does it cost?", "$2 per 1,000 new grants returned and nothing for grants filtered out or already sent. A daily alert with about 2 new grants a day costs about $0.12 a month, inside Apify's free $5 monthly credit."),
            ("Will I get the same grant twice?", "No. Alert mode remembers what it sent under your alert name and returns only new grants on the next run."),
            ("Can I see only grants a nonprofit can apply for?", "Yes. The ready-made alert is set to Nonprofits. You can switch to small businesses, colleges and universities, local or state governments, tribes or individuals. Grants open to anyone are always kept."),
            ("Do I need to know how to code?", "No. You open the ready-made task, type your keywords and your email, and add a daily schedule."),
            ("Is it better than Grants.gov's own email alerts?", "Grants.gov's saved-search email is free and fine for many. This alert sends only new grants, shows the award size and days left in each line, keeps every grant in a spreadsheet if you want, and can include government tenders too."),
        ],
    ),
    dict(
        slug="see-competitors-google-ads",
        actor="google-ads-transparency-scraper",
        task_id="6Xf915hfsjdfEU7BO",
        task_name="competitor-google-ads-alerts",
        short="Competitor Google ads",
        title="See competitors' Google ads, with new ad alerts",
        meta="See every Google ad a competitor runs, with ad copy and run dates, and get a weekly alert when they start or stop an ad. No code, a few cents a month.",
        h1="See your competitors' Google ads, and get told when they launch new ones",
        lede="Type a competitor's website. You get <b>every ad they run on Google</b> (Search, YouTube, Shopping, Maps and Play) from Google's own Ads Transparency Center, with the <b>ad copy</b>, format and <b>first and last shown dates</b>. Put it on a weekly schedule and you get <b>only the ads that started or stopped</b>, so you see a new campaign the week it launches.",
        price_line="<b>About $0.40 for the first look</b> at 3 competitors, then <b>a few cents a month</b> for weekly new-ad alerts. Apify's free plan gives you $5 of credit every month, so this runs free.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from our run on 24 November 2026 on <b>allbirds.com</b>, limited to 3 ads for the demo (Google says Allbirds has 700 to 800 ads).</p>"
            + table(["Ad", "Format", "First shown", "Last shown", "Running"], [
                ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR13057829271475585025">Allbirds® Comfortable Shoes - Shoes Made To Move</a>: "Made from TENCEL™ Lyocell (tree fiber) to stay breathable, moisture-wicking, and cool." Sitelinks: Men\'s Sale, Men\'s Shoes, Women\'s Shoes', "Text (Search), www.allbirds.co.uk", "4 Oct 2026", "24 Nov 2026", "Yes, 51 days"],
                ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR02046636767917899777">Image ad</a> (preview link to Google)', "Image", "2 Jun 2025", "24 Nov 2026", "Yes, 508 days"],
            ])
            + "<p><b>Advertiser summary from the same run (free):</b> Allbirds Inc, about 700 to 800 ads reported by Google; of the ads read, all are running now and 1 started in the last 30 days, a local Black Friday \"Early Access: up to 50% off\" ad. Longest running: the image ad above, 508 days.</p>"
            + '<p class="sources">Source: Apify run UtQIR3h3qwlEaVvZV, dataset AhYsNaM8fja4TEOf6, 24 Nov 2026. We left the Black Friday ad out of the table because its text was read from an image and came out partly garbled; the alert includes it with a link to the original.</p>'
        ),
        alert_title="What the weekly alert tells you",
        alert=[
            "<b>New ads</b> a competitor started since last week, with headline, description, display URL and sitelinks where Google keeps them as text.",
            "<b>Stopped ads</b>: ads that were running last week and aren't now.",
            "<b>Format and where it runs</b>: text, image or video, with a link to the ad on Google's Transparency Center.",
            "<b>First and last shown dates</b> and days running, so you can tell a test from a long-running winner.",
            "A free <b>summary</b> per competitor: ads running now, started in the last 30 days, longest running.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Replace allbirds.com with your competitors' websites or names, one per line. Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> About a minute later the first report is in your inbox: every ad your competitors run now, saved as the starting point. From then on you only hear about new ads.",
            "<b>Make it run every week.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Weekly</b> (or Daily), click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>. Weeks with no new ads send no email.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line (\"3 new ads from your competitors (allbirds.com 2, rothys.com 1)\"). Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["Each ad returned", "$1.20 per 1,000 ($0.0012 each)"],
            ["Advertiser summary, unchanged ads", "Free"],
            ["Example: first look at 3 competitors, 100 ads each", "<b>about $0.36</b>"],
            ["Example: weekly alert, about 10 new or stopped ads a week", "<b>about $0.05 a month</b>"],
        ],
        offer_what="your competitors' websites",
        compare=table(["", "Pandapi competitor ads", "SpyFu", "Other Apify ad scrapers"], [
            ["Price", "<b>cents a month</b>", "from $39 a month", "$1.90 to $5 per 1,000 ads"],
            ["Source", "Google Ads Transparency Center (every ad Google shows)", "its own crawl of Google results", "Google Ads Transparency Center"],
            ["Search, YouTube, Shopping, Maps and Play ads", "✅", "Search mainly", "✅"],
            ["New ads since last time", "✅", "history view", "some (new only)"],
            ["Ads that stopped", "✅", "❌", "❌"],
            ["Keywords, estimated spend, rankings", "❌", "✅", "❌"],
        ]) + '<p>SpyFu is the better pick if you need the keywords a competitor bids on, estimated spend or years of history. If you want to see their actual ads and know when new ones launch, this costs cents.</p><p class="sources">SpyFu plans: $39 Basic, $89 to $119 Pro, $187 to $249 Team a month depending on the source and billing; check spyfu.com. Apify prices from each actor\'s Store page, 21 November 2026.</p>',
        learn=[
            ("../competitor-google-ads-spend/", "Tutorial: how to see what a competitor spends on Google Ads"),
            (APIFY + "google-ads-transparency-scraper", "Full guide and all options on Apify (countries, formats, dates, OCR)"),
        ],
        faq=[
            ("Where do the ads come from?", "From Google's public Ads Transparency Center, which lists every ad an advertiser has shown on Google Search, YouTube, Shopping, Maps and Play in the past."),
            ("How much does it cost?", "$1.20 per 1,000 ads. A first look at 3 competitors with 100 ads each is about $0.36, and a weekly alert after that is a few cents a month. Apify's free plan includes $5 of credit every month."),
            ("Does it show the ad text?", "Yes, for text ads: headline, description, display URL and sitelinks where Google keeps them as text, or read from the ad image. Image and video ads come with a preview link."),
            ("Can I see ads in one country only?", "Yes. Set Region to a country (for example United Kingdom) to see only ads shown there."),
            ("Does it show keywords or ad spend?", "No. Google's Transparency Center doesn't publish keywords or spend, so no tool built on it can show them."),
            ("Do I need to know how to code?", "No. You open the ready-made task, type competitor websites and your email, and add a weekly schedule."),
        ],
    ),
    dict(
        slug="domain-ssl-expiry-alerts",
        actor="domain-intelligence",
        task_id="HbeTglnLcJnVUOlc1",
        task_name="domain-ssl-expiry-alerts",
        updated=("2026-11-27", "27 November 2026"),
        short="Domain and SSL expiry",
        title="Domain and SSL expiry alerts for all your client domains",
        meta="A weekly report on every domain you manage: domain expiry, SSL certificate expiry, SPF and DMARC problems, in plain words. No code, about $0.30 a month for 50 domains.",
        h1="Domain and SSL expiry alerts: never let a client's domain or certificate lapse",
        lede="Paste every domain you look after, yours or your clients'. Each week you get one row per domain with the <b>domain expiry date</b>, the <b>SSL certificate expiry</b>, the registrar, the email provider and <b>email security (SPF, DMARC, DKIM)</b>, and a plain list of problems like <b>\"SSL certificate expires in 6 days\"</b>.",
        price_line="<b>About $0.30 a month</b> for a weekly report on 50 domains. Apify's free plan gives you $5 of credit every month, so this runs free.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from our run on 24 November 2026 on three domains: two well-known ones and one that isn't registered.</p>"
            + table(["Domain", "Domain expires", "SSL expires", "Email security", "Problems found"], [
                ["github.com", "9 Oct 2028 (684 days), MarkMonitor", "27 Jan 2027 (64 days), Sectigo", "Microsoft 365; SPF 10 of 10 lookups; DMARC quarantine; DKIM found", "none"],
                ["bbc.co.uk", "13 Dec 2034 (2,940 days)", "24 Jan 2027 (60 days), GlobalSign", "Broadcom Email Security; SPF 4 lookups; DMARC reject", "No DKIM key found on common selectors"],
                ["pandapi-nope-2026x.com", "not registered (available)", "", "", "none"],
            ])
            + "<p>github.com sits exactly at SPF's limit of 10 DNS lookups: one more include and its SPF fails at receivers. That's the kind of thing the problem list is there to catch.</p>"
            + '<p class="sources">Source: Apify run agdNf1krwlCh4kmBT, dataset hqQLoQRapJczI4WlM, 24 Nov 2026. Expiry dates come from each registry\'s official RDAP service and each site\'s live certificate.</p>'
        ),
        alert_title="What the weekly report tells you",
        alert=[
            "<b>Domain expiry date and days left</b>, registrar and registry locks, straight from the registry (1,200+ extensions).",
            "<b>SSL certificate</b>: issuer, expiry date, days left, and whether it covers the host and is trusted.",
            "<b>Email security</b>: SPF with its DNS-lookup count (over 10 and mail fails), DMARC policy, DKIM keys, MTA-STS.",
            "A plain <b>problem list</b> per domain: domain expires within 30 days, certificate expires within 14 days, no DMARC, too many SPF lookups.",
            "Optional <b>change mode</b> (<b>Only changes since my last run</b>): later runs return only domains where something changed, and unchanged domains cost nothing. A domain or certificate entering its warning window counts as a change, so you hear about it once when it gets within 30 days, again in its last week, and on the day it expires, not every week. Renewals, new certificates, new mail providers and DMARC changes show up too.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Replace the example domains with yours, one per line (links and email addresses work too). Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> About a minute later you have the first report: every domain and certificate that expires soon, soonest first. If one needs attention, it's in your inbox too.",
            "<b>Make it run every week.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Weekly</b>, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>. Quiet weeks send no email.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line (\"1 domain needs attention: 1 domain expires within 30 days\"). Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["Each domain checked (registered or available)", "$1.50 per 1,000 ($0.0015 each)"],
            ["Invalid input, registry didn't answer", "Free"],
            ["Unchanged domain in change mode", "Free"],
            ["Example: 50 client domains, weekly", "<b>about $0.30 a month</b>"],
            ["Example: 300 domains, weekly", "about $1.95 a month"],
        ],
        offer_what="the domains you manage",
        compare=table(["", "Pandapi expiry report", "UptimeRobot", "Other Apify domain checkers"], [
            ["Price", "<b>about $0.30 a month</b> for 50 domains weekly", "SSL and domain expiry on paid plans only", "$2 to $3 per 1,000 domains, most with a start fee"],
            ["Domain expiry", "✅", "✅", "✅"],
            ["SSL expiry", "✅ same row", "✅", "❌ separate tool"],
            ["SPF lookup count, DMARC, DKIM", "✅", "❌", "presence only, or ❌"],
            ["Plain problem list per domain", "✅", "❌", "❌"],
            ["Uptime checks every minute, SMS alerts", "❌", "✅", "❌"],
        ]) + '<p>UptimeRobot is the better pick if you also need uptime checks every minute and an SMS the moment something breaks. If you want one weekly table of every client domain with expiry dates and email-security problems, this costs cents.</p><p class="sources">UptimeRobot: SSL and domain expiry alerts are listed for paid plans on uptimerobot.com/pricing (checked 26 November 2026). Apify prices from each actor\'s Store page, 24 November 2026.</p>',
        learn=[
            ("../domain-ssl-expiry-reminder-free/", "Tutorial: how to get a domain or SSL expiry reminder for free"),
            ("../bulk-spf-dmarc-checker/", "Bulk SPF and DMARC checker (the same check, set up for email security)"),
            ("../domain-availability-alert/", "Get notified when a domain you want becomes available"),
            (APIFY + "domain-intelligence", "Full guide and all options on Apify (availability checks, DKIM selectors, change mode)"),
        ],
        faq=[
            ("Where do the expiry dates come from?", "Domain dates come from each registry's official RDAP service (WHOIS where a registry has none). SSL dates come from the certificate each site serves right now."),
            ("How much does it cost?", "$1.50 per 1,000 domains checked. A weekly report on 50 domains is about $0.30 a month, inside Apify's free $5 monthly credit. Domains the registry didn't answer for are free."),
            ("Will it email me 30 days before expiry?", "Yes. Type your Apify account email in \"Email me the report at\". The weekly email comes when a domain expires within 30 days or a certificate within 14 days (you can change both numbers), with one line per domain and the expiry date. A week with nothing to report sends nothing."),
            ("Will it remind me every week about the same domain?", "Not in change mode. Switch on \"Only changes since my last run\" and a domain is reported once when it enters the 30-day window, once in its last week and once when it expires. In the plain weekly report every domain is listed every week."),
            ("Some domains show no expiry date. Why?", "A few registries (for example .de) don't publish expiry dates. The report says so for those domains."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste your domains, type your email and add a weekly schedule."),
        ],
    ),
    dict(
        slug="bulk-spf-dmarc-checker",
        actor="domain-intelligence",
        task_id="VABMg7wkThNeXLQKI",
        task_name="bulk-spf-dmarc-checker",
        updated=("2026-11-29", "29 November 2026"),
        short="Bulk SPF and DMARC check",
        title="Bulk SPF and DMARC checker for all your client domains",
        meta="Check SPF, DMARC and DKIM for every domain you manage in one run: SPF over 10 lookups, DMARC p=none, missing records, in plain words. About $0.30 a month for 50 domains weekly.",
        h1="Bulk SPF and DMARC checker: every client domain in one table",
        lede="Paste every domain you look after. In about a minute you get one row per domain with its <b>SPF record and DNS-lookup count</b>, <b>DMARC policy</b> and report address, <b>DKIM keys</b>, MTA-STS, BIMI and the mail provider, plus a plain problem like <b>\"SPF needs 11 DNS lookups, over the limit of 10\"</b>. Run it weekly and you get an email only when a domain fails SPF or DMARC.",
        price_line="<b>About $0.30 a month</b> to check 50 domains every week. Apify's free plan gives you $5 of credit every month, so this runs free.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from a run of the same code on 29 November 2026 on ten well-known domains. Three of the nine checked have something to fix.</p>"
            + table(["Domain", "Mail provider", "SPF", "DMARC", "Problem found"], [
                ["etsy.com", "Google Workspace", "<b>11 lookups</b>, -all", "reject, reports on", "<b>SPF needs 11 DNS lookups, over the limit of 10 (SPF fails at receivers)</b>"],
                ["canada.ca", "Microsoft 365", "4 lookups, -all", "<b>none</b>, reports on", "<b>DMARC policy is none (monitoring only, spoofed mail is still delivered)</b>"],
                ["zendesk.com", "Mimecast", "6 lookups, ~all", "reject, <b>no report address</b>", "DMARC has no report address (rua)"],
                ["airbnb.com", "Google Workspace", "8 lookups, -all", "reject, reports on", "none"],
                ["stripe.com", "Google Workspace", "7 lookups, ~all", "reject, reports on", "none"],
                ["shopify.com", "Google Workspace", "4 lookups, ~all", "reject, reports on, BIMI logo", "none"],
                ["wix.com", "Google Workspace", "1 lookup, ~all", "quarantine, reports on, BIMI logo", "none"],
            ])
            + "<p>The email report for this run starts: <b>\"2 domains need attention: 2 domains fail SPF or DMARC checks\"</b>, then one line each for etsy.com and canada.ca. The missing report address at zendesk.com is advice, so it stays in the table and doesn't send an email on its own.</p>"
            + '<p class="sources">Source: domain-intelligence (build 1.0.5 code) run on 29 Nov 2026 on shopify.com, canada.ca, mailchimp.com, nytimes.com, zendesk.com, stripe.com, wix.com, airbnb.com, etsy.com and gov.uk (gov.uk is a public suffix, so it came back as a free problem row). Records are public DNS, read at the time of the run; the domains may have changed them since.</p>'
        ),
        alert_title="What you get for each domain",
        alert=[
            "<b>SPF</b>: the record, the number of DNS lookups it needs (over 10 and SPF fails at receivers), empty lookups, two SPF records, and how it ends (<code>-all</code>, <code>~all</code>, <code>+all</code>).",
            "<b>DMARC</b>: policy (none, quarantine, reject), the share of mail it applies to, and whether reports go anywhere (rua).",
            "<b>DKIM</b> keys found on common selectors (add your own selectors), <b>MTA-STS</b>, <b>TLS-RPT</b> and <b>BIMI</b>.",
            "The <b>mail provider</b> (Google Workspace, Microsoft 365, Mimecast, Proofpoint...) from the MX records.",
            "A plain <b>problem list</b> per domain. Domains that fail SPF or DMARC go at the top of the email; softer advice stays in the table.",
            "Optional <b>change mode</b> (<b>Only changes since my last run</b>): later runs return only domains whose SPF, DMARC, mail provider or MTA-STS changed, and unchanged domains cost nothing. Handy when a client's IT changes DNS without telling you.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Replace the example domains with yours, one per line (email addresses and links work too). Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> About a minute later you have the table: every domain with its SPF, DMARC and DKIM, problems first. Export it as CSV or Excel from the <b>Output</b> tab. If a domain fails SPF or DMARC, it's in your inbox too.",
            "<b>Make it run every week.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Weekly</b>, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>. Weeks where every domain passes send no email.",
            "<b>Optional: Slack or Google Sheets.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> with the message <code>{{resource.statusMessage}}</code> (it posts the report's first line), or <b>Google Sheets</b> to keep a sheet of every domain. Apify's guide: <a href=\"https://docs.apify.com/platform/integrations\">Integrations</a>.",
        ],
        costs=[
            ["Each domain checked", "$1.50 per 1,000 ($0.0015 each)"],
            ["Invalid input, registry didn't answer", "Free"],
            ["Unchanged domain in change mode", "Free"],
            ["Example: 50 client domains, weekly", "<b>about $0.30 a month</b>"],
            ["Example: a one-off audit of 2,000 domains", "about $3 once"],
        ],
        offer_what="the domains you want checked",
        compare=table(["", "Pandapi bulk check", "MxToolbox", "EasyDMARC", "Cheapest Apify DMARC checker"], [
            ["Price", "<b>about $0.30 a month</b> for 50 domains weekly", "bulk lookups and monitoring on paid plans", "paid plans priced per domain", "$0.80 per 1,000 domains, plus a start fee"],
            ["Many domains in one run", "✅", "✅ paid", "✅ paid", "✅"],
            ["SPF lookup count, DMARC policy, DKIM", "✅", "✅", "✅", "✅ with an A-F grade"],
            ["Email only when a domain fails", "✅", "✅ paid", "✅", "❌"],
            ["Only changes since the last run", "✅", "✅ paid", "✅", "❌"],
            ["Domain and SSL expiry in the same row", "✅ (switch SSL on)", "❌ separate tools", "❌", "❌"],
            ["Reads your DMARC aggregate reports", "❌", "✅", "✅", "❌"],
        ]) + '<p>If you need someone to read your DMARC aggregate reports and walk you to p=reject, EasyDMARC or MxToolbox is the better pick. If you only need a one-off table, the cheapest Apify checker costs a little less per domain. If you look after many client domains and want a weekly check that only emails you when one breaks, this costs cents.</p><p class="sources">MxToolbox and EasyDMARC plan details from their listings on G2 and comparison sites (searched 29 November 2026); check their own pricing pages for current numbers. Apify checker: rowfeed/dmarc-checker Store page and input, 29 November 2026.</p>',
        learn=[
            ("../domain-ssl-expiry-alerts/", "Domain and SSL expiry alerts (the same check, set up for renewals)"),
            (APIFY + "domain-intelligence", "Full guide and all options on Apify (DKIM selectors, change mode, availability checks)"),
        ],
        faq=[
            ("Why does SPF fail over 10 lookups?", "The SPF standard (RFC 7208) lets a receiver stop after 10 DNS lookups (include, a, mx, redirect). Past that, SPF returns an error and many receivers treat your mail as failing SPF. The check counts every nested include."),
            ("How much does it cost?", "$1.50 per 1,000 domains checked. A weekly check of 50 domains is about $0.30 a month, inside Apify's free $5 monthly credit."),
            ("Will it email me every week about the same problem?", "In the plain weekly report, yes: a domain that still fails is listed each week until it's fixed. Switch on \"Only changes since my last run\" and you hear only when a record changes."),
            ("Does it send anything to the domains?", "No. It only reads public DNS records and the public MTA-STS file. Nothing is sent to the domains or their mail servers, and no login is needed."),
            ("Why is no DKIM key found for my domain?", "DKIM keys sit under a selector name the sender picks. The check tries 11 common ones (google, selector1, selector2, k1, s1...). Add your provider's selector in \"DKIM selectors to try\"."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste your domains, type your email and add a weekly schedule."),
        ],
    ),
    dict(
        slug="domain-availability-alert",
        actor="domain-intelligence",
        task_id="4tjJLDDKiPPyFkl8z",
        task_name="domain-availability-alert",
        updated=("2026-11-30", "30 November 2026"),
        short="Domain availability alert",
        title="Get notified when a domain becomes available",
        meta="Watch the domains you want and get an email when one becomes available, or is about to: last 45 days, expired, pending delete. Any extension. Unchanged domains cost nothing.",
        h1="Get notified when a domain becomes available",
        lede="Someone already owns the name you want? Put it on a watch list. Every day we check it at its <b>official registry</b> and email you only when something changes: it enters its <b>last 45 days</b>, it <b>expires</b>, it goes into <b>redemption or pending delete</b>, or it's <b>available to register</b>. Watch one name or hundreds, on any extension.",
        price_line="<b>Pennies a year.</b> Unchanged domains are free, so watching 10 names daily costs about $0.02 for the first check and $0.0015 each time one changes. Apify's free plan gives you $5 of credit every month.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from a run of the same code on 30 November 2026 on a small coffee shop's wish list: two names that are taken and three that are free.</p>"
            + table(["Domain", "Status", "Registrar", "Expires", "What you'd be told"], [
                ["roaster.com", "taken since 1995", "Cloudflare", "27 Dec 2027 (391 days)", "nothing until it's 45 days from expiry"],
                ["coffee.io", "taken since 2012", "GoDaddy", "20 Aug 2027 (262 days)", "nothing until it's 45 days from expiry"],
                ["slowpourcoffeeco.com", "<b>available</b>", "", "", "<b>slowpourcoffeeco.com is available to register</b>"],
                ["bluemaplebakery.ca", "<b>available</b>", "", "", "<b>bluemaplebakery.ca is available to register</b>"],
                ["dropwatchdemo-2026.com", "<b>available</b>", "", "", "<b>dropwatchdemo-2026.com is available to register</b>"],
            ])
            + "<p>The report's first line was: <b>\"All 2 registered domains are OK: nothing expires in the next 45 days; 3 domains are available to register\"</b>. We ran it again a minute later: 5 domains unchanged, <b>0 charged</b>, no email. The day coffee.io drops, the line becomes <b>\"coffee.io is now available to register\"</b> and the email goes out.</p>"
            + '<p class="sources">Source: domain-intelligence (build 1.0.6 code), change mode, run twice on 30 Nov 2026. Dates come from each registry\'s official RDAP service.</p>'
        ),
        alert_title="What the alert tells you",
        alert=[
            "<b>Available</b>: the domain can be registered right now (the registry has no record of it).",
            "<b>Getting close</b>: the domain enters its last 45 days before expiry (you can change the number), then its last week, then expires. Owners often renew late, so this is your early warning, not a promise.",
            "<b>About to drop</b>: the registry status changes, for example to redemption period or pending delete, the last steps before a .com becomes free.",
            "<b>New owner</b>: the registrar or expiry date changes, so you know it was renewed or sold.",
            "Also works as a <b>bulk availability check</b> for brand ideas: paste 200 names and see which are free today, on any of 1,200+ extensions.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Replace the example domains with the ones you want, one per line. Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> About a minute later you have the first report: which names are free now, and when the taken ones expire.",
            "<b>Make it run every day.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Daily</b>, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>. Days with no change send nothing and cost nothing.",
            "<b>For a valuable name, also place a backorder.</b> This alert tells you; it doesn't register the name. Popular .com names are caught by drop-catching services within seconds of dropping, so if the name matters, place a backorder at one of them as well, and use this alert to know when to act.",
        ],
        costs=[
            ["Each domain checked (first check, or when it changed)", "$1.50 per 1,000 ($0.0015 each)"],
            ["Unchanged domain in change mode", "Free"],
            ["Invalid input, registry didn't answer", "Free"],
            ["Example: 10 wanted domains, daily, a few changes a year", "<b>about $0.03 a year</b>"],
            ["Example: one-off check of 500 brand ideas", "about $0.75 once"],
        ],
        offer_what="the domains you want to watch",
        compare=table(["", "Pandapi domain watch", "Backorder services", "Registrar watch lists", "Other Apify availability checkers"], [
            ["Price", "<b>unchanged domains free</b>, $0.0015 per check otherwise", "free to place at some, pay when caught; others charge $10 to $70 upfront", "free with an account at that registrar", "per domain, some with a start fee on every run"],
            ["Watch many names, any registrar", "✅", "one order per name", "that registrar's view", "✅ one-off"],
            ["Email only when something changes", "✅", "when caught", "varies", "❌"],
            ["Warns before the drop (last 45 days, expired, pending delete)", "✅", "❌", "partial", "expiry date only"],
            ["Registers the name for you", "❌", "✅", "❌", "❌"],
        ]) + '<p>Backorder services are the ones that actually catch a dropping name, so use one for a name you really want. This watch list is for knowing early and cheaply, across every registry, which of your names are moving.</p><p class="sources">Backorder fee range from tld-list.com\'s backorder guide (searched 30 November 2026). Apify checkers from the Store, 30 November 2026: the most used one charges a start fee of $0.035 per run.</p>',
        learn=[
            ("../domain-ssl-expiry-alerts/", "Domain and SSL expiry alerts (for the domains you own)"),
            (APIFY + "domain-intelligence", "Full guide and all options on Apify (extensions to try, change mode, DNS and SSL checks)"),
        ],
        faq=[
            ("How do I get notified when a domain becomes available?", "Put the domain in the watch list, type your email and add a daily schedule. Each day the registry is checked, and you get an email the day it changes: close to expiry, expired, pending delete, or available."),
            ("Does it register the domain for me?", "No. It only tells you. For a valuable name, also place a backorder at a drop-catching service, because popular names are caught seconds after they drop."),
            ("How much does it cost?", "$1.50 per 1,000 checks, and unchanged domains are free in change mode. Watching 10 names daily costs a few cents a year."),
            ("How long before an expired domain becomes available?", "For .com and .net it's usually 30 to 45 days of grace, then 30 days of redemption, then 5 days pending delete, about 65 to 80 days in all. Other extensions differ, and the owner can renew at any point until the end."),
            ("Which extensions work?", "Any extension whose registry publishes RDAP or WHOIS: .com, .net, .org, .io, .ai, .ca, .co.uk and 1,200+ more. A few registries (like .de) don't publish expiry dates, and the report says so."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste your domains, type your email and add a daily schedule."),
        ],
    ),
    dict(
        slug="google-review-alerts",
        actor="google-review-alerts",
        task_id="grigFLqhFTZHzODej",
        task_name="new-google-review-alerts",
        updated=("2026-12-09", "9 December 2026"),
        short="Google review alerts",
        title="Google review alerts: email when you get a new Google review",
        meta="Get an email when your business or a competitor gets new Google reviews: how many, the stars of each, rating changes and who is gaining reviews faster. Cents a month.",
        h1="Google review alerts: get an email when your business gets a new Google review",
        lede="Paste your business, and your competitors, from <b>Google Maps</b>. Every morning you learn <b>how many new Google reviews</b> each place got, <b>how many stars each new review gave</b>, whether the rating moved, and who is collecting reviews faster. A new 1 or 2 star review comes with a link so you can answer it the same day.",
        price_line="<b>About $0.30 a month</b> to watch your business and 4 competitors every day ($0.002 per place checked). Apify's free plan gives you $5 of credit every month, so this runs free.",
        sample_title="A real report",
        sample=lambda: (
            "<p>Real rows from our run on 9 December 2026 on the <b>CN Tower</b> in Toronto (as \"your business\") and <b>EdgeWalk</b> next door (as a competitor). This is the first run, which saves the starting point.</p>"
            + table(["Place", "Exact rating", "Reviews", "1★", "2★", "3★", "4★", "5★"], [
                ["CN Tower (yours)", "4.62", "90,402", "1,338", "1,108", "4,542", "16,389", "67,025"],
                ["EdgeWalk at the CN Tower", "4.82", "841", "8", "7", "15", "66", "745"],
            ])
            + "<p>Google shows a 4.6 and a 4.8. The alert works out the <b>exact rating with two decimals</b> from Google's own star counts, so you see small moves long before the rounded number changes. From the next run on, each line says what changed: for example <i>\"CN Tower (yours): 4.62★ from 90,403 reviews. +1 since Dec 9 (1×5★).\"</i></p>"
            + '<p class="sources">Source: Apify run LSPktfd04st4zLIa3, dataset qkHvwseueWFqjuMty, 9 Dec 2026. Reviewer names are not collected unless you turn them on.</p>'
        ),
        alert_title="What the daily email tells you",
        alert=[
            "<b>New reviews per place since the last check, with their stars</b> (\"+3: 2×5★, 1×1★\"), worked out from Google's own 1 to 5 star counts, so you know a 1-star review arrived before you open Google.",
            "The <b>exact rating</b> with two decimals and every <b>rating move</b>, up or down.",
            "A <b>link to read the new low reviews</b>, and the review text when Google highlights it on the place card.",
            "A <b>competitor race</b>: new reviews in the last 7 and 30 days for you and each competitor (\"Mario Pizza 9, Joe Pizza (you) 2\").",
            "A <b>review history</b> that builds up by itself (one row per place per day: rating, reviews, star counts) that opens in Excel or Google Sheets.",
            "<b>Quiet days send nothing.</b> By default you only get an email when something changed.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Paste your places.</b> Open your business in Google Maps (click it so its panel opens), copy the link from the address bar and paste it in <b>Your business</b>. Do the same for each competitor in <b>Competitors</b>, one per line. Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> About a minute later the first report is in your inbox: every place's rating and review count, saved as the starting point.",
            "<b>Make it run every day.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Daily</b> and a time, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line. Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["Place checked", "$0.002 each"],
            ["Email, digest, history, competitor race", "Free"],
            ["Example: your business + 4 competitors, daily", "<b>about $0.30 a month</b>"],
            ["Example: an agency with 10 clients, 5 places each, daily", "about $3 a month"],
        ],
        offer_what="your business's Google Maps link (and a competitor's)",
        compare=table(["", "Pandapi Google review alerts", "Staraudit", "Grade.us", "ReviewTrackers"], [
            ["Price", "<b>$0.002 per place checked</b> (about $0.06 a month per place, daily)", "$29 a month for 1 location", "$99 a month", "from $39 to $59 a month per location"],
            ["Email when new Google reviews arrive", "✅", "✅", "✅", "✅"],
            ["Stars of each new review", "✅", "✅", "✅", "✅"],
            ["Watch competitors", "✅ any place, same price", "paid add-on", "✅", "✅"],
            ["Exact rating (two decimals) and history file", "✅", "not stated", "not stated", "✅ dashboards"],
            ["Reply to reviews from one inbox, other review sites", "❌ Google only", "✅", "✅", "✅"],
        ]) + '<p>Those tools are the better pick if you want to reply to reviews from one inbox or watch Yelp, Facebook and TripAdvisor too. If you want to know the same day when you or a competitor gets a new Google review, this costs cents instead of $29 or more per location.</p><p class="sources">Staraudit: capterra.com listing ($29 a month, 1 location); Grade.us: grade.us/home/plans ($99 a month); ReviewTrackers: GetApp and TrustRadius listings ($39 to $59 a month per location). Checked 30 November 2026; check their sites for current plans.</p>',
        learn=[
            ("../google-review-calculator/", "Free: how many 5-star reviews you need, and how you compare with competitors"),
            (APIFY + "google-review-alerts", "Full guide and all options on Apify"),
            ("../app-review-alerts/", "Apps: App Store and Google Play review alerts"),
            ("../shopify-app-review-alerts/", "Shopify apps: Shopify App Store review alerts"),
        ],
        faq=[
            ("Which businesses can I watch?", "Any public place on Google Maps: your business, your other locations or your competitors. Paste the Google Maps link from the address bar, a link with ?cid=, or a place ID. Up to 100 places in one run."),
            ("How much does it cost?", "$0.002 per place checked. Your business and 4 competitors checked daily is about $0.30 a month, inside Apify's free $5 monthly credit."),
            ("Do I get an email every day?", "Only when something changed, by default. You can switch it to every run."),
            ("Does it show the text of each new review?", "It always tells you how many new reviews arrived and the stars of each one. The text comes when Google highlights the review on the place card; otherwise the email links straight to the place's reviews so you can read and answer it."),
            ("Do you collect reviewer names?", "No, not by default. You can turn them on if you need them."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste your Google Maps links, type your email and add a daily schedule."),
        ],
    ),
    dict(
        slug="app-review-alerts",
        actor="app-store-reviews-scraper",
        task_id="uHrs9Rjcw3VtIOEUs",
        task_name="app-store-review-alerts",
        alt_setup=("Google Play version", "Y90LfxPgMSuWchgIf", "google-play-reviews-scraper", "google-play-review-alerts"),
        updated=("2026-12-01", "1 December 2026"),
        short="App review alerts",
        title="App Store review monitoring: new reviews of any app daily",
        meta="Get every new App Store or Google Play review of your app or a competitor's, daily, in Slack or a sheet, with a free summary of ratings and complaints. Cents a month.",
        h1="App Store review monitoring: get every new review of any app, every morning",
        lede="Paste your app, or a competitor's, from the <b>App Store</b> or <b>Google Play</b>. Every morning you get <b>only the reviews written since yesterday</b>: stars, title, text, country and app version, plus a free summary (average rating, share of 1 and 2 star reviews, the words people complain about). Catch a bad update the day it ships.",
        price_line="<b>About $0.10 a month</b> to watch 5 apps in 3 countries that get 20 new reviews a day. Apify's free plan gives you $5 of credit every month, so this runs free.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from our run on 20 November 2026 on <b>Notion</b>'s iPhone and iPad app, US App Store, the 10 most recent reviews (5 shown).</p>"
            + table(["Stars", "Review", "Date"], [
                ["★★★☆☆", "<b>iPad App Needs Fixes</b>: \"The sidebar doesn't work properly at all, you can't access the right sidebar... A safari web app works better.\"", "18 Nov 2026"],
                ["★☆☆☆☆", "<b>App crashes instantly every time it opens.</b> \"Newest version broke everything.\"", "18 Nov 2026"],
                ["★★☆☆☆", "<b>Nav</b>: \"The navigation is confusing because of the repetition where it says recent...\"", "16 Nov 2026"],
                ["★☆☆☆☆", "<b>Latest version keeps crashing</b>", "14 Nov 2026"],
                ["★★★★☆", "<b>App won't open</b>: \"I've just run the update on the App Store for my iPad app and it crashes when I try to open the app.\"", "13 Nov 2026"],
            ])
            + "<p><b>Summary from the same run (free):</b> average rating of the 10 recent reviews 2.1 (the app's all-time rating is 4.8); 7 of 10 are 1 or 2 stars; most-used complaint words: \"version\", \"update\", \"latest\". A daily alert would have flagged this update within a day.</p>"
            + '<p class="sources">Source: Apify run dAl4XyUduxobwOcPU, dataset vWsp1Ozki8ROC65os, 20 Nov 2026. Reviewer names are not collected.</p>'
        ),
        alert_title="What the daily alert tells you",
        alert=[
            "<b>Only new reviews</b> since the last run, remembered per alert name, so nothing arrives twice.",
            "<b>Stars, title, text, date, country and app version</b> for each review; on Google Play also the developer's reply.",
            "A free <b>summary</b>: average rating, rating split, share of negative reviews, top complaint words and ratings by app version.",
            "Filters: <b>only 1 and 2 star reviews</b>, keywords (\"crash\", \"refund\"), several countries or languages at once.",
            "Works for <b>competitors' apps</b> too: see what their users hate before you build the same thing.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b> (or the Google Play version). Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Replace the example app with your app and your competitors' apps, one per line (a store link or just the name), and pick your countries. Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address). Want complaints only? Set <b>Maximum stars</b> to 2.",
            "<b>Click Save &amp; Start.</b> About a minute later the first report is in your inbox: the latest reviews, saved as the starting point. From then on you only hear about new reviews, worst rating first.",
            "<b>Make it run every morning.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Daily</b> and a time, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>. Days with no new reviews send no email.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line (\"6 new reviews (Notion 4, Slack 2), average 3.2 stars, 2 of them 1-2 stars\"). Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["App Store review", "$0.15 per 1,000"],
            ["Google Play review", "$0.10 per 1,000"],
            ["Summary, apps not found", "Free"],
            ["Example: 5 apps, 3 countries, 20 new reviews a day", "<b>about $0.10 a month</b>"],
            ["Example: one big app, 500 new reviews a day", "about $2.25 a month"],
        ],
        offer_what="your app's store link (and a competitor's)",
        compare=table(["", "Pandapi review alerts", "AppFollow", "Other Apify review scrapers"], [
            ["Price", "<b>cents a month</b>, any number of apps", "plans listed at $19 (ASO), $179 and $599 a month, no permanent free plan", "$0.10 to $0.15 per 1,000 reviews"],
            ["App Store and Google Play", "✅", "✅", "usually one store per tool"],
            ["Only new reviews since last time", "✅", "✅", "❌ most have no memory"],
            ["Competitor apps", "✅", "paid plans", "✅"],
            ["Rating and complaint summary", "✅ free", "✅ dashboards", "❌"],
            ["Reply to reviews, tags, ASO tools", "❌", "✅", "❌"],
        ]) + '<p>AppFollow is the better pick if your team replies to reviews from one inbox or needs ASO keyword tools. If you want new reviews of your apps and your competitors\' apps in Slack or a sheet, this costs cents.</p><p class="sources">AppFollow plans as listed by Toolradar from AppFollow\'s own pricing page (ASO $19, Essential $179, Team $599 a month), checked 30 November 2026; check appfollow.io for current plans.</p>',
        learn=[
            ("https://rabroubx.hashnode.dev/how-to-get-notified-of-new-app-reviews-for-free-shopify-app-store-and-google-play-2026", "Tutorial on our blog: new app review alerts for free"),
            ("../export-app-store-reviews/", "Guide: export App Store reviews to CSV"),
            ("../export-google-play-reviews/", "Guide: export Google Play reviews to CSV"),
            ("../appfollow-alternative/", "AppFollow alternatives compared"),
            ("../appbot-alternative/", "Appbot alternative: review alerts and reply reminders for cents"),
            ("../reply-to-app-reviews/", "Tutorial: how to reply to app reviews and never miss a bad one"),
            ("../shopify-app-review-alerts/", "Shopify apps: Shopify App Store review alerts"),
            ("../google-review-alerts/", "Local businesses: Google review alerts"),
        ],
        faq=[
            ("Which apps can I watch?", "Any public app on the App Store or Google Play: yours or a competitor's. Paste the store link; add several apps, one per line."),
            ("How much does it cost?", "$0.15 per 1,000 App Store reviews and $0.10 per 1,000 Google Play reviews. 5 apps in 3 countries with 20 new reviews a day is about $0.10 a month, inside Apify's free $5 monthly credit."),
            ("Will I get the same review twice?", "No. The alert remembers the reviews it returned under your alert name and only returns new ones next time."),
            ("Can I get only bad reviews?", "Yes. Set the maximum rating to 2 to get only 1 and 2 star reviews, or add keywords like \"crash\" or \"refund\"."),
            ("Do you collect reviewer names?", "No. Rows have the review, rating, date, country and version, not the reviewer's name."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste your app's link, type your email and add a daily schedule."),
        ],
    ),
    dict(
        slug="hiring-alerts",
        actor="company-jobs-tracker",
        task_id="fYtUjoBZCBfpnO97F",
        task_name="hiring-alerts-target-companies",
        updated=("2026-11-26", "26 November 2026"),
        short="Hiring alerts",
        title="Hiring alerts: new jobs at your target companies",
        meta="Get an alert when the companies you sell to or recruit for post new jobs, live from their career sites, with a free hiring summary. No code, cents a month.",
        h1="Hiring signals: get an alert when your target companies post new jobs",
        lede="Name the companies you sell to, recruit for or want to work at. Each morning you get <b>only the jobs they posted since yesterday</b>: title, department, location, remote or hybrid and <b>salary</b> where published, live from their own career sites. A company hiring 5 salespeople or its first data engineer is a buying signal.",
        price_line="<b>About $0.13 a month</b> to watch 20 companies posting 30 new jobs a week (the first run, which lists every open job, costs about $1 per 1,000 jobs). Apify's free plan gives you $5 of credit every month.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from our run on 19 November 2026 on <b>Airbnb</b>, <b>Notion</b> and <b>Palantir</b>: the newest jobs.</p>"
            + table(["Company", "Job", "Where", "Salary", "Posted"], [
                ["Notion", '<a href="https://jobs.ashbyhq.com/notion/14879c7f-ded7-4e7f-932c-fb4a294afd68">Campaign Lead, Brand</a> (Marketing)', "San Francisco, hybrid", "$210,000 – $245,000", "18 Nov 2026"],
                ["Notion", '<a href="https://jobs.ashbyhq.com/notion/a8143379-6693-4046-b8cf-1528178d0f0f">CX Systems &amp; Automation Lead</a> (Customer Experience)', "San Francisco, hybrid", "$179,000 - $200,000", "18 Nov 2026"],
                ["Airbnb", '<a href="https://careers.airbnb.com/positions/8383877?gh_jid=8383877">Senior Connectivity Partner Manager</a> (Sales)', "United States, remote", "$139,000 — $163,000", "18 Nov 2026"],
                ["Palantir", '<a href="https://jobs.lever.co/palantir/e8bfc01c-620c-4b6a-b3f8-cd275228db06">Information Systems Security Engineer</a>', "Palo Alto, onsite", "$100,000 - $174,000", "18 Nov 2026"],
                ["Airbnb", '<a href="https://careers.airbnb.com/positions/8397762?gh_jid=8397762">Software Engineer, DevAI</a>', "United States, remote", "$162,000 — $190,000", "17 Nov 2026"],
            ])
            + "<p><b>Hiring summary from the same run (free):</b> Airbnb 197 open jobs, 97 posted in the last 30 days, 67% remote, top team Software Engineering (50). Notion 168 open, 60 in the last 30 days, top team Sales (66). Palantir 306 open, 20 in the last 30 days.</p>"
            + '<p class="sources">Source: Apify run 8a5VJYduhTMdgBMWW, dataset FyfJAOkrfN7aDkLhr, 19 Nov 2026 (565 jobs). Job posts are public company listings; no personal data is collected.</p>'
        ),
        alert_title="What the daily alert tells you",
        alert=[
            "<b>New jobs</b> each target company posted since the last run, with a link to apply or read more.",
            "<b>Title, department, location, remote/hybrid/onsite, salary range</b> where the company publishes it.",
            "<b>Closed jobs</b> (free): roles that were filled or pulled.",
            "A free <b>hiring summary</b> per company: open jobs, posted in the last 30 days, top departments, remote share.",
            "Filters: keywords (\"sales\", \"data engineer\"), locations, departments, remote only, only jobs with a salary.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Replace the example companies with yours, one per line (a name, a website or their careers page link). Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> About a minute later the first report is in your inbox: how many jobs each company has open, saved as the starting point. From then on you only hear about new jobs, with title, location, salary and link.",
            "<b>Make it run every morning.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Daily</b> and a time, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>. Days with no new jobs send no email.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line (\"7 new jobs at your companies (Airbnb 4, Notion 3), 2 closed\"). Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["Each job returned", "$1 per 1,000 ($0.001 each)"],
            ["Closed jobs, hiring summaries, companies not found", "Free"],
            ["Example: first run on 20 companies with 2,000 open jobs", "about $2 once"],
            ["Example: then 30 new jobs a week", "<b>about $0.13 a month</b>"],
        ],
        offer_what="the companies you want to watch",
        compare=table(["", "Pandapi hiring alerts", "TheirStack", "Other Apify job scrapers"], [
            ["Price", "<b>cents a month</b> after the first run", "free 200 credits; paid about $49 to $169 a month", "$5 to $12 per 1,000 jobs"],
            ["The companies you name, live from their career site", "✅ 11 job-board systems", "its own crawl", "some"],
            ["Only new jobs since last time", "✅", "✅", "some"],
            ["Closed jobs", "✅ free", "❌", "❌"],
            ["Find every company hiring for a role", "❌", "✅", "some"],
            ["Workday, LinkedIn, Indeed", "❌", "✅", "some"],
        ]) + '<p>TheirStack is the better pick when you want to discover companies hiring for a role across millions of firms. If you already know your target accounts and want their new jobs every morning, this costs cents.</p><p class="sources">TheirStack prices from its own comparison pages and third-party reviews, checked 26 November 2026. Apify prices from each actor\'s Store page, 18 November 2026.</p>',
        learn=[
            ("../company-jobs-api/", "Guide: every open job at the companies you name"),
            ("../theirstack-alternative/", "TheirStack alternatives compared"),
        ],
        faq=[
            ("Which career sites work?", "Greenhouse, Lever, Ashby, SmartRecruiters, Workable, Recruitee, BambooHR, Rippling, Teamtailor, Personio and Breezy. Type a company name or paste its careers page. Workday sites aren't supported yet."),
            ("How much does it cost?", "$1 per 1,000 jobs returned; closed jobs and summaries are free. The first run lists every open job, then 20 companies posting 30 new jobs a week cost about $0.13 a month."),
            ("Why is hiring a sales signal?", "A company hiring for a team usually gets budget for that team's tools. New sales, data or security roles are a common trigger for outreach."),
            ("Can I watch only some roles?", "Yes. Add keywords, locations or departments and only matching new jobs are returned."),
            ("Do I need to know how to code?", "No. You open the ready-made task, type company names and your email, and add a daily schedule."),
        ],
    ),
    dict(
        slug="website-technology-lookup",
        actor="website-tech-stack-detector",
        task_id="AKqawsQ9kzUwEccd2",
        task_name="website-technology-lookup",
        updated=("2026-11-26", "26 November 2026"),
        short="Website tech lookup",
        title="Website technology lookup in bulk, with change alerts",
        meta="See what any list of websites is built with (Shopify, WordPress, HubSpot, analytics, ad pixels, hosting) and get an alert when a site changes. No code, $1.50 per 1,000 sites.",
        h1="Website technology lookup: see what any list of websites is built with",
        lede="Paste a list of websites, your prospects or competitors. You get one row per site with its <b>CMS, ecommerce platform, analytics, ad pixels, payments, hosting and email provider</b>, from 7,700 technologies, plus its <b>social links</b>. Put it on a weekly schedule and you hear when a prospect <b>switches platform or adds a tool</b>.",
        price_line="<b>$1.50 per 1,000 websites</b>; a weekly watch on 500 prospects where 20 change is <b>about $0.13 a month</b> after the first run. Apify's free plan gives you $5 of credit every month.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real row from our run on 24 November 2026 on <b>allbirds.com</b>.</p>"
            + table(["What", "Found on allbirds.com"], [
                ["Ecommerce", "Shopify"],
                ["Payments", "Apple Pay, PayPal"],
                ["Tag manager", "Google Tag Manager"],
                ["CDN and security", "Cloudflare, HSTS, HTTP/3"],
                ["Email provider (from DNS)", "Microsoft 365"],
                ["Other tools (from DNS records)", "DocuSign, Miro, Cursor"],
                ["Social links", "Facebook, Instagram, X, YouTube, TikTok, Pinterest"],
            ])
            + "<p>15 technologies in total. The tools a company verifies in its DNS (DocuSign, Miro, Cursor here) are often the best hint of what software it already buys.</p>"
            + '<p class="sources">Source: Apify run G0g9p5S8dq8Hpj7yn, dataset kSnEvKBXXlnOWsr2I, 24 Nov 2026.</p>'
        ),
        alert_title="What each run tells you",
        alert=[
            "<b>CMS and ecommerce</b> (WordPress, Shopify, Webflow, WooCommerce...), <b>analytics and ad pixels</b>, <b>payments</b>, <b>live chat</b>, <b>CRM and marketing tools</b>.",
            "<b>Hosting, CDN and email provider</b> from the site and its DNS records.",
            "<b>Social links</b> (LinkedIn, Facebook, Instagram, X, YouTube, TikTok) in the same row.",
            "With monitoring on: <b>only sites that changed</b>, with the technologies added and removed.",
            "Evidence for each detection, so you can trust a lead list before you send it.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Paste your list of websites, one per line (a domain like allbirds.com is enough). Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> About a minute later the first report is in your inbox: one line per site with its platform, analytics, ad pixels, email tools, chat and payments. Export the full table to Excel or CSV from the run's <b>Overview</b> tab.",
            "<b>Make it run every week.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Weekly</b> and a time, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>. Later runs return only sites that added or removed a technology; quiet weeks send no email.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line (\"2 of 50 websites changed their technology: allbirds.com, rothys.com\"). Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["Site with at least one technology found", "$1.50 per 1,000 ($0.0015 each)"],
            ["Unreachable or blocked sites, unchanged sites in monitoring", "Free"],
            ["Example: a lead list of 2,000 websites", "<b>$3 once</b>"],
            ["Example: weekly watch on 500 prospects, 20 change a week", "<b>about $0.13 a month</b>"],
        ],
        offer_what="your list of websites (up to 20)",
        compare=table(["", "Pandapi tech lookup", "BuiltWith", "Other Apify tech detectors"], [
            ["Price", "<b>$1.50 per 1,000 sites</b>, no subscription", "single lookups free; lists from $295 a month", "$2 to $10 per 1,000"],
            ["Your own list of sites in bulk", "✅", "✅ paid", "✅"],
            ["Alert when a site changes stack", "✅", "✅ paid", "❌"],
            ["Social links and email provider in the same row", "✅", "❌", "❌"],
            ["Find every site using a technology", "❌ (bring your list)", "✅", "❌"],
            ["Years of history", "❌", "✅", "❌"],
        ]) + '<p>BuiltWith is the better pick if you need it to find every site that uses a technology, or years of history. If you already have a list of prospects and want to know what they run, and when that changes, this costs a few dollars at most.</p><p class="sources">BuiltWith plans $295, $495 and $995 a month (builtwith.com/plans, checked 26 November 2026). Apify prices from each actor\'s Store page, 21 November 2026.</p>',
        learn=[
            (APIFY + "website-tech-stack-detector", "Full guide and all options on Apify (confidence, evidence, contacts)"),
        ],
        faq=[
            ("How does it know what a site is built with?", "It reads the site's home page, scripts, headers and cookies and its DNS records, and matches them against 7,700 known technologies."),
            ("How much does it cost?", "$1.50 per 1,000 sites where something is found; unreachable sites are free. A 2,000-site list costs $3, and a weekly watch on 500 prospects is about $0.13 a month."),
            ("Can it find all websites using Shopify?", "No. You bring the list of websites (from your CRM, a directory or a search) and it tells you what each one runs."),
            ("Can I see when a prospect changes platform?", "Yes. Turn on monitoring and schedule it weekly: later runs return only the sites that changed, with what was added and removed."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste websites, type your email and click Start. Add a weekly schedule to hear when a site changes."),
        ],
    ),
    dict(
        slug="shopify-app-install-alerts",
        actor="website-tech-stack-detector",
        task_id="C4nNVbiPYXIUGErnG",
        task_name="shopify-app-install-alerts",
        updated=("2026-12-02", "2 December 2026"),
        short="Shopify app install alerts",
        title="Shopify app install alerts: know when a store adds or drops an app",
        meta="For Shopify app makers: see which apps and theme a list of stores uses, and get an email when a store installs or removes an app you watch. $1.50 per 1,000 stores.",
        h1="Know when a Shopify store installs or removes an app",
        lede="You make a Shopify app, or sell to Shopify stores. Paste the stores you care about and the apps to watch: <b>yours and your competitors'</b>. The first report says <b>which store uses which app</b>, and its theme. Then a weekly run emails you only when a store <b>adds or drops one of those apps</b>. A store that just removed a competitor's app is the warmest lead you'll get.",
        price_line="<b>$1.50 per 1,000 stores</b> that use one of your watched apps; stores using none of them and unchanged stores are free. Watching 200 stores every week costs <b>well under $1 a month</b>, inside Apify's free $5 monthly credit.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from our run on 2 December 2026: 3 Shopify stores, watching 6 product review apps (Judge.me, Loox, Yotpo Reviews, Okendo, Stamped, Junip).</p>"
            + table(["Store", "Watched apps found", "Theme", "Other Shopify apps seen"], [
                ["beardbrand.com", "Judge.me", "Split", "Growi, Sections.design"],
                ["tentree.com", "Okendo, Yotpo Reviews", "Shopify Theme Lab", "PushOwl, a custom cart app"],
                ["thesill.com", "Stamped", "Horizon", "Swym Wishlist Plus, Monk Free Gift With Purchase, Giftnote, Powerful Form Builder"],
            ])
            + "<p>The email for this run read: <i>\"3 of 3 websites use Judge.me, Loox, Yotpo Reviews, Okendo, Stamped, Junip; starting point saved, changes come from the next run.\"</i> From the next week on you only hear about changes, like <i>\"thesill.com: removed Stamped; added Judge.me\"</i>.</p>"
            + '<p class="sources">Source: Apify run C0NCtZwaGetCvOBvt, dataset kXtGYUOgJxFSUZbfP, 2 Dec 2026. Nothing on this page is made up; the change line above shows the format, not a real change.</p>'
        ),
        alert_title="What each run tells you",
        alert=[
            "<b>Which of your watched apps each store uses</b>: name the apps (Judge.me, Klaviyo, Recharge...) or a whole category (Reviews, Shopify themes).",
            "<b>Every Shopify app we can see</b> on the home page and one product page, where review, upsell and size-chart apps load. Apps built as Shopify app extensions are named from their own files, even small apps no list knows.",
            "<b>The store's theme</b> (Dawn, Prestige, Horizon or a custom theme).",
            "With monitoring on: <b>only the stores that added or removed a watched app</b>, with what changed. Quiet weeks send no email.",
            "Also in each row, free: platform, analytics, ad pixels, email and chat tools, payments, and the store's social links.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in three things.</b> Paste the stores, one per line (a domain like beardbrand.com is enough). Under <b>Only these technologies</b>, list your app and your competitors' apps. Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address).",
            "<b>Click Save &amp; Start.</b> A minute or two later the first report is in your inbox: which store uses which of your watched apps. That's saved as the starting point.",
            "<b>Make it run every week.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Weekly</b> and a time, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line (\"1 of 200 websites added or removed one of your watched technologies: thesill.com\"). Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["Store that uses at least one watched app", "$1.50 per 1,000 ($0.0015 each)"],
            ["Store using none of them, unchanged stores, blocked sites", "Free"],
            ["Example: first check of 1,000 prospect stores", "<b>$1.50 at most</b>"],
            ["Example: weekly watch on 200 stores, a few change", "<b>a few cents a month</b>"],
        ],
        offer_what="up to 20 Shopify stores and the apps you want to watch",
        compare=COMPARE_APP_ALERTS,
        learn=[
            ("../see-what-apps-a-shopify-store-uses/", "Tutorial: how to see what apps a Shopify store is using, for free"),
            ("../shopify-app-review-alerts/", "Shopify App Store review alerts (your app and your competitors')"),
            ("../website-technology-lookup/", "Website technology lookup for any website, not only Shopify"),
            ("../shopify-store-analyzer/", "Free Shopify Store Analyzer: products, launches, sales and best sellers of any store"),
            (APIFY + "website-tech-stack-detector", "Full guide and all options on Apify"),
        ],
        faq=[
            ("Which apps can it see?", "Every app that loads on the store's home page or on one product page: review apps (Judge.me, Loox, Yotpo, Okendo, Stamped, Junip), upsell, wishlist, subscription, loyalty, email and chat apps. Apps that only run in the checkout or the admin, with nothing on the storefront, can't be seen by anyone from outside."),
            ("Can it find every store that uses an app?", "No. You bring the list of stores (from your own customers, a directory, or the stores that reviewed a competitor's app) and it tells you what each one runs, and when that changes."),
            ("How do I get told when a store removes a competitor's app?", "Put the competitor's app in Only these technologies, keep monitoring on and schedule the task weekly. Later runs email you only the stores that added or removed one of your watched apps."),
            ("How much does it cost?", "$1.50 per 1,000 stores that use a watched app. Stores using none of them, unchanged stores and blocked sites are free, so a weekly watch on 200 stores costs a few cents a month."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste stores and app names, type your email and click Start. Add a weekly schedule and you're done."),
        ],
    ),
    dict(
        slug="shopify-app-review-alerts",
        actor="shopify-app-store-reviews",
        task_id="NA2oUfvAr1tIuaFQ9",
        task_name="shopify-app-review-alerts",
        presets_title="Ready-made alerts for your app category",
        presets_intro="The same alert with the main apps of a category already filled in. Open one, add your own app and your email, and remove any app you don't compete with.",
        presets=[
            ("Product review apps", "snWidDtvDTla9zyBf", "product-review-apps-review-alerts", "Judge.me, Loox, Yotpo and Okendo"),
            ("Email marketing apps", "moQ9N2ja0ubjov2uB", "email-marketing-apps-review-alerts", "Klaviyo, Omnisend and Privy"),
            ("Subscription apps", "KFdc0E7xCHh8jzFed", "subscription-apps-review-alerts", "Recharge, Seal, Loop, Appstle and Bold"),
            ("Page builder apps", "7AkEp6fuzDnjfQCU6", "page-builder-apps-review-alerts", "PageFly, GemPages and Shogun"),
            ("Loyalty apps", "tJ0Or0F1U0ARNC6Rz", "loyalty-apps-review-alerts", "Smile.io, LoyaltyLion and Growave"),
        ],
        updated=("2026-12-07", "7 December 2026"),
        short="Shopify app reviews",
        title="Shopify App Store review alerts for app makers, and fake-review checks",
        meta="Every new Shopify App Store review of your app and your competitors' apps, daily, in Slack or a sheet, with a free check for suspicious 5-star bursts. About $0.05 a month.",
        h1="Shopify App Store reviews: get every new review of your app and your competitors', daily",
        lede="Paste your Shopify app and the apps you compete with. Every morning you get <b>only the reviews posted since yesterday</b>: stars, text, the merchant's country, <b>how long they had used the app</b> and the developer's reply. A free summary per app adds the reply rate and a <b>suspicious-review check</b> (bursts of short 5-star reviews from stores that installed the app the same day). This is about merchant reviews on apps.shopify.com, not Shopify's app approval review.",
        price_line="<b>About $0.35 a month</b> to watch your app and 4 competitors daily, with their rating trend: $0.002 per app per run plus $0.0001 per new review. Reviews you already got are never charged again. No start fee, and Apify's free plan gives you $5 of credit every month.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real rows from our run on 21 November 2026 on <b>Judge.me Product Reviews</b>, the 20 newest reviews (5 shown). Merchant store names are not collected.</p>"
            + table(["Stars", "Review", "Country", "Used the app for", "Date"], [
                ["★★★☆☆", "\"The support team has been very helpful. We use the WhatsApp API to send review requests to customers. We'd like the 'Leave a Review' button in each message to automatically open the page for the specific product the customer purchased. The app doesn't currently offer this feature.\"", "India", "Over 1 year", "21 Nov 2026"],
                ["★★★★★", "\"This is a well rounded but easy to use app. Easily imported my reviews from Etsy to my Shopify store.\"", "United States", "5 months", "21 Nov 2026"],
                ["★★★★★", "\"Support is great\"", "South Africa", "About 1 year", "21 Nov 2026"],
                ["★★★★★", "\"还不错\" (\"not bad\")", "United States", "2 days", "21 Nov 2026"],
                ["★★★★★", "(stars only, no text)", "United States", "not shown", "20 Nov 2026"],
            ])
            + "<p><b>Summary from the same run (free):</b> 20 reviews in 2 days, average 4.9 (the listing shows 5.0 from 50,565 reviews); the one 3-star review is a feature request, a lead for any competitor that has that feature; 3 of the 20 came in the merchant's first week with the app; 4 are stars only, and 47% of the 5-star reviews with text are under 25 characters. The developer had not replied to any of them yet. The suspicious-review score needs 30 or more reviews in one run, so for a competitor check run the task once with 300 reviews per app (about 3 cents an app).</p>"
            + '<p class="sources">Source: Apify run gjdaJMLyFSqvEtkvI, dataset 68CVHtwhh6hbthM0Q, 21 Nov 2026. Reviews that name the developer\'s support staff or a store are left out of this sample.</p>'
        ),
        alert_title="What the daily alert tells you",
        alert=[
            "<b>Only new reviews</b> since the last run, remembered under your alert name, so nothing arrives twice.",
            "<b>Stars, text, date, country</b>, how long the merchant had used the app, and <b>the developer's reply</b> with its date.",
            "A free <b>summary per app</b>: average rating next to the listing's, reply rate and median reply time, ratings by country and by how long merchants used the app, top complaint words.",
            "A free <b>suspicious-review check</b>: review bursts, 5-star reviews after less than a day of use, repeated wording, very short 5-star reviews, as a 0 to 100 score with plain reasons.",
            "<b>Rating history</b> that builds up day by day: each app's exact rating (worked out from the star counts, so a drop from 4.966 to 4.954 shows even when the listing still says 4.9) and review count, the weekly change in the email (\"Loox: 4.88 stars from 10,235 reviews\" on day one, then \"+120 reviews this week, rating -0.01\"), and a warning when an app's rating falls.",
            "<b>Competitor listing changes</b> in the same email: a watched app changes a plan or its price, gains or loses the <b>Built for Shopify</b> badge, wins an award or moves category (\"Loox: plan 'Beginner' price $9.99/month to Free; new plan 'Unlimited' at $299.99/month\"). A listing change sends the email even on a day with no new reviews.",
            "<b>Reply reminders</b>: every 1 to 3 star review from the last 30 days that still has no developer reply, oldest first, with its link (\"Judge.me: 2 low reviews waiting, oldest 9 days old\"). For your app it's a to-do list; you get an email when one has waited 2 days, once per review. For competitors it shows which bad reviews they leave unanswered, which merchants see too.",
            "Filters: <b>only 1 and 2 star reviews</b> (a competitor's unhappy merchants are your best leads), a start date, or keywords like \"billing\" or \"support\".",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Replace the two example apps with your app and your competitors', one link per line (for example <code>https://apps.shopify.com/judgeme</code>). Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address). Want complaints only? Set <b>Maximum stars</b> to 2.",
            "<b>Click Save &amp; Start.</b> About a minute later the first report is in your inbox: the latest reviews, saved as the starting point. From then on you only hear about new reviews, worst rating first, with the merchant's country.",
            "<b>Make it run every morning.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Daily</b> and a time, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>. Days with no new reviews send no email.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line (\"6 new reviews (Judge.me 4, Loox 2), average 3.2 stars, 2 of them 1-2 stars\"). Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["Each review", "$0.10 per 1,000 ($0.0001 each)"],
            ["App row with rating, history and pricing plans (one per app per run)", "$2 per 1,000 ($0.002 each)"],
            ["Reviews you already got, unchanged apps' reviews", "Free"],
            ["Summary and suspicious-review check, apps not found", "Free"],
            ["Example: your app + 4 competitors, daily, a few new reviews a day", "<b>about $0.35 a month</b> (about $0.05 with app rows switched off)"],
            ["Example: 20 apps with 10 new reviews a day each", "about $1.80 a month"],
        ],
        offer_what="your app's Shopify App Store link and up to 2 competitors",
        compare=table(["", "Pandapi review alerts", "Shopify Partner Dashboard", "AppNavigator", "Other Apify scrapers"], [
            ["Price", "<b>cents a month</b>, no start fee", "free", "free website", "$0.06 to $50 per 1,000 reviews, most with a start fee"],
            ["Your own app's new reviews", "✅", "✅ by email", "browse only", "✅"],
            ["Competitors' new reviews", "✅", "❌ your apps only", "browse only, no alerts", "✅"],
            ["Only new since last time", "✅", "✅", "❌", "one actor, with a start fee each run"],
            ["Suspicious-review score with reasons", "✅ free", "❌", "❌", "❌"],
            ["Reply rate, by country and by usage time", "✅ free", "❌", "partly", "❌"],
            ["Competitor price plan and badge changes", "✅ in the same email", "❌", "❌", "❌"],
            ["Reminder about unanswered 1-3 star reviews", "✅ yours and competitors'", "❌", "❌", "❌"],
            ["Merchant store names", "off by default", "shown", "shown", "always collected"],
        ]) + '<p>For your own app only, the Partner Dashboard emails are free and enough. AppNavigator is good for browsing rankings and review history by hand. If you want your competitors\' new reviews too, in Slack or a sheet every morning, with a check for review bursts, this costs cents.</p><p class="sources">AppNavigator: appnavigator.io home page, checked 27 November 2026 (no paid plan found). Apify prices from each actor\'s Store page, 27 November 2026.</p>',
        learn=[
            ("https://rabroubx.hashnode.dev/how-to-get-notified-of-new-app-reviews-for-free-shopify-app-store-and-google-play-2026", "Tutorial on our blog: new app review alerts for free"),
            ("../shopify-app-store-ranking/", "Track your app's App Store category rank, with an email when it moves"),
            ("../shopify-app-reviews-export/", "Guide: export Shopify App Store reviews and spot suspicious ones"),
            ("../reply-to-app-reviews/", "Tutorial: reply to app reviews and get reminded about unanswered bad ones"),
            ("../app-review-alerts/", "Mobile apps: App Store and Google Play review alerts"),
            ("../google-review-alerts/", "Local businesses: Google review alerts"),
            (APIFY + "shopify-app-store-reviews", "Full guide and all options on Apify (app details, pricing plans, filters)"),
        ],
        faq=[
            ("Which apps can I watch?", "Any public app on the Shopify App Store: yours or a competitor's. Paste the app's link or its handle, one per line."),
            ("How much does it cost?", "$0.10 per 1,000 new reviews plus $0.002 per app per run for the rating row, no start fee. Your app and 4 competitors checked daily is about $0.35 a month, inside Apify's free $5 monthly credit. Reviews you already got are never charged again."),
            ("Can I see a competitor's rating trend?", "Yes. With the alert on a daily schedule, each run saves every app's exact rating and review count. The email shows the change over the week and warns you when an app's rating falls. The history starts the day you set it up."),
            ("Will I know when a competitor changes its pricing?", "Yes. Each daily run saves every watched app's listing: plans and prices, the Built for Shopify badge, awards and categories. When one changes, the email says what changed, old and new, even on a day with no new reviews."),
            ("Can it remind me to reply to bad reviews?", "Yes. Switch on Remind me about unanswered 1-3 star reviews. Each report lists the low reviews from the last 30 days that still have no developer reply, and you get an email when one has waited 2 days, once per review."),
            ("Will I get the same review twice?", "No. The alert remembers the reviews it returned under your alert name and returns only new ones next time."),
            ("Can it tell if a competitor's reviews are fake?", "It flags patterns worth a look, with reasons: bursts of reviews on one day, 5-star reviews from stores that had the app for less than a day, repeated wording. These are signals, not proof: some apps honestly ask for a review right after install."),
            ("Is this about Shopify's app approval review?", "No. This watches the reviews merchants leave on your app's App Store listing, not Shopify's review of your app submission."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste app links, click Start and add a daily schedule."),
        ],
    ),
    dict(
        slug="shopify-app-store-ranking",
        actor="shopify-app-store-reviews",
        task_id="46WB3zXxSmiiklpae",
        task_name="shopify-app-category-rank",
        updated=("2026-12-05", "5 December 2026"),
        short="Shopify App Store ranking",
        title="Shopify App Store ranking: track your app's category rank, with alerts",
        meta="For Shopify app makers: your app's and your competitors' rank in each App Store category, every day, with an email when one moves or a new app enters the top 10. About $0.24 a month.",
        h1="Track your Shopify app's ranking in the App Store, and get told when it moves",
        lede="You make a Shopify app. Paste your app and the apps you compete with. Every morning the alert reads each of their <b>App Store categories in Shopify's own order</b> and tells you where everyone sits: <b>\"Loox #5 of 452 in Product reviews (was #7)\"</b>. You get an email only when something moves on the first page, an app drops out, or <b>a new app enters a category's top 10</b>. The rank history builds up day by day in your own account.",
        price_line="<b>About $0.24 a month</b> to watch your app and 3 competitors every day. The ranks are free: you pay $0.002 per watched app per run, nothing for the other apps in the category. Apify's free plan gives you $5 of credit every month.",
        sample_title="A real sample report",
        sample=lambda: (
            "<p>Real ranks read on 5 December 2026 for four product review apps, in every category each one is listed in. The category's full list was read page by page, 24 apps per page, in the order Shopify shows it.</p>"
            + table(["App", "Category ranks", "Rating"], [
                ["Judge.me Product Reviews", "#1 of 452 in Product reviews; #1 of 1,017 in SEO", "4.97 from 51,098 reviews"],
                ["Loox", "#5 of 452 in Product reviews; #7 of 333 in Social proof", "4.88 from 10,229 reviews"],
                ["Junip", "#12 of 452 in Product reviews; #13 of 333 in Social proof", "4.89 from 1,180 reviews"],
                ["Okendo", "#27 of 452 in Product reviews; #28 of 437 in Loyalty and rewards", "4.88 from 1,454 reviews"],
            ])
            + "<p>The first run saves this as the starting point. From the next day on, the email leads with what moved, for example: <i>\"Category rank: Loox #5 in Product reviews (was #7); new in the top 10: Judge.me Ali Reviews Importer (Product reviews)\"</i>, then the full list with yesterday's rank next to each one.</p>"
            + '<p class="sources">Source: the alert\'s own code (shopify-app-store-reviews 1.0.8) run on 5 Dec 2026 against apps.shopify.com. Ranks and ratings are real; the "was #7" line shows the email format, made by setting the previous day\'s rank by hand, not a real move.</p>'
        ),
        alert_title="What the daily alert tells you",
        alert=[
            "<b>Your rank and each competitor's</b> in every category the app is listed in, with the number of apps in the category (\"#12 of 452 in Product reviews\").",
            "<b>Moves since yesterday</b>: any move on a category's first page (top 24, where merchants look), a move of 3 places or more further down, and an app entering or leaving the ranks read (the top 120 by default).",
            "<b>New apps in a category's top 10</b>: a new competitor worth a look, the day it gets there.",
            "<b>A rank history</b> kept per app, per category, per day, with the change since the last run and over 7 days on each app row.",
            "In the same email if you want them: <b>new reviews</b> of each app (worst first), the <b>exact rating trend</b>, and <b>competitor plan, price and Built for Shopify badge changes</b>. See <a href=\"../shopify-app-review-alerts/\">Shopify App Store review alerts</a>.",
        ],
        steps=[
            "<b>Create a free Apify account (1 minute).</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Replace the four example apps with your app and your competitors', one link per line (for example <code>https://apps.shopify.com/loox</code>). Then type the email address you signed up with in <b>Email me the report at</b> (Apify only sends to your own account's address). Want their new reviews too? Switch on <b>Get reviews</b>.",
            "<b>Click Save &amp; Start.</b> About a minute later the first report is in your inbox: every app's rank in each of its categories, saved as the starting point.",
            "<b>Make it run every morning.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Daily</b> and a time, click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide with pictures: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>. Days when nothing moves send no email.",
            "<b>Optional: Slack.</b> On your task's <b>Integrations</b> tab add <b>Slack</b> and use this message: <code>{{resource.statusMessage}}</code>. It posts the report's first line (\"Category rank: Loox #5 in Product reviews (was #7)\"). Apify's guide: <a href=\"https://docs.apify.com/platform/integrations/slack\">Slack integration</a>.",
        ],
        costs=[
            ["Category ranks, rank history, other apps in the category", "Free"],
            ["Each watched app per run (its row with rating, plans and ranks)", "$2 per 1,000 ($0.002 each)"],
            ["New reviews, if you switch them on", "$0.10 per 1,000 ($0.0001 each)"],
            ["Example: your app + 3 competitors, daily", "<b>about $0.24 a month</b>"],
            ["Example: your app + 9 competitors, daily, with their new reviews", "about $0.65 a month"],
        ],
        offer_what="your app's Shopify App Store link and up to 3 competitors",
        compare=table(["", "Pandapi rank alerts", "Mantle App Store Index", "scrapewise App Store stats", "applora App Store scraper"], [
            ["Price for a daily watch", "<b>about $0.24 a month</b> (your app + 3)", "inside Mantle: free under $5K MRR, then from $49 a month", "every app in the category is charged: about $0.90 a run for Product reviews", "cents, one run per mode"],
            ["Category rank", "✅", "✅", "✅", "✅"],
            ["Email when a rank moves", "✅ in plain words", "dashboard", "❌ dataset only", "❌"],
            ["New app in a category's top 10", "✅", "partly", "❌", "❌"],
            ["Rank history", "✅ per day, in your account", "✅", "compare with last run", "❌"],
            ["New reviews, rating trend, price and badge changes in the same email", "✅", "❌", "no email", "separate runs"],
            ["Keyword search rank", "❌ (robots.txt)", "✅", "✅", "✅"],
        ]) + '<p>If you want keyword search positions and you already run your app business on Mantle, its App Store Index covers that. If you want one morning email that says where you and your competitors rank, who moved, and what changed in their reviews and prices, for cents, this is it. We don\'t read the App Store\'s search pages, because its robots.txt asks robots not to.</p><p class="sources">Mantle: heymantle.com/pricing, checked 5 December 2026. Apify actors: each actor\'s Store page and input, 5 December 2026.</p>',
        learn=[
            ("../shopify-app-review-alerts/", "Shopify App Store review alerts for your app and your competitors'"),
            ("../shopify-app-install-alerts/", "Know when a Shopify store installs or removes your app (or a competitor's)"),
            ("../shopify-app-reviews-export/", "Guide: export Shopify App Store reviews and spot suspicious ones"),
            (APIFY + "shopify-app-store-reviews", "Full guide and all options on Apify"),
        ],
        faq=[
            ("Where does the rank come from?", "From the category's full app list on apps.shopify.com, in the order Shopify shows it to a visitor who isn't signed in, 24 apps per page. Sponsored slots are not counted. Every category your app is listed in is checked."),
            ("Can it track my keyword ranking in App Store search?", "No. The App Store's robots.txt asks robots not to use its search pages, so we only read category pages, which it allows. Mantle and a few Apify actors do track keyword positions."),
            ("How deep does it look?", "The top 120 apps of each category by default (5 pages). You can go up to 20 pages (480 apps). An app further down shows as \"not in the top 120\". The read stops as soon as every app you listed is found."),
            ("When do I get an email?", "When an app you watch moves on the first page of a category, moves 3 or more places further down, enters or leaves the ranks read, or when a new app enters a category's top 10. Days when nothing moves send no email."),
            ("How much does it cost?", "Ranks are free. Each watched app costs $0.002 per run, so your app and 3 competitors checked daily is about $0.24 a month, inside Apify's free $5 monthly credit."),
            ("Do I need to know how to code?", "No. You open the ready-made task, paste app links, type your email, click Start and add a daily schedule."),
        ],
    ),
    dict(
        slug="shopify-monitor-discord",
        actor="shopify-products-price-monitor",
        task_id="DeHHYK3MxFPIgMcz5",
        task_name="shopify-monitor-discord",
        updated=("2026-12-06", "6 December 2026"),
        short="Shopify monitor for Discord",
        title="Shopify monitor for Discord: restock, new product and price drop alerts",
        meta="Post a card to your Discord channel when a Shopify store adds a product, restocks one or drops a price: picture, price, size and link. No bot to host. Cents a month.",
        h1="Shopify monitor for Discord: new products, restocks and price drops in your channel",
        lede="Paste the Shopify stores you watch and a Discord channel webhook link. On the schedule you choose, <b>every hour</b> or every day, the monitor checks each store and posts <b>one card per new product, restock and price drop</b>: the product picture, the price (and the old price for a drop), the size or colour, and a link straight to the product. <b>No bot to host, no server, no proxies.</b> Quiet runs post nothing.",
        price_line="<b>Cents a month.</b> You pay $0.50 per 1,000 products once, on the first run, then <b>$0.001 per change</b>. Unchanged products and the Discord posts are free, so checking 3 stores every hour with about 20 changes a day costs <b>about $0.60 a month</b>. Apify's free plan gives you $5 of credit every month.",
        sample_title="A real sample post",
        sample=lambda: (
            "<p>What the channel got from a run on 6 December 2026 on <b>deathwishcoffee.com</b>: real products, prices, options and pictures.</p>"
            + table(["Card", "Price", "Option"], [
                ["<b>New:</b> Backcountry Camo Long Sleeve", "$35.00", ""],
                ["<b>New:</b> Death Wish Coffee Digital Gift Card", "$25.00", ""],
                ["<b>Back in stock:</b> Alpine Start Hoodie", "$45.00", "S"],
                ["<b>Price drop:</b> Red Eye Hoodie", "$45.00 (was $56.25, -20%)", "S"],
            ])
            + "<p>The first message of the run is the headline: <i>\"Death Wish Coffee: 1 price dropped, 1 item back in stock, 2 new products\"</i>. Each card links to the product page and shows its picture.</p>"
            + '<p class="sources">Source: the monitor\'s own code (shopify-products-price-monitor 1.0.15) run on 6 Dec 2026 against deathwishcoffee.com. Products, prices and pictures are real; to have something to post, the previous catalog was edited by hand (2 products removed, one price raised, one size marked sold out), so these are not real changes that day.</p>'
        ),
        alert_title="What lands in your Discord channel",
        alert=[
            "<b>New products</b> the moment a run finds them: picture, price, link.",
            "<b>Restocks</b>: a product or a size (S, M, 10.5...) that was sold out and is back, with its price.",
            "<b>Price drops</b> with the old price and the % off, and <b>\"lowest price seen\"</b> when it's the lowest since you started watching.",
            "A <b>headline</b> before the cards (\"Kith: 3 new products, 1 item back in stock\"). Up to 50 cards per run; more are counted with a link to the full list.",
            "Want more? Choose <b>Every change</b> to also post price rises, sell-outs and removed products, or <b>Only the headline</b> for a quiet channel. The same report can go to your email too.",
            "Mentions are switched off: a product called \"@everyone\" pings nobody.",
        ],
        steps=[
            "<b>Make a Discord webhook (1 minute).</b> In Discord open <b>Server settings</b> &gt; <b>Integrations</b> &gt; <b>Webhooks</b> &gt; <b>New Webhook</b>. Pick the channel, then click <b>Copy Webhook URL</b>. You need the Manage Webhooks permission on the server. Discord's guide: <a href=\"https://support.discord.com/hc/en-us/articles/228383668-Intro-to-Webhooks\">Intro to Webhooks</a>.",
            "<b>Create a free Apify account.</b> Click <b>Set it up in 3 minutes</b>. Apify opens with our ready-made task attached. Click <b>Continue with Google</b> (or type your email). It's free: $5 of credit every month, no card.",
            "<b>Fill in two things.</b> Replace the example store with the stores you watch, one per line (a link like <code>https://kith.com</code>, or one collection: <code>https://kith.com/collections/footwear</code>). Paste the webhook link in <b>Post to Discord</b>. Click <b>Save &amp; Start</b>: the first run saves every product as the starting point and posts one line.",
            "<b>Make it run on its own.</b> In Apify's left menu click <b>Schedules</b>, then <b>Create new</b>. Choose <b>Hourly</b> (or daily), click <b>Add</b> &gt; <b>Task</b> and pick your task, then <b>Save</b> and <b>Enable</b> (new schedules start switched off). Apify's guide: <a href=\"https://docs.apify.com/platform/schedules\">Schedules</a>.",
        ],
        costs=[
            ["Each product on the first run (the starting point)", "$0.50 per 1,000 ($0.0005 each)"],
            ["Each change: new product, restock, price change, sell-out", "$1 per 1,000 ($0.001 each)"],
            ["Unchanged products, quiet runs, Discord posts", "Free"],
            ["Example: 3 stores of 250 products, every hour, about 20 changes a day", "<b>$0.38 once, then about $0.60 a month</b>"],
        ],
        offer_what="up to 3 Shopify stores you want in your Discord channel",
        compare=table(["", "Pandapi Discord monitor", "Free GitHub monitors", "fetchwise store monitor", "that_red_bird restock monitor"], [
            ["Price", "<b>$0.001 per change</b>; unchanged products free", "free code, plus a server running all day (and often proxies)", "$0.004 per store per check + $0.001 per change: about $2.90 a month for 1 store hourly", "$0.002 per product checked + $0.01 per alert: about $144 a month for 100 products hourly"],
            ["Something to install or host", "❌ nothing", "✅ Node or Python, a config file, a machine that stays on", "❌", "❌"],
            ["Cards with picture, price and link", "✅", "✅", "✅", "alerts"],
            ["Old price, % off, lowest price seen", "✅", "❌", "❌", "❌"],
            ["Sizes and colours (per option restocks)", "✅", "some", "?", "✅"],
            ["Same report by email, prices per country, best sellers", "✅", "❌", "❌", "❌"],
            ["Speed", "every hour (Apify can go down to every minute)", "seconds", "your schedule", "your schedule"],
        ]) + '<p>If you need release-second alerts for checkout bots, a self-hosted monitor with proxies or a paid cook group is faster. If you want a channel that shows what your favourite stores add, restock and discount, with nothing to run yourself, this costs cents.</p><p class="sources">GitHub: Dam998/shopify-monitor (205 stars, last updated June 2023), yasserqureshi1/Sneaker-Monitors (480 stars). Apify prices from each actor\'s Store page, 6 December 2026.</p>',
        learn=[
            ("../competitor-price-monitoring/", "Competitor price alerts by email or Slack (the same monitor)"),
            ("../shopify-store-best-sellers/", "See a Shopify store's best sellers, and get told when a new one climbs"),
            ("../shopify-store-analyzer/", "Free Shopify Store Analyzer: look inside any store in your browser"),
            (APIFY + "shopify-products-price-monitor", "Full guide and all options on Apify (markets, collections, WooCommerce)"),
        ],
        faq=[
            ("Which stores can it watch?", "Any Shopify store that shows its public product list, which is almost all of them, and WooCommerce stores too. Paste the home page or a single collection. A few big shops behind bot protection can't be read; the run says so."),
            ("How fast are the alerts?", "As fast as your schedule. Hourly is a good choice for most people; Apify schedules can run every few minutes, but each run with changes costs a little, so very fast schedules on very busy stores cost more."),
            ("Will it post the same product twice?", "No. Each run compares the store with the last run under your monitor name and posts only what changed."),
            ("How much does it cost?", "$0.50 per 1,000 products on the first run, then $0.001 per change. Unchanged products and Discord posts are free. 3 stores checked every hour is usually under $1 a month, inside Apify's free $5 monthly credit."),
            ("Can I post to more than one channel?", "Make one task per channel: copy the task, paste the other channel's webhook link and the stores for that channel."),
            ("Do I need to code or run a bot?", "No. You paste store links and a webhook link, click Start and add a schedule. It runs on Apify, not on your computer."),
        ],
    ),
]

BY_SLUG = {p["slug"]: p for p in PAGES}


def setup_url(p):
    return f"https://console.apify.com/create-task-from-example/{p['task_id']}"


def task_url(p):
    return utm(f"{APIFY}{p['actor']}/examples/{p['task_name']}", p["actor"], p["slug"])


def offer_links(p):
    title = quote(f"Free sample report: {p['short']}")
    body = quote(f"What should we check? ({p['offer_what']}):\n\n\nWhere should we send the report? (an email address or your X handle):\n")
    gh = f"{EXAMPLES_REPO}/issues/new?title={title}&amp;body={body}&amp;labels=sample-report"
    return gh, X_PROFILE


def presets_html(p):
    """Optional ready-made variants of the outcome (more published Apify tasks), one click each."""
    if not p.get("presets"):
        return ""
    actor, slug = p["actor"], p["slug"]
    items = "".join(
        f'<li><a href="https://console.apify.com/create-task-from-example/{tid}" rel="nofollow"><b>{E(label)}</b></a>: {E(what)} '
        f'(<a href="{utm(APIFY + actor + "/examples/" + name, actor, slug)}">see the task</a>)</li>'
        for label, tid, name, what in p["presets"])
    title = p.get("presets_title", "Ready-made alerts for your trade")
    intro = p.get("presets_intro", "Same alert, with the keywords for your trade already filled in. Open one, add your email, and change any keyword you like.")
    return f'<h2>{E(title)}</h2><p>{E(intro)}</p><ul>{items}</ul>'


def page_html(p, head, foot, site_url):
    slug, actor = p["slug"], p["actor"]
    path = slug + "/"
    url = f"{site_url}/{path}" if site_url else ""
    ld = [
        {"@context": "https://schema.org", "@type": "Service", "name": p["h1"], "description": p["meta"],
         "provider": {"@type": "Organization", "name": "Pandapi"}, "areaServed": "Worldwide",
         **({"url": url, "image": f"{site_url}/assets/icons/api/{actor}.png"} if site_url else {})},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]},
    ]
    if site_url:
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Pandapi Tools", "item": f"{site_url}/"},
            {"@type": "ListItem", "position": 2, "name": "Alerts", "item": f"{site_url}/guides/#alerts"},
            {"@type": "ListItem", "position": 3, "name": p["h1"], "item": url}]})
    extra = '<link rel="stylesheet" href="../assets/guides.css">\n' + "\n".join(
        f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    gh, xp = offer_links(p)
    setup = (f'<div class="card cta setup"><img src="../assets/icons/api/{actor}.png" alt="" width="56" height="56">'
             f'<p>{p["price_line"]}</p>'
             f'<a class="btn" href="{setup_url(p)}" rel="nofollow">Set it up in 3 minutes</a>'
             + (f' <a class="btn secondary" href="https://console.apify.com/create-task-from-example/{p["alt_setup"][1]}" rel="nofollow">{E(p["alt_setup"][0])}</a>' if p.get("alt_setup") else '')
             + f'<span class="setup-note">Opens a ready-made Apify task with the example filled in. Free account, no card. '
             + f'<a href="{task_url(p)}">See the task first</a>.</span></div>')
    others = [q for q in PAGES if q["slug"] != slug]
    out = [head(p["title"], p["meta"], path, f"api/{actor}.png", extra)]
    out.append(f"""<main><div class="wrap article outcome">
<nav class="crumbs" aria-label="Breadcrumb"><a href="../">Pandapi Tools</a> › <a href="../guides/#alerts">Alerts</a> › <span>{E(p['short'])}</span></nav>
<div class="hero"><img src="../assets/icons/api/{actor}.png" alt="" width="64" height="64"><h1>{E(p['h1'])}</h1></div>
<p class="lede">{p['lede']}</p>
{setup}
<section class="content prose">
<h2>{p['sample_title']}</h2>
{p['sample']()}
{__import__('sample_pages').links_for(slug)}
<h2>{p['alert_title']}</h2>
<ul>{''.join(f'<li>{x}</li>' for x in p['alert'])}</ul>
<h2>Set it up in 3 minutes, no code</h2>
<ol class="steps">{''.join(f'<li>{s}</li>' for s in p['steps'])}</ol>
<p><a class="btn" href="{setup_url(p)}" rel="nofollow">Set it up in 3 minutes</a></p>{presets_html(p)}
<h2>What it costs</h2>
{table(["What", "Price"], p['costs'])}
<p>No subscription and no start fee. Apify's free plan gives you $5 of credit every month, and you can set a maximum cost per run so a run never spends more than you allow.</p>
<div class="card offer">
<h2>Get a free sample report first</h2>
<p>Not sure it's worth it? Send us {E(p['offer_what'])} and we'll run it once and send you the report, free. We do up to 5 free reports a week.</p>
<p><a class="btn" href="{gh}" rel="nofollow">Ask on GitHub</a> <a class="btn secondary" href="{xp}" rel="nofollow">Message us on X</a></p>
</div>
<h2>How it compares</h2>
{p['compare']}
<h2>Questions</h2>
{''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in p['faq'])}
<h2>Learn more</h2>
<ul>{''.join(f'<li><a href="{utm(u, actor, slug) if u.startswith("http") else u}">{E(label)}</a></li>' for u, label in p['learn'])}</ul>
</section>
<section class="content"><h2>Other alerts you can set up</h2><div class="grid">{''.join(tile(q) for q in others)}</div></section>
<aside class="card devbox" aria-label="For developers">
<h2>For developers</h2>
<p>The same engine is an Apify Actor with an HTTP API, webhooks and Python/JavaScript clients: <a href="{utm(APIFY + actor + '/api', actor, slug)}">API docs</a>. It's also in the <a href="{utm(APIFY + 'pandapi-mcp-server', actor, slug)}">Pandapi MCP server</a> for Claude and Cursor, and in the <a href="https://www.npmjs.com/package/n8n-nodes-pandapi">n8n node</a>.</p>
</aside>
<p class="byline">Updated {p.get("updated", (UPDATED, UPDATED_TEXT))[1]} · by the Pandapi team</p>
</div></main>
""")
    out.append(foot("../"))
    return "".join(out)


def tile(p, depth="../"):
    return (f'<a class="card tile" href="{depth}{p["slug"]}/"><img src="{depth}assets/icons/api/{p["actor"]}.png" alt="" width="56" height="56" loading="lazy">'
            f'<div><h3>{E(p["h1"].split(":")[0])}</h3><p>{E(p["meta"].split(". ")[0])}.</p></div></a>')
