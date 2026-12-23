import json, re, urllib.request

URL = "https://dordekha.pages.dev/mcp"
BN = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

def fetch_price(name):
    commodity = re.sub(r"\(.*?\)", "", name).strip()
    body = json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "get_market_price",
                   "arguments": {"district": "ঢাকা", "commodity": commodity}}
    }).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            text = r.read().decode("utf-8", "ignore")
    except Exception as e:
        print(name, "fail", e); return None
    text = text.translate(BN)
    m = re.search(r"(?:খুচরা|retail)[^0-9]{0,40}([0-9]+(?:\.[0-9]+)?)", text, re.I)
    if not m:
        print(name, "price not found"); return None
    return round(float(m.group(1)))

with open("prices.json", encoding="utf-8") as f:
    items = json.load(f)

for item in items:
    new = fetch_price(item["name"])
    if new and item["price"] * 0.3 < new < item["price"] * 3:
        item["change"] = new - item["price"]
        item["price"] = new
        print(item["name"], "->", new)
    else:
        item["change"] = 0

with open("prices.json", "w", encoding="utf-8") as f:
    f.write("[\n" + ",\n".join(
        json.dumps(x, ensure_ascii=False) for x in items) + "\n]\n")
print("done")
