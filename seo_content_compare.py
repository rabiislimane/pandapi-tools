"""Comparison and "alternative" pages (kind "compare"). Competitor facts come from their own
pricing pages or docs and the Apify Store API, checked 2026-11-21; the sources are listed on each
page. Be fair: every page says where the competitor is the better choice. See SEO-PAGES.md."""
from seo_pages import a, code, curl, table, steps

PAGES = []


def page(**kw):
    kw.setdefault("kind", "compare")
    PAGES.append(kw)


def sources(*links, checked="21 November 2026"):
    return f'<p class="sources">Sources, checked {checked}: ' + ", ".join(
        f'<a href="{u}" rel="nofollow noopener">{t}</a>' for t, u in links) + ". Prices change; check their pages before you buy.</p>"


# Firecrawl -----------------------------------------------------------------------------------------
S = "firecrawl-alternative"
page(
    slug=S, tool="web-page-to-markdown",
    title="Firecrawl Alternatives: Free and Pay-per-Page Options (2026)",
    h1="Firecrawl alternatives: free, open-source and pay-per-page options",
    description="Firecrawl vs Jina Reader, Crawl4AI, Apify Website Content Crawler and Pandapi Website to Markdown: prices, free tiers, crawling, chunking and when each one is the better pick.",
    lede="Firecrawl is the best-known way to turn websites into LLM-ready Markdown. It's also a monthly credit plan, and many people only need a few thousand pages, or a whole docs site once a week. Here are the alternatives, with prices and the cases where Firecrawl is still the right choice.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>Free and self-hosted:</b> Crawl4AI (open source, Python) or Firecrawl's own open-source version.</li>
<li><b>Free for single pages:</b> Jina Reader (put <code>r.jina.ai/</code> in front of a URL).</li>
<li><b>Pay per page, no subscription:</b> {a('web-page-to-markdown', S, 'Pandapi Website to Markdown')} at $1 per 1,000 pages, failed pages free.</li>
<li><b>Stay with Firecrawl</b> if you need web search, LLM extraction to JSON or browser actions in the same API.</li>
</ul>

<h2>Comparison</h2>
{table(["", "Firecrawl", "Jina Reader", "Crawl4AI", "Apify Website Content Crawler", "Pandapi Website to Markdown"], [
    ["Pricing", "Credits: free 1,000 pages/month, Hobby $19/month for 5,000, Standard $99/month for 100,000", "Free without a key (20 requests/min); a key raises limits; paid by output tokens", "Free, you host it", "Free actor; you pay Apify compute", "$1 per 1,000 pages, no subscription; failed pages free"],
    ["Whole-site crawl", "Yes", "No (one URL per call)", "Yes", "Yes", "Yes: URL list, sitemap or crawl with a path scope"],
    ["JavaScript pages", "Yes", "Yes", "Yes", "Yes", "Yes, browser only when a page needs it"],
    ["RAG chunks", "Not built in", "Not built in", "Yes, configurable", "Not built in", "Yes: heading path, token count and #anchor link per chunk"],
    ["Search and LLM extraction", "Yes", "Search via s.jina.ai", "LLM extraction", "No", "No"],
    ["Docs tabs (MkDocs, Docusaurus)", "Not stated", "Not stated", "Not stated", "Not stated", "Selected tab or all tabs"],
])}
<p>Cost for the same job, 5,000 pages a month: Firecrawl Hobby $19; Pandapi $5 (covered by Apify's free $5 monthly credit). At 100,000 pages Firecrawl Standard ($99) and Pandapi ($100) cost about the same, so pick on features.</p>

<h2>Where Firecrawl is better</h2>
<ul><li>One API for search, scrape, crawl and structured extraction.</li><li>A large ecosystem: SDKs, LangChain and LlamaIndex loaders, an MCP server.</li><li>Browser actions (click, scroll, type) before scraping.</li></ul>

<h2>Where Pandapi is better</h2>
<ul><li>No monthly plan: a 300-page site once a month costs $0.30.</li><li>RAG-ready chunks with heading paths and anchors, and token counts on every page.</li><li>Failed pages cost nothing.</li><li>Runs inside Apify: schedules, webhooks, n8n and Make, and an MCP server for agents.</li></ul>

<h2>Try it on your own site</h2>
{curl("web-page-to-markdown", {"sitemapUrls": [{"url": "https://your-docs.example.com/sitemap.xml"}], "maxPages": 300, "chunkSize": 800})}
{sources(("Firecrawl pricing", "https://www.firecrawl.dev/pricing"), ("Jina Reader", "https://jina.ai/reader"), ("Crawl4AI", "https://github.com/unclecode/crawl4ai"), ("Apify Website Content Crawler", "https://apify.com/apify/website-content-crawler"))}
""",
    faq=[
        ("Is there a free Firecrawl alternative?", "Yes. Crawl4AI is open source and free to self-host, Jina Reader converts single URLs free at low rate limits, and Apify's free plan gives $5 of credit a month, which covers about 5,000 pages with Pandapi Website to Markdown."),
        ("Is Firecrawl free?", "Firecrawl's free plan includes 1,000 page credits a month with 2 concurrent requests. Paid plans start at $19 a month for 5,000 credits, per its pricing page."),
        ("Which is cheapest for a one-off crawl?", "A pay-per-page API. A 2,000-page docs site costs $2 with Pandapi, with no plan to cancel afterwards."),
        ("Can I self-host Firecrawl?", "Yes, Firecrawl publishes an open-source version. Self-hosting means running and scaling the browsers yourself."),
    ],
    related=["jina-reader-alternative", "website-to-markdown-api", "firecrawl-mcp-alternative"],
    free_tools=["html-to-markdown"],
)

# Jina Reader ---------------------------------------------------------------------------------------
S = "jina-reader-alternative"
page(
    slug=S, tool="web-page-to-markdown",
    title="Jina Reader Alternatives for Whole Sites and RAG Chunks",
    h1="Jina Reader alternatives: when one URL at a time isn't enough",
    description="Jina Reader (r.jina.ai) turns one URL into Markdown for free at low rate limits. Here's when you need an alternative: whole-site crawls, sitemaps, RAG chunks, schedules. Options and prices compared.",
    lede="Putting <code>https://r.jina.ai/</code> in front of a URL is the fastest way to get Markdown for an LLM, and it's free to try. It's one URL per request, though. Once you need a whole docs site, a sitemap, chunks or a nightly sync, you're writing a crawler around it.",
    body=f"""
<h2>What Jina Reader does well</h2>
<ul><li>No setup: <code>curl https://r.jina.ai/https://example.com</code> returns Markdown.</li><li>Free without a key at 20 requests a minute; a free or paid key raises it to 500 requests a minute. Paid use is billed by output tokens.</li><li>Handles JavaScript pages and PDFs by URL.</li></ul>

<h2>Where you need something else</h2>
{table(["Need", "Jina Reader", "Pandapi Website to Markdown"], [
    ["Convert one URL now", "Best fit", "Works, but a run takes a few seconds to start"],
    ["Every page of a docs site", "You write the crawler and the queue", "Crawl from a start URL or read the sitemap"],
    ["Stay inside /docs/", "Your code", "crawlScope path"],
    ["RAG chunks", "Your code", "chunkSize + overlap, heading path, #anchor link"],
    ["Retries and failures", "Your code", "Retries built in; failed pages free"],
    ["Price model", "Tokens of output", "$1 per 1,000 pages, whatever their length"],
    ["Schedules and webhooks", "Your server", "Apify schedules, webhooks, n8n and Make"],
])}
<p>Per-page pricing favours long pages (docs, articles); token pricing favours short ones. For a typical 2,000-token docs page, 1,000 pages is 2 million tokens.</p>

<h2>Switching takes one call</h2>
{curl("web-page-to-markdown", {"urls": [{"url": "https://docs.example.com/"}], "crawl": True, "crawlScope": "path", "maxPages": 500, "chunkSize": 800})}
<p>Other options: Firecrawl (credit plans, search and extraction), Crawl4AI (free, self-hosted). See <a href="../firecrawl-alternative/">Firecrawl alternatives</a>.</p>
{sources(("Jina Reader", "https://jina.ai/reader"), ("Jina API rate limits", "https://jina.ai/api-dashboard/rate-limit/"))}
""",
    faq=[
        ("Is Jina Reader free?", "You can call r.jina.ai without a key at 20 requests a minute. With a key the limit rises to 500 a minute, and usage is billed by output tokens after any free allowance."),
        ("Can Jina Reader crawl a whole website?", "Not by itself: it converts one URL per request. You need your own crawler, or an API that crawls, such as Pandapi Website to Markdown or Firecrawl."),
        ("What's a good alternative for RAG?", "One that returns chunks with their heading path and a source link, so answers can cite the section. Pandapi Website to Markdown does that at $1 per 1,000 pages."),
    ],
    related=["firecrawl-alternative", "website-to-markdown-api", "mcp-server-for-web-and-pdf"],
    free_tools=["html-to-markdown"],
)

# Camelot vs Tabula ---------------------------------------------------------------------------------
S = "camelot-vs-tabula"
page(
    slug=S, tool="pdf-to-text-markdown",
    title="Camelot vs Tabula: Which Extracts PDF Tables Better?",
    h1="Camelot vs Tabula for PDF tables (and a no-code option)",
    description="Camelot vs tabula-py for extracting tables from PDFs in Python: lattice vs stream, setup, accuracy on borderless tables, multi-page tables, and when a hosted API is less work.",
    lede="Both are free, open source and good. They differ in setup, in how they find columns, and in how much tuning they need per layout. Here's how to choose, with code for each.",
    body=f"""
<h2>At a glance</h2>
{table(["", "Camelot", "tabula-py", "Pandapi PDF API"], [
    ["Language", "Python", "Python wrapper around Tabula (Java)", "HTTP API, any language or no code"],
    ["Setup", "pip install camelot-py (plus Ghostscript or pdfium backend)", "pip install tabula-py, needs Java", "None"],
    ["Ruled tables", "lattice mode, very good", "lattice mode, good", "Yes"],
    ["Borderless tables", "stream mode, often needs column hints", "stream mode, good on simple layouts", "Yes, columns from text alignment"],
    ["Table across pages", "Separate tables; join yourself", "Separate tables; join yourself", "Joined automatically"],
    ["Wrapped cell text", "Extra rows", "Extra rows", "Merged into the cell"],
    ["Scanned PDFs", "No", "No", "OCR text (tables on scans not detected yet)"],
    ["Accuracy report", "Yes (parsing report, whitespace)", "No", "Method per table (ruled/borderless)"],
    ["Cost", "Free", "Free", "$3 per 1,000 PDFs"],
])}

<h2>Camelot</h2>
{code('''import camelot
tables = camelot.read_pdf("report.pdf", pages="1-end", flavor="lattice")  # or "stream"
print(tables[0].parsing_report)
tables.export("report.xlsx", f="excel")''', 'python')}
<p>Pick Camelot when you can look at the output and tune it: <code>table_areas</code>, <code>columns</code> and <code>row_tol</code> fix most stream-mode problems.</p>

<h2>tabula-py</h2>
{code('''import tabula
dfs = tabula.read_pdf("report.pdf", pages="all", lattice=True)  # or stream=True
tabula.convert_into("report.pdf", "report.csv", output_format="csv", pages="all")''', 'python')}
<p>Pick tabula-py when Java is already there and the tables are simple. The Tabula desktop app is handy for drawing table areas by hand.</p>

<h2>When neither is worth the time</h2>
<p>When the PDFs come from many different sources (bank statements from ten banks, supplier invoices), each new layout means new tuning. A hosted API that handles borderless tables, page joins and numbers is less work:</p>
{curl("pdf-to-text-markdown", {"urls": [{"url": "https://example.com/statement.pdf"}], "spreadsheetOutput": "xlsx", "mergeMultiPageTables": True})}
<p>More in <a href="../extract-tables-from-pdf-to-excel/">extract tables from PDF to Excel</a>.</p>
{sources(("Camelot docs", "https://camelot-py.readthedocs.io/"), ("tabula-py docs", "https://tabula-py.readthedocs.io/"))}
""",
    faq=[
        ("Is Camelot better than Tabula?", "On ruled tables they're close. Camelot gives you more control and a parsing report, which helps on borderless tables; tabula-py is simpler if Java is installed. Neither joins tables across pages."),
        ("Does Camelot need Java?", "No. Camelot is pure Python with a Ghostscript or pdfium backend. tabula-py needs Java because it wraps Tabula."),
        ("Can either read scanned PDFs?", "No. Both need a text layer. Run OCR first (for example OCRmyPDF), or use an API with OCR."),
        ("Is there a no-code option?", "Yes. The Pandapi PDF API takes PDF links and returns Excel or CSV, $3 per 1,000 PDFs, with Apify's free credit covering about 1,600 PDFs a month."),
    ],
    related=["extract-tables-from-pdf-to-excel", "bank-statement-pdf-to-excel", "best-free-pdf-to-excel-converters"],
    free_tools=["pdf-to-markdown", "html-table-to-excel"],
)

# Best free PDF to Excel -----------------------------------------------------------------------------
S = "best-free-pdf-to-excel-converters"
page(
    slug=S, tool="pdf-to-text-markdown",
    title="Best Free PDF to Excel Converters for Tables (2026)",
    h1="The best free ways to convert PDF tables to Excel",
    description="Free ways to convert PDF tables to Excel compared: Excel's own PDF import, Smallpdf, iLovePDF, Adobe Acrobat online, Tabula, Camelot and a pay-per-PDF API. What each handles, privacy, and limits.",
    lede="\"PDF to Excel\" tools all claim the same thing. The differences show up on real files: borderless bank statements, tables over several pages, numbers that land as text. Here's what each free option is good at.",
    body=f"""
<h2>Compared</h2>
{table(["Option", "Best for", "Privacy", "Watch out for"], [
    ["Excel (Get Data › From PDF)", "Clean ruled tables, if you have Microsoft 365", "Stays on your computer", "Borderless and multi-page tables; Windows Microsoft 365 only"],
    ["Smallpdf, iLovePDF, Adobe online", "One file, now, no install", "Files are uploaded", "Daily limits on free tiers; scanned PDFs usually need a paid plan"],
    ["Tabula (desktop)", "Drawing table areas by hand", "Local", "Needs Java; one layout at a time"],
    ["Camelot / tabula-py", "Developers with repeatable layouts", "Local", "Tuning per layout; no OCR"],
    ["Pandapi PDF API", "Many PDFs, mixed layouts, automation", "Your own Apify account", "Not free beyond Apify's $5 monthly credit (about 1,600 PDFs)"],
])}

<h2>How to pick</h2>
<ul>
<li><b>One file, ruled table:</b> Excel's PDF import or an online converter.</li>
<li><b>Sensitive file:</b> something local: Excel, Tabula or Camelot. Our free <a href="../pdf-to-markdown/">PDF to Markdown</a> tool also runs fully in your browser if you need the text.</li>
<li><b>Bank statements or reports every month:</b> an API, so the same job runs on a schedule. See <a href="../bank-statement-pdf-to-excel/">bank statement PDF to Excel</a>.</li>
<li><b>Developer, one known layout:</b> Camelot. See <a href="../camelot-vs-tabula/">Camelot vs Tabula</a>.</li>
</ul>

<h2>Test any of them with this checklist</h2>
<ol><li>Are numbers real numbers (can you SUM the column)?</li><li>Is a table that spans two pages one table?</li><li>Do wrapped descriptions stay in one cell?</li><li>Are negative amounts like (12.00) kept?</li><li>Did a borderless table keep its columns?</li></ol>
<p>The {a('pdf-to-text-markdown', S, 'Pandapi PDF API')} was built around that list.</p>
""",
    faq=[
        ("What is the best free PDF to Excel converter?", "For one ruled table, Excel's own PDF import (Microsoft 365) or an online converter. For private files, a local tool like Tabula. For many PDFs or borderless statements, an API; Pandapi's costs $3 per 1,000 PDFs and Apify's free credit covers about 1,600 a month."),
        ("Can I convert PDF to Excel without uploading?", "Yes: Excel's PDF import, Tabula and Camelot run on your computer."),
        ("Why do my numbers come out as text?", "Thousands separators, currency signs and brackets for negatives make Excel treat cells as text. A converter that parses numbers fixes this; otherwise use Data › Text to Columns."),
    ],
    related=["extract-tables-from-pdf-to-excel", "camelot-vs-tabula", "convertio-alternative"],
    free_tools=["pdf-to-markdown", "html-table-to-excel"],
)

# Bank statements ----------------------------------------------------------------------------------------
S = "bank-statement-pdf-to-excel"
page(
    slug=S, tool="pdf-to-text-markdown",
    title="Convert Bank Statement PDFs to Excel (Bulk, Real Numbers)",
    h1="Convert bank statement PDFs to Excel, in bulk",
    description="Bank statements are borderless tables over many pages, which breaks most PDF converters. How to convert them to Excel or CSV with real numbers, one or hundreds at a time.",
    lede="Accountants and bookkeepers get statements as PDFs and need them in Excel, Xero, QuickBooks or Tally. Statements are the hardest PDF tables: no lines between columns, descriptions that wrap, and transactions that run over many pages.",
    body=f"""
<h2>Why statements break converters</h2>
<ul><li>No ruling lines, so tools that look for cell borders find nothing.</li><li>The transaction table continues on every page, with the header repeated.</li><li>Long descriptions wrap onto a second line and become a fake row.</li><li>Amounts like <code>1,204.50</code> or <code>(85.00)</code> land as text.</li></ul>

<h2>Free route for one statement</h2>
<p>Try Excel's Data › Get Data › From PDF first. If columns run together, Tabula's desktop app lets you draw the table area and pick "stream" mode. Check that the closing balance matches before you trust it.</p>

<h2>Many statements: the API route</h2>
{steps([
    f"Open the {a('pdf-to-text-markdown', S, 'PDF to Excel API on Apify')}.",
    "Add the statement PDFs (links, or upload in the console). Add the password if the bank protects them.",
    "Keep <b>mergeMultiPageTables</b> and <b>numbersAsNumbers</b> on and pick xlsx. Each statement gets its own workbook, and <code>tables.xlsx</code> collects every statement's tables in one file.",
    "Run, download the workbook, and check the balance column sums.",
])}
{curl("pdf-to-text-markdown", {"urls": [{"url": "https://example.com/statements/2026-09.pdf"}, {"url": "https://example.com/statements/2026-10.pdf"}], "spreadsheetOutput": "xlsx", "mergeMultiPageTables": True, "numbersAsNumbers": True})}
<p>Price: $3 per 1,000 PDFs whatever the page count; a year of monthly statements for 25 clients (300 PDFs) costs $0.90. Scanned statements get OCR text at $5 per 1,000 pages, but table cells aren't detected on scans yet, so ask the bank for the digital PDF when you can.</p>
<p>Dedicated statement converters (subscription tools priced per page) add bank-specific templates and direct exports to accounting software; worth it if that is your whole job.</p>
""",
    faq=[
        ("How do I convert a bank statement PDF to Excel for free?", "Try Excel's PDF import or Tabula's stream mode for one statement. For many, Apify's free $5 monthly credit covers about 1,600 PDFs through the Pandapi PDF API."),
        ("Will the numbers be real numbers?", "Yes, with numbersAsNumbers on: separators and currency signs are removed and bracketed amounts become negatives."),
        ("Does it work with scanned statements?", "It returns OCR text for scanned pages, but doesn't rebuild table cells from scans yet. Digital PDFs from online banking work best."),
    ],
    related=["extract-tables-from-pdf-to-excel", "best-free-pdf-to-excel-converters", "camelot-vs-tabula"],
    free_tools=["pdf-to-markdown"],
)

# Convertio -------------------------------------------------------------------------------------------------
S = "convertio-alternative"
page(
    slug=S, tool="pdf-to-text-markdown",
    title="Convertio Alternative for PDFs, JSON and CSV: No Upload",
    h1="A Convertio alternative for data files that never uploads them",
    description="Convertio converts 300+ formats by uploading your files. For PDF to Markdown, Markdown to PDF, JSON or CSV to Excel and HTML tables, Pandapi's free tools convert in your browser with no upload and no limits.",
    lede="Convertio is a great all-rounder: video, audio, images, documents, 300+ formats. For data files it has two downsides: your file goes to a server, and the free tier has daily limits. For the formats below, there's a free way that never uploads anything.",
    body=f"""
<h2>Which tool for which job</h2>
{table(["Job", "Convertio", "Pandapi free tool (in your browser)"], [
    ["PDF to Markdown or text", "Upload, convert, download", '<a href="../pdf-to-markdown/">PDF to Markdown</a>: batch, headers and page numbers removed'],
    ["Markdown to PDF", "Upload", '<a href="../markdown-to-pdf/">Markdown to PDF</a>: real text, table of contents'],
    ["JSON to Excel", "Upload", '<a href="../json-to-excel/">JSON to Excel</a>: nested JSON flattened, real .xlsx'],
    ["CSV or Excel to JSON", "Upload", '<a href="../csv-to-json/">CSV and Excel to JSON</a>'],
    ["HTML table to Excel", "Not its focus", '<a href="../html-table-to-excel/">HTML table to Excel</a>: paste from any page'],
    ["Video, audio, images, ebooks", "Yes, 300+ formats", "No: use Convertio"],
])}

<h2>Limits compared</h2>
<ul>
<li><b>Convertio free:</b> its terms list files up to 100 MB and a daily allowance of conversion time; paid plans start at $9.99 a month.</li>
<li><b>Pandapi free tools:</b> no account, no file size cap beyond your computer's memory, no daily limit, and nothing leaves your browser.</li>
</ul>

<h2>When you need it in bulk</h2>
<p>For thousands of PDFs, scanned files (OCR) or real Excel tables from PDFs, the {a('pdf-to-text-markdown', S, 'Pandapi PDF API')} costs $3 per 1,000 PDFs and runs on a schedule.</p>
{sources(("Convertio terms", "https://convertio.co/terms"))}
""",
    faq=[
        ("Is there a Convertio alternative that doesn't upload files?", "For PDF, Markdown, JSON, CSV and HTML table conversions, yes: Pandapi's free tools run in your browser, so files never leave your computer."),
        ("Is Convertio free?", "It has a free tier with a 100 MB file limit and a daily conversion allowance, per its terms; paid plans start at $9.99 a month."),
        ("Can it convert video or images?", "Pandapi's tools are for data and documents only. For media formats, Convertio is the better choice."),
    ],
    related=["tableconvert-alternative", "best-free-pdf-to-excel-converters", "extract-tables-from-pdf-to-excel"],
    free_tools=["pdf-to-markdown", "markdown-to-pdf", "json-to-excel", "csv-to-json"],
)

# TableConvert -----------------------------------------------------------------------------------------------
S = "tableconvert-alternative"
page(
    slug=S, tool="web-page-to-markdown",
    title="TableConvert Alternative: Free Table Converters, No Upload",
    h1="TableConvert alternatives for Excel, CSV, JSON and HTML tables",
    description="TableConvert converts tables between 30+ formats. If you need HTML tables to Excel, JSON to Excel with nested data, or CSV and Excel to JSON, Pandapi's free tools do it in your browser, with real .xlsx files and no limits.",
    lede="TableConvert is the Swiss army knife of table formats: Markdown, LaTeX, SQL, MediaWiki and more. For the everyday jobs (a web table into Excel, an API response into a spreadsheet) these free tools go deeper.",
    body=f"""
<h2>Side by side</h2>
{table(["Job", "TableConvert", "Pandapi free tools"], [
    ["Formats", "30+ (Markdown, LaTeX, SQL, MediaWiki, ASCII...)", "Excel, CSV, JSON, HTML, Markdown"],
    ["HTML table to Excel", "Paste HTML", 'Paste straight from a web page; merged cells, footnotes and numbers handled (<a href="../html-table-to-excel/">tool</a>)'],
    ["Nested JSON to Excel", "Flat JSON", 'Nested objects flattened to columns, lists to rows, real .xlsx (<a href="../json-to-excel/">tool</a>)'],
    ["CSV / Excel to JSON", "Yes", 'Yes, with types, nesting by dotted headers (<a href="../csv-to-json/">tool</a>)'],
    ["API", "Free plan: 100 conversions in total, then paid plans", "Browser tools are free; bulk data comes from our APIs"],
    ["Where it runs", "See its privacy notes", "In your browser; nothing uploaded"],
])}

<h2>Pick TableConvert when</h2>
<p>You need LaTeX, SQL INSERTs, MediaWiki or ASCII tables, or an online table editor. It covers far more output formats.</p>

<h2>Pick Pandapi when</h2>
<p>You want a real Excel file with numbers as numbers, nested JSON handled properly, or tables copied straight from a web page, with no upload and no limits.</p>

<h2>Tables from hundreds of pages?</h2>
<p>Copying tables page by page doesn't scale. The {a('web-page-to-markdown', S, 'Website to Markdown API')} fetches a list of URLs or a sitemap and returns every page's tables as Markdown tables, for $1 per 1,000 pages.</p>
{sources(("TableConvert pricing", "https://tableconvert.com/pricing"))}
""",
    faq=[
        ("Is there a free alternative to TableConvert?", "Yes. Pandapi's free tools convert HTML tables, JSON, CSV and Excel in your browser with no account and no limits. TableConvert remains better for exotic formats like LaTeX and SQL."),
        ("How do I copy a table from a website into Excel?", "Select the table on the page, copy it, and paste it into the HTML table to Excel tool. Download the .xlsx; numbers stay numbers."),
        ("Does TableConvert have an API?", "Yes. Its pricing page lists a free plan with 100 conversions in total and paid monthly plans above that."),
    ],
    related=["convertio-alternative", "website-to-markdown-api"],
    free_tools=["html-table-to-excel", "json-to-excel", "csv-to-json"],
)

# Hunter.io ---------------------------------------------------------------------------------------------------
S = "hunter-io-alternative"
page(
    slug=S, tool="website-contact-finder",
    title="Hunter.io Alternative: Company Contacts by Website, Pay per Site",
    h1="Hunter.io alternatives for finding company contact details",
    description="Hunter.io finds and verifies personal work emails with monthly credits. If you need the public contact details companies publish (info@, phone, socials, address) for a list of websites, here's a pay-per-site alternative and how they differ.",
    lede="Hunter is built to find a specific person's work email and verify it. A lot of people searching for \"Hunter alternative\" actually need something simpler: the published contact details of a list of companies for a CRM. That's a different tool, and much cheaper.",
    body=f"""
<h2>Two different jobs</h2>
{table(["", "Hunter.io", "Pandapi Website Contact Finder"], [
    ["Finds", "Personal work emails by name and domain, from its index and patterns", "Contacts published on the site: role emails, phones, socials, address"],
    ["Verification", "Yes, email verifier", "No"],
    ["Data source", "Hunter's database", "Live crawl of the site's own pages (contact, about, imprint)"],
    ["Pricing", "Free plan with 50 credits a month; paid plans from $49 a month (2,000 credits)", "$5 per 1,000 websites with contacts; nothing found = free"],
    ["Output", "Per person", "One CRM-ready row per website"],
])}
<p>If you need named decision-makers and verified addresses, Hunter (or Apollo, Snov.io) is the right tool. If you need "how do I reach this company", the site already tells you, and reading it is cheap.</p>

<h2>Example: 500 suppliers into a CRM</h2>
{steps(["Export the websites to a list.", f"Paste them into the {a('website-contact-finder', S, 'Website Contact Finder')}.", "Download the CSV: emails, phones, LinkedIn, Facebook, Instagram, X and address per site.", "Import into HubSpot, Pipedrive or a sheet."])}
<p>If 400 of the 500 publish contacts, that costs $2.</p>

<h2>Use it lawfully</h2>
<p>Use published business contacts for relevant B2B outreach and follow GDPR, CAN-SPAM and CASL. Role addresses (info@, sales@) are the default; personal addresses are off unless you change it.</p>
{sources(("Hunter pricing", "https://hunter.io/pricing"))}
""",
    faq=[
        ("What is a cheaper alternative to Hunter.io?", "For company-level contacts (role emails, phones, socials), a website crawler like Pandapi's Website Contact Finder at $5 per 1,000 sites with results. For verified personal emails, Hunter's free plan (50 credits a month) or similar tools."),
        ("Does Hunter.io have a free plan?", "Yes, 50 credits a month per its pricing page; paid plans start at $49 a month."),
        ("Does the contact finder verify emails?", "No. It returns addresses the site itself publishes, with the page they were found on."),
    ],
    related=["find-emails-from-websites", "company-jobs-api"],
    free_tools=["email-extractor", "link-extractor"],
)

# ScreenshotOne ----------------------------------------------------------------------------------------------
S = "screenshotone-alternative"
page(
    slug=S, tool="website-screenshot",
    title="ScreenshotOne Alternatives for Bulk Screenshots (2026)",
    h1="ScreenshotOne alternatives for bulk website screenshots",
    description="ScreenshotOne, Apify's free Screenshot URL actor and Pandapi Website Screenshot compared: free tiers, price per 1,000 shots, full page, mobile, cookie banners, and real-time vs batch.",
    lede="ScreenshotOne is a polished real-time screenshot API with a monthly plan. If your job is a batch (200 client sites, a weekly visual record, a landing-page audit), paying per shot with no subscription can be cheaper.",
    body=f"""
<h2>Compared</h2>
{table(["", "ScreenshotOne", "Apify Screenshot URL", "Pandapi Website Screenshot"], [
    ["Model", "Real-time API, monthly plans", "Free actor (you pay Apify compute)", "Batch, pay per screenshot"],
    ["Free", "100 screenshots a month", "Within Apify's $5 credit", "About 1,250 a month with Apify's $5 credit"],
    ["Paid", "Basic $17/month for 2,000; Growth $79/month for 10,000", "Compute cost", "$4 per 1,000 successful shots"],
    ["Full page", "Yes", "Yes", "Yes"],
    ["Desktop + mobile in one run", "One device per call", "Check its options", "Yes, plus laptop and tablet"],
    ["Cookie banners hidden", "Yes, plus ad blocking", "Check its options", "Yes"],
    ["PDF output", "Yes", "Check its options", "Yes"],
    ["Failed pages", "See their terms", "Compute used", "Free; 4xx/5xx pages reported, not charged"],
])}

<h2>Choose ScreenshotOne when</h2>
<p>You render screenshots on demand inside your app (link previews, OG images), need caching, signed URLs, ad blocking and many rendering options, and a few hundred milliseconds matter.</p>

<h2>Choose a batch API when</h2>
<p>You have a list and want a folder of images: {a('website-screenshot', S, 'Pandapi Website Screenshot')} takes the list, does desktop and mobile in one run and charges only for shots that worked.</p>
{curl("website-screenshot", {"urls": [{"url": "https://example.com"}], "devices": ["desktop", "mobile"], "fullPage": True})}
{sources(("ScreenshotOne pricing", "https://screenshotone.com/pricing"), ("Apify Screenshot URL", "https://apify.com/apify/screenshot-url"))}
""",
    faq=[
        ("Is ScreenshotOne free?", "It has a free plan with 100 screenshots a month; paid plans start at $17 a month for 2,000, per its pricing page."),
        ("What's the cheapest way to screenshot 1,000 websites?", "A pay-per-shot batch API. Pandapi charges $4 per 1,000 successful screenshots, and Apify's free credit covers about 1,250 a month."),
        ("Can I take mobile screenshots too?", "Yes. Add mobile (and tablet) to devices; each URL is captured on each device in the same run."),
    ],
    related=["website-screenshots-in-bulk", "html-to-pdf-api"],
    free_tools=["markdown-to-pdf"],
)

# Screaming Frog ----------------------------------------------------------------------------------------------
S = "screaming-frog-alternative"
page(
    slug=S, tool="broken-link-checker",
    title="Screaming Frog Alternative for Broken Links (Cloud, No Licence)",
    h1="A Screaming Frog alternative for finding broken links",
    description="Screaming Frog is a full SEO crawler; the free version stops at 500 URLs. If you just need broken links on a bigger site, checked on a schedule in the cloud, here are the alternatives and what they cost.",
    lede="Screaming Frog SEO Spider is the standard desktop SEO crawler, and its free version is generous for small sites. When your site is bigger than 500 URLs and all you need is broken links, a £199-a-year licence and a desktop app left running may be more than the job needs.",
    body=f"""
<h2>Compared for the broken-link job</h2>
{table(["", "Screaming Frog (free)", "Screaming Frog (paid)", "Google Search Console", "Pandapi Broken Link Checker"], [
    ["Limit", "500 URLs per crawl", "Unlimited (your machine)", "What Google crawled", "Your maxPagesToCrawl / maxLinksToCheck"],
    ["Cost", "Free", "£199 per user per year", "Free", "$0.80 per 1,000 links checked"],
    ["Runs", "Desktop", "Desktop, schedulable", "Google's schedule", "Cloud, Apify schedules"],
    ["Where each broken link is", "Yes (inlinks)", "Yes", "Partly", "Yes: page, anchor text, count"],
    ["External links", "Yes", "Yes", "No", "Yes, bot-blocked sites marked blocked"],
    ["Rest of SEO audit", "Limited", "Full: titles, canonicals, hreflang, JS rendering...", "Indexing, performance", "No: links only"],
])}

<h2>Keep Screaming Frog when</h2>
<p>You do technical SEO audits. It checks far more than links, and nothing here replaces it.</p>

<h2>Use a cloud checker when</h2>
<p>You want broken links found every week without opening a desktop app, results in Slack or a sheet, and to pay only for what you check: a 3,000-link site costs $2.40 a run.</p>
{curl("broken-link-checker", {"startUrls": [{"url": "https://example.com/"}], "maxPagesToCrawl": 500, "onlyBroken": True})}
<p>Start with the {a('broken-link-checker', S, 'Broken Link Checker')}, or read <a href="../broken-link-checker-api/">how to find broken links</a>.</p>
{sources(("Screaming Frog pricing", "https://www.screamingfrog.co.uk/seo-spider/pricing/"))}
""",
    faq=[
        ("Is Screaming Frog free?", "The free version crawls up to 500 URLs per crawl and can't save crawls. A licence is £199 per user per year, per its pricing page."),
        ("What's a free alternative for broken links?", "Google Search Console's Not found report, Screaming Frog's free version for small sites, or a cloud checker with free credit: Apify's $5 a month covers about 6,000 links with Pandapi."),
        ("Can it run every week automatically?", "Yes. Schedule the run on Apify and send the results by email, Slack or webhook."),
    ],
    related=["broken-link-checker-api", "website-screenshots-in-bulk"],
    free_tools=["link-extractor"],
)

# PDFShift / wkhtmltopdf --------------------------------------------------------------------------------------
S = "pdfshift-alternative"
page(
    slug=S, tool="html-to-pdf",
    title="PDFShift and wkhtmltopdf Alternatives for HTML to PDF",
    h1="PDFShift, DocRaptor and wkhtmltopdf alternatives for HTML to PDF",
    description="HTML to PDF options compared: wkhtmltopdf (archived), Puppeteer/Playwright, Gotenberg, PDFShift's credit plans and a pay-per-PDF API with templates. Price per 1,000 PDFs and when each fits.",
    lede="wkhtmltopdf was the default for years; it's archived now and its old WebKit doesn't understand modern CSS. The replacements are headless Chrome (do it yourself), a hosted API with a monthly plan, or a pay-per-PDF API.",
    body=f"""
<h2>Options</h2>
{table(["Option", "Engine", "Cost", "Good for"], [
    ["wkhtmltopdf", "Old Qt WebKit", "Free", "Legacy only: the project is archived; flexbox and grid don't work"],
    ["Puppeteer / Playwright", "Chrome", "Free + your servers", "Developers who can run browsers"],
    ["Gotenberg", "Chrome + LibreOffice in Docker", "Free + your servers", "Self-hosted API"],
    ["WeasyPrint", "Own engine", "Free", "Print-style CSS, no JavaScript"],
    ["PDFShift", "Chrome", "Free 50 credits a month; paid plans from about $9 a month for 500", "Real-time conversions from your app"],
    ["DocRaptor", "Prince", "Paid plans", "Complex print layouts (footnotes, PDF/UA)"],
    ["Pandapi HTML to PDF", "Chrome", "$3 per 1,000 PDFs, any page count", "Batches: URLs, HTML, or template + JSON rows"],
])}

<h2>What makes Pandapi different</h2>
<ul>
<li><b>Template + data:</b> a Handlebars template and an array of rows give one PDF per row, named from your data (invoices, certificates, reports).</li>
<li><b>No plan:</b> 500 invoices a month cost $1.50; failed documents are free.</li>
<li><b>Page count doesn't matter:</b> a 40-page report costs the same as a 1-page invoice.</li>
</ul>
<p>Choose PDFShift or DocRaptor if you convert on demand inside a web request and need an answer in a second, or if you need Prince-level print typography.</p>
{curl("html-to-pdf", {"urls": [{"url": "https://example.com/report"}], "pageFormat": "A4", "pageNumbers": True, "hideCookieBanners": True})}
<p>Start with the {a('html-to-pdf', S, 'HTML to PDF API')}.</p>
{sources(("PDFShift FAQ", "https://pdfshift.io/faq"), ("wkhtmltopdf status", "https://wkhtmltopdf.org/status.html"))}
""",
    faq=[
        ("What replaced wkhtmltopdf?", "Most projects moved to headless Chrome (Puppeteer or Playwright), Gotenberg for a self-hosted API, or a hosted HTML to PDF API."),
        ("Is PDFShift free?", "It gives 50 free credits a month, per its FAQ, with paid plans for more."),
        ("How do I make 1,000 invoices as PDFs?", "Write one HTML invoice template with Handlebars placeholders, put the 1,000 invoices in a JSON array, and run the HTML to PDF API. It costs $3."),
    ],
    related=["html-to-pdf-api", "screenshotone-alternative"],
    free_tools=["markdown-to-pdf"],
)

# AppFollow ---------------------------------------------------------------------------------------------------
S = "appfollow-alternative"
page(
    slug=S, tool="app-store-reviews-scraper",
    title="AppFollow Alternative for Exporting App Reviews (Pay per Review)",
    h1="AppFollow alternatives when you just need the reviews",
    description="AppFollow is a full review management suite with monthly plans. If you need App Store and Google Play reviews exported to CSV, filtered and monitored, a pay-per-review API costs cents. Compared honestly.",
    lede="AppFollow, Appbot and AppFigures are review management platforms: reply from one inbox, AI tags, alerts, ASO. Teams that only need the reviews in a spreadsheet or a data warehouse pay for a lot they don't use.",
    body=f"""
<h2>Suite vs data</h2>
{table(["", "AppFollow", "Pandapi review scrapers"], [
    ["What it is", "Review management and ASO platform", "Data APIs: App Store, Google Play, Shopify"],
    ["Reply to reviews", "Yes, with AI replies", "No"],
    ["Competitor reviews", "Yes", "Yes, any public app"],
    ["CSV / Excel export", "On paid plans (Essential and up)", "Every run: CSV, Excel, JSON"],
    ["Price", "Free for 2 apps; Essential $179/month ($129 billed yearly)", "$0.15 per 1,000 App Store reviews, $0.10 per 1,000 Google Play reviews"],
    ["Monitoring", "Alerts", "Only-new-reviews runs on a schedule"],
    ["Insights", "Dashboards, tags", "Free summary per app: rating by version and country, top complaint phrases"],
])}

<h2>Keep a suite when</h2>
<p>Support teams answer reviews daily, you need ASO keyword tracking, or non-technical people need dashboards.</p>

<h2>Use the APIs when</h2>
<p>You want raw reviews for analysis, an LLM, a BI tool or a one-off competitor study. Monitoring 10 apps weekly costs a few cents a week.</p>
{curl("app-store-reviews-scraper", {"apps": ["https://apps.apple.com/us/app/duolingo-language-lessons/id570060128"], "countries": ["us", "gb"], "onlyNewReviews": True, "monitorKey": "competitors"})}
<p>Start with the {a('app-store-reviews-scraper', S, 'App Store Reviews Scraper')}, or see <a href="../export-google-play-reviews/">Google Play</a> and <a href="../shopify-app-reviews-export/">Shopify</a>.</p>
{sources(("AppFollow plans (AppFollow blog)", "https://appfollow.io/blog/new-plans-at-appfollow-and-how-to-choose-the-right-one"))}
""",
    faq=[
        ("Is there a cheaper alternative to AppFollow?", "If you need review data rather than a reply inbox, yes: pay-per-review APIs cost $0.10 to $0.15 per 1,000 reviews, and Apify's free credit covers tens of thousands a month."),
        ("Can I export competitor app reviews?", "Yes. App Store and Google Play reviews are public; paste the app link or name."),
        ("Does it tag sentiment?", "The free summary lists top complaint and praise phrases and the worst recent reviews. For full sentiment tagging, send the CSV to your own model or a suite."),
    ],
    related=["export-app-store-reviews", "export-google-play-reviews", "shopify-app-reviews-export"],
    free_tools=["json-to-excel"],
)

# google-play-scraper ----------------------------------------------------------------------------------------
S = "google-play-scraper-alternative"
page(
    slug=S, tool="google-play-reviews-scraper",
    title="google-play-scraper Alternatives: Hosted Google Play Reviews API",
    h1="google-play-scraper vs hosted Google Play review scrapers",
    description="The google-play-scraper library (Python and Node) is free and good. Here's when a hosted scraper is less work: many apps and languages, monitoring, schedules, no breakage. Apify options compared by users, rating and price.",
    lede="The open-source <code>google-play-scraper</code> packages (Python and npm) are how most people start. They're free and they work, until you need many languages, a schedule, or a fix the morning Google changes its page.",
    body=f"""
<h2>Library vs hosted</h2>
{table(["", "google-play-scraper (library)", "Hosted scraper"], [
    ["Cost", "Free", "Per review"],
    ["Setup", "pip/npm, your server", "None"],
    ["Breakage", "Wait for a maintainer fix", "The scraper's owner fixes it"],
    ["Several languages", "One call per language", "One run, merged"],
    ["Only new reviews", "Your own database", "Built in (Pandapi)"],
    ["Schedules and exports", "Your cron and code", "Apify schedules, CSV, Sheets, webhooks"],
])}

<h2>Hosted options on Apify</h2>
{table(["Actor", "Users (30 days)", "Rating", "Price", "Notes"], [
    ["thewolves/google-play-reviews-scraper", "556", "3.97 (8 reviews)", "$0.10 per 1,000", "One country and language per run"],
    ["neatrat/google-play-store-reviews-scraper", "434", "4.95 (10)", "From $0.10 to $0.15 per 1,000 by plan", "One app per run; star, keyword, date filters"],
    ["Pandapi Google Play Reviews", "new", "no reviews yet", "$0.10 per 1,000", "Many apps × languages, monitoring, free summary, no reviewer names"],
])}
<p>We're the newest of the three, and we built it to fix what users of the others asked for: several languages in one run and only-new-reviews monitoring.</p>
{curl("google-play-reviews-scraper", {"apps": ["com.duolingo", "com.babbel.mobile.android.en"], "languages": ["en", "es"], "maxReviewsPerApp": 1000, "onlyNewReviews": True})}
<p>Try the {a('google-play-reviews-scraper', S, 'Google Play Reviews Scraper')}.</p>
{sources(("Apify Store", "https://apify.com/store"), ("google-play-scraper on PyPI", "https://pypi.org/project/google-play-scraper/"))}
""",
    faq=[
        ("Is google-play-scraper free?", "Yes, the Python and Node libraries are open source. You run and maintain them yourself."),
        ("Why use a hosted scraper?", "No server, several languages merged in one run, monitoring of new reviews, schedules and exports, and someone else fixes it when Google changes its pages."),
        ("Which is cheapest?", "Pandapi and thewolves both charge $0.10 per 1,000 reviews with no start fee."),
    ],
    related=["export-google-play-reviews", "export-app-store-reviews", "appfollow-alternative"],
    free_tools=["json-to-excel"],
)

# SAM.gov ------------------------------------------------------------------------------------------------------
S = "sam-gov-api-alternative"
page(
    slug=S, tool="public-tenders-feed",
    title="SAM.gov API Alternative: No Key, No 10-Requests-a-Day Limit",
    h1="SAM.gov API alternatives for contract opportunities",
    description="The SAM.gov Opportunities API needs an API key and allows 10 requests a day for non-federal users without a role. Alternatives compared: the SAM.gov website, scrapers, and one feed with SAM.gov, TED, UK and Canada.",
    lede="SAM.gov's API is official and free, but it's built for occasional use: a personal key, and a low daily request limit unless your account has a role in SAM.gov. If you search every day across keywords, or also bid in Europe or Canada, here are the alternatives.",
    body=f"""
<h2>SAM.gov API limits</h2>
<p>GSA's documentation lists 10 requests a day for a non-federal user with no role in SAM.gov, and 1,000 a day for a non-federal user with a role (for example an entity registration) or a system account. Every request needs your API key.</p>

<h2>Alternatives</h2>
{table(["Option", "Coverage", "Cost", "Catch"], [
    ["SAM.gov website + saved searches", "US federal", "Free", "Manual; email alerts only"],
    ["SAM.gov API with a role", "US federal", "Free", "Needs an entity registration role; you write the code"],
    ["Apify SAM.gov scrapers", "US federal", "Roughly $1 to $3 per 1,000 items, some with start fees", "US only"],
    ["Commercial bid platforms", "US, more", "Subscriptions", "Priced per seat"],
    ["Pandapi Government Tenders API", "SAM.gov + TED (EU) + UK + CanadaBuys + World Bank", "$2 per 1,000 notices", "No state/local portals yet"],
])}

<h2>One query, five sources</h2>
{curl("public-tenders-feed", {"keywords": ["cybersecurity"], "sources": ["sam", "ted", "uk-fts", "canadabuys"], "naicsCodes": ["541512"], "postedWithinDays": 7, "onlyNew": True, "stateKey": "cyber"})}
<p>You get US opportunities with NAICS, PSC and set-aside, next to European, UK and Canadian tenders in the same columns. Try the {a('public-tenders-feed', S, 'Government Tenders API')}, or read the <a href="../government-tenders-api/">full guide</a>.</p>
{sources(("GSA Get Opportunities Public API", "https://open.gsa.gov/api/get-opportunities-public-api/"), ("GSA Exclusions API rate limits", "https://open.gsa.gov/api/exclusions-api"))}
""",
    faq=[
        ("What is the SAM.gov API rate limit?", "GSA documents 10 requests a day for a non-federal personal key with no SAM.gov role, and 1,000 a day with a role or a system account."),
        ("Can I search SAM.gov without an API key?", "On the SAM.gov website, yes. For data in bulk, use a feed or scraper that handles access for you, such as the Pandapi Government Tenders API."),
        ("Does it include NAICS and set-asides?", "Yes, for SAM.gov notices: NAICS, PSC, set-aside, response deadline and contacts where published."),
    ],
    related=["government-tenders-api", "company-jobs-api"],
    free_tools=["json-to-excel"],
)

# TheirStack ---------------------------------------------------------------------------------------------------
S = "theirstack-alternative"
page(
    slug=S, tool="company-jobs-tracker",
    title="TheirStack Alternative: Track Jobs at Companies You Name",
    h1="TheirStack alternatives for tracking company hiring",
    description="TheirStack sells job postings and tech-stack data from a large database by credits. If you track a known list of companies, reading their career sites live costs $1 per 1,000 jobs, with new and closed jobs tracked. Compared.",
    lede="Job-data providers answer \"which companies are hiring for X?\" across the whole market. Many sales and recruiting teams ask a narrower question: \"what are these 50 companies hiring for, and what changed this week?\" That one is cheaper to answer.",
    body=f"""
<h2>Compared</h2>
{table(["", "TheirStack", "fantastic-jobs Career Site API (Apify)", "Pandapi Company Jobs Tracker"], [
    ["Question it answers", "Search jobs and tech stacks across the market", "Search a database of career-site jobs", "All jobs at the companies you name"],
    ["Source", "Many job boards and sites", "Career sites, enriched", "Live from 11 ATS (Greenhouse, Lever, Ashby...)"],
    ["Pricing", "Free plan 200 API credits a month; paid from $59 a month; 1 credit per job", "Per job + start fee", "$1 per 1,000 jobs; summaries and closed jobs free"],
    ["New and closed jobs", "Filters by date", "Not stated", "Yes: new, closed, days open per watchlist"],
    ["Tech stack data", "Yes", "No", "No"],
    ["Workday, LinkedIn, Indeed", "Yes", "Workday via separate actor", "No"],
])}

<h2>Choose TheirStack when</h2>
<p>You're searching the market (every company using Snowflake and hiring data engineers), or you need tech-stack data.</p>

<h2>Choose a watchlist when</h2>
<p>You know the companies: your accounts, competitors or portfolio. Live career-site data is exact, and closed jobs plus days open tell you more than a snapshot.</p>
{curl("company-jobs-tracker", {"companies": ["Airbnb", "stripe.com", "https://jobs.ashbyhq.com/notion"], "trackChanges": True, "watchlistName": "accounts"})}
<p>Start with the {a('company-jobs-tracker', S, 'Company Jobs Tracker')}.</p>
{sources(("TheirStack plans", "https://theirstack.com/en/docs/pricing/plans"), ("TheirStack credits", "https://theirstack.com/en/docs/pricing/credits"), ("Apify Store", "https://apify.com/fantastic-jobs/career-site-job-listing-api"))}
""",
    faq=[
        ("Is there a free alternative to TheirStack?", "For known companies, the ATS job-board APIs (Greenhouse, Lever, Ashby) are free to call yourself. The Jobs Tracker reads 11 of them for $1 per 1,000 jobs, and Apify's free credit covers about 5,000 jobs a month."),
        ("How much does TheirStack cost?", "Per its docs, there's a free plan with 200 API credits a month for new users, and paid plans; a job in the job search endpoint costs 1 credit."),
        ("Can I see when a job was closed?", "Yes, with trackChanges on: closed jobs come with first-seen date, closed date and days open, free."),
    ],
    related=["company-jobs-api", "find-emails-from-websites"],
    free_tools=["json-to-excel", "csv-to-json"],
)

# PurgoMalum ---------------------------------------------------------------------------------------------------
S = "purgomalum-alternative"
page(
    slug=S, tool="profanity-filter",
    title="PurgoMalum Alternative: Multilingual Profanity Filter API",
    h1="PurgoMalum alternatives for profanity filtering",
    description="PurgoMalum is a free, English-focused profanity filter web service. Alternatives compared: bad-words libraries, Neutrino, WebPurify and Pandapi's 26-language filter with leetspeak detection and PurgoMalum-compatible endpoints.",
    lede="PurgoMalum is free and simple, which is why so many small apps use it. Teams move on when they get users in other languages, see leetspeak getting through, or need an SLA.",
    body=f"""
<h2>Compared</h2>
{table(["", "PurgoMalum", "bad-words / better-profanity", "Pandapi Profanity Filter"], [
    ["Cost", "Free, no SLA", "Free library", "$0.20 per 1,000 texts"],
    ["Languages", "English", "English", "26, auto-detect by script"],
    ["Leetspeak, spacing, f*ck", "Some character swaps", "Limited", "Leetspeak, spaced, stretched, self-censored, look-alike letters"],
    ["Scunthorpe / Password", "Safe-word list", "Varies", "Whole words; tested on 370,105 English words"],
    ["Modes", "Mask or replace; contains check", "Clean or check", "Mask, replace, remove or flag; standard or strict"],
    ["Bulk", "No", "Your loop", "Yes, or another dataset"],
    ["Migration", "", "", "PurgoMalum-compatible endpoints"],
])}

<h2>Stay with PurgoMalum when</h2>
<p>Your users write in English, volume is small and a missed word is not a problem.</p>

<h2>Switch when</h2>
<p>You moderate reviews, chat or usernames in several languages, or users are actively getting around the filter.</p>
{curl("profanity-filter", {"texts": ["Ce produit est de la merde", "great app, love it"], "languages": ["auto"], "mode": "flag"})}
<p>Try the {a('profanity-filter', S, 'Profanity Filter API')}. Commercial moderation services such as WebPurify add human review and image moderation, at subscription prices.</p>
{sources(("PurgoMalum", "https://www.purgomalum.com/"))}
""",
    faq=[
        ("Is PurgoMalum free?", "Yes. It's a free web service with no SLA."),
        ("Is there a multilingual profanity API?", "Yes. Pandapi's filter covers 26 languages with automatic detection, for $0.20 per 1,000 texts."),
        ("How hard is it to switch from PurgoMalum?", "The instant API has PurgoMalum-compatible endpoints, so it's a base-URL change plus your Apify token."),
    ],
    related=["profanity-filter-api"],
    free_tools=["csv-to-json"],
)

# ZipCodeAPI --------------------------------------------------------------------------------------------------
S = "zipcodeapi-alternative"
page(
    slug=S, tool="postal-code-lookup",
    title="ZipCodeAPI & Zippopotam Alternatives: Distance, Radius, Bulk",
    h1="ZipCodeAPI and Zippopotam.us alternatives",
    description="ZipCodeAPI.com allows 10 free requests an hour (US and Canada); Zippopotam.us does free lookups only. Alternatives for distance, radius and bulk postal code lookups in 124 countries, compared.",
    lede="Two free services cover most hobby needs: Zippopotam.us for lookups and ZipCodeAPI.com for US distance and radius. Their limits show up quickly in a store locator or a territory map.",
    body=f"""
<h2>Compared</h2>
{table(["", "Zippopotam.us", "ZipCodeAPI.com", "GeoNames files", "Pandapi ZIP & Postal Code API"], [
    ["Countries", "About 60", "US and Canada", "100+", "124"],
    ["Lookup", "Yes", "Yes", "Your code", "Yes"],
    ["Distance / radius", "No", "Yes", "Your code", "Yes, plus place to codes and nearest code to a point"],
    ["Free limit", "Free, no SLA", "10 requests an hour", "Free download (CC BY 4.0)", "About 16,000 results a month with Apify's $5 credit"],
    ["Paid", "None", "Paid plans", "None", "$0.30 per 1,000 results; not found free"],
    ["Bulk", "One per call", "One per call", "Yes", "Thousands per run, or instant API"],
])}
<p>For full UK, Canadian and Dutch codes, all open-data options (including ours) only have the first part of the code. Address-level data needs the national postal service's paid file.</p>
{curl("postal-code-lookup", {"radiusCenters": ["US 60601"], "radius": 25, "radiusUnit": "mi", "distancePairs": ["US 10001; US 94105"]})}
<p>Try the {a('postal-code-lookup', S, 'ZIP & Postal Code API')}, or read the <a href="../zip-code-api/">guide</a>.</p>
{sources(("ZipCodeAPI plans", "https://www.zipcodeapi.com/Plans"), ("Zippopotam.us", "https://www.zippopotam.us/"), ("GeoNames postal codes", "https://download.geonames.org/export/zip/"))}
""",
    faq=[
        ("Is ZipCodeAPI free?", "It has a free tier of 10 requests an hour, per its plans page, for US and Canadian codes."),
        ("What's a free ZIP code radius API?", "ZipCodeAPI's free tier for low volume, or Apify's free $5 monthly credit with Pandapi's API, which covers about 16,000 results."),
        ("Does it work outside the US?", "Yes, 124 countries from GeoNames data."),
    ],
    related=["zip-code-api"],
    free_tools=["csv-to-json", "json-to-excel"],
)

# Hacker News ---------------------------------------------------------------------------------------------------
S = "hacker-news-api-vs-scraper"
page(
    slug=S, tool="hacker-news-scraper",
    title="Hacker News API vs Algolia vs a Scraper: Which to Use",
    h1="Hacker News Firebase API vs Algolia search vs a scraper",
    description="Hacker News has two free APIs: Firebase (items by ID, live lists) and Algolia (search). What each does, their limits like the 1,000-result cap, and when a no-code scraper is easier.",
    lede="Both official HN APIs are free and need no key. They solve different problems, and neither exports a CSV for you.",
    body=f"""
{table(["", "Firebase API", "Algolia HN Search", "Pandapi HN Scraper"], [
    ["Endpoint", "hacker-news.firebaseio.com/v0", "hn.algolia.com/api/v1", "Apify actor"],
    ["Best for", "Live front page, one item by ID, comment trees", "Keyword search with date and points filters", "Exports and schedules without code"],
    ["Search", "No", "Yes", "Yes (uses Algolia)"],
    ["Limits", "One item per request", "1,000 hits per query", "Pages past 1,000 for you"],
    ["Output", "JSON per item", "JSON pages", "CSV, Excel, JSON"],
    ["Cost", "Free", "Free", "$0.20 per 1,000 items"],
])}

<h2>Firebase: the live site</h2>
{code('''curl https://hacker-news.firebaseio.com/v0/topstories.json
curl https://hacker-news.firebaseio.com/v0/item/8863.json''', 'bash')}
<h2>Algolia: search</h2>
{code('curl "https://hn.algolia.com/api/v1/search?query=sqlite&tags=show_hn&numericFilters=points>100"', 'bash')}
<h2>No code</h2>
<p>When you want "every Show HN about AI agents since June with 50+ points, as a spreadsheet, every Monday", the {a('hacker-news-scraper', S, 'Hacker News Scraper')} does the paging and export.</p>
{curl("hacker-news-scraper", {"searchQuery": "AI agents", "contentType": "show_hn", "minPoints": 50, "dateFrom": "2026-06-01", "maxItems": 1000})}
{sources(("HN Firebase API", "https://github.com/HackerNews/API"), ("Algolia HN Search API", "https://hn.algolia.com/api"))}
""",
    faq=[
        ("Is the Hacker News API free?", "Yes, both the Firebase API and the Algolia search API are free and need no key."),
        ("How do I get more than 1,000 search results?", "Split the query by date ranges with numericFilters on created_at_i, or use a scraper that does it for you."),
        ("Which API has comments?", "Both. Firebase gives comment trees by item ID; Algolia can search comments by keyword."),
    ],
    related=["hacker-news-api-export"],
    free_tools=["json-to-excel"],
)

# Firecrawl MCP / web MCP ------------------------------------------------------------------------------------------
S = "firecrawl-mcp-alternative"
page(
    slug=S, tool="pandapi-mcp-server",
    title="Firecrawl MCP Alternatives: Web, PDF and Data MCP Servers",
    h1="Firecrawl MCP alternatives for Claude, Cursor and other agents",
    description="MCP servers for web data compared: Firecrawl MCP, Apify's MCP server, Bright Data MCP and the Pandapi MCP server. Tools, pricing, context size and when each one fits.",
    lede="An MCP server gives your agent hands. For web work, the choices are a focused scraper (Firecrawl), a huge catalogue (Apify, Bright Data), or a small set of data tools. The trade-off is context size against reach.",
    body=f"""
{table(["", "Firecrawl MCP", "Apify MCP server", "Bright Data MCP", "Pandapi MCP"], [
    ["Tools", "Scrape, crawl, map, search, extract", "Generic tools plus any Apify actor", "Many (search, scrape, browser)", "14 data tools: web, PDF, screenshots, links, contacts, tenders, reviews, jobs, postal codes, HN, profanity"],
    ["Results", "In the answer", "call-actor, then fetch the dataset", "In the answer", "In the answer (long jobs return a run ID)"],
    ["Pricing", "Firecrawl credits (free 1,000 a month)", "Each actor's price", "Bright Data plans", "Server free; each call at that API's price"],
    ["PDFs and tables", "Via scrape", "Depends on the actor", "Via scrape", "Yes, tables to Excel"],
    ["Spend cap per call", "Not stated", "Not stated", "Not stated", "maxCostUsd, default $1"],
])}

<h2>Pick by job</h2>
<ul>
<li>Web research with search: Firecrawl or Bright Data.</li>
<li>Any of 10,000+ scrapers: Apify's MCP server.</li>
<li>Read docs and PDFs, check sites, pull reviews, tenders or jobs with small tool definitions and a cost cap: Pandapi.</li>
</ul>
<p>Add it in Claude or Cursor with <code>https://mcp.apify.com/?tools=blueberry_rainstorm/pandapi-mcp-server</code>. Details on the {a('pandapi-mcp-server', S, 'Pandapi MCP Server page')} and in our <a href="../mcp-server-for-web-and-pdf/">MCP guide</a>.</p>
{sources(("Firecrawl pricing", "https://www.firecrawl.dev/pricing"), ("Apify MCP", "https://mcp.apify.com/"))}
""",
    faq=[
        ("Is there a free Firecrawl MCP alternative?", "The Pandapi MCP server is free; tool calls are billed per result on your Apify account, and Apify's free plan includes $5 a month."),
        ("Which MCP server is best for PDFs?", "One with a real PDF tool. Pandapi's pdf_extract returns Markdown, text and tables (Excel), and reads scans with OCR."),
        ("Do MCP tools use up my context window?", "Yes, every tool definition is sent to the model. Smaller servers leave more room for your task; we measured our tools at about a sixth of the same actors through a generic connection."),
    ],
    related=["mcp-server-for-web-and-pdf", "firecrawl-alternative", "website-to-markdown-api"],
    free_tools=["html-to-markdown", "pdf-to-markdown"],
)

# Prisync (strategy v3: FOCUS product, written for store owners, no code) --------------------------------------
S = "prisync-alternative"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-11-25", updated_text="25 November 2026",
    title="Prisync Alternative for Shopify Competitors: Price Alerts for Cents",
    h1="Prisync alternative: competitor price alerts for Shopify stores",
    description="Prisync starts at $99 a month for 100 products. If your competitors sell on Shopify or WooCommerce, you can get daily price, stock and new-product alerts for about $0.30 a month. Honest comparison, real sample, no code.",
    lede="Prisync is a solid price-tracking tool for retailers: you list your products, add each competitor's product URL, and it checks prices up to 3 times a day, from $99 a month. Many small Shopify brands only want one thing: an email when a competitor changes a price, launches a product or runs out of stock. That costs a few cents a month.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>Your competitors sell on Shopify or WooCommerce</b> (most direct-to-consumer brands do): paste their store links and get a daily change list for <b>about $0.30 a month</b>, with no product mapping. <a href="../competitor-price-monitoring/">See how it works</a>.</li>
<li><b>You need Amazon, Walmart or big retailers, repricing rules or a team dashboard</b>: stay with Prisync or a similar tool. Ours can't do those.</li>
</ul>

<h2>Side by side</h2>
{table(["", "Prisync", "Pandapi price alerts"], [
    ["Price", "$99 a month for 100 products, $199 for 1,000, $399 for 5,000 (URL-based plans)", "<b>about $0.30 a month</b> for 3 stores of 100 products checked daily; unchanged products free"],
    ["How you set it up", "Add your products, then each competitor's product URL", "Paste competitor store links; their whole catalog is watched"],
    ["A competitor launches a new product", "Not seen until you add its URL", "In your next daily alert"],
    ["Price, stock, new and removed product alerts", "Yes (email notifications on Premium)", "Yes, by email, Slack or Google Drive"],
    ["How often", "Up to 3 times a day", "As often as you schedule it (daily is typical)"],
    ["Which sites", "Any website, Amazon and marketplaces", "Shopify and WooCommerce stores only"],
    ["Repricing, MAP, dashboard", "Yes", "No"],
    ["Free to try", "Free trial", "Free: Apify's free plan includes $5 of credit every month, no card"],
])}

<h2>A real example</h2>
<p>On 25 November 2026, before Black Friday, we read 250 products from each of three Shopify shoe and apparel stores. This is the free store summary every run gives you:</p>
{table(["Store", "Products on sale", "Average discount", "Out of stock"], [
    ["Allbirds", "61%", "46% off", "1%"],
    ["Rothy's", "92%", "26% off", "3%"],
    ["Tentree", "80%", "25% off", "4%"],
])}
<p>The next runs list only what changed: each price drop or increase (old price, new price, % change), new and removed products, and items going out of or back in stock. <a href="../samples/sustainable-shoes-apparel-black-friday-prices/">Full sample report</a>.</p>
<p class="sources">Source: Apify run ZzxHjohCkQbkbLrLl, dataset p6ArXavmSVR7bb4LE, 25 Nov 2026. Nothing here is made up.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Replace the example with your competitors' store links, one per line, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. Every morning you get the changes by email.",
])}
<p>The <a href="../competitor-price-monitoring/">step-by-step guide with screenshots</a> also shows the Slack option.</p>

<h2>Want to see your own competitors first?</h2>
<p>Send us a competitor's store link and we'll run a free sample report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20price%20alerts&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>Where Prisync is the better choice</h2>
<ul><li>You compete with Amazon, Walmart or retailers that don't run on Shopify or WooCommerce.</li><li>You want automatic repricing rules or MAP monitoring.</li><li>A team needs one dashboard with your products matched to competitors'.</li></ul>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Competitor Price Monitor')}), with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("Prisync pricing", "https://prisync.com/pricing/"), ("Apify pricing", "https://apify.com/pricing"), checked="25 November 2026")}
""",
    faq=[
        ("Is there a cheaper alternative to Prisync?", "If your competitors run on Shopify or WooCommerce, yes: a scheduled price monitor on Apify costs about $0.30 a month for 3 stores of 100 products checked daily, and Apify's free plan includes $5 of credit a month."),
        ("How much does Prisync cost?", "Its URL-based plans are listed at $99 a month for 100 products, $199 for 1,000 and $399 for 5,000, with higher prices for its other plans (checked 25 November 2026)."),
        ("Can I track competitor prices for free?", "Yes, within Apify's free $5 monthly credit: you pay $0.50 per 1,000 products on the first run and $1 per 1,000 changes after that, and unchanged products are free."),
        ("Does it work on Amazon?", "No. It reads the public catalog of Shopify and WooCommerce stores. For Amazon and big retailers, Prisync or a similar tool is the better pick."),
    ],
    related=["competitor-price-monitoring"],
    free_tools=[],
)

# GovWin IQ (strategy v3: FOCUS tender alerts, written for small bid teams, no code) -----------------------------
S = "govwin-alternative"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-11-26", updated_text="26 November 2026",
    title="GovWin IQ Alternative for Small Bid Teams: Daily Tender Alerts for Cents",
    h1="GovWin alternative: daily tender alerts on your keywords for small bid teams",
    description="GovWin IQ is an annual, quote-based subscription. If you mainly need new tenders on your keywords every morning from SAM.gov, the EU, the UK, Canada and the World Bank, a daily alert costs about $0.60 a month. Honest comparison, real sample, no code.",
    lede="Deltek GovWin IQ is the heavyweight of government market intelligence: analyst research, forecasts, contract history and buyer contacts across US federal, state and local and Canadian markets, sold as an annual subscription on quote. Many small bid teams use only one part of it: a morning list of new tenders that match their keywords. That part costs cents.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You want new tenders on your keywords every morning</b>, from US federal (SAM.gov), the EU (TED), the UK, Canada and World Bank projects: a daily alert costs <b>about $0.60 a month</b>. <a href="../government-tender-alerts/">See how it works</a>.</li>
<li><b>You sell to US state and local government, or you need forecasts before solicitation, contract history, analyst reports and buyer contacts</b>: GovWin IQ (or GovSpend) is the right tool. Ours does none of that.</li>
</ul>

<h2>Side by side</h2>
{table(["", "GovWin IQ", "Pandapi tender alerts"], [
    ["Price", "No public price. Annual subscription, quoted by market, seats and modules (third-party estimates start around $5,000 a year)", "<b>about $0.60 a month</b> for a daily alert that finds about 10 new tenders a day"],
    ["US federal (SAM.gov)", "Yes", "Yes"],
    ["US state, local and education", "Yes (separate package)", "No"],
    ["Canada", "Yes (federal, provincial and local)", "Federal (CanadaBuys)"],
    ["EU (TED), UK (Contracts Finder, Find a Tender), World Bank", "Not its focus", "Yes, in the same list"],
    ["Daily email with only new tenders", "Yes", "Yes, by email, Slack or Google Drive"],
    ["Forecasts, contract history, buyer contacts, analyst research", "Yes", "No"],
    ["Contract and setup", "Annual contract, sales call", "No contract. Apify's free plan includes $5 of credit every month, no card"],
])}

<h2>A real example</h2>
<p>On 25 November 2026 we ran the alert for a cybersecurity firm (keywords: cybersecurity, cyber security, penetration testing). The email headline: <b>27 new tenders on your keywords, 4 closing within 7 days</b>. A few rows:</p>
{table(["Tender", "Buyer", "Where", "Deadline", "Value"], [
    ['<a href="https://ted.europa.eu/en/notice/-/detail/817289-2026">Provision of Cyber Security Services</a>', "Malta Information Technology Agency", "Malta · TED", "5 Jan 2027", "about $578,462"],
    ['<a href="https://ted.europa.eu/en/notice/-/detail/816280-2026">Renewal and support of the Darktrace cybersecurity platform</a>', "Tusla Child and Family Agency", "Ireland · TED", "8 Jan 2027", "about $6,561,000"],
    ['<a href="https://www.merx.com/public/solicitations/4207909153/abstract?language=EN">IT and OT Cybersecurity Source List</a>', "Defence Construction Canada", "Canada · CanadaBuys", "12 Jan 2027", "not published"],
    ['<a href="https://sam.gov/opp/5ed6173d3e954a7e824b7e2513930985/view">PCI DSS compliance validation, penetration testing and ASV scanning</a>', "US Army (W6QK ACC-APG)", "US · SAM.gov", "7 Dec 2026", "not published"],
])}
<p>Each row also has the notice type, days left, CPV or NAICS codes and a link to the official notice. <a href="../samples/cybersecurity-government-tenders/">Full sample report</a>, or the <a href="../samples/janitorial-cleaning-government-tenders/">cleaning services one</a> (43 new tenders the same morning).</p>
<p class="sources">Source: Apify run C0k3XcBWbtfQfCmah, dataset JGwiRk93bLCYuWRh3, 25 Nov 2026. Values are converted to US dollars from the currency the buyer published. Nothing here is made up.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Type your keywords (and words to exclude, countries or NAICS/CPV codes if you like) and your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. Every morning you get only the tenders you haven't seen.",
])}
<p>The <a href="../government-tender-alerts/">step-by-step guide with screenshots</a> also shows the Slack option.</p>

<h2>Want to see your own keywords first?</h2>
<p>Tell us your keywords and countries and we'll run a free sample report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>Where GovWin IQ is the better choice</h2>
<ul><li>You sell to US state, local or education buyers.</li><li>You want to hear about opportunities before the solicitation is published, from analyst research and forecasts.</li><li>You need past contract values, incumbents and buyer contacts to plan a bid.</li></ul>

<div class="card"><p><b>For developers:</b> the same feed is an API on Apify ({a('public-tenders-feed', S, 'Government Tenders API')}) with one schema for all six portals, plus webhooks, n8n and Make integrations. See also the <a href="../government-tenders-api/">developer guide</a>.</p></div>
{sources(("Deltek GovWin IQ", "https://www.deltek.com/en/govwin"), ("GovWin IQ for Canada", "https://www.deltek.com/en/government-contracting/govwin/canada"), ("Third-party GovWin pricing estimate (Tomba)", "https://tomba.io/blog/deltek-govwin-iq-pricing-reviews-pros-and-cons"), ("Apify pricing", "https://apify.com/pricing"), checked="26 November 2026")}
""",
    faq=[
        ("Is there a cheaper alternative to GovWin IQ?", "For daily alerts on new tenders, yes: a scheduled alert covering SAM.gov, TED, the UK, CanadaBuys and the World Bank costs about $0.60 a month for about 10 new tenders a day, inside Apify's free $5 monthly credit. For forecasts, state and local coverage and contract history, GovWin IQ or GovSpend are still the tools to compare."),
        ("How much does GovWin IQ cost?", "Deltek doesn't publish prices. It sells annual subscriptions quoted by market (federal, state and local, Canada), number of users and modules. Third-party estimates start around $5,000 a year."),
        ("Can I get government tender alerts for free?", "Yes. SAM.gov, TED and CanadaBuys each have free saved-search emails for their own portal. The alert here puts all of them in one email for about $0.60 a month, which Apify's free credit covers."),
        ("Does it cover US state and local bids?", "No. In the US it covers federal notices from SAM.gov."),
    ],
    related=["government-tender-alerts", "government-tenders-api"],
    free_tools=[],
    cta_line="<b>Tender alerts</b>: a daily alert with about 10 new tenders costs about $0.60 a month. Tenders filtered out or already sent are free, and Apify's free plan gives you $5 of credit every month.",
)

# Price2Spy (strategy v3: FOCUS price monitor, written for store owners, no code; real Black Friday changes) ------
S = "price2spy-alternative"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-11-27", updated_text="27 November 2026",
    title="Price2Spy Alternative for Shopify Competitors: Daily Price Alerts",
    h1="Price2Spy alternative: daily competitor price alerts for Shopify stores",
    description="Price2Spy no longer lists its plan prices publicly. If your competitors sell on Shopify or WooCommerce, daily price, stock and new-product alerts cost about $0.30 a month. Honest comparison with real Black Friday changes.",
    lede="Price2Spy is a mature price-monitoring tool for retailers and brands: it matches your products to competitors' pages on almost any site, including marketplaces, and adds repricing and MAP monitoring. Since spring 2026 it asks you to start a trial or contact sales instead of listing prices. If your competitors run on Shopify or WooCommerce and you just want an email when they cut prices, launch products or sell out, that costs a few cents a month.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>Your competitors sell on Shopify or WooCommerce</b>: paste their store links and get a daily list of what changed for <b>about $0.30 a month</b>, with no product matching. <a href="../competitor-price-monitoring/">See how it works</a>.</li>
<li><b>You compete on Amazon or marketplaces, or you need repricing, MAP checks or several price checks a day</b>: Price2Spy (or Prisync) is the better tool.</li>
</ul>

<h2>Side by side</h2>
{table(["", "Price2Spy", "Pandapi price alerts"], [
    ["Price", "Not listed publicly since spring 2026 (Starter and Basic were $39.95 and $157.95 a month before that); Premium on request; free trial", "<b>about $0.30 a month</b> for 3 stores of 100 products checked daily; unchanged products free"],
    ["How you set it up", "Import your products, then match each one to competitors' pages (Quick match, Automatch on higher tiers)", "Paste competitor store links; their whole catalog is watched"],
    ["A competitor launches a new product", "Not seen until it is matched", "In your next daily alert"],
    ["Price drops and increases, stock, new and removed products", "Yes (daily digest on Starter, instant alerts on Basic)", "Yes, by email, Slack or Google Drive"],
    ["Which sites", "Almost any website and marketplaces", "Shopify and WooCommerce stores only"],
    ["Repricing, MAP monitoring, dashboard", "Yes", "No"],
    ["Contract", "Monthly plans, sales contact for larger tiers", "None. Apify's free plan includes $5 of credit every month, no card"],
])}

<h2>A real example: Black Friday 2026</h2>
<p>We set up daily alerts on six well-known Shopify brands on 25 November and checked again on Black Friday morning, 27 November. This is what the second alert reported:</p>
{table(["Store", "What changed", "Example"], [
    ["Tentree", "Prices cut on <b>135 products</b> (median 12.5% off, up to 20%)", "Moray Sweater 148 to 118.40, 20% off"],
    ["Kylie Cosmetics", "Prices cut on <b>16 products</b> (median 30% off)", "Skin Tint Blurring Elixir $35 to $23.80, 32% off"],
    ["Rothy's", "Prices cut on <b>18 clogs</b> (16.8% off) and sizes sold out on 47 products", "The Cozy Clog $119 to $99"],
    ["SKIMS", "No price cuts; <b>33 items</b> sold out", "NikeSKIMS Waffle Racer sold out"],
    ["Allbirds", "No new cuts (it was already on sale); sizes sold out on 29 products", ""],
])}
<p>Every price row has the old price, the new price and the % change, with a link to the product. Prices are in each store's own currency. Full reports: <a href="../samples/sustainable-shoes-apparel-black-friday-prices/">shoes and apparel</a> and <a href="../samples/beauty-fashion-black-friday-prices/">beauty and fashion</a>.</p>
<p class="sources">Source: Apify runs AjuzoIwqz4ND0DFe5 (dataset xpm1HG3aKSMeH8R3r) and eHxVRcjll7YmXybW7 (dataset zicTv8e2t4qHNXHKc), 27 Nov 2026, compared with the 25 Nov baseline. Nothing here is made up.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Replace the example with your competitors' store links, one per line, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. Every morning you get only what changed.",
])}
<p>The <a href="../competitor-price-monitoring/">step-by-step guide with screenshots</a> also shows the Slack option.</p>

<h2>Want to see your own competitors first?</h2>
<p>Send us a competitor's store link and we'll run a free sample report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20price%20alerts&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>Where Price2Spy is the better choice</h2>
<ul><li>Your competitors sell on Amazon, eBay or sites that don't run on Shopify or WooCommerce.</li><li>You want repricing rules, MAP monitoring or up to 8 price checks a day.</li><li>A team needs a dashboard with your products matched to competitors' and an account manager.</li></ul>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Competitor Price Monitor')}), with webhooks, n8n and Make integrations and an MCP server for AI agents. See also our <a href="../prisync-alternative/">Prisync comparison</a>.</p></div>
{sources(("Price2Spy pricing tiers", "https://www.price2spy.com/pricing.html"), ("Price2Spy pricing history (PricingSaaS)", "https://pricingsaas.com/companies/price2spy"), ("Apify pricing", "https://apify.com/pricing"), checked="27 November 2026")}
""",
    faq=[
        ("Is there a cheaper alternative to Price2Spy?", "If your competitors run on Shopify or WooCommerce, yes: a scheduled price monitor on Apify costs about $0.30 a month for 3 stores of 100 products checked daily, inside Apify's free $5 monthly credit."),
        ("How much does Price2Spy cost?", "Price2Spy stopped listing plan prices publicly in spring 2026; you start a free trial or ask for a quote. Before that, its Starter plan was listed at $39.95 a month and Basic at $157.95 (checked 27 November 2026)."),
        ("Do I have to match my products to competitors' products?", "No. You paste a competitor's store link and every product in its catalog is watched. The daily alert lists price changes, new and removed products and stock changes."),
        ("Does it work on Amazon?", "No. It reads the public catalog of Shopify and WooCommerce stores. For Amazon and marketplaces, Price2Spy or Prisync is the better pick."),
    ],
    related=["prisync-alternative"],
    free_tools=[],
)

# SpyFu (strategy v3: FOCUS competitor ad alerts, written for marketers and small PPC teams, no code) -----------
S = "spyfu-alternative"
_TASK = "https://console.apify.com/create-task-from-example/6Xf915hfsjdfEU7BO"
page(
    slug=S, tool="google-ads-transparency-scraper", published="2026-11-28", updated_text="28 November 2026",
    title="SpyFu Free Alternative: See Every Google Ad a Competitor Runs",
    h1="SpyFu alternative: see every Google ad a competitor runs, and get told about new ones",
    description="SpyFu starts at $39 a month and estimates competitors' search ads from its own crawl. To see every ad a competitor runs on Google, straight from Google's Ads Transparency Center, with weekly new-ad alerts, pay a few cents a month. Honest comparison, real sample.",
    lede="SpyFu is a keyword research tool first: it shows which keywords a competitor bids on, estimated ad spend and years of search ad history, from its own crawl of Google results. If what you really want is simpler, \"what ads is this competitor running right now, and tell me when they launch a new one\", Google already publishes that in its Ads Transparency Center. A weekly alert on top of it costs a few cents a month.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You want to see a competitor's current Google ads</b> (Search, YouTube, Shopping, Maps and Play), with the ad text and the dates they were shown, and a weekly email when they start new ones: about <b>$0.40 for the first look at 3 competitors, then a few cents a month</b>. <a href="../see-competitors-google-ads/">See how it works</a>.</li>
<li><b>You need the keywords they bid on, estimated ad spend or SEO data</b>: SpyFu (or a similar keyword tool) is the right choice. Google's Transparency Center doesn't show keywords or spend, so we can't either.</li>
</ul>

<h2>Side by side</h2>
{table(["", "SpyFu", "Pandapi competitor ad alerts"], [
    ["Price", "Basic $39 a month ($29 billed yearly); Pro + AI $119 a month ($89 yearly), per third-party price trackers", "<b>$1.20 per 1,000 ads</b>: about $0.40 for a first look at 3 competitors, then a few cents a month"],
    ["Where the ads come from", "SpyFu's own crawl of Google search results", "Google's Ads Transparency Center (Google's own record of every ad)"],
    ["Ad formats", "Mainly search ads", "Text, image and video ads across Search, YouTube, Shopping, Maps and Play"],
    ["First and last shown dates", "History view by month", "Exact dates for every ad"],
    ["Email when a competitor starts new ads", "No", "Yes, weekly or daily, by email or Slack"],
    ["Keywords they bid on, estimated spend, SEO data", "Yes", "No"],
    ["Contract", "Monthly or yearly plan", "None. Apify's free plan includes $5 of credit every month, no card"],
])}

<h2>A real example</h2>
<p>On 26 November 2026 we ran the alert on <b>allbirds.com</b>, limited to 8 ads for the demo (Google lists several hundred for Allbirds). The email's first line: <b>"8 ads from 1 competitor, 1 started in the last 30 days."</b></p>
{table(["Ad", "Format", "First shown", "Last shown"], [
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR06808320902795624449">Allbirds: Comfortable, Sustainable Shoes &amp; Apparel</a> (the new one)', "Text (Search)", "12 Nov 2026", "26 Nov 2026"],
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR01031185956591370241">Video ad</a>', "Video (YouTube)", "20 Oct 2026", "26 Nov 2026"],
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR06883584947618054145">Image ad</a>', "Image", "17 Sep 2026", "26 Nov 2026"],
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR15179610838743908353">Video ad</a>', "Video (YouTube)", "29 Jan 2026", "26 Nov 2026"],
])}
<p>The 8 ads were 3 text, 2 image and 3 video ads, all still running. Each row links to the ad on Google, so you see the creative itself. On a weekly schedule, the next emails list only the ads that started or stopped.</p>
<p class="sources">Source: Apify run Fj3NmqYWFuM7Mem0e, dataset 1SWv069UJqBwhTQ84, 26 Nov 2026. Nothing here is made up.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Type your competitors' websites (for example <code>competitor.com</code>), one per line, and your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Weekly</b>, and add your task. Every week you get only the new and stopped ads.",
])}
<p>The <a href="../see-competitors-google-ads/">step-by-step guide with screenshots</a> also shows the Slack option.</p>

<h2>Want to see your own competitors first?</h2>
<p>Send us up to 3 competitor websites and we'll run a free sample report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20Google%20ads&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>Where SpyFu is the better choice</h2>
<ul><li>You want the keywords a competitor bids on and how much they likely spend.</li><li>You do SEO research too: rankings, backlinks, keyword ideas.</li><li>You want years of search ad history in one dashboard.</li></ul>
<p>The free way, for one competitor once: open <a href="https://adstransparency.google.com/">Google's Ads Transparency Center</a>, type the company's name and scroll. It has no alerts or export, which is what the tool above adds.</p>

<div class="card"><p><b>For developers:</b> the same tracker is an API on Apify ({a('google-ads-transparency-scraper', S, 'Competitor Google Ads Tracker')}), with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("SpyFu pricing", "https://www.spyfu.com/pricing"), ("SpyFu plans (CostBench, third party)", "https://costbench.com/software/seo-tools/spyfu/"), ("Google Ads Transparency Center", "https://adstransparency.google.com/"), ("Apify pricing", "https://apify.com/pricing"), checked="28 November 2026")}
""",
    faq=[
        ("Is there a free alternative to SpyFu?", "For seeing a competitor's ads, yes: Google's Ads Transparency Center is free to browse. For a weekly email with only new ads, a scheduled tracker costs a few cents a month inside Apify's free $5 monthly credit. For keyword and spend data there is no free equivalent."),
        ("How much does SpyFu cost?", "Third-party price trackers list Basic at $39 a month ($29 a month billed yearly) and Pro + AI at $119 a month ($89 billed yearly), checked 28 November 2026. SpyFu's own page has the current prices."),
        ("Can I see which keywords a competitor bids on?", "Not with this tool. Google's Transparency Center doesn't publish keywords, so you need a keyword tool like SpyFu for that."),
        ("Which ads does it find?", "Every ad Google lists for that advertiser in the Ads Transparency Center: text, image and video ads on Search, YouTube, Shopping, Maps and Play, with the first and last date each was shown."),
    ],
    related=["see-competitors-google-ads"],
    free_tools=[],
)

# Visualping (strategy v3: FOCUS competitor price alerts, for Shopify owners who tried page watchers) -----------
S = "visualping-alternative"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-11-29", updated_text="29 November 2026",
    title="Visualping Free Alternative for Competitor Prices: Whole Stores",
    h1="Visualping alternative for competitor prices: watch whole stores, not single pages",
    description="Visualping watches the pages you pick and emails you when anything on them changes. To get only price cuts, sell-outs and new products across a competitor's whole Shopify store, pay about $0.30 a month. Honest comparison, real Black Friday sample.",
    lede="Visualping is a good page watcher: pick a page, and it emails you when something on it changes. For competitor prices, that has two limits. You only see the pages you picked, so a new product or a sale on product 101 is missed, and 100 product pages is already a Business plan. If your competitors run on Shopify or WooCommerce, you can watch their whole store instead and get an email with only the price, stock and product changes.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>Your competitors sell on Shopify or WooCommerce</b> and you want a morning email with price cuts and increases, sold-out sizes and new products across their whole store: about <b>$0.30 a month</b> for 3 stores of 100 products. <a href="../competitor-price-monitoring/">See how it works</a>.</li>
<li><b>You want to watch any kind of page</b> (a pricing page, a terms page, a job board, a site that isn't Shopify), with screenshots and AI summaries: Visualping is the better tool, and its free plan covers 5 pages.</li>
</ul>

<h2>Side by side, for watching competitor prices</h2>
{table(["", "Visualping", "Pandapi competitor price alerts"], [
    ["Price", "Free: 5 pages, 150 checks a month. Personal from $14 a month (10 pages). Business from $140 a month ($100 billed yearly) for 200 pages", "<b>$0.50 per 1,000 products</b> on the first run, then <b>$1 per 1,000 changes</b>. About $0.30 a month for 3 stores of 100 products checked daily"],
    ["What it watches", "The pages you add, one by one", "Every product in each competitor's store"],
    ["New products and removed products", "Only if you watch a listing page", "Yes, listed in the email"],
    ["What the alert says", 'An email that the page changed, with a screenshot and an AI summary', "Old price, new price and % change; sold out and back in stock, size by size; new and removed products"],
    ["Banners, reviews and layout changes", "Can trigger alerts (you can tune them)", "Ignored. Only price, stock and product changes"],
    ["Works on", "Any website, including pages behind a login", "Shopify and WooCommerce stores only"],
    ["Contract", "Monthly or yearly plan", "None. Apify's free plan includes $5 of credit every month, no card"],
])}

<h2>A real example: Black Friday 2026</h2>
<p>We recorded six well-known stores on 25 November and checked them again on Black Friday morning, 27 November. Two results show what a page watcher would have missed:</p>
{table(["Store", "What changed", "With page watching"], [
    ["Tentree", "Prices cut on <b>135 products</b> overnight, median 12.5% off (Moray Sweater 148 to 118.40)", "You'd need 135+ watched pages to see it, a Business plan"],
    ["ColourPop", "<b>6 new products</b> (for example the Bright Nights palette, $74) and 4 back in stock", "New products aren't on your list yet, so no alert"],
    ["Kylie Cosmetics", "Prices cut on <b>16 products</b>, median 30% off (Skin Tint Blurring Elixir $35 to $23.80)", "Seen only if you picked those 16"],
])}
<p>Prices are in each store's own currency. That Black Friday email listed 977 changes across 6 stores (every size counts), so the day cost about $0.97. A normal day costs a few cents.</p>
<p class="sources">Source: Apify runs AjuzoIwqz4ND0DFe5 (dataset xpm1HG3aKSMeH8R3r) and eHxVRcjll7YmXybW7 (dataset zicTv8e2t4qHNXHKc), 27 Nov 2026, compared with the 25 Nov baseline. Nothing here is made up.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Replace the example with your competitors' store links, one per line, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>. The first run records today's prices.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. From the next morning you get only the changes.",
])}
<p>The <a href="../competitor-price-monitoring/">step-by-step guide with screenshots</a> also shows the Slack option.</p>

<h2>Want to see your own competitors first?</h2>
<p>Send us a competitor's store link and we'll run a free sample report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20price%20alerts&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>Where Visualping is the better choice</h2>
<ul><li>Your competitors aren't on Shopify or WooCommerce, or you watch Amazon listings.</li><li>You watch other kinds of pages too: pricing pages, terms, job boards, news.</li><li>You want screenshots of what changed, or need to log in before each check.</li></ul>
<p>The free way, for one competitor: watch their sale or "new arrivals" collection page on Visualping's free plan. You see when the list changes, but not which prices moved or by how much.</p>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Shopify Products Price Monitor')}), with webhooks, Google Sheets, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("Visualping pricing", "https://visualping.io/pricing"), ("Apify pricing", "https://apify.com/pricing"), checked="29 November 2026")}
""",
    faq=[
        ("Is there a free alternative to Visualping for competitor prices?", "Yes. Visualping's free plan covers 5 pages. To watch whole Shopify or WooCommerce stores, a daily price alert costs about $0.30 a month for 3 stores of 100 products, which Apify's free $5 monthly credit covers."),
        ("How much does Visualping cost?", "On its pricing page (checked 29 November 2026): free for 5 pages and 150 checks a month, Personal from $14 a month for 10 pages, Business from $140 a month ($100 billed yearly) for 200 pages."),
        ("Will I get alerts when only a banner or a review changes?", "No. The price alert compares product data, not the page, so it only reports price, stock and product changes."),
        ("Does it work on Amazon or non-Shopify stores?", "No, only Shopify and WooCommerce. For other sites, a page watcher like Visualping is the better fit."),
    ],
    related=["prisync-alternative", "price2spy-alternative"],
    free_tools=[],
)

# SAM.gov email alerts (strategy v3: FOCUS tender alerts, for small bid teams; free way first) -----------
S = "sam-gov-email-alerts"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-11-30", updated_text="30 November 2026",
    title="SAM.gov Email Alerts: Free Setup, Plus EU, UK and Canada Tenders",
    h1="SAM.gov email alerts: how to set them up for free, and get other countries in the same email",
    description="SAM.gov emails you new federal contract opportunities for free once you save a search and turn on Notify. Here are the steps, where they stop, and how to get SAM.gov, EU, UK and Canadian tenders in one morning email for about $0.60 a month.",
    lede="You don't need to pay anyone to get SAM.gov opportunities by email. Save a search, turn on Notify, and SAM.gov emails you when new notices match. It only covers US federal notices, though, and each saved search sends its own email. If you also bid in Europe, the UK or Canada, a single daily email can cover all of them.",
    body=f"""
<h2>The free way: SAM.gov Notify, step by step</h2>
{steps([
    'Sign in to <a href="https://sam.gov/">SAM.gov</a> (a free Login.gov account). You can search without signing in, but you need an account to get emails.',
    "Open <b>Contract Opportunities</b>, type your keywords, and add filters such as NAICS code, set-aside or place of performance.",
    "Click <b>Save Search</b> and give it a name.",
    "Go to <b>Saved Searches</b>, open the <b>Actions</b> menu next to your search, and choose <b>Notify</b>. To stop the emails later, choose <b>Stop Notify</b>.",
])}
<p>SAM.gov then emails you when new opportunities match that search. Make one saved search per product line, because each search has its own keywords and its own email.</p>

<h2>Where it stops</h2>
<ul>
<li><b>US federal only.</b> State and local bids, and tenders from other countries, are not on SAM.gov.</li>
<li><b>One email per saved search.</b> Three product lines means three emails, each in a different order.</li>
<li><b>No single deadline order.</b> A notice closing in 5 days can sit under one closing in 6 weeks.</li>
<li><b>Other countries need their own accounts:</b> TED for the EU, Contracts Finder and Find a Tender for the UK, CanadaBuys for Canada, each with its own search rules and email format.</li>
</ul>
<p>If you only bid on US federal work, SAM.gov Notify is all you need. Stop here.</p>

<h2>One email for SAM.gov and other countries</h2>
<p>Our tender alert checks SAM.gov, TED, Contracts Finder, Find a Tender, CanadaBuys and World Bank projects on your keywords and sends one email each morning, with only the tenders you haven't seen yet, soonest deadline first. EU tender titles are matched in every EU language, so "cleaning" also finds a Czech or French notice.</p>
{table(["", "SAM.gov Notify", "US bid alert services", "Pandapi tender alerts"], [
    ["Price", "Free", "About $49 to $199 a month (for example GovContractFinder, SamSearch)", "<b>about $0.60 a month</b> for a daily alert that finds about 10 new tenders a day"],
    ["US federal (SAM.gov)", "Yes", "Yes", "Yes"],
    ["US state and local bids", "No", "Some", "No"],
    ["EU, UK, Canada, World Bank", "No", "No", "Yes, in the same email"],
    ["One list sorted by deadline", "No (one email per saved search)", "Yes", "Yes"],
    ["Contract history, AI bid help", "No", "Some", "No"],
])}

<h2>A real example</h2>
<p>On 25 November 2026 we ran it for a cleaning company with the keywords cleaning, janitorial and custodial. The email's first line: <b>"43 new tenders on your keywords (US 15, GB 11, FR 5, DE 2, ES 2, CA 2, and 6 more countries), 4 closing within 7 days."</b></p>
{table(["Tender", "Where", "Deadline"], [
    ['<a href="https://www.find-tender.service.gov.uk/Notice/110668-2026">Cleaning services at Swansea City Bus Station</a> (about $914,188)', "UK, Find a Tender", "1 Dec 2026"],
    ['<a href="https://sam.gov/opp/4087c3ce712e4bfab1e3ec3ba2f7125a/view">Janitorial services (5 year)</a>', "US, SAM.gov", "1 Dec 2026"],
    ['<a href="https://sam.gov/opp/678bdb6d86354b7da1a692f3e13ebabe/view">Restroom janitorial, Snake River Canyon National Cemetery</a>', "US, SAM.gov", "3 Dec 2026"],
    ['<a href="https://sam.gov/opp/f6c1f22bd90845638e0aa3c1cac776a1/view">Janitorial services, Lincoln IL</a>', "US, SAM.gov", "7 Dec 2026"],
    ['<a href="https://ted.europa.eu/en/notice/-/detail/819902-2026">Cleaning services for the University of South Bohemia, 2027 to 2031</a> (title in Czech)', "Czech Republic, TED", "10 Dec 2026"],
])}
<p>15 of the 43 came from SAM.gov. The other 28 came from portals that SAM.gov Notify doesn't cover. See the <a href="../government-tender-alerts/">full setup guide</a>.</p>
<p class="sources">Source: Apify run SKtyiep33tdIfBvfw, dataset VQnIXuPyecKwqeAed, 25 Nov 2026. Nothing here is made up.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Type your keywords (for example <code>cleaning services, janitorial, custodial</code>) and your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>. About a minute later the first report is in your inbox.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. From then on you get only new notices.",
])}

<h2>Not sure your keywords will find anything?</h2>
<p>Tell us your keywords and countries and we'll send you a free sample report: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<div class="card"><p><b>For developers:</b> the same feed is an API on Apify ({a('public-tenders-feed', S, 'Government Tenders API')}), with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("SAM.gov", "https://sam.gov/"), ("SAM.gov saved searches (GSA Schedule Services knowledge base)", "https://www.gsascheduleservices.com/kb/sam/how-do-i-save-my-contract-opportunities-search-in-sam-gov.md"), ("GovContractFinder alerts", "https://govcontractfinder.com/alerts"), ("Apify pricing", "https://apify.com/pricing"), checked="30 November 2026")}
""",
    faq=[
        ("Are SAM.gov email alerts free?", "Yes. Saved searches and Notify emails are free with a SAM.gov account. You never need to pay a third party to see federal opportunities."),
        ("How do I stop SAM.gov emails?", "Go to Saved Searches, open the Actions menu next to the search and choose Stop Notify. The saved search stays; only the emails stop."),
        ("Does SAM.gov send state and local bids?", "No. SAM.gov covers US federal opportunities. State and local bids are on each state's own portal or in paid services."),
        ("Can I get EU, UK and Canadian tenders in the same email?", "Yes, with a daily tender alert that checks SAM.gov, TED, Contracts Finder, Find a Tender, CanadaBuys and the World Bank. It costs about $0.60 a month for about 10 new tenders a day, within Apify's free $5 monthly credit."),
    ],
    related=["govwin-alternative", "sam-gov-api-alternative"],
    free_tools=[],
    cta_line="<b>Tender alerts</b>: a daily alert with about 10 new tenders costs about $0.60 a month. Tenders filtered out or already sent are free, and Apify's free plan gives you $5 of credit every month.",
)

# Export Google Ads Transparency Center (strategy v3: FOCUS competitor ad alerts, marketers who want a spreadsheet) -----------
S = "export-google-ads-transparency-center"
_TASK = "https://console.apify.com/create-task-from-example/6Xf915hfsjdfEU7BO"
page(
    slug=S, tool="google-ads-transparency-scraper", published="2026-12-01", updated_text="1 December 2026",
    title="Export Google Ads Transparency Center Data to Excel or Google Sheets",
    h1="Export a competitor's ads from Google Ads Transparency Center to a spreadsheet",
    description="Google's Ads Transparency Center shows every ad a company runs, but has no export button. Here are the free ways (browser extensions) and a no-code export to Excel, CSV or Google Sheets with first and last shown dates, from $1.20 per 1,000 ads.",
    lede="Google's Ads Transparency Center lists every ad an advertiser runs on Search, YouTube, Shopping, Maps and Play, with the dates each one was shown. What it doesn't have is a download button. To compare competitors, count their video ads or see which ads ran all year, you need the list in a spreadsheet.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>A few dozen ads, once</b>: a free browser extension can copy what's on the page into a CSV. Free plans cap how many ads you get a day.</li>
<li><b>Every ad of several competitors, in Excel or Google Sheets, kept up to date</b>: a no-code export costs <b>$1.20 per 1,000 ads</b>, so about $0.40 for a first look at 3 competitors. <a href="../see-competitors-google-ads/">See how it works</a>.</li>
</ul>

<h2>The free ways</h2>
{steps([
    'By hand: open <a href="https://adstransparency.google.com/">adstransparency.google.com</a>, type the company name, and copy each ad into a sheet. It works for 10 ads, not for 300.',
    "A browser extension: several add a CSV button to the Transparency Center (for example Ads Insight Pro, AdLens, and Google Ads Transparency Center Data Extractor). Their free plans have daily limits, roughly 20 to 100 ads a day according to their store listings, and you run them by hand each time.",
])}

<h2>Side by side</h2>
{table(["", "Copy by hand", "Free browser extensions", "Pandapi ad export"], [
    ["Price", "Free", "Free with daily limits, paid plans for more", "<b>$1.20 per 1,000 ads</b>, no subscription"],
    ["Several competitors in one sheet", "Slow", "One page at a time", "Yes, one domain or name per line"],
    ["First shown, last shown, days running", "Copy each date", "Varies by extension", "Yes, for every ad"],
    ["Format (text, image, video) and a link to each ad", "Yes", "Usually", "Yes"],
    ["Runs on a schedule, emails only new ads", "No", "No", "Yes, weekly or daily"],
    ["Google Sheets", "Paste it in", "Download, then import", "Yes, through Apify's Google Sheets integration"],
])}

<h2>A real export</h2>
<p>On 26 November 2026 we exported <b>allbirds.com</b>, limited to 8 ads for the demo (Google lists several hundred for Allbirds). Each row in the sheet:</p>
{table(["Format", "First shown", "Last shown", "Days running"], [
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR01862186502583222273">Text: "Allbirds Comfortable Shoes, Shoes Made To Move"</a>', "12 Feb 2026", "26 Nov 2026", "263"],
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR15179610838743908353">Video (YouTube)</a>', "29 Jan 2026", "26 Nov 2026", "158"],
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR03339972392792358913">Text: "Allbirds Comfortable"</a>', "20 Jul 2026", "26 Nov 2026", "125"],
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR06883584947618054145">Image</a>', "17 Sep 2026", "26 Nov 2026", "68"],
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR06808320902795624449">Text: "Allbirds: Comfortable, Sustainable Shoes &amp; Apparel"</a>', "12 Nov 2026", "26 Nov 2026", "14"],
])}
<p>The 8 ads were 3 text, 2 image and 3 video ads, all still running. The text ad that ran for 263 days is a good hint at one of their best performers: advertisers rarely keep paying for an ad that doesn't work. Text ads also come with the headline and description read from the ad, so you can sort and search them.</p>
<p class="sources">Source: Apify run Fj3NmqYWFuM7Mem0e, dataset 1SWv069UJqBwhTQ84, 26 Nov 2026. Nothing here is made up.</p>

<h2>Export it in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Type your competitors' websites (for example <code>competitor.com</code>), one per line. Click <b>Save &amp; Start</b>.",
    "When the run finishes, click <b>Export</b> and choose Excel or CSV. For Google Sheets, add the Google Sheets integration on the task, and every run fills your sheet.",
])}
<p>To get told about new ads, add a weekly schedule and your email in <b>Email me the report at</b>: the <a href="../see-competitors-google-ads/">step-by-step guide</a> shows where to click.</p>

<h2>Want to see your own competitors first?</h2>
<p>Send us up to 3 competitor websites and we'll export their ads for you, free: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20Google%20ads&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>What the export can't show</h2>
<p>Google's Transparency Center doesn't publish keywords, spend, clicks or impressions for commercial ads, so no export of it can either. For keyword and spend estimates, use a keyword tool like SpyFu (see our <a href="../spyfu-alternative/">SpyFu comparison</a>).</p>

<div class="card"><p><b>For developers:</b> the same export is an API on Apify ({a('google-ads-transparency-scraper', S, 'Competitor Google Ads Tracker')}), with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("Google Ads Transparency Center", "https://adstransparency.google.com/"), ("Ads Insight Pro (Chrome Web Store)", "https://chromewebstore.google.com/detail/ads-insight-pro/dioeoalmcoaochdaapkaeoaaeghhkakd"), ("Google Ads Transparency Center Data Extractor (Chrome Web Store)", "https://chromewebstore.google.com/detail/google-ads-transparency-c/nejgahcmfhmjddljfeeaipgabfangcnb"), ("Apify pricing", "https://apify.com/pricing"), checked="1 December 2026")}
""",
    faq=[
        ("Can you download data from Google Ads Transparency Center?", "Not from Google's site: it has no export button. A browser extension can copy a page to CSV, and a scheduled export can put every ad of several advertisers into Excel, CSV or Google Sheets."),
        ("Is it free?", "The browser extensions have free daily limits. Our export costs $1.20 per 1,000 ads, and Apify's free plan includes $5 of credit every month, so a first look at a few competitors costs nothing out of pocket."),
        ("Does the export include keywords or ad spend?", "No. Google doesn't publish them for commercial ads, so no Transparency Center export has them."),
        ("Which ads does it include?", "Every ad Google lists for that advertiser: text, image and video ads on Search, YouTube, Shopping, Maps and Play, with first and last shown dates and a link to each ad."),
    ],
    related=["spyfu-alternative", "see-competitors-google-ads"],
    free_tools=[],
)

# Tutorial backfill (12-01 monthly review: Hashnode blocked, tutorials live on our site): competitor prices -----------
S = "track-competitor-prices-shopify-free"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-12-01", updated_text="1 December 2026",
    title="How to Track Competitor Prices on Shopify for Free (2026)",
    h1="How to track competitor prices on Shopify for free",
    description="Get an email when a competitor's Shopify store cuts prices, sells out or adds products. The free manual way, where it breaks, and a no-code daily alert, with real Black Friday numbers.",
    lede="If your competitors run on Shopify or WooCommerce, which most direct-to-consumer brands do, you don't need a $99-a-month price tool. You can check a few product pages by hand for free, or set up a daily email that lists every price cut, sell-out and new product across their whole store. For three stores of about 100 products, that costs about $0.30 a month, and Apify's free monthly credit covers it.",
    body=f"""
<h2>The free manual way</h2>
{steps([
    "Make a list of 10 to 20 products you compete with directly, in a spreadsheet: product, competitor, link, price.",
    'Once a week, open each link and update the price column. Add a column for "in stock".',
    "For the products that matter most, use a page-change watcher. Tools like Visualping, Distill.io or a free Shopify app (GJ Price Tracker's free tier watches 5 products) email you when one page changes.",
])}
<p>A tip that saves time: every Shopify store publishes its catalog at <code>store-address.com/products.json</code>. Open it in your browser and you see the prices of up to 30 products at a time, without clicking through the shop.</p>

<h2>Where it breaks</h2>
<ul>
<li><b>You only see the products you picked.</b> When a competitor launches a new product or a bundle, it isn't on your list.</li>
<li><b>Sales move faster than a weekly check.</b> On Black Friday, one store below cut 135 products overnight.</li>
<li><b>Variants hide the real story.</b> A product can stay in stock while every popular size sells out.</li>
<li><b>Page watchers alert on everything.</b> A banner or a review count changing triggers an email too, so people stop reading them.</li>
</ul>
<p>For a handful of products and one competitor, the spreadsheet is enough. Stop here.</p>

<h2>The free no-code way: one email a day, whole stores</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works). It\'s free, with $5 of credit every month and no card.',
    "Paste your competitors' store links, one per line. Shopify or WooCommerce is detected for you.",
    "Type your email in <b>Email me the report at</b> and click <b>Save &amp; Start</b>. The first run records today's prices.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, add your task, then <b>Save</b> and <b>Enable</b>. From the next morning you get only the changes.",
])}
<p>Slack works too: the <a href="../competitor-price-monitoring/">setup guide</a> shows the two extra clicks.</p>

<h2>What it caught on Black Friday 2026</h2>
<p>We set up alerts on six well-known Shopify brands on 25 November. The Black Friday morning email (27 November) said:</p>
{table(["Store", "What changed", "Example"], [
    ["Tentree", "Prices cut on <b>135 products</b>, median 12.5% off, up to 20%", "Moray Sweater 148 to 118.40"],
    ["Kylie Cosmetics", "Prices cut on <b>16 products</b>, median 30% off", "Skin Tint Blurring Elixir $35 to $23.80"],
    ["Rothy's", "<b>18 clogs</b> cut 16.8%, and sizes sold out on 47 products", "The Cozy Clog $119 to $99"],
    ["SKIMS", "No price cuts, <b>33 items</b> sold out", "NikeSKIMS Waffle Racer sold out"],
    ["Allbirds", "No new cuts (already on sale), sizes sold out on 29 products", ""],
    ["ColourPop", "6 new products, 4 back in stock", ""],
])}
<p>Prices are in each store's own currency. Three coffee roasters we watched the same way didn't move their prices at all, which is also worth knowing.</p>
<p class="sources">Source: Apify runs AjuzoIwqz4ND0DFe5 (dataset xpm1HG3aKSMeH8R3r) and eHxVRcjll7YmXybW7 (dataset zicTv8e2t4qHNXHKc), 27 Nov 2026, compared with the 25 Nov baseline. Nothing here is made up.</p>

<h2>What it costs</h2>
<ul>
<li><b>First run:</b> $0.50 per 1,000 products, to record today's prices.</li>
<li><b>After that:</b> $1 per 1,000 changes. Products that didn't change are free.</li>
<li><b>A normal month</b> for 3 stores of about 100 products checked daily: <b>about $0.30</b>.</li>
<li><b>A big sale day costs more:</b> the Black Friday email for the three apparel stores listed 854 changes (every size counts), so that day cost about $0.85.</li>
</ul>

<h2>Get a free sample report first</h2>
<p>Send us one competitor's store link and we'll run a free sample report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20price%20alerts&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>How the options compare</h2>
{table(["", "Spreadsheet + weekly check", "Page watchers and free Shopify apps", "Pandapi price alerts", "Prisync"], [
    ["Price", "Free", "Free for a few pages, then paid", "About $0.30 a month (3 stores x 100 products)", "$99 a month for 100 products"],
    ["Whole store, new products included", "No", "No", "Yes", "No (you add each product)"],
    ["Sizes and stock", "By hand", "Some", "Yes, per variant", "Yes"],
    ["Amazon and marketplaces", "By hand", "Some", "No", "Yes"],
    ["Repricing, dashboard", "No", "No", "No", "Yes"],
])}
<p>If you compete on Amazon or need repricing rules, Prisync is the better tool (see our <a href="../prisync-alternative/">Prisync comparison</a>). If your competitors sell on Shopify or WooCommerce and you want a morning email, the alert above does it for cents.</p>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Shopify Products Price Monitor')}), with webhooks, Google Sheets, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("Prisync pricing", "https://prisync.com/pricing/"), ("Apify pricing", "https://apify.com/pricing"), checked="1 December 2026")}
""",
    faq=[
        ("Is it allowed to track a competitor's prices?", "Yes. Prices on a public store are public. The alert reads the same public catalog every Shopify and WooCommerce store publishes for browsers and search engines, slowly, and without logging in."),
        ("How do I know if a competitor uses Shopify?", "Add /products.json to their store address. If you see a page of product data, it's Shopify."),
        ("Can I see the price history?", "Yes. Each change row carries the product's past prices and the lowest and highest price seen. Download any run as Excel or CSV."),
        ("Does it work on Amazon?", "No. For Amazon, use a tool built for marketplaces."),
    ],
    related=["prisync-alternative", "visualping-alternative", "price2spy-alternative"],
    free_tools=[],
)

# Tutorial (Fri 12-04 slot, run early at the owner's request): competitor Google Ads spend, honest answer -----------
S = "competitor-google-ads-spend"
_TASK = "https://console.apify.com/create-task-from-example/6Xf915hfsjdfEU7BO"
page(
    slug=S, tool="google-ads-transparency-scraper", published="2026-12-01", updated_text="1 December 2026",
    title="How to See What Competitors Spend on Google Ads (Free Ways, 2026)",
    h1="How to see what a competitor spends on Google Ads, and what you can know for free",
    description="Google doesn't publish what a business spends on ads, so every spend number is an estimate. Here is what you can see for free (every ad they run, how long each runs, the keyword cost), what paid tools estimate, and a weekly alert on new ads for cents.",
    lede="Short answer: nobody can see a competitor's real Google Ads budget. Google publishes spend only for political ads. Every number you see elsewhere is an estimate. What you can see for free is often more useful: every ad they run, when each one started, how long they keep it, and what the keywords they likely bid on cost.",
    body=f"""
<h2>What you can see for free</h2>
{steps([
    'Every ad they run: open <a href="https://adstransparency.google.com/">Google\'s Ads Transparency Center</a>, type the company name, and you see their text, image and video ads on Search, YouTube, Shopping, Maps and Play, with the first and last date each was shown.',
    "How hard they push: count the ads running now and check how long each has run. Ten ads running for months points to a steady budget; one ad that started last week points to a test. Advertisers rarely keep paying for an ad that doesn't work, so the longest-running ads are usually their best.",
    "What the clicks cost: in Google Keyword Planner (free with a Google Ads account), type the keywords you think they target. It shows a low and high bid range per keyword and the monthly searches, so you can price their likely traffic.",
])}

<h2>Where the free way stops</h2>
<ul>
<li><b>No spend, no impressions, no keywords.</b> The Transparency Center doesn't publish them for commercial ads.</li>
<li><b>No alerts and no export.</b> You see a competitor's new campaign only if you happen to look that week.</li>
<li><b>Several competitors means a lot of scrolling.</b> Counting ads and dates by hand doesn't scale past one or two.</li>
</ul>

<h2>Paid estimates, and how to read them</h2>
<p>Tools like SpyFu (from $39 a month, per third-party price trackers) and Semrush estimate a competitor's monthly budget from their own crawl of Google results: which keywords showed the ad, times an estimated cost per click. They're useful for direction and comparison ("they spend about twice what we do"), not as a real number. If the budget question decides real money, treat the estimate as a range.</p>

<h2>The cheap way: a weekly email with their new ads</h2>
<p>Our tracker reads the Transparency Center for you, puts every ad with its dates in a sheet, and emails you only the ads that started or stopped since last week.</p>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Type your competitors' websites, one per line, and your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Weekly</b>, and add your task.",
])}

<h2>A real example</h2>
<p>On 26 November 2026 we ran it on <b>allbirds.com</b>, limited to 8 ads for the demo (Google lists several hundred for Allbirds). The first line of the email: <b>"8 ads from 1 competitor, 1 started in the last 30 days."</b></p>
{table(["What we saw", "What it suggests"], [
    ["A text ad running since 12 Feb 2026 (263 days)", "A proven ad they keep paying for"],
    ["3 of 8 ads are YouTube videos, two running since September", "A steady video budget, not just search"],
    ['One new text ad from 12 Nov 2026, "Comfortable, Sustainable Shoes &amp; Apparel"', "A new message tested before the holidays"],
])}
<p class="sources">Source: Apify run Fj3NmqYWFuM7Mem0e, dataset 1SWv069UJqBwhTQ84, 26 Nov 2026. Nothing here is made up.</p>

<h2>What it costs</h2>
<p>$1.20 per 1,000 ads. A first look at 3 competitors costs about $0.40, then a weekly alert costs a few cents a month. Apify's free plan includes $5 of credit every month.</p>

<h2>Want to see your own competitors first?</h2>
<p>Send us up to 3 competitor websites and we'll run a free sample report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20Google%20ads&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<div class="card"><p><b>For developers:</b> the same tracker is an API on Apify ({a('google-ads-transparency-scraper', S, 'Competitor Google Ads Tracker')}), with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("Google Ads Transparency Center", "https://adstransparency.google.com/"), ("Google Keyword Planner", "https://ads.google.com/home/tools/keyword-planner/"), ("SpyFu plans (CostBench, third party)", "https://costbench.com/software/seo-tools/spyfu/"), ("Apify pricing", "https://apify.com/pricing"), checked="1 December 2026")}
""",
    faq=[
        ("Can I see exactly how much a competitor spends on Google Ads?", "No. Google publishes spend only for political ads. Every tool that shows a commercial advertiser's budget is estimating."),
        ("What is the best free way to size up a competitor's Google Ads?", "Count their running ads and how long each has run in the Ads Transparency Center, then price their likely keywords in Keyword Planner."),
        ("Are SpyFu's budget estimates accurate?", "They're estimates from SpyFu's own crawl of search results. Use them to compare competitors, not as a real budget."),
        ("How do I know when a competitor launches a new Google ad?", "Google doesn't send alerts. A weekly tracker on the Transparency Center emails you the ads that started or stopped, for a few cents a month."),
    ],
    related=["spyfu-alternative", "export-google-ads-transparency-center", "see-competitors-google-ads"],
    free_tools=[],
)

# Distill.io (strategy v3: FOCUS competitor price alerts, for Shopify owners who tried a page-watcher extension) -----------
S = "distill-io-alternative"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-12-02", updated_text="2 December 2026",
    title="Distill.io Alternative for Competitor Prices: Whole Stores, Cents",
    h1="Distill.io alternative for competitor prices: watch whole stores, not single pages",
    description="Distill.io watches the pages or page parts you pick, free in your browser and from $15 a month in the cloud. To get every price cut, sell-out and new product across a competitor's whole Shopify store in one email, pay about $0.30 a month. Honest comparison, real Black Friday sample.",
    lede="Distill.io is a good page watcher: select the price on a product page, and it alerts you when it changes. Its browser extension is free and checks as often as you like while your computer is on. For competitor prices it has two limits: you only see the products you picked, and the free plan runs just 5 monitors in the cloud and sends 30 emails a month. If your competitors run on Shopify or WooCommerce, you can watch their whole store instead and get one email with only the price, stock and product changes.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>Your competitors sell on Shopify or WooCommerce</b> and you want one morning email with price cuts and increases, sold-out sizes and new products across their whole store: about <b>$0.30 a month</b> for 3 stores of 100 products. <a href="../competitor-price-monitoring/">See how it works</a>.</li>
<li><b>You watch a handful of pages on any kind of site</b>, need checks every few minutes (a restock drop, a ticket page), or the site isn't Shopify: Distill.io is the better tool, and its free browser extension may be all you need.</li>
</ul>

<h2>Side by side, for watching competitor prices</h2>
{table(["", "Distill.io", "Pandapi competitor price alerts"], [
    ["Price", "Free: 25 monitors, only 5 in the cloud (every 6 hours), 30 email alerts a month. Starter $15 a month (50 monitors), Professional $35 a month (150), Flexi from $80 a month (500+). 20% off billed yearly", "<b>$0.50 per 1,000 products</b> on the first run, then <b>$1 per 1,000 changes</b>. About $0.30 a month for 3 stores of 100 products checked daily"],
    ["What it watches", "The pages or page parts you add, one monitor each", "Every product in each competitor's store"],
    ["New products and removed products", "Only if you watch a listing page", "Yes, listed in the email"],
    ["What the alert says", "That the selected text changed, with the old and new text", "Old price, new price and % change; sold out and back in stock, size by size; new and removed products"],
    ["Runs when your computer is off", "Cloud monitors only (5 on the free plan)", "Yes, it runs in the cloud"],
    ["How often", "Every few seconds in your browser, every 6 hours to 2 minutes in the cloud by plan", "Once a day or once a week (your schedule)"],
    ["Works on", "Any website, including pages behind a login", "Shopify and WooCommerce stores only"],
    ["Contract", "Monthly or yearly plan", "None. Apify's free plan includes $5 of credit every month, no card"],
])}
<p>The math for 100 competitor products: on Distill.io that's 100 monitors, which means the Professional plan at $35 a month for cloud checks, or leaving your browser open all day on the free plan (and 30 email alerts a month would run out on a busy day).</p>

<h2>A real example: Black Friday 2026</h2>
<p>We recorded six well-known stores on 25 November and checked them again on Black Friday morning, 27 November. Two results show what watching single pages would have missed:</p>
{table(["Store", "What changed", "With page monitors"], [
    ["Tentree", "Prices cut on <b>135 products</b> overnight, median 12.5% off (Moray Sweater 148 to 118.40)", "You'd need 135+ monitors to see it, a paid plan"],
    ["ColourPop", "<b>6 new products</b> (for example the Bright Nights palette, $74) and 4 back in stock", "New products have no monitor yet, so no alert"],
    ["Kylie Cosmetics", "Prices cut on <b>16 products</b>, median 30% off (Skin Tint Blurring Elixir $35 to $23.80)", "Seen only if you picked those 16"],
])}
<p>Prices are in each store's own currency. That Black Friday email listed 977 changes across 6 stores (every size counts), so the day cost about $0.97. A normal day costs a few cents.</p>
<p class="sources">Source: Apify runs AjuzoIwqz4ND0DFe5 (dataset xpm1HG3aKSMeH8R3r) and eHxVRcjll7YmXybW7 (dataset zicTv8e2t4qHNXHKc), 27 Nov 2026, compared with the 25 Nov baseline. Nothing here is made up.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Replace the example with your competitors' store links, one per line, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>. The first run records today's prices.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. From the next morning you get only the changes.",
])}
<p>The <a href="../competitor-price-monitoring/">step-by-step guide with screenshots</a> also shows the Slack option. Brands that watch resellers for prices under their minimum can use the <a href="../map-price-monitoring/">MAP monitoring setup</a>.</p>

<h2>Want to see your own competitors first?</h2>
<p>Send us a competitor's store link and we'll run a free sample report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20price%20alerts&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>Where Distill.io is the better choice</h2>
<ul><li>Your competitors aren't on Shopify or WooCommerce, or you watch Amazon listings.</li><li>You need checks every few minutes, for example a restock or a limited drop.</li><li>You watch other kinds of pages too: pricing pages, terms, job boards, news.</li><li>You need to log in or click through a page before each check (Distill's macros).</li></ul>
<p>The free way, for one competitor: add their sale or "new arrivals" collection page to Distill's browser extension. You see when the list changes, but not which prices moved or by how much, and only while your browser is open.</p>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Shopify Products Price Monitor')}), with webhooks, Google Sheets, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("Distill.io pricing", "https://distill.io/pricing/"), ("Apify pricing", "https://apify.com/pricing"), checked="2 December 2026")}
""",
    faq=[
        ("Is there a free alternative to Distill.io for competitor prices?", "Yes. Distill's own free plan covers 5 cloud monitors and 30 email alerts a month. To watch whole Shopify or WooCommerce stores, a daily price alert costs about $0.30 a month for 3 stores of 100 products, which Apify's free $5 monthly credit covers."),
        ("How much does Distill.io cost?", "On its pricing page (checked 2 December 2026): free for 25 monitors (5 in the cloud) and 30 email alerts a month, Starter $15 a month, Professional $35 a month, Flexi from $80 a month, with 20% off billed yearly."),
        ("Do I need to keep my browser open?", "With Distill's free extension, yes, for local monitors. The store price alert runs in the cloud on a schedule, so your computer can be off."),
        ("Does it work on Amazon or non-Shopify stores?", "No, only Shopify and WooCommerce. For other sites, a page watcher like Distill.io is the better fit."),
    ],
    related=["visualping-alternative", "prisync-alternative", "track-competitor-prices-shopify-free"],
    free_tools=[],
)

# Domain / SSL expiry reminder tutorial (strategy v3: FOCUS domain-intelligence, for agencies, IT admins and site owners; free way first) -----------
S = "domain-ssl-expiry-reminder-free"
_TASK = "https://console.apify.com/create-task-from-example/HbeTglnLcJnVUOlc1"
page(
    slug=S, tool="domain-intelligence", published="2026-12-02", updated_text="2 December 2026",
    title="How to Get a Domain or SSL Expiry Reminder for Free (2026)",
    h1="How to get a reminder before a domain or SSL certificate expires, for free",
    description="Your registrar must remind you before a domain expires, and Let's Encrypt stopped sending certificate expiry emails in 2025. Here are the free ways to get both reminders, where they fail, and one weekly report for all your domains for about $0.30 a month.",
    lede="For one domain you own, the free reminders are enough: turn on auto-renew, keep your registrar email current, and add a free certificate monitor. They break when you look after many domains, for clients or across several registrars, because each reminder goes to whoever registered the domain. Below are the free steps, where they fail, and a weekly report that covers every domain and certificate in one email.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>Domain:</b> for .com, .net, .org and the other generic endings, ICANN requires your registrar to remind you about one month and one week before expiry, and again within 5 days after. Country endings (.ca, .co.uk, .fr) set their own rules. The reminder only helps if it reaches someone who still reads that inbox.</li>
<li><b>SSL certificate:</b> most hosts renew it for you. Let's Encrypt stopped its expiry emails on 4 June 2025, so if a renewal fails, nobody warns you unless you add a monitor. Red Sift's free Certificates Lite emails you for up to 250 certificates.</li>
<li><b>Many domains (an agency, an IT team):</b> one weekly report with every domain's expiry date, every certificate's expiry, and a plain list of problems costs about <b>$0.30 a month</b> for 50 domains. <a href="../domain-ssl-expiry-alerts/">See how it works</a>.</li>
</ul>

<h2>The free way, step by step</h2>
{steps([
    "At your registrar, turn on <b>auto-renew</b> for each domain and check that the card on file hasn't expired.",
    "Check that the registrant email is an inbox someone reads (a shared address like domains@ is safer than one person's). That's where the one-month and one-week reminders go.",
    'Look up the real expiry date on <a href="https://lookup.icann.org/">ICANN Lookup</a> (generic endings) or your country registry, and put a calendar reminder 30 days before it.',
    'For certificates, add your sites to a free certificate monitor such as <a href="https://redsift.com/pulse-platform/certificates-lite">Red Sift Certificates Lite</a>, or click the padlock in your browser to see the expiry date and add it to your calendar.',
])}

<h2>Where the free way breaks</h2>
<ul>
<li><b>Reminders go to the wrong person.</b> A domain registered by a former employee, a freelancer or the client sends its reminders there.</li>
<li><b>Many registrars, many logins.</b> Fifty client domains can sit at ten registrars, each with its own email format.</li>
<li><b>Auto-renew fails quietly.</b> An expired card or a moved DNS record stops a renewal, and the first sign is a site that's down or email that bounces.</li>
<li><b>Certificates renew more often every year.</b> The CA/Browser Forum is cutting the longest a certificate can last: 200 days from March 2026, 100 days from March 2027 and 47 days from March 2029. More renewals mean more chances for one to fail.</li>
<li><b>Fake reminders.</b> "Domain expiry alert: action required" is a common phishing email. A check that reads the registry tells you the real date, so you know whether a reminder is genuine.</li>
</ul>
<p>If you own one or two domains at one registrar, the free steps above are enough. Stop here.</p>

<h2>One weekly report for every domain and certificate</h2>
<p>Paste all the domains you look after. Each week you get one row per domain with the domain expiry date, the certificate expiry date, the registrar and the email security setup, plus a plain list of problems such as "Domain expires in 47 days". With <b>Only changes since my last run</b> on, you hear about a domain when it enters its warning window, again in its last week, and on the day it expires, not every week.</p>

<h3>A real report</h3>
<p>Our run on 26 November 2026 on three well-known domains:</p>
{table(["Domain", "Domain expires", "Certificate expires", "Problems found"], [
    ["wikipedia.org", "13 Jan 2027 (<b>47 days</b>), MarkMonitor", "2 Jan 2027 (37 days), Let's Encrypt", "Domain expires in 47 days"],
    ["github.com", "9 Oct 2028 (683 days), MarkMonitor", "27 Jan 2027 (62 days), Sectigo", "none"],
    ["bbc.co.uk", "13 Dec 2034 (2,938 days)", "24 Jan 2027 (58 days), GlobalSign", "none"],
])}
<p>Nothing is wrong with Wikipedia: large sites renew each year, and its Let's Encrypt certificate renews about every two months. It shows how often these dates come round. Even with an 8-year domain, the BBC's certificate is under 60 days from expiry.</p>
<p class="sources">Source: Apify run f6OUu9Yx2J7F7v97w (dataset vznclBf5HreYZvMjN), 26 Nov 2026. Domain dates come from each registry's official RDAP service, certificate dates from each site's live certificate. Nothing here is made up.</p>

<h3>Set it up in 3 minutes, no code</h3>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Replace the example domains with yours, one per line, and type the email you signed up with in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>. About a minute later you have the first report, soonest expiry first.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Weekly</b>, add your task, then <b>Save</b> and <b>Enable</b>. Quiet weeks send no email.",
])}
<p>For Slack, add Slack on the task's <b>Integrations</b> tab. The <a href="../domain-ssl-expiry-alerts/">setup guide</a> shows where to click.</p>

<h3>What it costs</h3>
<p>$1.50 per 1,000 domains checked, and unchanged domains are free in change mode. 50 client domains checked weekly come to <b>about $0.30 a month</b>, and 300 domains to about $1.95. Apify's free plan includes $5 of credit every month.</p>

<h2>Want to see your own domains first?</h2>
<p>Send us the domains you manage and we'll run the report once for free: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Domain%20and%20SSL%20expiry&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>How the options compare</h2>
{table(["", "Registrar reminders", "Red Sift Certificates Lite", "UptimeRobot", "Pandapi expiry report"], [
    ["Price", "free", "free, up to 250 certificates", "free plan checks uptime only; SSL and domain expiry need a paid plan", "about $0.30 a month for 50 domains weekly"],
    ["Domain expiry", "yes, for domains at that registrar", "no", "yes (paid)", "yes, any registrar, 1,200+ endings"],
    ["Certificate expiry", "no", "yes", "yes (paid)", "yes, in the same row"],
    ["SPF, DMARC, DKIM", "no", "no", "no", "yes"],
    ["Uptime checks every few minutes", "no", "no", "yes", "no"],
    ["Who gets the alert", "the registrant on file", "you", "you", "you, by email or Slack"],
])}
<p>If you also want to know within minutes when a site goes down, UptimeRobot is the better tool. If you want one weekly list of every renewal date and email-security problem across all your domains, the report above does it for cents.</p>

<div class="card"><p><b>For developers:</b> the same check is an API on Apify ({a('domain-intelligence', S, 'Domain Intelligence')}), with webhooks, Google Sheets, n8n and Make integrations and an MCP server for AI agents. It also tells you when a domain you want becomes available: <a href="../domain-availability-alert/">domain availability alerts</a>.</p></div>
{sources(("ICANN: Expired Registration Recovery Policy", "https://www.icann.org/resources/pages/registrant-about-errp-2018-12-07-en"), ("Let's Encrypt: expiration emails ended", "https://letsencrypt.org/2025/06/26/expiration-notification-service-has-ended/"), ("UptimeRobot: SSL monitoring", "https://help.uptimerobot.com/en/articles/11358746-monitor-ssl-certificate-expiration-errors-with-uptimerobot"), ("Apify pricing", "https://apify.com/pricing"), checked="2 December 2026")}
""",
    faq=[
        ("Will my registrar remind me before my domain expires?", "For generic endings like .com, .net and .org, yes: ICANN requires reminders about one month and one week before expiry, and within 5 days after. They go to the registrant email on file. Country endings follow their own registry's rules."),
        ("Does Let's Encrypt still email me before my certificate expires?", "No. Let's Encrypt ended its expiry emails on 4 June 2025 and recommends a third-party monitor, such as Red Sift Certificates Lite, which is free for up to 250 certificates."),
        ("Is a 'domain expiry alert, action required' email real?", "Often it's phishing. Check the real expiry date on ICANN Lookup or with a registry-based report, and renew only through your registrar's own site."),
        ("How much does a weekly expiry report cost?", "About $0.30 a month for 50 domains checked weekly ($1.50 per 1,000 checks, unchanged domains free in change mode), which Apify's free $5 monthly credit covers."),
    ],
    related=[],
    free_tools=[],
)

# Pricefy (Daily app factory 2026-12-03; Shopify Community thread 385312 asks for one; engine: price monitor 1.0.10 "your own store") ---
S = "pricefy-alternative"
_TASK = "https://console.apify.com/create-task-from-example/LiKeMLatNumtQPcO5"
_TASK_ALERTS = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-12-03", updated_text="3 December 2026",
    title="Pricefy Alternative for Shopify: Compare Prices Without Matching",
    h1="Pricefy alternative: see who sells your products for less, no manual matching",
    description="Pricefy's free plan has no price alerts and paid plans start at $49 a month. For Shopify and WooCommerce competitors, compare your prices on the products you both sell, matched by SKU, for cents a month.",
    lede="Pricefy is a popular price-monitoring tool for online stores: it matches your products to competitors' with AI, sends alerts and reprices, from $49 a month (its free plan covers 50 products but sends no change alerts). One complaint we found is about matching: a Shopify merchant wrote that Pricefy's Google-based matches were often wrong and that fixing 2,000 products across 5 competitors by hand was not worth it. If your competitors also run on Shopify or WooCommerce, there is a simpler way: products with the same SKU, or the same brand and name, are matched exactly, and you get the list of everything a competitor sells for less than you.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>Your competitors sell on Shopify or WooCommerce and stock the same brands as you</b>: add your store and theirs, and get a daily list of the products they sell for less, with both prices and the link, for <b>about $0.30 a month</b>. Nothing to match by hand.</li>
<li><b>You compete on Amazon, eBay or Google Shopping, need products matched to similar (not identical) ones, or want automatic repricing</b>: Pricefy (or Prisync) is the better tool.</li>
</ul>

<h2>Side by side</h2>
{table(["", "Pricefy", "Pandapi price alerts"], [
    ["Price", "Free for 50 products and 5 competitors, without change alerts. Alerts from Starter at $49 a month (100 products), Pro $99 (2,000), Business $189 (15,000)", "<b>about $0.30 a month</b> for 3 stores of 100 products checked daily; your own store is read free; unchanged products free"],
    ["Matching your products to theirs", "AI automatch, then you fix wrong matches", "Exact: same SKU (also when one store adds the size), or same brand and name. Unsure ones are skipped, never guessed"],
    ["A competitor launches a new product", "Not seen until it is matched", "In your next daily alert"],
    ["Price drops, stock, new and removed products", "Price change alerts on paid plans", "Yes, by email, Slack or Google Drive"],
    ["How often", "Once a day (Free), twice a day (paid)", "As often as you schedule it (daily is typical)"],
    ["Which sites", "Any website, Amazon, eBay, Google Shopping", "Shopify and WooCommerce stores only"],
    ["Repricing, MAP, dashboard", "Repricing from Pro, MAP from Business, dashboard", "MAP alerts yes (<a href='../map-price-monitoring/'>see how</a>); no repricing or dashboard"],
])}

<h2>A real example: who sells the same sneakers for less</h2>
<p>On 3 December 2026 we used the Pittsburgh shop Social Status as "your store" and compared it with Bodega and Extra Butter (1,000 products from each). <b>80 products</b> were the same in both stores, all matched by SKU with nothing done by hand. <b>15 were cheaper at a competitor</b>:</p>
{table(["Product", "Competitor", "Their price", "Your price", "Cheaper by"], [
    ["Nike Air Force 1 '07", "Bodega", "$57.50", "$115.00", "50%"],
    ["Air Jordan 4 Retro &quot;Birds of Paradise&quot; (women's)", "Bodega", "$132.00", "$220.00", "40%"],
    ["Air Jordan 1 Low OG &quot;Phantom and Pine Green&quot;", "Bodega", "$90.00", "$150.00", "40%"],
    ["Nike Air Max 95 Big Bubble Premium", "Bodega", "$108.00", "$180.00", "40%"],
    ["Air Jordan 13 Retro &quot;Flint&quot;", "Bodega", "$150.50", "$215.00", "30%"],
])}
<p>The other 60 matched products had the same price in both stores, and 5 were cheaper at Social Status. The email lists every cheaper product with a link to the competitor's page. With a daily schedule you get an email only when a competitor <b>newly</b> undercuts you, next to the usual price drops, sell-outs and new products.</p>
<p class="sources">Source: a local run of the same code as the Apify actor (version 1.0.10), 3 Dec 2026, public product feeds of socialstatuspgh.com, bdgastore.com and extrabutterny.com. Nothing here is made up.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Put your own store's link in <b>Your own store (compare prices)</b>, your competitors' store links in <b>Stores</b>, and your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. You get an email when a competitor newly sells one of your products for less.",
])}
<p>Only want to know what competitors change, without your own store? Use the <a href="{_TASK_ALERTS}">competitor price alert task</a> and the <a href="../competitor-price-monitoring/">step-by-step guide</a>.</p>

<h2>Want to see your own store first?</h2>
<p>Send us your store and one competitor and we'll run a free comparison for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Compare%20my%20prices&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>Where Pricefy is the better choice</h2>
<ul><li>Your competitors sell on Amazon, eBay, Google Shopping or sites that don't run on Shopify or WooCommerce.</li><li>You need products matched to similar ones, not only the same product (our matching needs the same SKU, or the same brand and name).</li><li>You want automatic repricing, two checks a day or a team dashboard.</li></ul>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Competitor Price Monitor')}): rows get <code>myPrice</code>, <code>priceVsMinePercent</code> and <code>cheaperThanMine</code>, with webhooks, n8n and Make integrations and an MCP server for AI agents. See also our <a href="../prisync-alternative/">Prisync</a> and <a href="../price2spy-alternative/">Price2Spy</a> comparisons.</p></div>
{sources(("Pricefy pricing", "https://www.pricefy.io/pricing"), ("Shopify Community: Competitor Price Spy similar to Pricefy", "https://community.shopify.com/t/competitor-price-spy-similar-to-pricefy/385312"), ("Apify pricing", "https://apify.com/pricing"), checked="3 December 2026")}
""",
    faq=[
        ("Is there a cheaper alternative to Pricefy?", "If your competitors run on Shopify or WooCommerce, yes: a daily price monitor on Apify costs about $0.30 a month for 3 stores of 100 products, inside Apify's free $5 monthly credit, and your own store is read for free."),
        ("How much does Pricefy cost?", "Pricefy lists a Free plan (50 products, 5 competitors, no change alerts), Starter at $49 a month (100 products), Pro at $99 (2,000), Business at $189 (15,000) and Enterprise at $499, 25% less billed yearly (checked 3 December 2026)."),
        ("Do I have to match my products to my competitors' products?", "No. Add your own store and products with the same SKU, or the same brand and name, are matched for you. When two of your products share a SKU or a name, that one is skipped, so a match is never a guess."),
        ("Does it work on Amazon or Google Shopping?", "No. It reads the public catalog of Shopify and WooCommerce stores. For Amazon, eBay and Google Shopping, Pricefy or Prisync is the better pick."),
    ],
    related=["prisync-alternative", "price2spy-alternative", "competitor-price-monitoring"],
    free_tools=[],
)

# Best Shopify competitor price tracker apps (strategy v3: FOCUS price monitor; honest roundup that names the free plans) -----------
S = "shopify-competitor-price-tracker"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-12-03", updated_text="3 December 2026",
    title="Shopify Competitor Price Tracker Apps: Free Plans Compared (2026)",
    h1="Shopify competitor price tracker apps: the free plans compared",
    description="Six ways to track competitor prices on Shopify, with what each free plan really covers: Snoopie, StoreSentry, PricePulse, njX Price Watch, Pricefy, and a daily email for about $0.30 a month. Prices checked 3 December 2026.",
    lede="Most competitor price trackers on the Shopify App Store have a free plan, but the free plans differ a lot: some watch a few product links, some watch whole stores, and one sends no alerts at all. Here is what each one covers for free, what the first paid plan costs, and which to pick for your case. We make one of the options, and we say where the others are the better choice.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You watch 1 or 2 competitors that sell on Shopify:</b> start free with StoreSentry (2 whole stores, daily) or our daily email (whole stores, about $0.30 a month for 3 stores, inside Apify's free credit).</li>
<li><b>Your competitors sell on Amazon or on sites that aren't Shopify:</b> pick a link-based tracker such as PricePulse, njX Price Watch or Pricefy, which read any product page you paste.</li>
<li><b>You want your own products matched to theirs and repriced automatically:</b> Pricefy does matching and repricing rules, from $49 a month.</li>
</ul>

<h2>The free plans side by side</h2>
{table(["App", "Free plan", "First paid plan", "What it watches"], [
    ["Snoopie", "Free plan listed: alerts on price changes and on added or removed products, by email, Slack or Discord", "see the listing", "Competitor Shopify stores and Amazon, down to collections"],
    ["StoreSentry", "2 competitor stores, daily catalog checks, email alerts", "$19 a month: 5 stores, hourly checks, price history", "Whole competitor catalogs"],
    ["PricePulse", "10 of your products against 30 competitor links, daily, in-app alerts only", "$19 a month: 100 products, email and Slack", "Links you match to your products, any site; Amazon on the $99 plan"],
    ["njX Price Watch", "5 competitor links, read once a day, one alert channel", "$9 a month: 100 links, twice a day", "Links you paste, any site, next to your own price"],
    ["Pricefy", "50 products, 5 competitors, daily, <b>no change alerts</b>", "$49 a month: 100 products, alerts", "Your products matched to competitors, with repricing"],
    ["Pandapi price alerts (runs on Apify, no app install)", "Apify's free $5 monthly credit covers about 3 stores of 100 products checked daily", "pay per use: $0.50 per 1,000 products on the first run, then $1 per 1,000 changes", "Every product in each competitor's Shopify or WooCommerce store"],
])}
<p class="sources">Plans as listed on each app's Shopify App Store page and on Pricefy's pricing page, checked 3 December 2026. StoreSentry, PricePulse and njX Price Watch launched in 2026 and have few or no reviews yet; Snoopie has 25 reviews (5.0) and Pricefy 71 (4.4).</p>

<h2>Links or whole stores: the choice that matters most</h2>
<p>Link-based trackers watch the exact product pages you add. That's precise, and it works on any site, but you only see the products you thought to add: a new product or a sale on the rest of the store is missed. Store-based trackers read the competitor's whole Shopify catalog every day, so new products, removed products and sell-outs show up without any setup, but they only work on Shopify (and, for ours, WooCommerce).</p>

<h2>A real example: what a whole-store check caught on Black Friday</h2>
{table(["Store", "What changed overnight (25 to 27 November 2026)"], [
    ["Tentree", "Prices cut on <b>135 products</b>, median 12.5% off (Moray Sweater 148 to 118.40)"],
    ["Kylie Cosmetics", "Prices cut on <b>16 products</b>, median 30% off (Skin Tint Blurring Elixir $35 to $23.80)"],
    ["ColourPop", "<b>6 new products</b> (for example the Bright Nights palette, $74) and 4 back in stock"],
])}
<p>A link-based free plan with 5 to 30 links would have shown a handful of these. That Black Friday email listed 977 changes across 6 stores (every size counts) and cost about $0.97; a normal day costs a few cents.</p>
<p class="sources">Source: Apify runs AjuzoIwqz4ND0DFe5 (dataset xpm1HG3aKSMeH8R3r) and eHxVRcjll7YmXybW7 (dataset zicTv8e2t4qHNXHKc), 27 Nov 2026, compared with the 25 Nov baseline. Prices are in each store's own currency.</p>

<h2>Set up the daily email in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Replace the example with your competitors' store links, one per line, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>. The first run records today's prices.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. From the next morning you get only the changes.",
])}
<p>Want to see which of your own products competitors sell for less? Add your store too: <a href="../pricefy-alternative/">compare your prices with competitors</a>. Brands watching resellers can use <a href="../map-price-monitoring/">MAP monitoring</a>.</p>

<h2>Want to see your own competitors first?</h2>
<p>Send us a competitor's store link and we'll run a free sample report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20price%20alerts&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>Which one to pick</h2>
<ul>
<li><b>One or two Shopify competitors, zero budget:</b> StoreSentry's free plan or our daily email. Try both on the same store and keep the email you prefer to read.</li>
<li><b>A few key products on Amazon or other sites:</b> njX Price Watch (5 links free, 100 for $9 a month) or PricePulse.</li>
<li><b>Hundreds of your own SKUs matched and repriced:</b> Pricefy or Prisync; they cost more but do the matching and pricing rules for you.</li>
<li><b>Several Shopify or WooCommerce competitors, one morning email, no subscription:</b> our price alerts.</li>
</ul>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Shopify Products Price Monitor')}), with webhooks, Google Sheets, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("Snoopie on the Shopify App Store", "https://apps.shopify.com/snoopie"), ("StoreSentry", "https://apps.shopify.com/storesentry-1"), ("PricePulse", "https://apps.shopify.com/pricepulse-3"), ("njX Competitor Price Watch", "https://apps.shopify.com/njx-competitor-price-watch"), ("Pricefy pricing", "https://www.pricefy.io/pricing"), ("Apify pricing", "https://apify.com/pricing"), checked="3 December 2026")}
""",
    faq=[
        ("Is there a free competitor price tracker for Shopify?", "Yes. StoreSentry watches 2 competitor stores daily for free, njX Price Watch 5 links, PricePulse 10 of your products against 30 links, and Snoopie lists a free plan. Pricefy's free plan has no change alerts. A daily whole-store email on Apify costs about $0.30 a month for 3 stores, inside Apify's free $5 credit."),
        ("Do I need to install an app on my store?", "For the Shopify apps, yes. The Apify price alert doesn't install anything: it reads competitors' public product feeds and emails you."),
        ("Can these track Amazon prices?", "Snoopie, Pricefy and PricePulse (on its $99 plan) mention Amazon. Store-based checks like StoreSentry and ours read Shopify (and, for ours, WooCommerce) stores only."),
        ("Will I get alerts for every small change?", "The daily email lists only real changes: price up or down with the %, sold out and back in stock, new and removed products. Unchanged products cost nothing."),
    ],
    related=["prisync-alternative", "distill-io-alternative", "track-competitor-prices-shopify-free"],
    free_tools=[],
)

# Shopify store best sellers (Daily app factory 2026-12-04; engine: price monitor 1.0.11 "Best sellers" on Shopify) ---
S = "shopify-store-best-sellers"
_TASK = "https://console.apify.com/create-task-from-example/xFGH2FNPouOhsum9R"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-12-04", updated_text="4 December 2026",
    title="See Any Shopify Store's Best Sellers: Free Way and Daily Alerts",
    h1="See any Shopify store's best sellers, and get told when a new one climbs",
    description="Shopify stores rank their own products by sales. See any store's best sellers for free, or get a daily email with its top 10 and what's climbing, for cents a month. Spy tools compared.",
    lede="Every Shopify store keeps a \"Best selling\" order of its products, worked out by Shopify from its sales. Many stores show it to anyone who asks, so you can see a competitor's best sellers without a spy tool. What you can't do by hand is watch it every day. This page shows the free way first, then a daily email that lists a store's top 10 and tells you when a new product climbs into it, next to its price drops, sell-outs and new launches.",
    body=f"""
<h2>The free way: one link</h2>
<p>Add <code>/collections/all?sort_by=best-selling</code> to the store's address, for example <code>www.deathwishcoffee.com/collections/all?sort_by=best-selling</code>, and open it in your browser. The products are listed from best seller down. For one collection, use its link instead of <code>/collections/all</code>, for example <code>/collections/mugs?sort_by=best-selling</code>.</p>
<p>This works on many Shopify stores, but not all: some stores don't have an \"all\" page, some build the list in your browser in a different order, and some hide it. It's also a snapshot. You won't know what changed since last week unless you write it down.</p>

<h2>A daily email with the top 10 and what's climbing</h2>
<p>Our monitor opens the same \"Best selling\" list for you every day and keeps the ranks. On 4 December 2026 it read Death Wish Coffee's list:</p>
{table(["Rank", "Product", "Price"], [
    ["1", "Dark Roast Coffee", "$19.99"],
    ["2", "Dark Roast Single-Serve Pods", "$14.99"],
    ["3", "Valhalla Java Odinforce Blend", "$15.99"],
    ["4", "Valhalla Java Single-Serve Pods", "$14.99"],
    ["5", "Dark Roast + Valhalla Java Bundle", "$35.98"],
    ["6", "Medium Roast Coffee", "$19.99"],
    ["7", "Pumpkin Chai Coffee", "$13.99"],
])}
<p>From the next day the email marks every product that entered the top 10 (\"Pumpkin Chai Coffee $13.99 (was #12)\" or \"(new)\") and lists what dropped out. A new best seller sends the email even on a day with no price change. The same email has the store's price drops and increases, items out of stock and back, and new and removed products.</p>
<p class="sources">Source: a local run of the same code as the Apify actor (version 1.0.11), 4 Dec 2026, on the public pages of deathwishcoffee.com. Of 20 large Shopify brands we tried that day, 10 showed their list (others build it in the browser or block automated visitors). When a store doesn't, the email says \"Best sellers: not shown\" and you still get its price and stock changes.</p>

<h2>Spy tools compared</h2>
{table(["", "Koala Inspector", "PPSPY", "ShopHunter", "Pandapi best-seller alerts"], [
    ["Price", "Free plan; Premium $22 a month", "$39 to $299 a month (third-party listing)", "$50 to $500 a month (third-party listings)", "<b>cents a month</b>: about $0.08 for the first run on 3 stores, then $0.001 per change; inside Apify's free $5 credit"],
    ["Where the best sellers come from", "Its Chrome extension, store by store", "Sales estimated by its own model", "Revenue and orders estimated", "The store's own \"Best selling\" order (a rank, not a guess)"],
    ["Daily email when a product climbs", "Not on the free plan", "Trackers on paid plans", "Alerts on paid plans", "Yes, with price, stock and new-product changes"],
    ["Revenue and order estimates", "Yes (Premium)", "Yes", "Yes", "No: we don't guess sales numbers"],
    ["Store discovery, ad spying, product libraries", "Yes", "Yes", "Yes", "No"],
])}
<p>If you want revenue estimates, ads and lists of winning products across all of Shopify, the spy tools do more. If you already know which stores you compete with and want to hear when their best sellers change, a scheduled monitor costs almost nothing.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Replace the example with the stores you watch, one link per line (a collection link ranks that collection only), and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. You get an email when a new product enters a store's top 10, or when prices or stock change.",
])}
<p>Want to compare those stores with your own prices too? See <a href="../pricefy-alternative/">compare your prices on the products you both sell</a>.</p>

<h2>Want to see a store's best sellers first?</h2>
<p>Send us up to 3 store links and we'll run a free report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Shopify%20best%20sellers&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>. You can also try our free <a href="../shopify-store-analyzer/">Shopify Store Analyzer</a> in your browser.</p>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Competitor Price Monitor')}): rows get <code>bestSellerRank</code> and the free summary row a <code>bestSellers</code> list, with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("Koala Inspector pricing", "https://www.koalainspector.com/pricing"), ("PPSPY pricing (ProductLair)", "https://productlair.com/ppspy-pricing"), ("ShopHunter (Dynamic Business)", "https://dynamicbusiness.com/ai-tools/shophunter-product-tracking-tool-for-e-commerce.html"), ("ShopHunter (Tekpon)", "https://tekpon.com/software/shophunter/reviews/"), ("Apify pricing", "https://apify.com/pricing"), checked="4 December 2026")}
""",
    faq=[
        ("How do I see a Shopify store's best sellers?", "Open the store's address with /collections/all?sort_by=best-selling added, for example store.com/collections/all?sort_by=best-selling. The products are listed from best seller down. It works on many Shopify stores, but some hide or reorder the list."),
        ("Is the best-seller order based on real sales?", "Yes. Shopify sorts a store's products by its sales when the Best selling order is chosen. It is a rank, not a sales count, so it tells you what sells most, not how many."),
        ("Can I get an alert when a competitor's product starts selling well?", "Yes. A daily monitor on Apify keeps each store's ranks and emails you when a product enters the top 10, with its old rank. A few stores cost cents a month, inside Apify's free $5 monthly credit."),
        ("Can it estimate a store's revenue?", "No. Tools such as PPSPY and ShopHunter estimate sales with their own models. We only report what the store itself shows: its best-seller order, prices, stock and new products."),
    ],
    related=["shopify-competitor-price-tracker", "pricefy-alternative", "competitor-price-monitoring"],
    free_tools=[],
)

# Koala Inspector alternative (Daily distribution 2026-12-04; engines: free Shopify Store Analyzer + price monitor) ---
S = "koala-inspector-alternative"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-12-04", updated_text="4 December 2026",
    title="Koala Inspector Alternative: Free, No Extension, No Tokens (2026)",
    h1="Koala Inspector alternative: look inside any Shopify store for free, no extension",
    description="Koala Inspector's free plan gives 15 tokens a month. See any Shopify store's products, discounts, sell-outs, launches and best sellers in your browser for free, with no extension.",
    lede="Koala Inspector is a popular Chrome extension for looking inside Shopify stores: theme, apps, products, sales estimates and ads. Its free plan gives you 15 tokens a month, and Premium is $22 a month. If what you mostly want is a competitor's products, prices, discounts, sell-outs and new launches, you can get that for free in your browser, with no extension and no tokens. And if you want to hear when those change, a daily email costs cents a month.",
    body=f"""
<h2>What Koala Inspector does well</h2>
<p>Koala Inspector reads a store's theme and the apps it uses (it recognizes over 2,000 Shopify apps), lists its products, estimates sales, shows ads and lets you track stores for changes. Its free plan is <b>15 tokens a month</b> with no card. <b>Premium is $22 a month</b> for 220 tokens, tracking of up to 50 stores and VIP support, and one-time token packs start at $3.99. Sales numbers are estimates, so use them to compare stores, not as real revenue.</p>

<h2>The free alternative: our Shopify Store Analyzer</h2>
<p>Type a store's address into our free <a href="../shopify-store-analyzer/">Shopify Store Analyzer</a>. It runs in your browser, with no extension, no sign-up and no token limit, and shows every product and price, what's on sale and by how much, what's sold out, what launched in the last 30 days, the store's best sellers (when it lists them) and its price range. You can download the whole catalog to Excel or CSV. Here is what two stores looked like on 4 December 2026:</p>
{table(["Store", "Products", "On sale (median discount)", "Sold out", "Published in the last 30 days", "Price range"], [
    ["beardbrand.com", "65", "6 (15% off)", "11", "5", "$10 to $170"],
    ["deathwishcoffee.com", "150", "45 (21% off)", "4", "21", "$5.71 to $64.29"],
])}
<p class="sources">Source: the stores' public product feeds (/products.json), read on 4 December 2026, the same data the analyzer shows.</p>
<p>To compare two or three stores side by side, use <a href="../compare-shopify-stores/">Compare Shopify Stores</a>. To see which apps and tools a store uses (reviews, email, pixels, payments), use our <a href="../website-technology-lookup/">website technology lookup</a>, or open the store, view its page source and search for an app's name.</p>

<h2>When you want to know what changed</h2>
<p>A look at a store tells you what it sells today. To hear when a competitor cuts a price, sells out of a size or launches a product, our monitor checks the stores every morning and emails you only the changes. Unchanged products cost nothing, so watching 3 stores daily costs about $0.30 a month, inside Apify's free $5 monthly credit.</p>

<h2>Koala Inspector vs the free options</h2>
{table(["", "Koala Inspector", "Pandapi Store Analyzer (free)", "Pandapi daily price alerts"], [
    ["Price", "Free: 15 tokens a month; Premium $22 a month (220 tokens); packs from $3.99", "<b>Free</b>, no token limit", "About $0.30 a month for 3 stores, daily"],
    ["Install", "Chrome extension", "Nothing: a web page", "Nothing: an email"],
    ["Products, prices, discounts, sold out", "Yes", "Yes", "Yes, and what changed since yesterday"],
    ["New launches", "Yes", "Yes, by month", "Yes, in the email"],
    ["Best sellers", "Yes", "Yes, when the store lists them", "Yes, top 10 changes"],
    ["Excel or CSV export", "Yes", "Yes", "Yes (CSV, Excel, Google Sheets)"],
    ["Theme and apps", "Yes", "No (use the tech lookup page)", "No"],
    ["Sales and ad estimates", "Yes", "No: we don't guess sales", "No"],
    ["Alerts by email", "Tracking on Premium", "No", "Yes, every morning"],
])}

<h2>Which one to pick</h2>
<ul>
<li><b>You hunt for winning products and want sales estimates, apps and ads in one click:</b> Koala Inspector is built for that, and Premium is fair for daily use.</li>
<li><b>You want to look inside a few competitors' stores without an extension or a token count:</b> the free Store Analyzer.</li>
<li><b>You already know your competitors and want to hear when they change prices, stock or launches:</b> the daily email.</li>
</ul>

<h2>Set up the daily email in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works).',
    "Replace the example with your competitors' store links, one per line, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. From the next day you get an email only when something changes.",
])}

<h2>Want to see a report first?</h2>
<p>Send us up to 3 competitor store links and we'll run a free report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20competitor%20prices&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Competitor Price Monitor')}), with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
{sources(("Koala Inspector", "https://koala-inspector.com/"), ("Koala Inspector on AlternativeTo", "https://alternativeto.net/software/koala-inspector/about/"), ("Apify pricing", "https://apify.com/pricing"), checked="4 December 2026")}
""",
    faq=[
        ("Is Koala Inspector free?", "Yes, it has a free plan with 15 tokens a month and no card. Premium is $22 a month for 220 tokens and tracking of up to 50 stores, and token packs start at $3.99."),
        ("Is there a free Shopify store analyzer without an extension?", "Yes. Our Shopify Store Analyzer runs in your browser with no extension, no sign-up and no token limit. It shows a store's products, prices, discounts, sold-out items, recent launches and best sellers, and exports to Excel or CSV."),
        ("Can I see which apps a Shopify store uses for free?", "Yes. Open the store, view the page source and search for an app's name, or paste the store into a technology lookup tool. Koala Inspector shows apps in one click."),
        ("Can I get an email when a competitor changes prices?", "Yes. A daily monitor on Apify emails you only the changes: price cuts and increases, sell-outs, back in stock and new products. 3 stores cost about $0.30 a month, inside Apify's free $5 credit."),
    ],
    related=["shopify-competitor-price-tracker", "pricefy-alternative", "track-competitor-prices-shopify-free"],
    free_tools=[],
)

# Tutorial: see what apps a Shopify store uses (Marketing tutorials 2026-12-04; engine website-tech-stack-detector, run C0NCtZwaGetCvOBvt) ---
S = "see-what-apps-a-shopify-store-uses"
_TASK = "https://console.apify.com/create-task-from-example/C4nNVbiPYXIUGErnG"
page(
    slug=S, tool="website-tech-stack-detector", published="2026-12-04", updated_text="4 December 2026",
    title="How to See What Apps a Shopify Store Is Using, for Free (2026)",
    h1="How to see what apps a Shopify store is using, for free",
    description="Three free ways to see which apps and theme a Shopify store uses: the page source, a browser extension, and a report for a whole list of stores that tells you when one adds or drops an app.",
    lede="Most Shopify apps leave a trace on the store's pages: a script, a widget, a folder named after the app. So you can see what a store runs without asking anyone. For one store, the page source and a few minutes are enough. For a list of stores, or to hear when a store drops a competitor's app, you need something that checks for you. Here are the free ways, where each one stops, and what we found on three real stores.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>One store, now:</b> open it, view the page source and search for app names (steps below). Free, 5 minutes.</li>
<li><b>A few stores a month:</b> a free browser extension. Koala Inspector gives 15 lookups a month, Wappalyzer 50.</li>
<li><b>A list of stores, and an email when one adds or drops an app:</b> a scheduled report. A weekly watch on 200 stores costs a few cents a month.</li>
</ul>

<h2>The free way: read the page source</h2>
{steps([
    "Open the store's home page, then right-click and choose <b>View page source</b> (Ctrl+U on Windows, Cmd+Option+U on a Mac).",
    "Press Ctrl+F (Cmd+F) and search for the names of apps you suspect: <code>judge.me</code>, <code>loox</code>, <code>yotpo</code>, <code>okendo</code>, <code>klaviyo</code>, <code>recharge</code>. Each hit is usually a script the app loads.",
    "Search for <code>extensions</code> too. Newer apps load their files from a folder with the app's name in it, which also finds small apps you'd never think to search for.",
    "Do the same on one product page. Review, upsell, wishlist and size-chart apps often load only there.",
    "For the theme, search for <code>theme_store_id</code> or <code>Shopify.theme</code>: the name next to it is the theme (Dawn, Prestige, Horizon...).",
])}
<p><b>Where it stops:</b> one store at a time, and you need to know which names to look for. Apps that only run in the checkout or the admin leave nothing on the storefront, so no one outside can see them. And you only see today: you won't know when a store swaps one app for another.</p>

<h2>What three real stores were running</h2>
<p>We checked three Shopify stores on 2 December 2026, home page plus one product page:</p>
{table(["Store", "Theme", "Review app", "Other Shopify apps seen", "Email and SMS tools"], [
    ["beardbrand.com", "Split", "Judge.me", "Growi, Sections.design", "Klaviyo"],
    ["tentree.com", "Shopify Theme Lab", "Okendo, Yotpo Reviews", "PushOwl, a custom cart app", "Klaviyo, Attentive, Mailchimp"],
    ["thesill.com", "Horizon", "Stamped", "Swym Wishlist Plus, Monk Free Gift With Purchase, Giftnote, Powerful Form Builder", "Klaviyo"],
])}
<p>All three used Klaviyo and Recharge, and each used a different review app. Tentree had two review apps loading at once, which can mean a switch from one to the other is under way. A report like this on your own list of prospects tells you who to call first.</p>
<p class="sources">Source: Apify run C0NCtZwaGetCvOBvt of our Website Tech Stack Detector, 2 Dec 2026 (3 stores, cost under $0.01). The full report found 26 to 37 technologies per store, including payments, email providers and hosting.</p>

<h2>For a whole list of stores, with alerts</h2>
<p>If you make a Shopify app, or sell to Shopify stores, the useful question isn't "what does this one store run?" but "which of my 200 prospects use my competitor's app, and who just dropped it?" Our ready-made task answers both:</p>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Paste the stores, one per line (a domain like beardbrand.com is enough). Under <b>Only these technologies</b>, list your app and your competitors' apps. Type your email in <b>Email me the report at</b> and click <b>Save &amp; Start</b>.",
    "A minute later the first report is in your inbox: which store uses which of your watched apps, and its theme.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Weekly</b> and add your task. From then on you get an email only when a store adds or removes one of your watched apps.",
])}
<p><b>What it costs:</b> $1.50 per 1,000 stores that use one of your watched apps. Stores using none of them, unchanged stores and blocked sites are free. Apify's free plan gives you $5 of credit every month, so a weekly watch on a few hundred stores stays free. Full details on the <a href="../shopify-app-install-alerts/">Shopify app install alerts</a> page.</p>

<h2>The options compared</h2>
{table(["", "Page source", "Koala Inspector", "Wappalyzer", "BuiltWith", "Pandapi weekly report"], [
    ["Price", "Free", "Free: 15 lookups a month; Premium $22 a month", "Free: 50 lookups a month; Pro $250 a month", "From $295 a month", "$1.50 per 1,000 stores using a watched app; a few cents a month for 200 stores"],
    ["Shopify apps it names", "What you know to look for", "2,000+ Shopify apps", "General web technologies, some Shopify apps", "General web technologies", "Every app it can see, including small ones, by their own files"],
    ["Many stores at once", "No", "One by one in the extension", "Lists on paid plans", "Yes", "Yes, paste a list"],
    ["Alert when a store adds or drops an app", "No", "Store tracking on Premium", "On paid plans", "On paid plans", "Yes, weekly email"],
    ["Find every store that uses an app", "No", "Partly", "Lead lists on paid plans", "Yes, its main strength", "No: you bring the list"],
])}
<p>If you need to <i>find</i> every store that uses an app, BuiltWith and Wappalyzer's lead lists are built for that. If you already have your list (your customers, your prospects, the stores that reviewed a competitor's app), a weekly report costs almost nothing.</p>

<h2>Want to see a report first?</h2>
<p>Send us up to 20 store links and the apps you want to watch, and we'll run a free report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Shopify%20apps&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>. To look at one store's products, discounts and best sellers instead, try the free <a href="../shopify-store-analyzer/">Shopify Store Analyzer</a>.</p>

<div class="card"><p><b>For developers:</b> the same detector is an API on Apify ({a('website-tech-stack-detector', S, 'Website Tech Stack Detector')}): rows include <code>shopifyApps</code>, <code>shopifyThemeName</code> and 7,700 technologies by category, with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("Koala Inspector", "https://koala-inspector.com/"), ("Wappalyzer pricing", "https://www.wappalyzer.com/pricing/"), ("BuiltWith plans", "https://builtwith.com/plans"), ("Apify pricing", "https://apify.com/pricing"), checked="4 December 2026")}
""",
    faq=[
        ("How can I see what apps a Shopify store is using?", "Open the store, view the page source (Ctrl+U) and search for app names like judge.me, klaviyo or recharge, and for 'extensions'. Check a product page too. For many stores at once, use a browser extension or a scheduled report."),
        ("Is there a free Shopify app detector?", "Yes. Koala Inspector's free plan gives 15 lookups a month and Wappalyzer's 50. Reading the page source is free and unlimited, one store at a time."),
        ("Can I see every app a store has installed?", "No one can from outside. Apps that only run in the checkout or the admin leave nothing on the storefront. You can see every app that loads on the store's pages: reviews, upsells, wishlists, email popups, chat."),
        ("Can I get told when a store removes a competitor's app?", "Yes. Put the competitor's app on a watch list and run a weekly report; you get an email only when a store adds or drops a watched app. 200 stores cost a few cents a month on Apify's free credit."),
    ],
    related=["koala-inspector-alternative", "shopify-competitor-price-tracker", "track-competitor-prices-shopify-free"],
    free_tools=[],
)

# BuiltWith alternative (Daily distribution 2026-12-06; engine website-tech-stack-detector, run C0NCtZwaGetCvOBvt) ---
S = "builtwith-alternative"
_TASK = "https://console.apify.com/create-task-from-example/C4nNVbiPYXIUGErnG"
page(
    slug=S, tool="website-tech-stack-detector", published="2026-12-06", updated_text="6 December 2026",
    title="Free BuiltWith Alternative for Shopify Stores and Your Own Lists (2026)",
    h1="BuiltWith alternative: free lookups, and a cheap weekly report for your own list of stores",
    description="BuiltWith paid plans start at $295 a month. Look up one site free, or watch your own list of Shopify stores for apps and themes for a few cents a month.",
    lede="BuiltWith is the best-known way to see what a website is built with, and its lead lists are hard to beat. But its paid plans start at $295 a month. If you already know which sites you care about (your prospects, your customers, your competitors' customers), you can get the same answer for free for one site, or as a weekly email for a whole list for a few cents a month. This page shows what each option does, what it costs, and what we found on three real Shopify stores.",
    body=f"""
<h2>What BuiltWith does well</h2>
<p>BuiltWith knows a huge number of web technologies, keeps years of history, and can build lead lists of every site that uses a given tool. Looking up one site at a time is free. The paid plans are <b>Basic at $295 a month</b> (2 technology reports), <b>Pro at $495 a month</b> (unlimited reports for one user) and <b>Team at $995 a month</b>, with a one-month minimum term. If your job is to <i>find</i> every store that uses a tool, it is built for that.</p>

<h2>When you don't need BuiltWith</h2>
<p>Most small teams have a narrower question: "which of <i>these</i> 200 stores use my competitor's app, and who just switched?" You bring the list, so you don't pay for the lead database. Here are the free and cheap ways:</p>
<ul>
<li><b>One site, now:</b> BuiltWith's free lookup, our <a href="../website-technology-lookup/">website technology lookup</a>, or the page source (right-click, View page source, search for an app's name). See our <a href="../see-what-apps-a-shopify-store-uses/">step-by-step guide</a>.</li>
<li><b>A list of sites, every week, by email:</b> our ready-made report. It names the Shopify apps and theme on each store, and emails you only when a store adds or drops an app you watch.</li>
</ul>

<h2>What it found on three real Shopify stores</h2>
{table(["Store", "Theme", "Review app", "Email and SMS tools"], [
    ["beardbrand.com", "Split", "Judge.me", "Klaviyo"],
    ["tentree.com", "Shopify Theme Lab", "Okendo, Yotpo Reviews", "Klaviyo, Attentive, Mailchimp"],
    ["thesill.com", "Horizon", "Stamped", "Klaviyo"],
])}
<p>All three ran Klaviyo and Recharge, and each used a different review app. Tentree loaded two review apps at once, which often means a switch is under way: the kind of signal a sales team wants to hear about the week it happens.</p>
<p class="sources">Source: Apify run C0NCtZwaGetCvOBvt of our Website Tech Stack Detector, 2 December 2026 (3 stores, home page plus one product page, cost under $0.01). It found 26 to 37 technologies per store.</p>

<h2>BuiltWith vs the free and cheap options</h2>
{table(["", "BuiltWith", "Wappalyzer", "Page source", "Pandapi weekly report"], [
    ["Price", "Free single lookups; Basic $295 a month, Pro $495, Team $995", "Free: 50 lookups a month; Pro $250 a month", "Free", "$1.50 per 1,000 stores using a watched app; a few cents a month for 200 stores"],
    ["Find every site that uses a tool (lead lists)", "Yes, its main strength", "On paid plans", "No", "No: you bring the list"],
    ["Check a list of sites at once", "Yes", "On paid plans", "No", "Yes, paste a list"],
    ["Shopify apps by name", "Many", "Some", "What you know to look for", "Every app it can see, including small ones, by their own files"],
    ["Shopify theme name", "Yes", "Yes", "Yes, if you know where to look", "Yes"],
    ["Email when a site adds or drops a tool", "Usage alerts", "On paid plans", "No", "Yes, weekly, only the changes"],
    ["Technology history", "Many years", "Some", "No", "From your first run"],
])}

<h2>Which one to pick</h2>
<ul>
<li><b>You need lists of every store that uses a tool:</b> BuiltWith (or Wappalyzer's paid plans). Nothing cheap replaces the lead database.</li>
<li><b>You check a site now and then:</b> the free lookups are enough.</li>
<li><b>You have your own list and want to hear about changes:</b> the weekly report, for cents.</li>
</ul>

<h2>Set up the weekly report in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Paste your stores, one per line (a domain like beardbrand.com is enough). Under <b>Only these technologies</b>, list the apps you care about. Type your email in <b>Email me the report at</b> and click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Weekly</b> and add your task. From then on you get an email only when a store adds or removes a watched app.",
])}
<p><b>What it costs:</b> $1.50 per 1,000 stores that use one of your watched apps. Stores using none of them, unchanged stores and blocked sites are free. Apify's free plan gives $5 of credit every month, so a weekly watch on a few hundred stores stays free.</p>

<h2>Want to see a report first?</h2>
<p>Send us up to 20 store links and the apps you want to watch, and we'll run a free report: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20tech%20stack&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<div class="card"><p><b>For developers:</b> the same detector is an API on Apify ({a('website-tech-stack-detector', S, 'Website Tech Stack Detector')}): rows include <code>shopifyApps</code>, <code>shopifyThemeName</code> and 7,700 technologies by category, with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("BuiltWith plans", "https://builtwith.com/plans"), ("Wappalyzer pricing", "https://www.wappalyzer.com/pricing/"), ("Apify pricing", "https://apify.com/pricing"), checked="6 December 2026")}
""",
    faq=[
        ("Is there a free alternative to BuiltWith?", "For single sites, yes: BuiltWith's own lookup is free, Wappalyzer gives 50 free lookups a month, and a site's page source shows most tools. For a list of sites checked every week, a scheduled report on Apify costs a few cents a month."),
        ("How much does BuiltWith cost?", "Single-site lookups are free. Paid plans are Basic at $295 a month, Pro at $495 a month and Team at $995 a month, checked 6 December 2026."),
        ("Can I see which Shopify apps a store uses without BuiltWith?", "Yes. View the store's page source and search for app names, or run a report that names the Shopify apps and theme for a list of stores."),
        ("Can I get an email when a site changes its technology?", "Yes. Put the tools you care about on a watch list and schedule a weekly run; you get an email only when a site adds or drops one of them."),
    ],
    related=["see-what-apps-a-shopify-store-uses", "koala-inspector-alternative", "shopify-competitor-price-tracker"],
    free_tools=[],
)

# Tutorial: see a Shopify store's sales (Marketing tutorials 2026-12-07; engine shopify-products-price-monitor, Black Friday runs AjuzoIwqz4ND0DFe5 / eHxVRcjll7YmXybW7) ---
S = "see-shopify-store-sales"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-12-07", updated_text="7 December 2026",
    title="How to See Another Shopify Store's Sales, for Free (2026)",
    h1="How to see another Shopify store's sales, for free",
    description="No one outside can see a Shopify store's real sales. Here are the free signals that show what sells (best sellers, sell-outs, launches) and what Black Friday showed on 6 brands.",
    lede="Short answer: you can't see another Shopify store's real sales or revenue. Shopify doesn't publish them, and the spy tools that show a number are estimating it. What you can see, for free, is what the store itself shows: the order it ranks products by sales, which products and sizes sell out, what it launches and what it discounts. Watched over a few weeks, those tell you what sells. Here is how to read them by hand, where that stops working, and what they showed on six big brands over Black Friday.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>Real sales numbers:</b> not possible from outside. Only the store owner sees them in Shopify.</li>
<li><b>Sales estimates:</b> spy tools (Koala Inspector, PPSPY, ShopHunter) show revenue and order guesses from their own models. Useful to compare stores, not as real numbers.</li>
<li><b>What sells, for free:</b> the store's own best-seller order, plus sell-outs, restocks and launches watched over time.</li>
</ul>

<h2>The free signals you can read yourself</h2>
{steps([
    '<b>Best sellers.</b> Add <code>/collections/all?sort_by=best-selling</code> to the store\'s address. Shopify sorts the products by the store\'s own sales, so the top of that list is what sells most. It\'s a rank, not a count. See <a href="../shopify-store-best-sellers/">how to read a store\'s best sellers</a>.',
    "<b>Sell-outs.</b> Open a product and look at which sizes or colors can't be added to the cart. A size that was there last week and is gone today sold out, or was pulled. Write down 10 products in a spreadsheet and check them weekly.",
    "<b>Launches.</b> Add <code>/collections/all?sort_by=created-descending</code> to see the newest products first. A store that launches often and keeps the products up is usually selling them.",
    "<b>Reviews.</b> Note the review count on the store's best products each week. Review counts grow with orders, with a lag.",
])}
<p><b>Where it stops working:</b> it's all by hand, one store at a time, and a snapshot only tells you something when you compare it with last week. Most people give up after two weeks. Some stores also hide the best-seller order or build it in the browser in a different order.</p>

<h2>What sell-outs showed over Black Friday</h2>
<p>We watched six big Shopify brands from 25 November to Black Friday, 27 November 2026, about 250 products per store, and counted the products that ran out of at least one size or color in those two days:</p>
{table(["Store", "Products that sold out (some or all sizes)", "Of those, on a new discount", "Products with a new price cut"], [
    ["Rothy's", "47", "7", "18"],
    ["SKIMS", "33", "0", "0"],
    ["Allbirds", "29", "0", "0"],
    ["Tentree", "15", "8", "135"],
    ["ColourPop", "2", "0", "0"],
    ["Kylie Cosmetics", "0", "0", "16 (median 30% off)"],
])}
<p>SKIMS and Allbirds ran out of dozens of products without cutting a single price in those two days, while Tentree cut 135 prices and sold out of 15. Sell-outs say more about demand than discounts do. A product can also go out of stock because the store stopped selling it, so read sell-outs as a signal, not a sales count.</p>
<p class="sources">Source: Apify runs AjuzoIwqz4ND0DFe5 (apparel) and eHxVRcjll7YmXybW7 (beauty) of our Competitor Price Monitor, 27 Nov 2026, compared with the same stores on 25 Nov. Public product pages only.</p>

<h2>The free no-code way: a daily email of sell-outs, restocks and best sellers</h2>
<p>Our monitor does the weekly spreadsheet for you, every morning. It emails you only what changed in the stores you watch: products and sizes that sold out or came back, price cuts and increases, new products, and products that climbed into the top 10 best sellers.</p>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Replace the example with the stores you watch, one link per line, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>. The first report lists each store's products, prices, sold-out items and best sellers.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b>, and add your task. From the next day you get an email only when something changes. You can also send it to Slack or Google Sheets from the task's <b>Integrations</b> tab.",
])}
<p><b>What it costs:</b> about $0.30 a month for 3 stores of 100 products checked daily. Unchanged products cost nothing. Apify's free plan gives $5 of credit every month, so a small watch list stays free.</p>

<h2>Want to see a report first?</h2>
<p>Send us up to 3 competitor store links and we'll run a free report: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Shopify%20sales%20signals&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>. For a one-off look at a store's catalog, try the free <a href="../shopify-store-analyzer/">Shopify Store Analyzer</a>.</p>

<h2>The options compared</h2>
{table(["", "By hand", "Koala Inspector", "PPSPY", "ShopHunter", "Pandapi daily email"], [
    ["Price", "Free", "Free plan; Premium $22 a month", "$39 to $299 a month (third-party listing)", "$50 to $500 a month (third-party listings)", "About $0.30 a month for 3 stores, inside Apify's free credit"],
    ["Revenue and order numbers", "No", "Estimates (Premium)", "Estimates", "Estimates", "No: we don't guess sales"],
    ["Best-seller order", "Yes, one store at a time", "Yes", "Yes", "Yes", "Yes, top 10 with changes"],
    ["Sell-outs and restocks over time", "If you keep a spreadsheet", "Store tracking on Premium", "On paid plans", "On paid plans", "Yes, every morning"],
    ["Price changes", "If you keep a spreadsheet", "Yes", "Yes", "Yes", "Yes"],
    ["Find new stores and winning products", "No", "Yes", "Yes", "Yes", "No: you bring the stores"],
])}
<p>If you hunt for winning products across all of Shopify and want revenue estimates, the spy tools are built for that. If you know your competitors and want to see what sells in their stores week by week, the free signals plus a daily email cost almost nothing.</p>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Competitor Price Monitor')}): change rows have <code>changeType</code> (outOfStock, backInStock, priceDrop, new...) and <code>bestSellerRank</code>, with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("Koala Inspector pricing", "https://www.koalainspector.com/pricing"), ("PPSPY pricing (ProductLair)", "https://productlair.com/ppspy-pricing"), ("ShopHunter (Tekpon)", "https://tekpon.com/software/shophunter/reviews/"), ("Apify pricing", "https://apify.com/pricing"), checked="7 December 2026")}
""",
    faq=[
        ("Can you see how much another Shopify store sells?", "Not the real numbers. Only the store owner sees sales in Shopify. Spy tools show estimates from their own models. For free, you can see the store's best-seller order and watch its sell-outs, restocks and launches."),
        ("How do I see a Shopify store's best sellers?", "Add /collections/all?sort_by=best-selling to the store's address. Shopify sorts the products by the store's own sales. Some stores hide or reorder the list."),
        ("Are Shopify sales estimate tools accurate?", "They are estimates. They are useful to compare two stores, but don't treat them as real revenue."),
        ("Can I get an alert when a competitor's product sells out?", "Yes. A daily monitor on Apify emails you when products or sizes sell out or come back, with price changes and new products. 3 stores cost about $0.30 a month, inside Apify's free $5 monthly credit."),
    ],
    related=["shopify-store-best-sellers", "koala-inspector-alternative", "track-competitor-prices-shopify-free"],
    free_tools=[],
)

# Wappalyzer alternative (Daily distribution 2026-12-08; engine website-tech-stack-detector, run C0NCtZwaGetCvOBvt) ---
S = "wappalyzer-alternative"
_TASK = "https://console.apify.com/create-task-from-example/C4nNVbiPYXIUGErnG"
page(
    slug=S, tool="website-tech-stack-detector", published="2026-12-08", updated_text="8 December 2026",
    title="Wappalyzer Alternative for Shopify Apps and Store Lists (2026)",
    h1="Wappalyzer alternative: check a whole list of Shopify stores, and hear when one switches apps",
    description="Wappalyzer's extension is great for one site at a time. To check a list of Shopify stores every week and hear when one adds or drops an app, a scheduled report costs cents.",
    lede="Wappalyzer is the easiest way to see what one website is built with: install the extension, open the site, click the icon. It gets harder when you want the same answer for 200 Shopify stores every week, or want to know the day a store drops your competitor's app. Wappalyzer's free plan gives 50 lookups a month and its Pro plan is $250 a month. Here is what each option does, what it costs, and what a weekly report found on three real stores.",
    body=f"""
<h2>What Wappalyzer does well</h2>
<p>The Wappalyzer browser extension shows a site's technologies in one click: its platform, analytics, payments, email tools and many more. It's the quickest check there is for a single site. Its website lookups are free up to <b>50 a month</b>, and the paid plans add bulk lookups, lead lists, alerts and an API, starting with <b>Pro at $250 a month</b>.</p>

<h2>Where it gets hard for Shopify work</h2>
<ul>
<li><b>Small Shopify apps:</b> Wappalyzer names the big ones, but many smaller apps are missing because it matches a fixed list of technologies.</li>
<li><b>Lists:</b> checking 200 stores one by one in the extension takes hours; bulk lookups are on paid plans.</li>
<li><b>Changes:</b> the extension shows today. To know when a store adds or drops an app, you have to check again and compare.</li>
</ul>

<h2>The cheap way: a weekly report for your own list</h2>
<p>Our report reads each store the way a visitor's browser does, home page plus one product page, and names the Shopify apps it finds by their own files, including small ones, plus the theme. Put the apps you care about on a watch list and schedule it weekly: you get an email only when a store adds or drops one of them. Here is what it found on three stores:</p>
{table(["Store", "Theme", "Review app", "Other Shopify apps seen"], [
    ["beardbrand.com", "Split", "Judge.me", "Growi, Sections.design"],
    ["tentree.com", "Shopify Theme Lab", "Okendo, Yotpo Reviews", "PushOwl, a custom cart app"],
    ["thesill.com", "Horizon", "Stamped", "Swym Wishlist Plus, Monk Free Gift With Purchase, Giftnote, Powerful Form Builder"],
])}
<p class="sources">Source: Apify run C0NCtZwaGetCvOBvt of our Website Tech Stack Detector, 2 December 2026 (3 stores, cost under $0.01). It found 26 to 37 technologies per store.</p>

<h2>Wappalyzer vs the other options</h2>
{table(["", "Wappalyzer", "Page source", "BuiltWith", "Pandapi weekly report"], [
    ["Price", "Extension free; 50 free lookups a month; Pro $250 a month", "Free", "Free single lookups; from $295 a month", "$1.50 per 1,000 stores using a watched app; a few cents a month for 200 stores"],
    ["One site, right now", "Yes, one click", "Yes, 5 minutes", "Yes", "Yes, but slower than the extension"],
    ["Small Shopify apps by name", "Some", "If you know what to search for", "Many", "Every app it can see, by its own files"],
    ["A list of sites at once", "Paid plans", "No", "Paid plans", "Yes, paste a list"],
    ["Email when a site adds or drops a tool", "Paid plans", "No", "Usage alerts", "Yes, weekly, only the changes"],
    ["Lead lists of every site using a tool", "Paid plans", "No", "Yes", "No: you bring the list"],
])}
<p>For a quick look at one site, keep the Wappalyzer extension. For lead lists across the whole web, Wappalyzer's paid plans or BuiltWith do that. For your own list of Shopify stores, checked every week, the report costs almost nothing.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Paste your stores, one per line (a domain like beardbrand.com is enough). Under <b>Only these technologies</b>, list the apps you care about. Type your email in <b>Email me the report at</b> and click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Weekly</b> and add your task. From then on you get an email only when a store adds or removes a watched app.",
])}
<p><b>What it costs:</b> $1.50 per 1,000 stores that use one of your watched apps. Stores using none of them, unchanged stores and blocked sites are free. Apify's free plan gives $5 of credit every month, so a weekly watch on a few hundred stores stays free.</p>

<h2>Want to see a report first?</h2>
<p>Send us up to 20 store links and the apps you want to watch, and we'll run a free report: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20tech%20stack&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>. For a step-by-step on doing it by hand, see <a href="../see-what-apps-a-shopify-store-uses/">how to see what apps a Shopify store uses</a>.</p>

<div class="card"><p><b>For developers:</b> the same detector is an API on Apify ({a('website-tech-stack-detector', S, 'Website Tech Stack Detector')}): rows include <code>shopifyApps</code>, <code>shopifyThemeName</code> and 7,700 technologies by category, with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("Wappalyzer pricing", "https://www.wappalyzer.com/pricing/"), ("BuiltWith plans", "https://builtwith.com/plans"), ("Apify pricing", "https://apify.com/pricing"), checked="4 to 8 December 2026")}
""",
    faq=[
        ("Is there a free alternative to Wappalyzer?", "For one site at a time, Wappalyzer's own extension is free, and so is reading the page source. For a list of sites checked every week with change alerts, a scheduled report on Apify costs a few cents a month."),
        ("How much does Wappalyzer cost?", "The extension is free and website lookups are free up to 50 a month. Paid plans start with Pro at $250 a month, checked December 2026."),
        ("Does Wappalyzer detect Shopify apps?", "It detects Shopify and many popular apps. Smaller apps are often missing because it matches a fixed list of technologies."),
        ("Can I get told when a store adds or removes an app?", "Yes. Put the apps on a watch list and schedule a weekly run; you get an email only when a store adds or drops one of them."),
    ],
    related=["builtwith-alternative", "see-what-apps-a-shopify-store-uses", "koala-inspector-alternative"],
    free_tools=[],
)

# Restock alerts tutorial (thread "Prepare tomorrow's midnight publish batch", 2026-12-09; data samples_data/*-bf.json) ---
S = "shopify-restock-alerts-free"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-12-09", updated_text="9 December 2026",
    title="How to Get Restock Alerts From Any Shopify Store, for Free (2026)",
    h1="How to get restock alerts from any Shopify store, for free",
    description="Get told when a sold-out product or size comes back at any Shopify store: the free check anyone can do, why the store's own Notify me button isn't enough, and a daily email for cents.",
    lede="Two different people search for this. If you <b>run</b> a Shopify store and want to email your customers when something is back, you need a back-in-stock app in your own store (jump to the last section). If you want to know when <b>another</b> store restocks, a product you want or a competitor's best seller, this guide is for you. You can check any Shopify product for free in ten seconds, and you can get an email every morning listing what came back across whole stores. Here is how, and what it caught over Black Friday.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>One product, now:</b> add <code>.js</code> to the product's address and look for <code>"available": true</code>. Free, ten seconds.</li>
<li><b>The store's own "Notify me" button:</b> works only if that store installed a back-in-stock app, and only for the product you signed up for.</li>
<li><b>Every restock across whole stores, by email:</b> a daily monitor. It also catches sell-outs, price cuts and new products. About $0.30 a month for 3 stores.</li>
</ul>

<h2>The free check: is this product back?</h2>
{steps([
    "Open the product on the store and copy its address, for example <code>https://www.stumptowncoffee.com/products/camp-coffee-tumbler</code>.",
    "Add <code>.js</code> to the end and open it: <code>https://www.stumptowncoffee.com/products/camp-coffee-tumbler.js</code>. Every Shopify store answers this address.",
    'Press Ctrl+F (Cmd+F) and search for <code>"available"</code>. The first one is the whole product; then there is one per size or color. <code>true</code> means you can buy it, <code>false</code> means sold out.',
    "Use <code>.js</code>, not <code>.json</code>: the <code>.json</code> version leaves out the stock flag.",
])}
<p><b>Where it stops:</b> you have to remember to check, one product at a time. Restocks of popular items can sell out again within hours, and you only learn about products you already knew to check. A new color that arrives already in stock never shows up as a restock at all.</p>

<h2>What restocks looked like over Black Friday</h2>
<p>We watched nine Shopify brands from 25 to 27 November 2026 (up to about 250 products per store) and listed every product that was sold out on the first day and back on the second:</p>
{table(["Store", "Came back in stock", "Examples", "Sold out in the same 2 days"], [
    ["ColourPop", "4", "Fresh Kiss lip balms (Umbreon, Espeon, Eevee), Daybreak and Moonlight trio", "2"],
    ["Stumptown Coffee", "4", "Cold Brew with Oatly packs, Camp Coffee Tumbler", "1"],
    ["SKIMS", "2", "NikeSKIMS Matte Micro Scoop Bra, Vintage Sport Fleece Zip Up Hoodie", "33"],
    ["Rothy's", "1", "The D'Orsay Point, Conch Raffia-Knit", "47"],
    ["Onyx Coffee Lab", "1", "NotNeutral Lino 10oz mug", "1"],
    ["Allbirds, Tentree, Death Wish Coffee, Kylie Cosmetics", "0", "", "29, 15, 3 and 0"],
])}
<p>Restocks were rare next to sell-outs: 12 products came back while 131 ran out of a size or more. That is why checking by hand misses them. The ColourPop balms came back as a set on the same morning, which is the kind of thing you only see when something checks every product for you.</p>
<p class="sources">Source: Apify runs eHxVRcjll7YmXybW7 (beauty), AjuzoIwqz4ND0DFe5 (apparel) and Ygcx0NiagpVU9KUO3 (coffee) of our Competitor Price Monitor, 27 Nov 2026, compared with the same stores on 25 Nov. Public product pages only.</p>

<h2>The free no-code way: a daily restock email</h2>
<p>Our monitor reads each store's public catalog every morning and emails you only what changed: products and sizes that <b>came back in stock</b>, ones that sold out, price cuts and new products. You don't need to list products in advance: it watches the whole store.</p>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Replace the example with the stores you watch, one link per line, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>. The first run takes a snapshot of every product and size.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Daily</b> (or every few hours for fast-selling drops), and add your task. From then on you get an email only when something changes.",
])}
<p>Want the alert in Discord instead of email, with the picture, price, size and link? See <a href="../shopify-monitor-discord/">the Shopify monitor for Discord</a>.</p>
<p><b>What it costs:</b> about $0.30 a month for 3 stores of 100 products checked daily. Unchanged products cost nothing. Apify's free plan gives $5 of credit every month, so a small watch list stays free.</p>

<h2>The options compared</h2>
{table(["", "Check .js by hand", "Store's Notify me button", "Page-change watcher (Visualping, Distill)", "Pandapi daily email"], [
    ["Price", "Free", "Free", "Free plans with limits; paid plans for more pages and checks", "About $0.30 a month for 3 stores, inside Apify's free credit"],
    ["Works on any Shopify store", "Yes", "Only stores that installed a back-in-stock app", "Yes, page by page", "Yes"],
    ["Products you didn't pick in advance", "No", "No", "No", "Yes, the whole store"],
    ["Size and color level", "Yes", "Usually", "Only if the page shows it clearly", "Yes"],
    ["Also sell-outs, price cuts, new products", "No", "No", "Any change on the page, noisy", "Yes, each labelled"],
])}
<p>For one product you really want, the store's own Notify me button is the easiest, when it has one. For whole stores, or competitors you track for business, a daily email is the only option that doesn't need a list of products first.</p>

<h2>If you run the store: back-in-stock emails for your own customers</h2>
<p>To let your shoppers sign up for "email me when it's back", install a back-in-stock app from the Shopify App Store (search "back in stock"); many have a free plan for a small number of alerts, and Klaviyo can send these emails too if you already use it. That runs inside your store and needs your admin access. The guide above is for watching stores you don't own.</p>

<h2>Want to see a report first?</h2>
<p>Send us up to 3 store links and we'll run a free report: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Shopify%20restocks&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>. For a one-off look at a store's catalog and what's sold out today, try the free <a href="../shopify-store-analyzer/">Shopify Store Analyzer</a>.</p>

<div class="card"><p><b>For developers:</b> the same monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Competitor Price Monitor')}): change rows have <code>changeType</code> (backInStock, outOfStock, priceDrop, new...) per variant, with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("Visualping pricing", "https://visualping.io/pricing"), ("Distill.io pricing", "https://distill.io/pricing/"), ("Apify pricing", "https://apify.com/pricing"), checked="9 December 2026")}
""",
    faq=[
        ("How do I get notified when a Shopify product is back in stock?", "If the store has a Notify me button, use it. Otherwise add .js to the product's address and check \"available\", or let a daily monitor email you when any product or size at that store comes back."),
        ("Can I get restock alerts for a store that has no Notify me button?", "Yes. Every Shopify store publishes its products and their stock status for browsers. A monitor reads that each day and emails you when something comes back, without the store installing anything."),
        ("Can I track restocks by size?", "Yes. Each size and color has its own stock flag, so a monitor can tell you that a size 9 came back, not just the product."),
        ("How much does a restock alert cost?", "Checking by hand is free. A daily email for 3 stores of 100 products costs about $0.30 a month on Apify, inside its free $5 monthly credit."),
    ],
    related=["see-shopify-store-sales", "track-competitor-prices-shopify-free", "shopify-store-best-sellers"],
    free_tools=[],
)

# AdBeat alternative (Daily distribution 2026-12-09; engine google-ads-transparency-scraper, run Fj3NmqYWFuM7Mem0e) ---
S = "adbeat-alternative"
_TASK = "https://console.apify.com/create-task-from-example/6Xf915hfsjdfEU7BO"
page(
    slug=S, tool="google-ads-transparency-scraper", published="2026-12-09", updated_text="9 December 2026",
    title="AdBeat Alternative: Competitor Google Ad Alerts for Cents (2026)",
    h1="AdBeat alternative: see every Google ad a competitor runs, and get an email when they launch a new one",
    description="AdBeat's paid plans start at $249 a month for display and native ad research. If you only need a competitor's Google ads and an email when new ones start, it costs cents.",
    lede="AdBeat is built for media buyers who research display and native ads across 150+ ad networks: who advertises where, which landing pages they send traffic to, and which creatives keep running. Its paid plans start at $249 a month. If the question you actually ask is smaller, \"what Google ads is this competitor running, and tell me when they start a new one\", Google already publishes the answer in its Ads Transparency Center. A weekly email on top of it costs a few cents a month.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You want a competitor's Google ads</b> (Search, YouTube, display, Shopping, Maps and Play), with the ad itself and the dates it ran, and a weekly email when they start new ones: about <b>$0.40 for a first look at 3 competitors, then a few cents a month</b>.</li>
<li><b>You buy display or native traffic</b> (Taboola, Outbrain, programmatic) and want to see which networks, publishers and landing pages competitors use: AdBeat is built for that, and we don't cover those networks.</li>
</ul>

<h2>Side by side</h2>
{table(["", "AdBeat", "Pandapi competitor ad alerts"], [
    ["Price", "Basic free; Standard $249 a month; Advanced $399 a month; Enterprise on request", "<b>$1.20 per 1,000 ads</b>: about $0.40 for a first look at 3 competitors, then a few cents a month"],
    ["Networks", "150+ display networks, DSPs and exchanges, plus 31 native networks, including Google Display and YouTube", "Google only: Search, YouTube, display, Shopping, Maps and Play"],
    ["Where the data comes from", "AdBeat's own monitoring of ad networks", "Google's Ads Transparency Center (Google's own record of every ad)"],
    ["Email when a competitor starts new ads", "5 alerts on Standard, 10 on Advanced (competitor new-ad alerts on Advanced)", "Yes, for every competitor you list, weekly or daily, by email or Slack"],
    ["Publishers, landing pages, estimated spend", "Yes", "No"],
    ["Free trial", "No trial for paid plans; 30-day satisfaction guarantee", "Apify's free plan includes $5 of credit every month, no card"],
])}

<h2>A real example</h2>
<p>On 26 November 2026 we ran the alert on <b>allbirds.com</b>, limited to 8 ads for the demo (Google lists several hundred for Allbirds). The email's first line: <b>"8 ads from 1 competitor, 1 started in the last 30 days."</b></p>
{table(["Ad", "Format", "First shown", "Last shown"], [
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR06808320902795624449">Allbirds: Comfortable, Sustainable Shoes &amp; Apparel</a> (the new one)', "Text (Search)", "12 Nov 2026", "26 Nov 2026"],
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR01031185956591370241">Video ad</a>', "Video (YouTube)", "20 Oct 2026", "26 Nov 2026"],
    ['<a href="https://adstransparency.google.com/advertiser/AR01371945870127267841/creative/CR06883584947618054145">Image ad</a>', "Image", "17 Sep 2026", "26 Nov 2026"],
])}
<p>Each row links to the ad on Google, so you see the creative itself. On a weekly schedule, the next emails list only the ads that started or stopped.</p>
<p class="sources">Source: Apify run Fj3NmqYWFuM7Mem0e, dataset 1SWv069UJqBwhTQ84, 26 Nov 2026. Nothing here is made up.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Type your competitors' websites (for example <code>competitor.com</code>), one per line, and your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, then <b>Weekly</b>, and add your task. Every week you get only the new and stopped ads.",
])}

<h2>Want to see your own competitors first?</h2>
<p>Send us up to 3 competitor websites and we'll run a free sample report for you: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20Google%20ads&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>Where AdBeat is the better choice</h2>
<ul><li>You buy native or programmatic traffic and need to see competitors on Taboola, Outbrain and other networks.</li><li>You want the publishers and landing pages behind each campaign, and estimated spend.</li><li>You research a whole market, not a short list of competitors.</li></ul>
<p>The free way, for one competitor once: AdBeat's free Basic plan, or <a href="https://adstransparency.google.com/">Google's Ads Transparency Center</a> (type the company's name and scroll). Neither emails you when a new ad starts, which is what the alert above adds.</p>

<div class="card"><p><b>For developers:</b> the same tracker is an API on Apify ({a('google-ads-transparency-scraper', S, 'Competitor Google Ads Tracker')}), with webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("AdBeat pricing", "https://www.adbeat.com/pricing"), ("Google Ads Transparency Center", "https://adstransparency.google.com/"), ("Apify pricing", "https://apify.com/pricing"), checked="9 December 2026")}
""",
    faq=[
        ("Is there a free alternative to AdBeat?", "AdBeat's own Basic plan is free. For a competitor's Google ads, Google's Ads Transparency Center is free to browse, and a weekly email with only the new ads costs a few cents a month inside Apify's free $5 monthly credit."),
        ("How much does AdBeat cost?", "AdBeat lists Standard at $249 a month and Advanced at $399 a month, with Enterprise on request and a free Basic plan, checked 9 December 2026. Paid plans have no free trial."),
        ("Does this show native ads on Taboola or Outbrain?", "No. It covers Google only: Search, YouTube, display, Shopping, Maps and Play, from Google's Ads Transparency Center."),
        ("Can I get an email when a competitor launches a new ad?", "Yes. Schedule the task weekly or daily and each email lists only the ads that started or stopped since the last run."),
    ],
    related=["spyfu-alternative", "see-competitors-google-ads", "competitor-google-ads-spend"],
    free_tools=[],
)

# Cleaning contracts tutorial (Tutorials run Wed 2026-12-09; engine public-tenders-feed, run tCI0CK1zETMrYcKM0) ---
S = "find-government-cleaning-contracts"
_TASK = "https://console.apify.com/create-task-from-example/vL3c6D3WuwjOmD4PU"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-09", updated_text="9 December 2026",
    title="How to Find Government Cleaning Contracts to Bid On, for Free (2026)",
    h1="How to find government cleaning contracts to bid on, for free",
    description="Where government cleaning and janitorial contracts are posted, the free saved searches on each portal, and how to get all of them in one morning email for about $0.33 a month.",
    lede="Governments buy cleaning all the time: office cleaning, janitorial services, window cleaning, floor care. Every contract is posted on a public portal, for free, and each portal will email you new ones if you save a search. The catch is that there are several portals, each with its own codes and its own emails. Here is where to look, the free setup on each one, and what one week of real cleaning tenders looked like.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>US federal:</b> search SAM.gov for NAICS code <b>561720</b> (Janitorial Services) and turn on Notify. Free.</li>
<li><b>UK, EU and Canada:</b> Find a Tender and Contracts Finder (UK), TED (EU) and CanadaBuys each have free saved-search emails. Search for CPV code <b>90910000</b> (cleaning services).</li>
<li><b>All of them in one email:</b> a daily alert on the word "cleaning" (or "janitorial") across all these portals costs about <b>$0.33 a month</b>, inside Apify's free $5 monthly credit.</li>
</ul>

<h2>What one week looked like</h2>
<p>From 25 November to 1 December 2026, an alert on cleaning and janitorial keywords found <b>38 new tenders</b>: 15 in the US, 7 in the UK, 5 in Germany and the rest across 9 more countries. 5 of them closed within 7 days, so a weekly check would have missed them. A few of them:</p>
{table(["Tender", "Buyer", "Where", "Deadline", "Value"], [
    ['<a href="https://www.find-tender.service.gov.uk/Notice/111897-2026">Cleaning Services for Milton Keynes City Council</a>', "Milton Keynes City Council", "UK · Find a Tender", "15 Dec 2026", "about $5,874,999"],
    ['<a href="https://sam.gov/opp/74b44d88c9fc4c8fb34d49dbfe52e40f/view">Non-personal janitorial services for NWS Louisville, KY</a>', "NOAA, Dept of Commerce", "US · SAM.gov", "10 Dec 2026", "not published"],
    ['<a href="https://sam.gov/opp/bea5c47dc93547f5a410da2609424d49/view">Janitorial Services for the Hastings WFO</a>', "NOAA, Dept of Commerce", "US · SAM.gov", "14 Dec 2026", "not published"],
    ['<a href="https://canadabuys.canada.ca/en/tender-opportunities?search_filter=cb-26-23007556">Janitorial Services for Saskatoon</a>', "National Research Council of Canada", "Canada · CanadaBuys", "21 Dec 2026", "not published"],
    ['<a href="https://ted.europa.eu/en/notice/-/detail/838990-2026">Daily office cleaning and window cleaning</a> (title in French)', "ONEM", "Belgium · TED", "23 Dec 2026", "about $327,210"],
    ['<a href="https://ted.europa.eu/en/notice/-/detail/839131-2026">Building cleaning services, EU-wide open procedure</a> (title in German)', "Bundesanstalt für Immobilienaufgaben", "Germany · TED", "14 Dec 2026", "not published"],
    ['<a href="https://ted.europa.eu/en/notice/-/detail/838124-2026">Window cleaning for Lund University</a> (title in Swedish)', "Lunds universitet", "Sweden · TED", "24 Jan 2027", "about $974,187"],
])}
<p>The full list of 38 is on our <a href="../samples/janitorial-cleaning-government-tenders/">sample report page</a>.</p>
<p class="sources">Source: Apify run tCI0CK1zETMrYcKM0, dataset vJk7GuZdk3TFQDKkH, 1 Dec 2026. Foreign titles are shown in English here; the alert gives the original title.</p>

<h2>The free way: a saved search on each portal</h2>
{steps([
    '<b>US federal:</b> sign in to <a href="https://sam.gov/">SAM.gov</a> (free Login.gov account), open <b>Contract Opportunities</b>, filter by NAICS <b>561720</b> and your state, then save the search and turn on <b>Notify</b>.',
    '<b>UK:</b> on <a href="https://www.find-tender.service.gov.uk/">Find a Tender</a> and <a href="https://www.contractsfinder.service.gov.uk/">Contracts Finder</a>, search "cleaning", save the search and choose email alerts. Smaller UK contracts are often only on Contracts Finder.',
    '<b>EU:</b> on <a href="https://ted.europa.eu/">TED</a>, search CPV <b>90910000</b> and your countries, then save the search with a notification.',
    '<b>Canada:</b> on <a href="https://canadabuys.canada.ca/">CanadaBuys</a>, search "janitorial", save the search and turn on email notifications.',
])}
<p><b>Where it breaks:</b> four or five accounts and four or five emails, each in its own format. Titles in Europe come in the local language, so a search for "cleaning" misses <i>Gebäudereinigung</i> or <i>nettoyage</i> unless you use the CPV code. And the same tender can arrive twice from two portals.</p>
<p><b>Not covered by any of these:</b> US state, city and school district bids. Those are on each state's own portal; paid bid services collect them.</p>

<h2>The free no-code way: one morning email for all of them</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made cleaning task</a> and create a free Apify account (Google sign-in works, no card).',
    "The keywords are already set to janitorial, custodial and office cleaning. Add or remove words, and pick the countries you bid in. Type your email in <b>Email me the report at</b> and click <b>Save &amp; Start</b>.",
    "A minute later the first list is in your inbox, soonest deadline first, with buyer, value and a link to the official notice.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Daily</b> and add your task. From then on each email has only the tenders you haven't seen.",
])}
<p><b>What it costs:</b> $2 per 1,000 tenders returned, and nothing for tenders filtered out or already sent. At the rate above (38 a week) that's about <b>$0.33 a month</b>. Apify's free plan gives $5 of credit every month, so it runs free. Full details on the <a href="../government-tender-alerts/">government tender alerts</a> page.</p>

<h2>Want to see your own list first?</h2>
<p>Send us your keywords and the countries or states you work in, and we'll run a free sample report: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Cleaning%20tenders&amp;labels=sample-report">short request form</a> or message <a href="https://x.com/PandapiDev">@PandapiDev on X</a>.</p>

<h2>The options compared</h2>
{table(["", "Portal saved searches", "US bid alert services", "GovSpend, GovWin", "Pandapi tender alerts"], [
    ["Price", "Free", "About $49 to $199 a month", "Custom quote (GovWin about $5,000 a year and up)", "<b>about $0.33 a month</b> for cleaning tenders"],
    ["US federal (SAM.gov)", "Yes", "Yes", "Yes", "Yes"],
    ["US state, city and school bids", "Each state's own portal", "Yes", "Yes", "No"],
    ["EU, UK, Canada, World Bank", "One portal at a time", "No", "No", "Yes, in one list"],
    ["One email, no duplicates", "No", "Yes", "Yes", "Yes"],
    ["Contract history, buyer intelligence", "No", "Some", "Yes", "No"],
])}
<p>If most of your work is US state and local cleaning contracts, a bid service or GovSpend covers those portals and we don't. For federal, UK, EU and Canadian cleaning work, the daily alert costs almost nothing.</p>

<div class="card"><p><b>For developers:</b> the same feed is an API on Apify ({a('public-tenders-feed', S, 'Government Tenders Feed')}), with CPV and NAICS filters, webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("SAM.gov", "https://sam.gov/"), ("Find a Tender", "https://www.find-tender.service.gov.uk/"), ("TED", "https://ted.europa.eu/"), ("CanadaBuys", "https://canadabuys.canada.ca/"), ("Apify pricing", "https://apify.com/pricing"), checked="9 December 2026")}
""",
    faq=[
        ("How do I find cleaning contracts to bid on for free?", "Save a search on each government portal: SAM.gov with NAICS 561720 in the US, Find a Tender and Contracts Finder in the UK, TED with CPV 90910000 in the EU and CanadaBuys in Canada. Each one emails you new matches for free."),
        ("What is the NAICS code for janitorial services?", "561720 (Janitorial Services). Window cleaning and floor care contracts are usually posted under the same code on SAM.gov."),
        ("What is the CPV code for cleaning services?", "90910000 (Cleaning services). Building cleaning is 90911200 and window cleaning 90911300."),
        ("Can I get cleaning tenders from several countries in one email?", "Yes. A daily alert covering SAM.gov, TED, the UK portals, CanadaBuys and the World Bank puts them in one list. For cleaning keywords it costs about $0.33 a month, inside Apify's free $5 monthly credit."),
        ("Does this include US state and local cleaning bids?", "No. In the US it covers federal notices from SAM.gov. State, city and school district bids are on each state's own portal."),
    ],
    related=["sam-gov-email-alerts", "govwin-alternative", "government-tenders-api"],
    free_tools=[],
)

# GovSpend alternative (Daily distribution 2026-12-10; engine public-tenders-feed, run C0k3XcBWbtfQfCmah) ---
S = "govspend-alternative"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-10", updated_text="10 December 2026",
    title="GovSpend Alternative: Daily Tender Alerts Under $1 a Month (2026)",
    h1="GovSpend alternative: new tenders on your keywords every morning, for under $1 a month",
    description="GovSpend sells US public-sector spend data by quote. If you mainly need new tenders on your keywords from SAM.gov, the EU, the UK and Canada, a daily alert costs under $1 a month.",
    lede="GovSpend is built for teams that sell to US state, local and education buyers: what agencies buy, what they pay, who holds the contract and when it comes up for renewal. It doesn't publish prices; you book a demo and get a quote. If what you need is simpler, \"email me the new tenders on my keywords every morning\", and you bid on federal, European, UK or Canadian work, a daily alert does that for well under $1 a month.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You sell to US state and local government</b> and need past purchase orders, contract renewal dates and buyer intelligence: GovSpend (or GovWin) is built for that, and we don't cover state and local portals.</li>
<li><b>You want new tenders on your keywords every morning</b> from SAM.gov, TED (EU), the UK portals, CanadaBuys and the World Bank: a daily alert costs <b>about $0.60 a month</b>. <a href="../government-tender-alerts/">See how it works</a>.</li>
</ul>

<h2>Side by side</h2>
{table(["", "GovSpend", "Pandapi tender alerts"], [
    ["Price", "Not published: demo and quote", "<b>about $0.60 a month</b> for a daily alert that finds about 10 new tenders a day"],
    ["US state, local and K-12", "Yes, its main strength", "No"],
    ["US federal", "Yes (through its Fedmine product)", "Yes (SAM.gov)"],
    ["EU, UK, Canada, World Bank", "No", "Yes, in one list"],
    ["Past purchase orders, spend, contract renewals", "Yes", "No"],
    ["Daily email with only new tenders on your keywords", "Ask in the demo", "Yes"],
    ["Contract and setup", "Sales call, subscription", "None. Apify's free plan includes $5 of credit every month, no card"],
])}

<h2>A real example</h2>
<p>An alert on cybersecurity keywords, run on 25 November 2026, found <b>27 new tenders</b> in the US, Europe, Canada and the Middle East, 4 of them closing within 7 days. A few of them:</p>
{table(["Tender", "Buyer", "Where", "Deadline", "Value"], [
    ['<a href="https://sam.gov/opp/5ed6173d3e954a7e824b7e2513930985/view">PCI DSS Compliance Validation, Penetration Testing and ASV Vulnerability Scanning</a>', "US Army Contracting Command", "US · SAM.gov", "7 Dec 2026", "not published"],
    ['<a href="https://ted.europa.eu/en/notice/-/detail/817289-2026">Provision of Cyber Security Services</a>', "Malta Information Technology Agency", "Malta · TED", "5 Jan 2027", "about $578,462"],
    ['<a href="https://ted.europa.eu/en/notice/-/detail/816280-2026">Renewal and support of the Darktrace cybersecurity platform</a>', "Tusla Child and Family Agency", "Ireland · TED", "8 Jan 2027", "about $6,561,000"],
    ['<a href="https://ted.europa.eu/en/notice/-/detail/810385-2026">Digital cyber forensic system</a> (title in Romanian)', "Direcția Generală de Protecție Internă", "Romania · TED", "4 Jan 2027", "about $157,890"],
])}
<p>The full list is on our <a href="../samples/cybersecurity-government-tenders/">sample report page</a>.</p>
<p class="sources">Source: Apify run C0k3XcBWbtfQfCmah, dataset JGwiRk93bLCYuWRh3, 25 Nov 2026. Foreign titles are shown in English here; the alert gives the original title.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Type your keywords (for example <code>cybersecurity</code> or <code>janitorial</code>), pick the countries you bid in, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Daily</b> and add your task. Each morning's email has only the tenders you haven't seen.",
])}
<p><b>What it costs:</b> $2 per 1,000 tenders returned, and nothing for tenders filtered out or already sent. About 10 new tenders a day is about $0.60 a month, inside Apify's free $5 monthly credit.</p>

<h2>Want to see your own list first?</h2>
<p>Send us your keywords and the countries you work in, and we'll run a free sample report: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">short request form</a> or message us through the <a href="../government-tender-alerts/">tender alerts page</a>.</p>

<h2>Where GovSpend is the better choice</h2>
<ul><li>Most of your buyers are US states, cities, counties or school districts.</li><li>You plan around contract renewal dates and want to know who holds the current contract and what they charge.</li><li>Your team wants buyer contacts and account intelligence in one platform.</li></ul>
<p>Free ways to start: <a href="../sam-gov-email-alerts/">SAM.gov's own email alerts</a> for federal work, and each state's procurement portal, most of which offer free bid notifications after you register as a vendor.</p>

<div class="card"><p><b>For developers:</b> the same feed is an API on Apify ({a('public-tenders-feed', S, 'Government Tenders Feed')}), with CPV and NAICS filters, webhooks, n8n and Make integrations and an MCP server for AI agents.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("GovSpend", "https://govspend.com/"), ("SAM.gov", "https://sam.gov/"), ("TED", "https://ted.europa.eu/"), ("Apify pricing", "https://apify.com/pricing"), checked="10 December 2026")}
""",
    faq=[
        ("Is there a cheaper alternative to GovSpend?", "For daily alerts on new tenders, yes: a scheduled alert covering SAM.gov, TED, the UK portals, CanadaBuys and the World Bank costs about $0.60 a month, inside Apify's free $5 monthly credit. For US state and local spend data and contract renewals, GovSpend and GovWin are still the tools to compare."),
        ("How much does GovSpend cost?", "GovSpend doesn't publish prices on its website. You book a demo and get a quote, checked 10 December 2026."),
        ("Does this include US state and local bids?", "No. In the US it covers federal notices from SAM.gov. State, city and school district bids are on each state's own portal."),
        ("Can I filter by NAICS or CPV code?", "Yes: NAICS codes for SAM.gov, CPV codes for European tenders, countries, a minimum value and words to exclude."),
    ],
    related=["govwin-alternative", "sam-gov-email-alerts", "find-government-cleaning-contracts"],
    free_tools=[],
)

# Appbot alternative (Daily distribution 2026-12-11; engine google-play-reviews-scraper, runs t4Q172XGgfgAO4jdc, iVF0rX6o8kr7UA5Kv) ---
S = "appbot-alternative"
_GP = "https://console.apify.com/create-task-from-example/Y90LfxPgMSuWchgIf"
_AS = "https://console.apify.com/create-task-from-example/uHrs9Rjcw3VtIOEUs"
_SH = "https://console.apify.com/create-task-from-example/NA2oUfvAr1tIuaFQ9"
page(
    slug=S, tool="google-play-reviews-scraper", published="2026-12-11", updated_text="11 December 2026",
    title="Appbot Alternative: App Review Alerts for Cents a Month (2026)",
    h1="Appbot alternative: new app reviews and reply reminders in your inbox, for cents a month",
    description="Appbot starts at $49 a month. If you mainly need new App Store, Google Play or Shopify App Store reviews by email, plus a reminder when a bad review has no reply, it costs cents.",
    lede="Appbot is a review analytics platform for app teams: sentiment, topics, dashboards, replies from one place and integrations with Slack, Zendesk and Teams. Plans start at $49 a month. If what you need is simpler, \"email me every new review of my app and my competitors' apps, and remind me when a bad review still has no reply\", that costs cents a month. It also covers the <b>Shopify App Store</b>, which Appbot doesn't list.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>Your support team answers reviews every day</b> and wants sentiment, topics and dashboards for several people: Appbot is built for that.</li>
<li><b>You want new reviews by email, a reminder for unanswered 1 to 3 star reviews, and a rating-drop alert</b>, for your apps and your competitors': <b>about $0.20 a month</b> for 5 apps. <a href="../app-review-alerts/">See how it works</a>.</li>
<li><b>You make a Shopify app:</b> Appbot covers the App Store, Google Play and Microsoft Store, not the Shopify App Store. <a href="../shopify-app-review-alerts/">Shopify App Store review alerts</a>.</li>
</ul>

<h2>Side by side</h2>
{table(["", "Appbot", "Pandapi review alerts"], [
    ["Price", "Small $49 a month billed yearly ($59 monthly), Medium $99 ($119), Large from $166 ($219)", "<b>about $0.20 a month</b> for 5 apps with a few new reviews a day"],
    ["Stores", "App Store, Google Play, Microsoft Store", "App Store, Google Play, <b>Shopify App Store</b>"],
    ["New reviews by email", "Yes, daily or continuous email reports", "Yes, only reviews you haven't seen"],
    ["Reminder for bad reviews with no reply", "Not listed", "Yes: 1 to 3 star reviews from the last 30 days still waiting for a reply, oldest first (Google Play, Shopify)"],
    ["Rating-drop alert", "Ratings history", "Yes: an email when an app's store rating falls (Google Play, Shopify)"],
    ["Competitor apps", "Yes", "Yes, any public app"],
    ["Reply from the tool, sentiment, topics, translations", "Yes", "No: you reply in the store console from the link"],
    ["Users", "1 user on Small, 3 on Medium", "No seats: the email goes to your Apify account address; forward it or post it to Slack"],
    ["Contract", "14-day trial, then a plan", "None. Apify's free plan includes $5 of credit every month, no card"],
])}

<h2>A real example</h2>
<p>A Google Play alert on <b>Todoist</b>, run on 7 December 2026, found one new review and <b>3 low reviews still waiting for a developer reply</b>. This is the email's text:</p>
{table(["Stars", "Review", "Waiting"], [
    ["★☆☆☆☆", "\"Requires account. No thanks...\" (25 Nov 2026)", "12 days"],
    ["★★★☆☆", "\"every time you put Christmas or Xmas into a task it automatically assigns it to December 25th no matter what you do...\" (3 Dec 2026)", "4 days"],
    ["★☆☆☆☆", "\"Looks nice, but i can't set a due-date for a task to next week, and yet plan it into my day today...\" (6 Dec 2026)", "1 day"],
])}
<p>Each line links to the review on Google Play, so you can answer it in one click. The same check on the Shopify App Store, on 6 December 2026, flagged an 11-day-old 3-star review of <b>Loox</b> with no reply. On 11 December the alert saved Todoist's rating (4.60 stars from 309,038 ratings) as the starting point for rating-drop emails.</p>
<p class="sources">Source: Apify runs t4Q172XGgfgAO4jdc (dataset S6GzhMqIXHNrNc8HB, 7 Dec 2026), iVF0rX6o8kr7UA5Kv (dataset VVWcUUCnpBd5Mcyzs, 6 Dec 2026) and 9bFgRzl7jLKpDCFFK (11 Dec 2026). Reviewer names are not collected.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'Open the ready-made alert for <a href="{_GP}">Google Play</a>, the <a href="{_AS}">App Store</a> or the <a href="{_SH}">Shopify App Store</a>, and create a free Apify account (Google sign-in works, no card).',
    "Paste your app and your competitors' apps, one per line. Switch on <b>Remind me about unanswered 1-3 star reviews</b>, type your email in <b>Email me the report at</b>, and click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Daily</b> and add your task. Days with nothing new send no email.",
])}
<p><b>What it costs:</b> $0.10 per 1,000 Google Play or Shopify reviews, $0.15 per 1,000 App Store reviews, and a rating row per app per run if you switch it on ($0.001 on the App Store and Google Play, $0.002 on Shopify). Reviews you already got are free. Your app and 4 competitors, daily, with a few new reviews a day, is about $0.20 a month (about $0.35 on Shopify), inside Apify's free $5 monthly credit.</p>

<h2>Want to see your own report first?</h2>
<p>Send us your app's store link (and a competitor's), and we'll run a free sample report: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20App%20review%20alerts&amp;labels=sample-report">short request form</a>.</p>

<h2>Where Appbot is the better choice</h2>
<ul><li>Several people reply to reviews every day and want one shared inbox with auto-replies.</li><li>You want sentiment and topic charts across thousands of reviews, in many languages, with translation.</li><li>You send reviews into Zendesk, Jira or Teams as tickets.</li></ul>

<div class="card"><p><b>For developers:</b> the same alerts are APIs on Apify ({a('google-play-reviews-scraper', S, 'Google Play Reviews Scraper')}, {a('app-store-reviews-scraper', S, 'App Store Reviews Scraper')}, {a('shopify-app-store-reviews', S, 'Shopify App Store Reviews')}), with CSV, Excel and JSON exports, webhooks and only-new-reviews monitoring.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("Appbot plans", "https://appbot.co/plans/"), ("Apify pricing", "https://apify.com/pricing"), checked="11 December 2026")}
""",
    faq=[
        ("Is there a cheaper alternative to Appbot?", "For new review emails, reply reminders and rating-drop alerts, yes: about $0.20 a month for 5 apps, inside Apify's free $5 monthly credit. For shared reply inboxes, sentiment and topic analysis, Appbot and AppFollow are the tools to compare."),
        ("How much does Appbot cost?", "Small is $49 a month billed yearly or $59 monthly, Medium $99 or $119, Large from $166 or $219, Premium from $479 billed yearly, with a 14-day free trial (appbot.co/plans, checked 11 December 2026)."),
        ("Does Appbot track Shopify App Store reviews?", "Its plans page lists iOS, Google Play and Windows app reviews. Shopify app makers can use our Shopify App Store review alerts instead."),
        ("Can I reply to reviews from the email?", "Each review links to its page in the store, where you reply from your developer or partner account. The tool itself doesn't post replies."),
    ],
    related=["appfollow-alternative", "export-google-play-reviews", "shopify-app-reviews-export"],
    free_tools=[],
)

# Tutorial (Fri 2026-12-11): reply to app reviews + unanswered-review reminders. Runs t4Q172XGgfgAO4jdc, iVF0rX6o8kr7UA5Kv ---
S = "reply-to-app-reviews"
_GP = "https://console.apify.com/create-task-from-example/Y90LfxPgMSuWchgIf"
_SH = "https://console.apify.com/create-task-from-example/NA2oUfvAr1tIuaFQ9"
page(
    slug=S, tool="google-play-reviews-scraper", published="2026-12-11", updated_text="11 December 2026",
    title="How to Reply to App Reviews and Never Miss a Bad One (Free, 2026)",
    h1="How to reply to Google Play, App Store and Shopify app reviews, and never miss a bad one (free)",
    description="Where to reply to reviews on Google Play, the App Store and the Shopify App Store, what to write, and a free daily reminder for 1 to 3 star reviews that still have no reply.",
    lede="You reply to Google Play reviews in Play Console, to App Store reviews in App Store Connect, and to Shopify App Store reviews in the Partner Dashboard. The hard part isn't the reply, it's noticing the bad review in time. Below: the steps for each store, what to write, and a free daily email that lists every 1 to 3 star review still waiting for your answer.",
    body=f"""
<h2>Where to reply, store by store</h2>
{table(["Store", "Where", "Good to know"], [
    ["Google Play", "Play Console: open your app, then <b>Ratings and reviews</b>, then <b>Reviews</b>, and click <b>Reply</b> under the review", "Replies are public and limited to <b>350 characters</b>. Editing a reply doesn't notify the user again"],
    ["App Store", "App Store Connect: open your app, then <b>Ratings and Reviews</b>, and click <b>Respond</b>", "Needs the Admin or Customer Support role. One response per review, shown within 24 hours. The customer is notified and can update their review"],
    ["Shopify App Store", "Partner Dashboard: <b>Apps</b>, your app, <b>View and reply to reviews</b> in Latest merchant feedback, then <b>Reply</b>", "Needs the owner or the Manage public listings permission. The merchant gets an email, and another one each time you edit the reply. They can change their stars"],
])}

<h2>What to write</h2>
<ul>
<li><b>Reply within a day or two.</b> On the App Store and the Shopify App Store the reviewer is told about your reply and can update their review, stars included.</li>
<li><b>Name the problem, then the next step:</b> "Sorry the reminders stopped after the update. We fixed it in version 12.4; if it still happens, write to support@... with your phone model."</li>
<li><b>Keep it short and plain.</b> Google Play cuts you at 350 characters anyway, and everyone else reading the page skims.</li>
<li><b>No selling.</b> Shopify's own guidance says the reply isn't the place to promote features or other apps, except to say that a feature an old review asked for now exists.</li>
<li><b>Come back and edit</b> when you ship the fix (on Shopify, remember each edit emails the merchant).</li>
</ul>

<h2>The free manual way, and where it breaks</h2>
<p>Open each console every morning and sort reviews by newest. It works for one app with a few reviews a week. It breaks when you have several apps or stores, when a 2-star review lands on a Friday night and is a week old by the time someone sees it, and when you also want to watch your competitors' reviews, which no console shows.</p>

<h2>The free reminder: every unanswered 1 to 3 star review, by email</h2>
<p>Our review alerts read the public store pages once a day. With <b>Remind me about unanswered 1-3 star reviews</b> switched on, each email also lists the low reviews from the last 30 days that still have no developer reply, oldest first, with a link to each. A review that has waited 2 days gets its own email, once. This works on <b>Google Play</b> and the <b>Shopify App Store</b>; Apple's public review feed doesn't show developer responses, so for the App Store you get new reviews only.</p>

<h3>A real example</h3>
<p>The Google Play alert on <b>Todoist</b>, 7 December 2026: one new review, and <b>3 low reviews waiting for a reply</b>.</p>
{table(["Stars", "Review", "Waiting"], [
    ["★☆☆☆☆", "\"Requires account. No thanks...\" (25 Nov 2026)", "12 days"],
    ["★★★☆☆", "\"every time you put Christmas or Xmas into a task it automatically assigns it to December 25th no matter what you do...\" (3 Dec 2026)", "4 days"],
    ["★☆☆☆☆", "\"Looks nice, but i can't set a due-date for a task to next week, and yet plan it into my day today...\" (6 Dec 2026)", "1 day"],
])}
<p>On the Shopify App Store the same check, on 6 December 2026, flagged a 3-star review of <b>Loox</b> that had waited 11 days. It works on competitors' apps too, which tells you which of their unhappy users nobody is talking to.</p>
<p class="sources">Source: Apify runs t4Q172XGgfgAO4jdc (dataset S6GzhMqIXHNrNc8HB, 7 Dec 2026) and iVF0rX6o8kr7UA5Kv (dataset VVWcUUCnpBd5Mcyzs, 6 Dec 2026). Reviewer names are not collected.</p>

<h3>Set it up in 3 minutes, no code</h3>
{steps([
    f'Open the ready-made alert for <a href="{_GP}">Google Play</a> or the <a href="{_SH}">Shopify App Store</a> and create a free Apify account (Google sign-in works, no card).',
    "Paste your app (and competitors' apps if you like), one per line. Switch on <b>Remind me about unanswered 1-3 star reviews</b>, type your email in <b>Email me the report at</b>, and click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Daily</b> and add your task. Days with nothing new and nothing overdue send no email. Want it in Slack instead? See the steps on the <a href=\"../app-review-alerts/\">app review alerts page</a>.",
])}
<p><b>What it costs:</b> $0.10 per 1,000 new reviews, plus a rating row per app per run if you switch it on ($0.001 on Google Play, $0.002 on Shopify). The reminder check itself is free. Your app and 4 competitors, daily, is about $0.20 a month on Google Play and $0.35 on Shopify, inside Apify's free $5 monthly credit.</p>
<p>Want to see it on your app first? Send us the store link and we'll run a free sample report: <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20App%20review%20alerts&amp;labels=sample-report">short request form</a>.</p>

<h2>Other ways to get reminded</h2>
{table(["", "Price", "Reply from the tool", "Unanswered-review reminder"], [
    ["Checking the consoles yourself", "Free", "Yes", "No"],
    ["Pandapi review alerts", "About $0.20 a month for 5 apps", "No: links to the console", "Yes (Google Play, Shopify App Store)"],
    ["Appbot (App Store, Google Play, Microsoft Store)", "From $49 a month billed yearly", "Yes, on Large", "Not listed"],
    ["AppFollow", "Plans listed at $19 (ASO), $179 and $599 a month", "Yes, with AI replies", "Review inbox"],
])}
<p>If several people answer reviews all day, a shared inbox like Appbot or AppFollow is worth paying for. If you just need to know which bad reviews are still waiting, the email is enough. More: <a href="../appbot-alternative/">Appbot alternative</a>, <a href="../appfollow-alternative/">AppFollow alternatives</a>.</p>

<div class="card"><p><b>For developers:</b> the same data is available as APIs on Apify ({a('google-play-reviews-scraper', S, 'Google Play Reviews Scraper')}, {a('shopify-app-store-reviews', S, 'Shopify App Store Reviews')}), with a <code>waitingForReply</code> count in each run's summary, webhooks and n8n and Make integrations.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("Google Play Developer API: reply to reviews", "https://developers.google.com/android-publisher/reply-to-reviews"), ("App Store Connect Help: respond to reviews", "https://developer.apple.com/help/app-store-connect/monitor-ratings-and-reviews/respond-to-reviews"), ("Shopify: manage app reviews", "https://shopify.dev/docs/apps/launch/marketing/manage-app-reviews"), ("Shopify Partners blog: reply to reviews", "https://www.shopify.com/partners/blog/reply-to-reviews"), ("Appbot plans", "https://appbot.co/plans/"), checked="11 December 2026")}
""",
    faq=[
        ("How do I reply to Google Play reviews?", "In Play Console, open your app, go to Ratings and reviews, then Reviews, and click Reply under the review. Replies are public and can be up to 350 characters."),
        ("How do I respond to App Store reviews?", "In App Store Connect, open your app, go to Ratings and Reviews and click Respond. You need the Admin or Customer Support role; the response shows within 24 hours and the customer is notified."),
        ("How do I reply to Shopify App Store reviews?", "In the Partner Dashboard, open Apps, pick your app and choose View and reply to reviews. The merchant gets an email, and another one each time you edit the reply."),
        ("Can I get reminded about reviews I haven't answered?", "Yes. A daily alert with Remind me about unanswered 1-3 star reviews lists the low reviews from the last 30 days with no reply, oldest first, for Google Play and the Shopify App Store. It costs cents a month."),
        ("Can a user change their rating after I reply?", "Yes. On the App Store and the Shopify App Store the reviewer is notified of your reply and can edit their review, stars included. Google Play users can edit their reviews too."),
    ],
    related=["export-google-play-reviews", "appfollow-alternative", "shopify-app-reviews-export"],
    free_tools=[],
)

# Best free price monitoring software (Daily distribution 2026-12-12; engine shopify-products-price-monitor, runs AjuzoIwqz4ND0DFe5, eHxVRcjll7YmXybW7) ---
S = "free-price-monitoring-software"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-12-12", updated_text="12 December 2026",
    title="Free Competitor Price Monitoring Software: 6 Options Compared (2026)",
    h1="Free competitor price monitoring software: what the free plans really cover",
    description="Free plans of Visualping, Distill.io, Pricefy and others compared for watching competitor prices, plus a Google Sheet and a Shopify store monitor that costs cents a month.",
    lede="Most price monitoring tools have a free plan or a trial, but the free part is small: a few pages, no alerts, or 14 days. Which one fits depends on where your competitors sell and how many products you need to watch. Here is what each free option actually gives you, checked on each tool's own pricing page.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>A few product pages on any site:</b> Visualping's free plan (5 pages) or Distill.io's free browser extension.</li>
<li><b>Your competitors sell on Shopify or WooCommerce</b> and you want their whole store, not a few pages: a daily store monitor costs <b>about $0.30 a month</b> for 3 stores of 100 products, inside Apify's free $5 monthly credit. <a href="../competitor-price-monitoring/">See how it works</a>.</li>
<li><b>Marketplaces (Amazon, Walmart) or hundreds of matched products:</b> a paid tool like Prisync, Price2Spy or Pricefy. Use the trial to test the matching first.</li>
</ul>

<h2>What each free option covers</h2>
{table(["Option", "Free plan", "Alerts on the free plan", "Paid from", "Best for"], [
    ["Google Sheets (IMPORTXML)", "Free", "No: you open the sheet", "Free", "10-20 pages you check by hand; breaks when a site changes its layout or blocks Google"],
    ["Visualping", "5 pages, 150 checks a month", "Yes, by email", "$14 a month (10 pages)", "Any kind of page, a handful of products"],
    ["Distill.io", "25 monitors, 5 of them in the cloud (every 6 hours), 30 email alerts a month", "Yes, limited", "$15 a month (50 monitors)", "A few pages checked often while your computer is on"],
    ["Pricefy", "50 products, 5 competitors, checked once a day", "No change alerts", "$49 a month (100 products)", "Matching your catalog to competitors on many sites"],
    ["Prisync", "14-day free trial", "During the trial", "$99 a month (100 products)", "Retailers with a mapped catalog"],
    ["Price2Spy", "Free trial only", "During the trial", "Prices not listed publicly", "Marketplaces, MAP monitoring, repricing"],
    ["Pandapi store monitor", "Inside Apify's free $5 monthly credit", "Yes, by email, Slack or Google Sheets", "About $0.30 a month for 3 stores of 100 products", "Whole Shopify or WooCommerce stores: price changes, sell-outs and new products"],
])}
<p>Page watchers alert you about the pages you picked. A new product or a cut on a product you didn't pick goes unseen, which matters most on sale days.</p>

<h2>A real example: Black Friday</h2>
<p>We recorded six well-known Shopify stores on 25 November 2026 and checked them again on Black Friday morning, 27 November. Three of the changes:</p>
{table(["Store", "What changed", "With 5 watched pages"], [
    ["Kylie Cosmetics", "Prices cut on <b>16 products</b>, median 30% off (Skin Tint Blurring Elixir $35 to $23.80)", "Seen only if you picked those products"],
    ["Rothy's", "Prices cut on <b>18 clogs</b> (16.8% off) and sizes sold out on 47 products", "A few of them at most"],
    ["ColourPop", "<b>6 new products</b> (for example the Bright Nights palette, $74) and 4 back in stock", "New products have no watcher yet"],
])}
<p>The store monitor's email listed every change across the 6 stores in one message. That Black Friday email cost about $0.97, because every size counts as a change; a normal day costs a few cents.</p>
<p class="sources">Source: Apify runs AjuzoIwqz4ND0DFe5 (dataset xpm1HG3aKSMeH8R3r) and eHxVRcjll7YmXybW7 (dataset zicTv8e2t4qHNXHKc), 27 Nov 2026, compared with the 25 Nov baseline.</p>

<h2>Set up the free store monitor in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Paste your competitors' store links, one per line, type your email in <b>Email me the report at</b>, and click <b>Save &amp; Start</b>. The first run saves the starting point.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Daily</b> and add your task. Each morning you get only what changed. Slack and Google Sheets steps are on the <a href=\"../competitor-price-monitoring/\">competitor price monitoring page</a>.",
])}
<p><b>What it costs:</b> $0.50 per 1,000 products on the first run, then $1 per 1,000 changes. Unchanged products are free. 3 stores of 100 products checked daily is about $0.30 a month.</p>

<h2>Want to see a report on your competitor first?</h2>
<p>Send us a competitor's store link and we'll run a free sample report: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20price%20alerts&amp;labels=sample-report">short request form</a>.</p>

<h2>How to choose</h2>
<ul>
<li><b>Fewer than 5 products, any site:</b> start with Visualping or Distill.io free.</li>
<li><b>A competitor's whole Shopify store:</b> the store monitor, because it needs no list of pages and catches new products.</li>
<li><b>Amazon, big retailers, or repricing:</b> trial Prisync, Price2Spy or Pricefy; read our comparisons first: <a href="../prisync-alternative/">Prisync</a>, <a href="../price2spy-alternative/">Price2Spy</a>, <a href="../pricefy-alternative/">Pricefy</a>, <a href="../visualping-alternative/">Visualping</a>, <a href="../distill-io-alternative/">Distill.io</a>.</li>
</ul>

<div class="card"><p><b>For developers:</b> the monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Shopify Products & Price Monitor')}) with JSON, CSV and Excel output, webhooks and n8n and Make integrations.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("Visualping pricing", "https://visualping.io/pricing"), ("Distill.io pricing (checked 2 Dec 2026)", "https://distill.io/pricing/"), ("Pricefy pricing", "https://www.pricefy.io/pricing"), ("Prisync pricing", "https://prisync.com/pricing/"), ("Price2Spy pricing (checked 27 Nov 2026)", "https://www.price2spy.com/pricing.html"), ("Apify pricing", "https://apify.com/pricing"), checked="12 December 2026 (Visualping, Pricefy, Prisync); Distill.io 2 December, Price2Spy 27 November")}
""",
    faq=[
        ("Is there free competitor price monitoring software?", "Yes, with limits: Visualping watches 5 pages free, Distill.io runs 5 cloud monitors free, Pricefy tracks 50 products free without alerts. For whole Shopify or WooCommerce stores, a daily monitor costs about $0.30 a month, inside Apify's free $5 monthly credit."),
        ("Can I track competitor prices in Google Sheets?", "Yes, with IMPORTXML on each product page. It's free, but it has no alerts, and it stops working when a site changes its layout or blocks Google's fetcher."),
        ("Which free tool sends price change alerts?", "Visualping and Distill.io send email alerts on their free plans for the pages you pick. Pricefy's free plan has no change alerts."),
        ("Does it work for Amazon prices?", "The store monitor reads Shopify and WooCommerce stores only. For Amazon, use a tool built for marketplaces, such as Price2Spy or Prisync."),
    ],
    related=["prisync-alternative", "pricefy-alternative", "visualping-alternative"],
    free_tools=["shopify-store-analyzer"],
)

# Minderest alternative (Daily distribution 2026-12-13; engine shopify-products-price-monitor, runs AjuzoIwqz4ND0DFe5, eHxVRcjll7YmXybW7) ---
S = "minderest-alternative"
_TASK = "https://console.apify.com/create-task-from-example/Zhd4WMwiEeWgKkVXT"
page(
    slug=S, tool="shopify-products-price-monitor", published="2026-12-13", updated_text="13 December 2026",
    title="Minderest Alternative for Small Shopify Brands: Price Alerts for Cents (2026)",
    h1="Minderest alternative: competitor price alerts for small online stores, for cents a month",
    description="Minderest is an enterprise pricing platform sold by demo. If your competitors sell on Shopify or WooCommerce and you want a daily email of their price cuts, sell-outs and new products, it costs about $0.30 a month.",
    lede="Minderest is a price intelligence and AI dynamic pricing platform for large retailers and brands: it monitors retailers, marketplaces and comparison sites in many countries, and its sister product Reactev sets prices automatically. It doesn't publish prices; you request a demo. A small store usually needs something much simpler: \"email me when a competitor changes a price, sells out or launches a product\". If those competitors run on Shopify or WooCommerce, that costs about $0.30 a month.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You're a large retailer or brand</b> that needs marketplaces, comparison sites, MAP monitoring and automatic repricing across thousands of products: Minderest (or Price2Spy, Prisync) is built for that.</li>
<li><b>Your competitors sell on Shopify or WooCommerce</b> and you want a morning email of what changed in their whole store: <b>about $0.30 a month</b> for 3 stores of 100 products. <a href="../competitor-price-monitoring/">See how it works</a>.</li>
</ul>

<h2>Side by side</h2>
{table(["", "Minderest", "Pandapi price alerts"], [
    ["Price", "Not published: request a demo", "<b>about $0.30 a month</b> for 3 stores of 100 products checked daily"],
    ["What it watches", "Retailers, marketplaces and comparison sites, any country", "Whole Shopify and WooCommerce stores"],
    ["Product matching", "Done for you, by their team and AI", "None needed: every product in the store is read"],
    ["New products and sell-outs", "Catalogue and assortment tools", "Yes, in the same daily email"],
    ["Dynamic pricing, MAP monitoring", "Yes (Reactev, MAP and MSRP monitoring)", "No"],
    ["Contract and setup", "Sales demo, onboarding", "None. Apify's free plan includes $5 of credit every month, no card"],
])}

<h2>A real example: Black Friday</h2>
<p>We recorded six well-known Shopify stores on 25 November 2026 and checked them again on Black Friday morning, 27 November. Three of the changes in that morning's email:</p>
{table(["Store", "What changed"], [
    ["Kylie Cosmetics", "Prices cut on <b>16 products</b>, median 30% off (Skin Tint Blurring Elixir $35 to $23.80)"],
    ["Rothy's", "Prices cut on <b>18 clogs</b> (16.8% off) and sizes sold out on 47 products"],
    ["ColourPop", "<b>6 new products</b> (for example the Bright Nights palette, $74) and 4 back in stock"],
])}
<p>That Black Friday email listed every change across the 6 stores and cost about $0.97, because every size counts as a change. A normal day costs a few cents.</p>
<p class="sources">Source: Apify runs AjuzoIwqz4ND0DFe5 (dataset xpm1HG3aKSMeH8R3r) and eHxVRcjll7YmXybW7 (dataset zicTv8e2t4qHNXHKc), 27 Nov 2026, compared with the 25 Nov baseline.</p>

<h2>Set it up in 3 minutes, no code</h2>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Paste your competitors' store links, one per line, type your email in <b>Email me the report at</b>, and click <b>Save &amp; Start</b>. The first run saves the starting point.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Daily</b> and add your task. Each morning you get only what changed. Slack and Google Sheets steps are on the <a href=\"../competitor-price-monitoring/\">competitor price monitoring page</a>.",
])}
<p><b>What it costs:</b> $0.50 per 1,000 products on the first run, then $1 per 1,000 changes. Unchanged products are free.</p>

<h2>Want to see a report on your competitor first?</h2>
<p>Send us a competitor's store link and we'll run a free sample report: open a <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Competitor%20price%20alerts&amp;labels=sample-report">short request form</a>.</p>

<h2>Where Minderest is the better choice</h2>
<ul><li>Your competitors are marketplaces, big-box retailers or comparison sites, not Shopify stores.</li><li>You want prices set automatically from demand and market position.</li><li>You're a brand that needs MAP and MSRP compliance across many resellers.</li></ul>
<p>Other comparisons: <a href="../prisync-alternative/">Prisync</a>, <a href="../price2spy-alternative/">Price2Spy</a>, <a href="../pricefy-alternative/">Pricefy</a>, and <a href="../free-price-monitoring-software/">free price monitoring software</a>.</p>

<div class="card"><p><b>For developers:</b> the monitor is an API on Apify ({a('shopify-products-price-monitor', S, 'Shopify Products & Price Monitor')}) with JSON, CSV and Excel output, webhooks and n8n and Make integrations.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("Minderest", "https://www.minderest.com/"), ("Apify pricing", "https://apify.com/pricing"), checked="13 December 2026")}
""",
    faq=[
        ("Is there a cheaper alternative to Minderest?", "For competitors on Shopify or WooCommerce, yes: a daily store monitor costs about $0.30 a month for 3 stores of 100 products, inside Apify's free $5 monthly credit. For marketplaces, MAP monitoring and dynamic pricing, compare Minderest with Price2Spy and Prisync."),
        ("How much does Minderest cost?", "Minderest doesn't publish prices on its website; you request a demo (checked 13 December 2026)."),
        ("Does this track Amazon prices?", "No. It reads Shopify and WooCommerce stores only."),
        ("Do I need to match my products to theirs?", "No. The monitor reads every product in the competitor's store and reports what changed."),
    ],
    related=["prisync-alternative", "price2spy-alternative", "free-price-monitoring-software"],
    free_tools=["shopify-store-analyzer"],
)

# Tutorial (Mon 2026-12-14): find government tenders in the UK for free. Run tCI0CK1zETMrYcKM0 (dataset vJk7GuZdk3TFQDKkH) ---
S = "find-tenders-uk"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-14", updated_text="14 December 2026",
    title="How to Find Government Tenders in the UK for Free (2026)",
    h1="How to find government tenders in the UK for free",
    description="Where UK public sector tenders are published (Find a Tender and Contracts Finder), how to get free email alerts from both, and a free weekly email of new bids for your trade.",
    lede="UK public sector contracts are published on two free government websites: <b>Find a Tender</b> for larger contracts and <b>Contracts Finder</b> for smaller ones. Search both for your keywords, save the searches so they email you, and add the portals your local councils use. Or get one free weekly email that already combines them for your trade.",
    body=f"""
<h2>Where UK tenders are published</h2>
{table(["Website", "What's on it", "Free email alerts"], [
    ['<a href="https://www.find-tender.service.gov.uk/">Find a Tender</a>', "Contracts above the UK procurement thresholds, from central government, councils, the NHS, schools and housing associations", "Yes: sign in and save a search"],
    ['<a href="https://www.contractsfinder.service.gov.uk/">Contracts Finder</a>', "Lower-value contracts from central government and the wider public sector", "Yes: sign in and save a search"],
    ["Council and NHS e-tendering portals", "Where you download the documents and submit your bid; some smaller contracts only appear here", "Usually, after you register as a supplier"],
])}
<p>Most bids you'll win as a small business start on one of the first two websites, then send you to the buyer's own portal to bid.</p>

<h2>The free manual way</h2>
{steps([
    "Create a free account on Find a Tender and on Contracts Finder.",
    "Search each for the words buyers use for your work. Try several: <code>cleaning</code>, <code>janitorial</code>, <code>window cleaning</code>, <code>facilities management</code>. Narrow by region if you only work locally.",
    "Save each search so new matches arrive by email, and check the email every morning.",
])}
<p><b>Where it breaks:</b> two sites with two sets of saved searches, so the same tender can arrive twice, or not at all if a buyer used a word you didn't think of. Deadlines are inside each notice, so it's easy to open one with four days left. And UK-only alerts miss Irish, EU, US and Canadian work if you can deliver there too.</p>

<h2>A real example: one week of UK cleaning tenders</h2>
<p>A tender alert on cleaning keywords for <b>25 November to 1 December 2026</b> found <b>7 new UK notices</b> on Find a Tender (38 across all countries). A few of them:</p>
{table(["Tender", "Buyer", "Deadline", "Value"], [
    ['<a href="https://www.find-tender.service.gov.uk/Notice/111897-2026">Cleaning Services for Milton Keynes City Council</a>', "Milton Keynes City Council", "15 Dec 2026", "about $5.9 million"],
    ['<a href="https://www.find-tender.service.gov.uk/Notice/113850-2026">Raddlebarn Primary Cleaning Tender</a>', "Raddlebarn Primary School", "see notice", "about $359,000"],
    ['<a href="https://www.find-tender.service.gov.uk/Notice/113664-2026">STAR Housing: Cleaning Services</a>', "Shropshire Towns and Rural Housing", "see notice", "not published"],
    ['<a href="https://www.find-tender.service.gov.uk/Notice/112895-2026">Provision of Window Cleaning Services</a>', "Fife Council", "see notice", "not published"],
])}
<p>A primary school and a housing association sit next to a city council: small buyers publish here too, and their contracts suit small firms.</p>
<p class="sources">Source: Apify run tCI0CK1zETMrYcKM0, dataset vJk7GuZdk3TFQDKkH, notices published 25 November to 1 December 2026. Values are converted to US dollars by the feed; the notice gives the original amount in pounds.</p>

<h2>The free way with one email: bid alerts for your trade</h2>
<p>Our <a href="../bid-alerts/">free bid alerts</a> read the official sites every morning. Pick your trade and <b>United Kingdom</b>, enter your email, and every Monday you get the new bids that fit, with the deadline and the link to the official notice. Free, no card, unsubscribe in one click. See what's open today on the <a href="../bids/cleaning/united-kingdom/">UK cleaning bids page</a>.</p>

<h2>Daily, on your own keywords: tender alerts</h2>
<p>If a week is too slow, or your work doesn't fit one trade, a daily alert on your own keywords covers Find a Tender, Contracts Finder, the EU (TED), SAM.gov, CanadaBuys and the World Bank in one email.</p>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Type your keywords, pick United Kingdom (and any other countries you bid in), and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Daily</b> and add your task. Each morning's email has only tenders you haven't seen, and a reminder 3 days before a deadline.",
])}
<p><b>What it costs:</b> $2 per 1,000 tenders returned. About 10 new tenders a day is about $0.60 a month, inside Apify's free $5 monthly credit. Want to see your list first? <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">Ask for a free sample report</a> with your keywords.</p>

<h2>Free and paid options compared</h2>
{table(["", "Price", "Covers", "Best for"], [
    ["Find a Tender + Contracts Finder saved searches", "Free", "UK", "One trade, a few keywords"],
    ["Pandapi bid alerts", "Free, weekly", "UK, US, Canada, by trade", "Small contractors who want one email"],
    ["Pandapi tender alerts", "About $0.60 a month, daily", "UK, EU, US, Canada, World Bank, your keywords", "Bidding across countries"],
    ["Stotles", "Free plan; Basic £99 a month billed yearly + VAT", "Every UK and Irish tender, buyer intelligence", "Teams tracking renewals and buyers"],
    ["Tracker, Tenders Direct and similar", "Quote", "UK and international, with researched notices", "Bid teams that want a managed service"],
])}

<div class="card"><p><b>For developers:</b> both UK services have free APIs; see our <a href="../contracts-finder-api/">Contracts Finder API guide</a>, or use the combined feed ({a('public-tenders-feed', S, 'Government Tenders Feed')}) with <code>sources: ["uk-cf", "uk-fts"]</code>.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("Find a Tender", "https://www.find-tender.service.gov.uk/"), ("Contracts Finder", "https://www.contractsfinder.service.gov.uk/"), ("Stotles pricing", "https://www.stotles.com/pricing"), ("Apify pricing", "https://apify.com/pricing"), checked="14 December 2026")}
""",
    faq=[
        ("Where are UK government tenders published?", "On Find a Tender (contracts above the UK thresholds) and Contracts Finder (lower-value contracts). Both are free to search. Many councils and NHS bodies then take bids through their own e-tendering portals."),
        ("How do I get UK tender alerts for free?", "Create free accounts on Find a Tender and Contracts Finder and save your searches, or sign up for our free weekly bid alerts and pick your trade and United Kingdom."),
        ("Do I have to pay to bid on UK public contracts?", "No. Finding and bidding on public contracts is free; paid services only save time on finding and qualifying them."),
        ("How do small businesses find local council contracts?", "Search Find a Tender and Contracts Finder by region and your trade's words, and register as a supplier on the portals your local councils use, which send their own notifications."),
    ],
    related=["contracts-finder-api", "find-government-cleaning-contracts", "govspend-alternative"],
    free_tools=[],
)

# MERX alternative (Daily distribution 2026-12-15; engines: free bid alerts + public-tenders-feed; data: free bids feed generated 2026-12-13) ---
S = "merx-alternative"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-15", updated_text="15 December 2026",
    title="MERX Alternative: Free Canadian Bid Alerts (CanadaBuys, Quebec, Toronto) 2026",
    h1="MERX alternative: free alerts for Canadian government bids",
    description="MERX Premium starts at $50 a month billed yearly for one province. Federal, Quebec and City of Toronto bids are free to read; get the new ones by email, free, for your trade.",
    lede="MERX is Canada's best-known tender service: thousands of public and private opportunities, document downloads and electronic bid submission. Its free Basic account only shows buyers who pay for your access, and Premium starts at $50 a month billed yearly for one province. Many Canadian bids are also published for free on official sites: CanadaBuys for federal work, SEAO for Quebec and the City of Toronto's own portal. We read those every morning and email you the new ones for your trade, free.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You bid on provincial, municipal and private work across Canada</b> and want documents and e-bidding in one place: MERX (or Biddingo, bids&amp;tenders) is worth comparing, and the buyer may require it to submit.</li>
<li><b>You want to know about new federal, Quebec or Toronto bids in your trade</b>: our <a href="../bid-alerts/">free bid alerts</a> send them every Monday. Pick your trade and province. Free, no card.</li>
<li><b>You want them daily, on your own keywords, with US, UK and EU tenders too</b>: a daily tender alert costs about $0.60 a month. <a href="../government-tender-alerts/">See how it works</a>.</li>
</ul>

<h2>Side by side</h2>
{table(["", "MERX", "Pandapi bid alerts (free)", "Pandapi tender alerts"], [
    ["Price", "Basic free (only participating buyers); Premium Local $50, Regional $100, National $167 a month billed yearly (CAD, plus tax); month to month listed at $199, $299, $499", "Free", "About $0.60 a month (USD), inside Apify's free $5 monthly credit"],
    ["Canadian sources", "Public and private tenders across Canada", "CanadaBuys (federal), SEAO (Quebec), City of Toronto", "CanadaBuys"],
    ["Other countries", "U.S. tenders (separate offering)", "US (SAM.gov, cities, E-Rate) and UK", "US, UK, EU, World Bank"],
    ["How often", "Daily notification (Premium)", "Weekly email, Mondays", "Daily email, only new tenders"],
    ["Documents and e-bidding", "Yes, unlimited on Premium", "No: links to the official notice", "No: links to the official notice"],
])}

<h2>What's open in Canada right now</h2>
<p>Our free feed had <b>655 open Canadian bids</b> on 13 December 2026: 412 from SEAO (Quebec), 227 from CanadaBuys and 16 from the City of Toronto, 95 of them in Ontario. A few published that week:</p>
{table(["Bid", "Buyer", "Closes"], [
    ['<a href="https://canadabuys.canada.ca/en/tender-opportunities?search_filter=cb-443-77206704">Elevator Maintenance Services Contract, Geological Survey of Canada, Calgary</a>', "Natural Resources Canada", "14 Jan 2027"],
    ['<a href="https://canadabuys.canada.ca/en/tender-opportunities?search_filter=cb-499-43756210">Office Furniture Delivery and Installation</a>', "Defence Research and Development Canada", "29 Dec 2026"],
    ['<a href="https://canadabuys.canada.ca/en/tender-opportunities?search_filter=cb-285-68877349">Ablutions Building: Electrical Systems</a>', "Correctional Service of Canada", "8 Jan 2027"],
    ["RFP: Professional Engineering Services for Protection of At-Risk Toronto Water Infrastructure", "City of Toronto", "5 Feb 2027"],
])}
<p>Browse them by trade and province: <a href="../bids/construction/ontario/">construction in Ontario</a>, <a href="../bids/it-services/ontario/">IT in Ontario</a>, <a href="../bids/construction/quebec/">construction in Quebec</a>, or <a href="../bids/">all trades</a>.</p>
<p class="sources">Source: Pandapi bids feed generated 13 December 2026 from CanadaBuys, SEAO and the City of Toronto bids portal (official open data).</p>

<h2>Get the new ones by email, free</h2>
{steps([
    'Open <a href="../bid-alerts/">bid alerts</a>, pick your trade (cleaning, construction, IT, snow removal and 18 more) and your province.',
    "Type your email and click <b>Send me free bid alerts</b>, then confirm with one click in the email we send.",
    "Every Monday you get the new bids that fit: what's being bought, who is buying, where, the deadline and the link to the official notice. Unsubscribe in one click.",
])}
<p>Need it daily or on your own keywords? <a href="{_TASK}">Open the ready-made tender alert</a>, pick Canada and any other countries, type your keywords and email, and schedule it daily: about $0.60 a month. Want to see your list first? <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">Ask for a free sample report</a>.</p>

<h2>Where MERX is the better choice</h2>
<ul><li>Your buyers are municipalities, hospitals, universities or utilities that publish only on MERX, or the bid must be submitted there.</li><li>You bid on private construction projects and follow them from planning to award.</li><li>You want every document downloaded in one account.</li></ul>
<p>Free ways to start: <a href="https://canadabuys.canada.ca/en/tender-opportunities">CanadaBuys</a> lets you save searches and get email notifications, and SEAO and the City of Toronto publish their bids for free. MERX Basic is free too, for its participating buyers.</p>

<div class="card"><p><b>For developers:</b> CanadaBuys tenders are in the same daily feed as SAM.gov, TED and the UK portals ({a('public-tenders-feed', S, 'Government Tenders Feed')}), with keyword, CPV and value filters and webhooks.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("MERX pricing", "https://www.merx.com/public/pricing"), ("CanadaBuys tender opportunities", "https://canadabuys.canada.ca/en/tender-opportunities"), ("Apify pricing", "https://apify.com/pricing"), checked="15 December 2026")}
""",
    faq=[
        ("Is there a free alternative to MERX?", "For federal, Quebec and City of Toronto bids, yes: they are published free on CanadaBuys, SEAO and the City's portal, and our free bid alerts email you the new ones for your trade every Monday. Buyers that publish only on MERX still need MERX."),
        ("How much does MERX cost?", "MERX Basic is free for participating buyers. Premium is listed at $50 (one province), $100 (one region) and $167 (all of Canada) a month billed yearly, in Canadian dollars before tax, with higher month-to-month prices (merx.com/public/pricing, checked 15 December 2026)."),
        ("Where do I find Canadian government contracts for free?", "Federal contracts are on CanadaBuys, Quebec public bodies publish on SEAO, and many cities have their own bid portals. Our free bid alerts combine CanadaBuys, SEAO and the City of Toronto."),
        ("Can I submit bids through Pandapi?", "No. We only find the bids and link to the official notice; you bid where the buyer says."),
    ],
    related=["govspend-alternative", "find-tenders-uk", "govwin-alternative"],
    free_tools=[],
)

# BidNet Direct alternative (Daily distribution 2026-12-16; engines: free bid alerts + public-tenders-feed; data: free bids feed generated 2026-12-16) ---
S = "bidnet-alternative"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-16", updated_text="16 December 2026",
    title="BidNet Direct Alternative: Free Government Bid Alerts for Contractors (2026)",
    h1="BidNet Direct alternative: free alerts for government bids",
    description="BidNet Direct Premium costs $599 to $1,999 a year. Federal bids and many city bids are free to read: get the new ones for your trade by email, free.",
    lede="BidNet Direct is one of the biggest bid networks in the US: hundreds of state and local agencies post their bids there, and you can download documents and submit bids online. Its free Basic account covers the bids of its member agencies, and Premium, which adds bids gathered from other state and local sites, costs $599 a year for one state and up to $1,999 for the whole country. Federal bids (SAM.gov) and many city bids are published for free on official sites. We read those every morning and email you the new ones for your trade, free.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You bid on state, county and city work in many places</b> and want documents and online submission in one account: BidNet Direct (or a similar network) is worth comparing, and some buyers require it to submit.</li>
<li><b>You want to hear about new federal and big-city bids in your trade</b>: our <a href="../bid-alerts/">free bid alerts</a> send them every Monday. Pick your trade and state. Free, no card.</li>
<li><b>You want them daily, on your own keywords, with Canada, the UK and the EU too</b>: a daily tender alert costs about $0.60 a month. <a href="../government-tender-alerts/">See how it works</a>.</li>
</ul>

<h2>Side by side</h2>
{table(["", "BidNet Direct", "Pandapi bid alerts (free)", "Pandapi tender alerts"], [
    ["Price", "Basic free (member agency bids only); Premium Local $599, Regional $1,199, National $1,999 a year (USD, before tax); federal bids add-on $149 a year", "Free", "About $0.60 a month, inside Apify's free $5 monthly credit"],
    ["US sources", "Its member agencies, plus state and local bids gathered from other sites on Premium", "SAM.gov (federal), New York City, Los Angeles, Delaware, Montgomery County MD, Baton Rouge, E-Rate", "SAM.gov"],
    ["Other countries", "No", "Canada and the UK", "Canada, UK, EU, World Bank"],
    ["How often", "Real-time matches (Basic), daily summary (Premium)", "Weekly email, Mondays", "Daily email, only new tenders"],
    ["Documents and online bidding", "Yes, for member agencies", "No: links to the official notice", "No: links to the official notice"],
])}

<h2>What's open right now</h2>
<p>Our free feed had <b>714 open US bids</b> outside E-Rate on 16 December 2026, 335 of them in construction and renovation: 312 from SAM.gov and 23 from city, county and state portals. California (33), Virginia (32), New York (26) and Texas (19) had the most. A few published this week:</p>
{table(["Bid", "Buyer", "Closes"], [
    ['<a href="https://sam.gov/opp/d58868fce16442ab8cc0f5f4702937bc/view">General Construction Services for Elevator Modernization at the Thurgood Marshall U.S. Courthouse</a>', "GSA Public Buildings Service, New York", "27 Jan 2027"],
    ['<a href="https://sam.gov/opp/8b1ce02a847b4d25a1c53d11be70a967/view">General Construction IDIQ MACC</a>', "NIWC Pacific (Navy), California", "5 Jan 2027"],
    ['<a href="https://sam.gov/opp/87c465dbd5d3449e9dfc04849006f12b/view">Construct Inpatient Tower 7th Floor, Cincinnati</a>', "Department of Veterans Affairs", "28 Dec 2026"],
    ['<a href="https://sam.gov/opp/3241a28178624b0d83bbdce4cf7e0196/view">Kenai National Wildlife Refuge asphalt repair, Alaska</a>', "U.S. Fish and Wildlife Service", "29 Dec 2026"],
])}
<p>Browse them by trade and state: <a href="../bids/construction/california/">construction in California</a>, <a href="../bids/construction/virginia/">construction in Virginia</a>, <a href="../bids/construction/new-york/">construction in New York</a>, <a href="../bids/construction/texas/">construction in Texas</a>, or <a href="../bids/">all trades</a>.</p>
<p class="sources">Source: Pandapi bids feed generated 16 December 2026 from SAM.gov and city and state open data portals.</p>

<h2>Get the new ones by email, free</h2>
{steps([
    'Open <a href="../bid-alerts/">bid alerts</a>, pick your trade (construction, cleaning, HVAC, IT and 18 more) and your state.',
    "Type your email and click <b>Send me free bid alerts</b>, then confirm with one click in the email we send.",
    "Every Monday you get the new bids that fit: what's being bought, who is buying, where, the deadline and the link to the official notice. Unsubscribe in one click.",
])}
<p>Need it daily or on your own keywords? <a href="{_TASK}">Open the ready-made tender alert</a>, pick the US and any other countries, type your keywords and email, and schedule it daily: about $0.60 a month. Want to see your list first? <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">Ask for a free sample report</a>.</p>

<h2>Where BidNet Direct is the better choice</h2>
<ul><li>Your buyers are counties, cities, school districts or utilities that post on BidNet Direct, or the bid must be submitted there.</li><li>You need state and local bids from many states in one place; our free feed covers federal bids and a handful of cities, not every county.</li><li>You want every document downloaded in one account.</li></ul>
<p>Free ways to start: <a href="https://sam.gov/">SAM.gov</a> lets you save a search and get email notifications for federal bids, and BidNet Direct's Basic account is free for its member agencies.</p>

<div class="card"><p><b>For developers:</b> SAM.gov notices are in the same daily feed as TED, the UK portals and CanadaBuys ({a('public-tenders-feed', S, 'Government Tenders Feed')}), with keyword, NAICS and value filters and webhooks.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("BidNet Direct plans", "https://www.bidnetdirect.com/vendor-solutions"), ("SAM.gov", "https://sam.gov/"), ("Apify pricing", "https://apify.com/pricing"), checked="16 December 2026")}
""",
    faq=[
        ("Is BidNet Direct free?", "The Basic account is free and shows the bids of BidNet Direct's member agencies, with bid matches by email. Premium, which adds state and local bids gathered from other sites, is listed at $599 (one state), $1,199 (three states) and $1,999 (nationwide) a year, in US dollars before tax (bidnetdirect.com/vendor-solutions, checked 16 December 2026)."),
        ("Is BidNet Direct worth it?", "It depends on your buyers. If the agencies you sell to post on BidNet Direct, the free Basic account may be all you need. If you mostly want federal work, SAM.gov is free, and our free bid alerts send you the new federal bids for your trade every Monday."),
        ("Is there a free alternative to BidNet Direct?", "For federal bids and some big cities, yes: SAM.gov and the cities' own portals are free, and our free bid alerts combine them by trade and state. State and county bids that are only on BidNet Direct still need BidNet Direct."),
        ("Can I submit bids through Pandapi?", "No. We only find the bids and link to the official notice; you bid where the buyer says."),
    ],
    related=["merx-alternative", "govspend-alternative", "govwin-alternative"],
    free_tools=[],
)

# Tutorial (Wed 2026-12-16): find construction bids in your area for free. Data: free bids feed generated 2026-12-16 (official open data) ---
S = "find-construction-bids"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-16", updated_text="16 December 2026",
    title="How to Find Construction Bids in Your Area for Free (2026)",
    h1="How to find construction bids in your area for free",
    description="Where public construction bids are posted (federal, state, city), how to get free email alerts from each, and one free weekly email of new construction bids for your state or province.",
    lede="Public construction work is posted for free on government websites: <b>SAM.gov</b> for federal jobs, your <b>state's procurement portal</b>, and your <b>city and county</b> bid pages (in Canada, CanadaBuys and the provincial portals). Search each for your trade, save the searches so they email you, and check them every week. Or get one free weekly email that already combines them for your area.",
    body=f"""
<h2>Where public construction bids are posted</h2>
{table(["Where", "What's on it", "Free email alerts"], [
    ['<a href="https://sam.gov/">SAM.gov</a>', "Federal construction: military bases, VA hospitals, courthouses, national parks, dams and roads", "Yes: sign in with Login.gov and save a search"],
    ["Your state's procurement portal", "State agencies, the department of transportation, state universities", "Usually, after you register as a vendor"],
    ["City, county and school district bid pages", "Most small jobs: parks, schools, water, roads, building repairs", "Varies; some only post a list on their website"],
    ['<a href="https://canadabuys.canada.ca/en/tender-opportunities">CanadaBuys</a>, <a href="https://www.seao.gouv.qc.ca/">SEAO</a> (Quebec)', "Canadian federal and Quebec public bodies", "Yes, with a free account"],
])}
<p>Private construction (a developer building apartments, a general contractor looking for subs) isn't on these sites. It comes through general contractors' plan rooms and paid lead services. This guide is about public work.</p>

<h2>The free manual way</h2>
{steps([
    "Create free accounts on SAM.gov and on your state's procurement portal, and bookmark the bid pages of your city, county and nearby school districts.",
    "Search each for the words buyers use for your work: <code>construction</code>, <code>renovation</code>, <code>repair</code>, <code>paving</code>, <code>roofing</code>, <code>HVAC</code>. On SAM.gov, add your NAICS code (for example 236220 for commercial building) and your state.",
    "Save every search that allows it, and put a weekly reminder in your calendar to check the pages that don't.",
])}
<p><b>Where it breaks:</b> five or ten websites, each with its own login and its own words. City pages often have no alerts at all, so you only see a job if you remember to look. And deadlines are short: most of the bids above close two to four weeks after they were posted, so a bid found late is a bid you can't price properly.</p>

<h2>A real example: what's open this week</h2>
<p>Our free feed had <b>736 open public construction bids</b> on 16 December 2026: 335 in the US (312 federal from SAM.gov, the rest from Delaware, New York City, Los Angeles and other local portals), 395 in Canada (321 in Quebec) and 6 in the UK. In the US, California (33), Virginia (32), New York (26) and Texas (19) had the most. A few of them:</p>
{table(["Bid", "Buyer", "Closes"], [
    ['<a href="https://sam.gov/opp/3241a28178624b0d83bbdce4cf7e0196/view">Kenai National Wildlife Refuge asphalt repair, Alaska</a>', "U.S. Fish and Wildlife Service", "29 Dec 2026"],
    ['<a href="https://mmp.delaware.gov/Bids/Details/9432">Milford US 113 Pathway, Phase 1</a>', "State of Delaware, Department of Transportation", "5 Jan 2027"],
    ['<a href="https://sam.gov/opp/87c465dbd5d3449e9dfc04849006f12b/view">Construct Inpatient Tower 7th Floor, Cincinnati</a>', "Department of Veterans Affairs", "28 Dec 2026"],
    ['<a href="https://canadabuys.canada.ca/en/tender-opportunities?search_filter=cb-922-72205136">Blocking Wharf Repairs, Eastern Passage, Nova Scotia</a>', "Fisheries and Oceans Canada", "8 Jan 2027"],
    ['<a href="https://www.contractsfinder.service.gov.uk/Notice/f844047c-74ba-4a0b-85d9-f0f8492aa54c">Castle Dene Play Area Refurbishment</a>', "Northumberland County Council", "14 Jan 2027"],
])}
<p>A wildlife refuge parking lot and a play area sit next to a hospital tower: small jobs that suit small firms are posted in the same places as the big ones.</p>
<p>See what's open in your area today: <a href="../bids/construction/california/">California</a>, <a href="../bids/construction/virginia/">Virginia</a>, <a href="../bids/construction/new-york/">New York</a>, <a href="../bids/construction/texas/">Texas</a>, <a href="../bids/construction/ontario/">Ontario</a>, <a href="../bids/construction/quebec/">Quebec</a>, or <a href="../bids/construction/">every state and province</a>.</p>
<p class="sources">Source: Pandapi bids feed generated 16 December 2026 from SAM.gov, CanadaBuys, SEAO, UK Contracts Finder and city and state open data portals. Counts are open bids with a future deadline, outside E-Rate.</p>

<h2>The free way with one email: bid alerts for your trade</h2>
{steps([
    'Open <a href="../bid-alerts/">bid alerts</a>, pick <b>Construction and renovation</b> (or roofing, paving, HVAC, electrical, plumbing, painting) and your state or province.',
    "Type your email and click <b>Send me free bid alerts</b>, then confirm with one click in the email we send.",
    "Every Monday you get the new bids that fit: what's being built, who is buying, where, the deadline and the link to the official notice. Free, no card, unsubscribe in one click.",
])}

<h2>Daily, on your own keywords: tender alerts</h2>
<p>If a week is too slow, a daily alert on your own words (for example <code>roof replacement</code>, <code>chiller</code>, <code>asphalt</code>) checks SAM.gov, CanadaBuys, the UK and the EU every morning.</p>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Type your keywords, pick your countries, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Daily</b> and add your task. Each email has only bids you haven't seen, and a reminder 3 days before a deadline.",
])}
<p><b>What it costs:</b> $2 per 1,000 bids returned. About 10 new bids a day is about $0.60 a month, inside Apify's free $5 monthly credit. Want to see your list first? <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">Ask for a free sample report</a> with your keywords.</p>

<h2>Free and paid options compared</h2>
{table(["", "Price", "Covers", "Best for"], [
    ["SAM.gov and state portal saved searches", "Free", "One site each", "One trade in one state"],
    ["Pandapi bid alerts", "Free, weekly", "US federal + some cities, Canada, UK, by trade and area", "Small contractors who want one email"],
    ["Pandapi tender alerts", "About $0.60 a month, daily", "US, Canada, UK, EU, World Bank, your keywords", "Firms that want it daily"],
    ['<a href="../bidnet-alternative/">BidNet Direct</a>', "Basic free; Premium $599 to $1,999 a year", "Its member agencies, plus state and local bids on Premium", "Bidding with many counties and cities"],
    ["ConstructConnect, Dodge", "Quote", "Public and private projects, plans and specs", "Firms that also chase private work"],
])}

<div class="card"><p><b>For developers:</b> the same notices are in one daily feed ({a('public-tenders-feed', S, 'Government Tenders Feed')}) with keyword, NAICS, CPV and value filters and webhooks.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("SAM.gov", "https://sam.gov/"), ("BidNet Direct plans", "https://www.bidnetdirect.com/vendor-solutions"), ("Apify pricing", "https://apify.com/pricing"), checked="16 December 2026")}
""",
    faq=[
        ("Where can I find construction bids for free?", "Federal jobs are on SAM.gov, state jobs on your state's procurement portal, and local jobs on your city, county and school district bid pages; in Canada, CanadaBuys and the provincial portals. All are free. Our free bid alerts send the new ones for your trade and area every Monday."),
        ("How do I find construction bids in my area?", "Search SAM.gov with your state and NAICS code, register on your state's vendor portal, and check your city and county bid pages. Or pick your trade and state on our free bid alerts and get them in one weekly email."),
        ("Do I need to register to bid on government construction jobs?", "To bid on federal work you need an active SAM.gov registration (free). States and cities usually ask you to register as a vendor on their own portal, also free. You don't need to register anywhere just to find the bids."),
        ("Does this cover private construction projects?", "No. Private projects come through general contractors and paid lead services. Our alerts cover public bids only."),
    ],
    related=["bidnet-alternative", "find-government-cleaning-contracts", "find-tenders-uk"],
    free_tools=[],
)

# ConstructConnect alternative (Daily distribution 2026-12-17; engines: free bid alerts + public-tenders-feed; data: free bids feed generated 2026-12-17) ---
S = "constructconnect-alternative"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-17", updated_text="17 December 2026",
    title="ConstructConnect Alternative: Free Public Construction Bid Alerts (2026)",
    h1="ConstructConnect alternative: free alerts for public construction bids",
    description="ConstructConnect starts at $117 to $129 a month per market. Public construction bids are free to read: get the new ones for your trade and state by email, free.",
    lede="ConstructConnect is a big construction lead service: public and private commercial projects, plans and specs, plan holder lists and contacts, from planning to bidding. Its Starter plan costs $129 a month per market and per seat (or $117 a month billed yearly), and Professional starts at $199 a month billed yearly. If what you need is public work (federal, state and city bids), those are published for free on official sites. We read them every morning and email you the new ones for your trade, free.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You chase private commercial projects</b>, need plans, specs and plan holder lists, or want to follow a project from planning to award: ConstructConnect (or Dodge) is worth comparing. A free tool won't replace that.</li>
<li><b>You only want public bids in your trade and area</b>: our <a href="../bid-alerts/">free bid alerts</a> send the new federal, city and provincial bids every Monday. Pick your trade and state. Free, no card.</li>
<li><b>You want them daily, on your own keywords</b>: a daily tender alert costs about $0.60 a month. <a href="../government-tender-alerts/">See how it works</a>.</li>
</ul>

<h2>Side by side</h2>
{table(["", "ConstructConnect", "Pandapi bid alerts (free)", "Pandapi tender alerts"], [
    ["Price", "Starter $129 a month (month to month) or $117 billed yearly, per market and per seat; Professional from $199 a month billed yearly; Premium from $10,000 a year", "Free", "About $0.60 a month, inside Apify's free $5 monthly credit"],
    ["What's covered", "Public and private commercial projects, from planning to bidding", "Public bids only: SAM.gov, New York City, Los Angeles, Delaware and other local portals, CanadaBuys, Quebec (SEAO), UK", "Public tenders: SAM.gov, CanadaBuys, UK, EU, World Bank"],
    ["Plans, specs and contacts", "Yes (documents on Professional)", "No: links to the official notice", "No: links to the official notice"],
    ["How often", "In the app, with saved searches", "Weekly email, Mondays", "Daily email, only new tenders"],
])}

<h2>What's open right now</h2>
<p>Our free feed had <b>755 open public construction bids</b> on 17 December 2026: 358 in the US (333 federal from SAM.gov, the rest from New York City, Los Angeles, Delaware and other local portals), 391 in Canada and 6 in the UK. A few published this week:</p>
{table(["Bid", "Buyer", "Closes"], [
    ['<a href="https://sam.gov/opp/d21c538f8263420e9daa01ea58e278c2/view">Small Arms Range Construction, Pease Air National Guard Base</a>', "New Hampshire National Guard", "7 Jan 2027"],
    ['<a href="https://sam.gov/opp/bd1b4c0d690e4b438fa4ece94f59db3f/view">Littcarr Campground paving, Carr Creek Lake, Kentucky</a>', "U.S. Army Corps of Engineers, Louisville", "14 Jan 2027"],
    ['<a href="https://sam.gov/opp/88b8ee24e8644e50bf5ab8826a37f6bc/view">Replace radiant heating system and exhaust fan, Dam Neck Annex, Virginia Beach</a>', "Navy (NAVFAC Mid-Atlantic)", "12 Jan 2027"],
    ['<a href="https://a856-cityrecord.nyc.gov/RequestDetail/20261202002">CUNY Central Office renovation</a>', "City University of New York", "30 Dec 2026"],
])}
<p>Browse them by trade and state: <a href="../bids/construction/">construction bids by state and province</a>, <a href="../bids/paving/">paving</a>, <a href="../bids/hvac/">HVAC</a>, <a href="../bids/roofing/">roofing</a>. New to public bids? Read <a href="../find-construction-bids/">how to find construction bids in your area for free</a>.</p>
<p class="sources">Source: Pandapi bids feed generated 17 December 2026 from SAM.gov, CanadaBuys, SEAO, UK Contracts Finder and city and state open data portals. Counts are open bids with a future deadline.</p>

<h2>Get the new ones by email, free</h2>
{steps([
    'Open <a href="../bid-alerts/">bid alerts</a>, pick your trade (construction, roofing, paving, HVAC, electrical, plumbing and more) and your state or province.',
    "Type your email and click <b>Send me free bid alerts</b>, then confirm with one click in the email we send.",
    "Every Monday you get the new bids that fit: what's being built, who is buying, where, the deadline and the link to the official notice. Unsubscribe in one click.",
])}
<p>Need it daily or on your own keywords? <a href="{_TASK}">Open the ready-made tender alert</a>, pick your countries, type your keywords and email, and schedule it daily: about $0.60 a month. Want to see your list first? <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">Ask for a free sample report</a>.</p>

<h2>Where ConstructConnect is the better choice</h2>
<ul><li>Most of your work is private: developers, general contractors and owners who never post on a government site.</li><li>You need plans and specs, plan holder lists and contacts to find who's bidding.</li><li>You want projects early, while they're still being planned, not only once they're out for bid.</li></ul>
<p>Free ways to start: <a href="https://sam.gov/">SAM.gov</a> saved searches for federal work, and your state and city bid pages. Our <a href="../bidnet-alternative/">BidNet Direct comparison</a> covers state and local bid networks.</p>

<div class="card"><p><b>For developers:</b> SAM.gov, CanadaBuys and UK notices are in one daily feed ({a('public-tenders-feed', S, 'Government Tenders Feed')}), with keyword, NAICS and value filters and webhooks.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("ConstructConnect pricing", "https://www.constructconnect.com/pricing"), ("SAM.gov", "https://sam.gov/"), ("Apify pricing", "https://apify.com/pricing"), checked="17 December 2026")}
""",
    faq=[
        ("How much does ConstructConnect cost?", "ConstructConnect Project Intelligence Starter is $129 a month month to month, or $117 a month billed yearly, per market and per seat. Professional starts at $199 a month billed yearly, and Premium starts at $10,000 a year (constructconnect.com/pricing, checked 17 December 2026)."),
        ("Is there a free alternative to ConstructConnect?", "For public bids, yes: federal, state and city bids are published free on official sites, and our free bid alerts send the new ones for your trade and area every Monday. For private projects, plans and plan holder lists there is no real free alternative."),
        ("Does ConstructConnect have a free trial?", "Its pricing page offers a guided proof of value for Professional and a self-serve Starter plan that is month to month, so you can cancel after a month."),
        ("Can I submit bids through Pandapi?", "No. We only find the bids and link to the official notice; you bid where the buyer says."),
    ],
    related=["bidnet-alternative", "find-construction-bids", "merx-alternative"],
    free_tools=[],
)

# GovTribe alternative (Daily distribution 2026-12-18; engines: free bid alerts + public-tenders-feed; data: free bids feed generated 2026-12-18) ---
S = "govtribe-alternative"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-18", updated_text="18 December 2026",
    title="GovTribe Alternative: Free Federal Bid Alerts for Small Businesses (2026)",
    h1="GovTribe alternative: free alerts for new federal bids",
    description="GovTribe costs $1,900 a year per seat. SAM.gov bids are free to read: get the new ones for your trade and state by email, free, or daily on your keywords.",
    lede="GovTribe is a government contracting research platform: federal, state and local opportunities, award history, competitors, buyer contacts and AI tools. It costs $1,900 a year for one seat ($2,100 for Pro), after a 7-day free trial. If what you need is to hear about new federal bids in your trade, those are published for free on SAM.gov. We read SAM.gov every morning and email you the new ones for your trade, free.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You need market research</b>: who won past contracts, which agencies spend in your area, competitors' contract vehicles, buyer contacts. GovTribe (or GovWin, GovSpend) is built for that. A free tool won't replace it.</li>
<li><b>You only want new bids in your trade and state</b>: our <a href="../bid-alerts/">free bid alerts</a> send the new SAM.gov and city bids every Monday. Free, no card.</li>
<li><b>You want them daily, on your own keywords or NAICS codes</b>: a daily tender alert costs about $0.60 a month. <a href="../government-tender-alerts/">See how it works</a>.</li>
</ul>

<h2>Side by side</h2>
{table(["", "GovTribe", "Pandapi bid alerts (free)", "Pandapi tender alerts"], [
    ["Price", "$1,900 a year per seat; Pro $2,100 (less per seat for teams); 7-day free trial", "Free", "About $0.60 a month, inside Apify's free $5 monthly credit"],
    ["Bids covered", "Federal, state and local opportunities", "SAM.gov (federal), New York City, Los Angeles, Delaware and other local portals, Canada, UK", "SAM.gov, CanadaBuys, UK, EU, World Bank"],
    ["Awards, competitors, contacts", "Yes", "No", "No"],
    ["How often", "Saved searches with alerts", "Weekly email, Mondays", "Daily email, only new bids, with a deadline reminder"],
])}

<h2>What's open on SAM.gov right now</h2>
<p>Our free feed had <b>749 open SAM.gov bids</b> in the trades we track on 18 December 2026, 373 of them published in the last 7 days. Construction (357), IT (132) and HVAC (88) had the most. A few from this week:</p>
{table(["Bid", "Buyer", "Closes"], [
    ['<a href="https://sam.gov/opp/cd23ec57f77e42bba298ac508417e1ab/view">Recreation Area Janitorial Services, Townshend Lake, Vermont</a>', "U.S. Army Corps of Engineers, New England", "28 Dec 2026"],
    ['<a href="https://sam.gov/opp/88a277ca847c4607a4b3e888595a3137/view">Bowling alley lane resurfacing, Seymour Johnson AFB, North Carolina</a>', "U.S. Air Force", "28 Dec 2026"],
    ['<a href="https://sam.gov/opp/243db00ea7b24da99aa86de7c28721f0/view">Heat exchanger repair, Colorado</a>', "Department of Veterans Affairs", "28 Dec 2026"],
    ['<a href="https://sam.gov/opp/6270df36dd4846bd9c50f54ec78100b5/view">Gardening and landscaping services, U.S. Consulate General Curaçao</a>', "Department of State", "6 Jan 2027"],
])}
<p>Small jobs with short deadlines: three of these four close within 11 days of being posted, which is why a weekly or daily email matters more than a monthly search. Browse by trade: <a href="../bids/cleaning/">cleaning</a>, <a href="../bids/construction/">construction</a>, <a href="../bids/hvac/">HVAC</a>, <a href="../bids/it-services/">IT</a>, <a href="../bids/landscaping/">landscaping</a>.</p>
<p class="sources">Source: Pandapi bids feed generated 18 December 2026 from SAM.gov Contract Opportunities (official open data). Counts are open bids with a future deadline in our 22 trades.</p>

<h2>Get the new ones by email, free</h2>
{steps([
    'Open <a href="../bid-alerts/">bid alerts</a>, pick your trade (cleaning, construction, IT, HVAC, landscaping, security guards and more) and your state.',
    "Type your email and click <b>Send me free bid alerts</b>, then confirm with one click in the email we send.",
    "Every Monday you get the new bids that fit: what's being bought, who is buying, where, the deadline and the link to the SAM.gov notice. Unsubscribe in one click.",
])}
<p>Need it daily or on your own keywords? <a href="{_TASK}">Open the ready-made tender alert</a>, pick the US, type your keywords and email, and schedule it daily: about $0.60 a month. Want to see your list first? <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">Ask for a free sample report</a>.</p>

<h2>Where GovTribe is the better choice</h2>
<ul><li>You plan pursuits months ahead with forecasts, recompetes and award history.</li><li>You need to know who your competitors are, which vehicles they hold and who the buyers are.</li><li>A team shares pipelines and exports.</li></ul>
<p>Free ways to start: <a href="https://sam.gov/">SAM.gov</a> saved searches email you new federal bids, and USAspending shows past awards for free. See also our <a href="../govwin-alternative/">GovWin</a> and <a href="../govspend-alternative/">GovSpend</a> comparisons.</p>

<div class="card"><p><b>For developers:</b> SAM.gov notices are in one daily feed with TED, the UK portals and CanadaBuys ({a('public-tenders-feed', S, 'Government Tenders Feed')}), with keyword, NAICS and value filters and webhooks.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("GovTribe pricing", "https://govtribe.com/pricing"), ("SAM.gov", "https://sam.gov/"), ("Apify pricing", "https://apify.com/pricing"), checked="18 December 2026")}
""",
    faq=[
        ("How much does GovTribe cost?", "GovTribe is $1,900 a year for one seat and GovTribe Pro is $2,100, billed yearly, with lower per-seat prices for teams (from $1,200 at 6+ seats) and a 7-day free trial (govtribe.com/pricing, checked 18 December 2026)."),
        ("Is GovTribe free?", "No. It has a 7-day free trial with no card, then a yearly subscription. SAM.gov itself is free, and our free bid alerts send the new SAM.gov bids for your trade every Monday."),
        ("Is there a free alternative to GovTribe?", "For finding new federal bids, yes: SAM.gov saved searches and our free bid alerts. For award history, competitors and contacts, the free option is USAspending, which takes more digging."),
        ("Can I submit bids through Pandapi?", "No. We only find the bids and link to the official notice; you bid where the buyer says."),
    ],
    related=["govwin-alternative", "govspend-alternative", "bidnet-alternative"],
    free_tools=[],
)

# Tutorial (Fri 2026-12-18): how to get snow removal contracts (government bids, free). Data: free bids feed generated 2026-12-18 (official open data) ---
S = "snow-removal-contracts"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-18", updated_text="18 December 2026",
    title="How to Get Snow Removal Contracts from the Government, Free (2026)",
    h1="How to get snow removal contracts from the government (free)",
    description="Where public snow removal and plowing contracts are posted, when in the year to look, and how to get an email when a new one opens in your area, free.",
    lede="Towns, school boards, federal buildings and military sites all pay for snow plowing, salting and roof snow removal, and they post those contracts for free on government bid sites: <b>SAM.gov</b> for federal sites, your <b>city, county and state</b> bid pages, and in Canada <b>CanadaBuys</b> and <b>SEAO</b> (Quebec). The trick is timing: most seasonal contracts are awarded between spring and fall, and the ones posted in winter often close within a week.",
    body=f"""
<h2>When snow removal contracts are posted</h2>
<ul>
<li><b>Spring to fall:</b> most towns and agencies tender the next winter (often 1 to 3 seasons, sometimes with option years). This is when the big, multi-year contracts open.</li>
<li><b>Winter:</b> short-notice bids for sites that lost a contractor or were missed. They're real work, but the deadlines are days, not weeks.</li>
</ul>
<p>So the best time to start watching is now, and the best way is an alert, not a monthly look.</p>

<h2>A real example: what was open on 18 December 2026</h2>
<p>Our free feed had <b>11 open public snow removal bids</b> that day: 8 federal bids on SAM.gov and 3 in Canada (CanadaBuys and Quebec's SEAO). Some of them:</p>
{table(["Bid", "Buyer", "Posted", "Closes"], [
    ['<a href="https://sam.gov/opp/7fa132ef87db4e4da0c91468d0f2f12b/view">Snow removal and landscaping at FAA facilities, Nashua, NH</a>', "Federal Aviation Administration", "15 Dec", "22 Dec"],
    ['<a href="https://sam.gov/opp/7a673e0cc49d4125a70d5ad66c13ce69/view">Snow and ice removal, Bullville, NY</a>', "U.S. Army (Army Reserve site)", "16 Dec", "23 Dec"],
    ['<a href="https://sam.gov/opp/f733d2a642054fb28447d72c0758362e/view">Grounds maintenance and snow removal, VA Oklahoma City</a>', "Department of Veterans Affairs", "16 Dec", "21 Dec"],
    ['<a href="https://sam.gov/opp/b8ed27b4faa8424f95a86460291dc75a/view">Snow and ice removal, Bedford, VA</a>', "U.S. Army (Army Reserve site)", "7 Dec", "28 Dec"],
    ['<a href="https://seao.gouv.qc.ca/avis-resultat-recherche/consulter?ItemId=c3c5c497-cacb-4cee-938b-dd74ec1475b5">Snow removal and winter road maintenance 2027-2030</a>', "Municipalité de Sainte-Christine, Quebec", "2 Dec", "11 Jan"],
])}
<p>Three of these federal bids gave contractors 5 to 7 days to answer. The Quebec town is already tendering three winters ahead. Both are typical: watch all year, and answer fast in winter.</p>
<p>See what's open today: <a href="../bids/snow-removal/">snow removal bids</a>. In French: <a href="../alertes-appels-d-offres/">alertes d'appels d'offres gratuites</a> (déneigement).</p>
<p class="sources">Source: Pandapi bids feed generated 18 December 2026 from SAM.gov, CanadaBuys and SEAO (official open data). Counts are open bids with a future deadline; we left out a vehicle rental, a gas system contract and a snow truck purchase that matched the words but aren't snow removal work.</p>

<h2>The free manual way</h2>
{steps([
    'On <a href="https://sam.gov/">SAM.gov</a>, search Contract Opportunities for <code>snow removal</code>, <code>snow and ice</code> and <code>snow plowing</code>, filter by your state, and save the search so it emails you. Some snow contracts use service code S208 (landscaping and groundskeeping), like the VA Oklahoma City bid above.',
    "Bookmark the bid pages of your town, county, school board and state transportation department. In Canada, save a search on CanadaBuys and, in Quebec, on SEAO (<code>déneigement</code>).",
    "Put a reminder in your calendar for April and September to check every page for next winter's tenders.",
])}
<p><b>Where it breaks:</b> town pages rarely send alerts, and a winter bid posted on Monday can close on Friday. If you look once a week, you'll miss some.</p>

<h2>The free way with one email: bid alerts for snow removal</h2>
{steps([
    'Open <a href="../bid-alerts/">bid alerts</a>, pick <b>Snow removal</b> and your state or province.',
    "Type your email and click <b>Send me free bid alerts</b>, then confirm with one click in the email we send.",
    "Every Monday you get the new snow removal bids that fit, with the deadline and the link to the official notice. Free, no card, unsubscribe in one click. French emails for Quebec.",
])}

<h2>Daily, for winter's short deadlines: tender alerts</h2>
<p>Because winter bids close in days, a daily email is safer. A daily alert on <code>snow removal</code>, <code>snow plowing</code>, <code>de-icing</code> and <code>déneigement</code> checks SAM.gov, CanadaBuys and the UK and EU portals every morning.</p>
{steps([
    f'<a href="{_TASK}">Open the ready-made task</a> and create a free Apify account (Google sign-in works, no card).',
    "Type your keywords, pick your countries, and type your email in <b>Email me the report at</b>. Click <b>Save &amp; Start</b>.",
    "Click <b>Schedules</b>, then <b>Create new</b>, choose <b>Daily</b> and add your task. Each email has only bids you haven't seen, and a reminder 3 days before a deadline.",
])}
<p><b>What it costs:</b> $2 per 1,000 bids returned, so a handful of snow bids a day costs a few cents a month, inside Apify's free $5 monthly credit. Want to see your list first? <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">Ask for a free sample report</a>.</p>

<h2>Free and paid options compared</h2>
{table(["", "Price", "Covers", "Best for"], [
    ["SAM.gov, CanadaBuys and SEAO saved searches", "Free", "One site each", "One area, one site at a time"],
    ["Pandapi bid alerts", "Free, weekly", "US federal + some cities, Canada, UK, by trade and area", "Small snow and landscaping firms"],
    ["Pandapi tender alerts", "A few cents a month, daily", "US, Canada, UK, EU, your keywords", "Winter, when deadlines are days"],
    ['<a href="../bidnet-alternative/">BidNet Direct</a>', "Basic free; Premium $599 to $1,999 a year", "Its member agencies, plus state and local bids on Premium", "Bidding with many towns and counties"],
    ['<a href="../merx-alternative/">MERX</a>', "Basic free; Premium from $50 a month billed yearly (CAD)", "Canadian public and private tenders", "Canadian towns that post only on MERX"],
])}

<div class="card"><p><b>For developers:</b> the same notices are in one daily feed ({a('public-tenders-feed', S, 'Government Tenders Feed')}) with keyword, NAICS and value filters and webhooks.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("SAM.gov", "https://sam.gov/"), ("CanadaBuys tender opportunities", "https://canadabuys.canada.ca/en/tender-opportunities"), ("SEAO", "https://www.seao.gouv.qc.ca/"), ("Apify pricing", "https://apify.com/pricing"), checked="18 December 2026")}
""",
    faq=[
        ("How do I get snow removal contracts?", "Public ones are posted on SAM.gov (federal sites), your city, county and state bid pages, and in Canada on CanadaBuys and SEAO. Register as a vendor where you want to bid, watch those pages all year, and answer quickly: winter bids often close within a week. Our free bid alerts send the new ones for your area every Monday."),
        ("When do towns put snow removal out to bid?", "Most seasonal contracts are tendered between spring and fall for the coming winter, often for one to three seasons. Short-notice bids still appear in winter."),
        ("Do I need to register to bid on federal snow removal contracts?", "Yes: to bid on federal work you need an active SAM.gov registration, which is free. You don't need to register just to find the bids."),
        ("Does this cover commercial snow removal for private properties?", "No. Private properties (malls, offices, condos) hire through property managers. Our alerts cover public bids only."),
    ],
    related=["find-construction-bids", "find-government-cleaning-contracts", "merx-alternative"],
    free_tools=[],
)

# FindRFP alternative (Daily distribution 2026-12-19; engines: free bid alerts + public-tenders-feed; data: free bids feed generated 2026-12-19) ---
S = "findrfp-alternative"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-19", updated_text="19 December 2026",
    title="FindRFP Alternative: Free Government Bid Alerts by Email (2026)",
    h1="FindRFP alternative: free government bid alerts by email",
    description="FindRFP costs $19.95 a month for four states or $29.95 nationwide. Federal and many city bids are free to read: get the new ones for your trade by email, free.",
    lede="FindRFP is a bid alert service: a database of government bids and RFPs with daily email notifications. It costs $19.95 a month for up to four states or $29.95 a month nationwide ($199.50 or $299.50 a year). That's cheap next to most bid services. Still, federal bids (SAM.gov) and many city bids are published for free on official sites, and we email the new ones for your trade every week, free.",
    body=f"""
<h2>The short answer</h2>
<ul>
<li><b>You want state, county and city bids from many places in one daily email</b> and $20 to $30 a month is fine: FindRFP is a fair, cheap option to try.</li>
<li><b>You want new federal bids and big-city bids in your trade, free</b>: our <a href="../bid-alerts/">free bid alerts</a> send them every Monday. Pick your trade and state. Free, no card.</li>
<li><b>You want them daily, on your own keywords, with Canada, the UK and the EU too</b>: a daily tender alert costs about $0.60 a month. <a href="../government-tender-alerts/">See how it works</a>.</li>
</ul>

<h2>Side by side</h2>
{table(["", "FindRFP", "Pandapi bid alerts (free)", "Pandapi tender alerts"], [
    ["Price", "Regional (up to 4 states) $19.95 a month or $199.50 a year; National $29.95 a month or $299.50 a year", "Free", "About $0.60 a month, inside Apify's free $5 monthly credit"],
    ["US sources", "Its database of federal, state and local bids", "SAM.gov (federal), New York City, Los Angeles, Delaware, Montgomery County MD, Baton Rouge", "SAM.gov"],
    ["Other countries", "No", "Canada and the UK", "Canada, UK, EU, World Bank"],
    ["How often", "Daily email", "Weekly email, Mondays", "Daily email, only new bids, with a deadline reminder"],
    ["Matching", "Your categories and states", "Your trade (22 trades) and state", "Your own keywords"],
])}

<h2>What's open right now</h2>
<p>Our free feed had <b>789 open US bids</b> outside E-Rate on 19 December 2026: 718 federal from SAM.gov and 71 from New York City, Los Angeles, Delaware, Montgomery County and Baton Rouge. 365 of them were published in the last 7 days. A few local ones:</p>
{table(["Bid", "Buyer", "Closes"], [
    ['<a href="https://a856-cityrecord.nyc.gov/RequestDetail/20261208017">Elevator modernization, 615 W 150 St, Manhattan</a>', "NYC Housing Preservation and Development", "11 Jan 2027"],
    ['<a href="https://www.centralauctionhouse.com/rfpc10656-city-of-baton-rouge.html">Janitorial services for BR Metro facilities</a>', "City of Baton Rouge", "14 Jan 2027"],
    ['<a href="https://mmp.delaware.gov/Bids/Details/9440">Pavement and rehabilitation, North III</a>', "State of Delaware, Department of Transportation", "5 Jan 2027"],
    ['<a href="https://www.rampla.org/s/opportunity-details?id=006Ql00000oOFVmIAO">IT professional services for the LAPD</a>', "City of Los Angeles, Police Department", "25 Feb 2027"],
])}
<p>Browse them by trade: <a href="../bids/construction/">construction</a>, <a href="../bids/cleaning/">cleaning</a>, <a href="../bids/it-services/">IT</a>, <a href="../bids/">all trades</a>.</p>
<p class="sources">Source: Pandapi bids feed generated 19 December 2026 from SAM.gov and city and state open data portals. Counts are open bids with a future deadline.</p>

<h2>Get the new ones by email, free</h2>
{steps([
    'Open <a href="../bid-alerts/">bid alerts</a>, pick your trade (cleaning, construction, IT, HVAC, landscaping and 17 more) and your state.',
    "Type your email and click <b>Send me free bid alerts</b>, then confirm with one click in the email we send.",
    "Every Monday you get the new bids that fit: what's being bought, who is buying, where, the deadline and the link to the official notice. Unsubscribe in one click.",
])}
<p>Need it daily or on your own keywords? <a href="{_TASK}">Open the ready-made tender alert</a>, pick the US and any other countries, type your keywords and email, and schedule it daily: about $0.60 a month. Want to see your list first? <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">Ask for a free sample report</a>.</p>

<h2>Where FindRFP is the better choice</h2>
<ul><li>You sell to counties, school districts and small towns across several states; our free feed covers federal bids and a handful of cities, not every county.</li><li>You want one daily email for all of it at a fixed, low price.</li></ul>
<p>Free ways to start: <a href="https://sam.gov/">SAM.gov</a> saved searches for federal bids, and your state's vendor portal. See also our <a href="../bidnet-alternative/">BidNet Direct</a> and <a href="../govtribe-alternative/">GovTribe</a> comparisons.</p>

<div class="card"><p><b>For developers:</b> SAM.gov, CanadaBuys and UK notices are in one daily feed ({a('public-tenders-feed', S, 'Government Tenders Feed')}), with keyword, NAICS and value filters and webhooks.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("FindRFP subscription plans", "https://www.findrfp.com/service/subscription.aspx"), ("SAM.gov", "https://sam.gov/"), ("Apify pricing", "https://apify.com/pricing"), checked="19 December 2026")}
""",
    faq=[
        ("Is FindRFP legit?", "FindRFP is a paid bid notification service with its prices published on its website: $19.95 a month for up to four states and $29.95 a month nationwide, or $199.50 and $299.50 a year (findrfp.com, checked 19 December 2026). As with any bid service, check that it covers the agencies you sell to before you pay."),
        ("How much does FindRFP cost?", "Regional (up to four states) is $19.95 a month or $199.50 a year; National is $29.95 a month or $299.50 a year. Group plans for associations are quoted."),
        ("Is there a free alternative to FindRFP?", "For federal bids and some big cities, yes: SAM.gov and the cities' portals are free, and our free bid alerts send the new ones for your trade every Monday. Bids from smaller counties and towns may still need a paid service or their own websites."),
        ("Can I submit bids through Pandapi?", "No. We only find the bids and link to the official notice; you bid where the buyer says."),
    ],
    related=["bidnet-alternative", "govtribe-alternative", "find-construction-bids"],
    free_tools=[],
)

# Landscaping contracts (Daily distribution 2026-12-20; engines: free bid alerts + public-tenders-feed; data: free bids feed generated 2026-12-20) ---
S = "landscaping-contracts"
_TASK = "https://console.apify.com/create-task-from-example/hdv8OVr0yH8q0Oqhg"
page(
    slug=S, tool="public-tenders-feed", published="2026-12-20", updated_text="20 December 2026",
    title="How to Get Landscaping Contracts from the Government, Free (2026)",
    h1="How to get landscaping and lawn care contracts from the government (free)",
    description="Where public landscaping, mowing and grounds contracts are posted, why winter is when next season's work is tendered, and how to get new bids by email, free.",
    lede="Federal sites, highways, parks, schools and towns pay for mowing, grounds maintenance, tree work and weed control, and they post those contracts for free on government bid sites: <b>SAM.gov</b> for federal work, your <b>city, county and state</b> bid pages, and in Canada <b>CanadaBuys</b> and <b>SEAO</b> (Quebec). A lot of next summer's work is tendered in winter, so winter is a good time to start looking.",
    body=f"""
<h2>Winter is when grounds contracts are tendered</h2>
<p>Our free feed had <b>60 open public landscaping and grounds bids</b> on 20 December 2026, in the middle of winter: 32 federal bids on SAM.gov, 24 in Canada (21 from Quebec) and 4 in the UK. Agencies want the contract signed before the grass grows, so the mowing, tree and weed bids for 2027 are out now.</p>
{table(["Bid", "Buyer", "Closes"], [
    ['<a href="https://sam.gov/opp/67ce7c43fef942f4879e727a062942e6/view">Mowing and landscaping, Ray Roberts Lake office, Pilot Point, Texas</a>', "U.S. Army Corps of Engineers, Fort Worth", "18 Jan 2027"],
    ['<a href="https://sam.gov/opp/914c5e9cfd5542c09efa26114ea9776a/view">Landscaping, Wilmington VA Medical Center, Delaware</a>', "Department of Veterans Affairs", "30 Dec 2026"],
    ['<a href="https://sam.gov/opp/f6559ca35ad54965ab4b6aca7981f524/view">Landscape maintenance for USDA-ARS, Corvallis, Oregon</a>', "U.S. Department of Agriculture", "8 Jan 2027"],
    ['<a href="https://sam.gov/opp/b88f6949018547a3b7f20edd5c141a8a/view">Grounds maintenance, Oswego, New York</a>', "U.S. Army (Army Reserve site)", "13 Jan 2027"],
    ['<a href="https://seao.gouv.qc.ca/avis-resultat-recherche/consulter?ItemId=66a67787-92ed-4411-a9bf-8b19ceca377f">Mowing of highways 20 and 55, rural sector (Mauricie)</a>', "Quebec Ministry of Transport", "22 Jan 2027"],
])}
<p>Many are small, local jobs (one lake office, one medical center, one reserve site) that suit a small crew. See what's open today: <a href="../bids/landscaping/">landscaping bids</a>.</p>
<p class="sources">Source: Pandapi bids feed generated 20 December 2026 from SAM.gov, CanadaBuys, SEAO and UK Contracts Finder (official open data). Counts are open bids with a future deadline in the landscaping and grounds trade.</p>

<h2>The free manual way</h2>
{steps([
    'On <a href="https://sam.gov/">SAM.gov</a>, search Contract Opportunities for <code>grounds maintenance</code>, <code>mowing</code>, <code>landscaping</code>, <code>tree removal</code> and <code>vegetation</code>, filter by your state, and save the search so it emails you. Some federal grounds contracts use service code S208.',
    "Bookmark the bid pages of your town, county, school district and state transportation and parks departments. In Canada, save searches on CanadaBuys and, in Quebec, on SEAO (<code>tonte</code>, <code>entretien paysager</code>).",
    "Check them every week from December to April, when many of the season's contracts come out.",
])}
<p><b>Where it breaks:</b> buyers use different words (grounds, mowing, vegetation, turf, brush), so one saved search misses bids. Town pages rarely send alerts, and some federal bids close a week after they're posted.</p>

<h2>The free way with one email: bid alerts for landscaping</h2>
{steps([
    'Open <a href="../bid-alerts/">bid alerts</a>, pick <b>Landscaping and grounds</b> and your state or province.',
    "Type your email and click <b>Send me free bid alerts</b>, then confirm with one click in the email we send.",
    "Every Monday you get the new landscaping, mowing and tree bids that fit, with the deadline and the link to the official notice. Free, no card, unsubscribe in one click. French emails for Quebec.",
])}
<p>Want it daily, on your own words? <a href="{_TASK}">Open the ready-made tender alert</a>, type keywords like <code>mowing</code>, <code>grounds maintenance</code> and <code>tree removal</code>, pick your countries and add your email, then schedule it daily. A handful of bids a day costs a few cents a month, inside Apify's free $5 monthly credit. Want to see your list first? <a href="https://github.com/rabroubx-coder/pandapi-examples/issues/new?title=Free%20sample%20report%3A%20Tender%20alerts&amp;labels=sample-report">Ask for a free sample report</a>.</p>

<h2>Free and paid options compared</h2>
{table(["", "Price", "Covers", "Best for"], [
    ["SAM.gov, CanadaBuys and SEAO saved searches", "Free", "One site each", "One area, one site at a time"],
    ["Pandapi bid alerts", "Free, weekly", "US federal + some cities, Canada, UK, by trade and area", "Small landscaping and lawn care firms"],
    ["Pandapi tender alerts", "A few cents a month, daily", "US, Canada, UK, EU, your keywords", "Firms that want it daily"],
    ['<a href="../findrfp-alternative/">FindRFP</a>', "$19.95 a month (4 states) or $29.95 (national)", "Federal, state and local bids", "Selling to many towns and counties"],
    ['<a href="../bidnet-alternative/">BidNet Direct</a>', "Basic free; Premium $599 to $1,999 a year", "Its member agencies, plus state and local bids on Premium", "Bidding where agencies use BidNet"],
])}

<div class="card"><p><b>For developers:</b> the same notices are in one daily feed ({a('public-tenders-feed', S, 'Government Tenders Feed')}) with keyword, NAICS and value filters and webhooks.</p></div>
<p>Disclosure: we make this at Pandapi.</p>
{sources(("SAM.gov", "https://sam.gov/"), ("CanadaBuys tender opportunities", "https://canadabuys.canada.ca/en/tender-opportunities"), ("SEAO", "https://www.seao.gouv.qc.ca/"), ("Apify pricing", "https://apify.com/pricing"), checked="20 December 2026")}
""",
    faq=[
        ("How do I find landscaping contracts?", "Public ones are posted on SAM.gov (federal sites), your city, county and state bid pages, and in Canada on CanadaBuys and SEAO. Search with several words (grounds maintenance, mowing, tree removal, vegetation) and save the searches. Our free bid alerts send the new ones for your area every Monday."),
        ("When are landscaping contracts bid out?", "Many are bid in winter and early spring, so the contract starts before the growing season. On 20 December 2026 our feed already had 60 open landscaping and grounds bids, many for the 2027 season."),
        ("How do I get lawn care contracts with the government?", "Register for free on SAM.gov to bid on federal work, register as a vendor with your state and town, and answer the small local bids first: one lake office or one medical center is a realistic start for a small crew."),
        ("Does this cover commercial lawn care for private properties?", "No. Private properties (offices, HOAs, retail) hire through property managers. Our alerts cover public bids only."),
    ],
    related=["snow-removal-contracts", "find-construction-bids", "find-government-cleaning-contracts"],
    free_tools=[],
)
