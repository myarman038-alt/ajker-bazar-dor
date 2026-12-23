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

# --- extra items from DAM ---
import html as _html
_EXTRA = [
    ("কাঁচা পেঁপে", "আলু", 35, r"কাঁচা পেঁপে"),
    ("মিষ্টি কুমড়া", "আলু", 50, r"মিষ্টি কুম[ড়ড]া"),
    ("লাউ", "আলু", 90, r"লাউ \(প্রতিটি\)"),
    ("কাতল মাছ", "রুই মাছ", 360, r"কাতল"),
    ("পাঙ্গাস মাছ", "রুই মাছ", 215, r"পাঙ্গাস"),
    ("তেলাপিয়া মাছ", "রুই মাছ", 215, r"তেলাপি[য়য]া"),
]
try:
    _req = urllib.request.Request("https://dam.dhakadiv.gov.bd/",
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    _page = urllib.request.urlopen(_req, timeout=30).read().decode("utf-8", "ignore")
    _text = re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", _page))).translate(BN)
    print("site2 size", len(_text))
except Exception as _e:
    _text = ""
    print("site2 fail", _e)

with open("prices.json", encoding="utf-8") as _f:
    _items = json.load(_f)
_names = [x["name"] for x in _items]
for _name, _tpl, _price, _key in _EXTRA:
    if _name not in _names:
        _base = next((x for x in _items if x["name"] == _tpl), _items[0])
        _new = dict(_base)
        _new.update(name=_name, price=_price, change=0)
        if _name == "লাউ" and "unit" in _new:
            _new["unit"] = "প্রতিটি"
        _items.append(_new)
        print("added", _name)
    _item = next(x for x in _items if x["name"] == _name)
    _m = re.search(_key + r".{0,45}?:\s*([0-9]+)\s*-\s*([0-9]+)", _text) if _text else None
    if _m:
        _val = (int(_m.group(1)) + int(_m.group(2))) // 2
        if _item["price"] * 0.3 < _val < _item["price"] * 3:
            _item["change"] = _val - _item["price"]
            _item["price"] = _val
            print(_name, "->", _val)
with open("prices.json", "w", encoding="utf-8") as _f:
    _f.write("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in _items) + "\n]\n")
print("extra done")
for _name, _key in [("মিষ্টি কুমড়া", r"মিষ্টি কুমড?়?া"),
                    ("তেলাপিয়া মাছ", r"তেলাপিয?়?া")]:
    _item = next((x for x in _items if x["name"] == _name), None)
    _m = re.search(_key + r".{0,45}?:\s*([0-9]+)\s*-\s*([0-9]+)", _text) if _text else None
    if _item and _m:
        _val = (int(_m.group(1)) + int(_m.group(2))) // 2
        _item["change"] = _val - _item["price"]
        _item["price"] = _val
        print(_name, "->", _val)
with open("prices.json", "w", encoding="utf-8") as _f:
    _f.write("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in _items) + "\n]\n")
print("fix done")
for _name, _key in [("মিষ্টি কুমড়া", r"কুম.{0,3}া \(প্রতি"),
                    ("তেলাপিয়া মাছ", r"তেলাপি.{0,3}া\(")]:
    _item = next((x for x in _items if x["name"] == _name), None)
    _m = re.search(_key + r".{0,45}?:\s*([0-9]+)\s*-\s*([0-9]+)", _text) if _text else None
    if _item and _m:
        _val = (int(_m.group(1)) + int(_m.group(2))) // 2
        _item["change"] = _val - _item["price"]
        _item["price"] = _val
        print(_name, "->", _val)
    else:
        print(_name, "still not found")
with open("prices.json", "w", encoding="utf-8") as _f:
    _f.write("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in _items) + "\n]\n")
print("fix2 done")
