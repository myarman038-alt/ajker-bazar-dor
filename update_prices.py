import json, re, html, urllib.request

URL = "https://theagronews.com/"
BN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
ALIASES = {
    "মোটা চাল (স্বর্ণা)": ["স্বর্ণা চাল", "মোটা চাল"],
    "মাঝারি চাল (পাইজাম)": ["পাইজাম চাল", "মাঝারি চাল"],
    "সরু চাল (মিনিকেট)": ["মিনিকেট চাল", "সরু চাল"],
}

req = urllib.request.Request(URL, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
try:
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
except Exception as e:
    print("fetch fail", e); raise SystemExit
text = html.unescape(re.sub(r"<[^>]+>", " ", page))
text = re.sub(r"\s+", " ", text).translate(BN)
print("page size", len(text))

with open("prices.json", encoding="utf-8") as f:
    items = json.load(f)

def find_price(item):
    names = [item["name"],
             item["name"].replace("লিটার)", "লিটারের বোতল)")]
    names += ALIASES.get(item["name"], [])
    if not any(c.isdigit() for c in item["name"].translate(BN)):
        base = re.sub(r"\s*\([^)]*\)", "", item["name"]).strip()
        if base not in names:
            names.append(base)
    for n in names:
        n = n.translate(BN)
        pat = re.escape(n) + r"(?:\s*\([^)]*\))?\s+([0-9][0-9,]*)"
        m = re.search(pat, text)
        if m:
            return int(m.group(1).replace(",", ""))
    return None

for item in items:
    new = find_price(item)
    if new and item["price"] * 0.3 < new < item["price"] * 3:
        item["change"] = new - item["price"]
        item["price"] = new
        print(item["name"], "->", new)
    else:
        item["change"] = 0
        print(item["name"], "not found, old price kept")

with open("prices.json", "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(
        json.dumps(x, ensure_ascii=False) for x in items) + "\n]\n")
print("done")
