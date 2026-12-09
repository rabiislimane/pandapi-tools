"""Refresh the Shopify Theme Store list used by the theme detector page.

Usage: python3 refresh_themes.py            (reads themes.shopify.com politely, ~10 minutes)
       python3 refresh_themes.py raw.json   (only rebuild themes.json + theme-db.js from an earlier raw crawl)
Reads the theme sitemap and one preset page per theme (robots.txt allows both; no query strings, no .json).
Writes themes.json (used by theme_detector_content.py for the static tables) and theme-db.js (used by the page).
"""
import datetime, os
import re, html, json, time, sys, urllib.request
UA = "Mozilla/5.0 (compatible; PandapiThemeIndex/1.0)"
def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace"), r.geturl()
HERE = os.path.dirname(os.path.abspath(__file__))


def crawl():
    sm, _ = get("https://themes.shopify.com/sitemap_theme_en.xml")
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    first = {}
    for u in locs:
        m = re.match(r"https://themes.shopify.com/themes/([a-z0-9-]+)/presets/([a-z0-9-]+)$", u)
        if not m: continue
        h, p = m.groups()
        if h not in first or p == h: first[h] = u
    print(len(first), "themes", file=sys.stderr)
    out = {}
    for i, (h, u) in enumerate(sorted(first.items())):
        try:
            s, final = get(u)
        except Exception as e:
            print("ERR", h, e, file=sys.stderr); time.sleep(2); continue
        idm = re.search(r'theme-id-value="(\d+)"[^>]*theme-name-value="([^"]+)"', s)
        t = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
        name = html.unescape(idm.group(2)) if idm else h
        price = re.search(re.escape(name) + r" (\$[\d,]+ USD|Free)", t)
        by = re.search(r"\bby ([^.]{2,60}?) (?:[A-Z][a-z]+ with|Spotlight|$)", t)
        des = re.search(r'href="/designers/([a-z0-9-]+)"', s)
        by2 = re.search(r"Designed by (.{2,60}?) Get support", t)
        rev = re.search(r"Reviews (\d+)% positive ([\d,]+) reviews", t)
        ver = re.search(r"Version (\d+\.\d+\.\d+) • ([A-Z][a-z]+ \d{1,2}, \d{4})", t)
        i0 = s.find("Stores using this theme")
        ex = sorted(set(re.findall(r'href="(https?://[^"/]+)/?"', s[i0:i0 + 20000]))) if i0 > 0 else []
        ex = [e for e in ex if "shopify.com" not in e][:6]
        out[idm.group(1) if idm else "h:" + h] = {
            "n": name, "h": h,
            "p": price.group(1).replace(" USD", "") if price else None,
            "d": by2.group(1) if by2 else None, "ds": des.group(1) if des else None,
            "r": int(rev.group(1)) if rev else None, "rc": int(rev.group(2).replace(",", "")) if rev else None,
            "v": ver.group(1) if ver else None, "vd": ver.group(2) if ver else None, "ex": ex,
        }
        if i % 25 == 0: print(i, h, out[list(out)[-1]], file=sys.stderr)
        time.sleep(1.2)
    return out


def write(out):
    rows = []
    for k, t in sorted(out.items(), key=lambda kv: kv[1]["n"].lower()):
        rows.append([None if k.startswith("h:") else k, t["n"], t["h"], t["p"], t["d"], t["r"], t["rc"], t["v"], t["vd"], (t["ex"] or [])[:5]])
    data = {"updated": datetime.date.today().strftime("%-d %B %Y"), "themes": rows}
    with open(os.path.join(HERE, "themes.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(HERE, "theme-db.js"), "w", encoding="utf-8") as f:
        f.write("/* Shopify Theme Store list for the theme detector. Built by refresh_themes.py; don't edit by hand. */\n")
        f.write("(function (r, d) { if (typeof module === 'object' && module.exports) module.exports = d; else r.PandapiThemeDB = d; })(typeof self !== 'undefined' ? self : this, ")
        f.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ");\n")
    print("wrote", len(rows), "themes", file=sys.stderr)


if __name__ == "__main__":
    write(json.load(open(sys.argv[1])) if len(sys.argv) > 1 else crawl())
