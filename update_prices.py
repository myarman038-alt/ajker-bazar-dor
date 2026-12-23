import json, re, html, urllib.request

URL = "https://theagronews.com/"
req = urllib.request.Request(URL, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
try:
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
except Exception as e:
    print("fetch fail", e); raise SystemExit
text = html.unescape(re.sub(r"<[^>]+>", " ", page))
text = re.sub(r"\s+", " ", text)
print("page size", len(text))
i = text.find("পেঁয়াজ")
print("SNIP", text[i-100:i+400] if i >= 0 else "no onion")
i = text.find("চাল")
print("SNIP2", text[i-100:i+400] if i >= 0 else "no rice")

with open("prices.json", encoding="utf-8") as f:
    items = json.load(f)

for item in items:
    m = re.search(re.escape(item["name"]) + r"\s+([0-9][0-9,]*)", text)
    new = int(m.group(1).replace(",", "")) if m else None
    if new and item["price"] * 0.3 < new < item["price"] * 3:
        item["change"] = new - item["price"]
        item["price"] = new
        print(item["name"], "->", new)
    else:
        item["change"] = 0
        print(item["name"], "not found")

with open("prices.json", "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(
        json.dumps(x, ensure_ascii=False) for x in items) + "\n]\n")
print("done")
