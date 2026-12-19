import json, os, time, datetime, requests

WEBHOOK = os.environ.get("DISCORD_WEBHOOK", "")
MAX_POINTS = 1500  # history points kept per item

cfg = json.load(open("watchlist.json"))
try:
    data = json.load(open("data.json"))
except Exception:
    data = {"items": {}}

def parse_price(s):
    return float("".join(c for c in s if c.isdigit() or c == "."))  # commas dropped (INR/USD style)

def fetch(name):
    r = requests.get(
        "https://steamcommunity.com/market/priceoverview/",
        params={"appid": cfg["appid"], "currency": cfg["currency"], "market_hash_name": name},
        headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    r.raise_for_status()
    j = r.json()
    if not j.get("success") or "lowest_price" not in j:
        return None
    return {"price": parse_price(j["lowest_price"]), "text": j["lowest_price"],
            "volume": j.get("volume", "n/a")}

def discord(name, state, p, target):
    if not WEBHOOK:
        return
    below = state == "low"
    requests.post(WEBHOOK, json={"embeds": [{
        "title": f"{'📉 Below' if below else '📈 Above'} target: {name}",
        "description": f"Now **{p['text']}** (target {target})  ·  volume 24h: {p['volume']}",
        "color": 0xB3362E if below else 0x1F7A4D,
        "url": f"https://steamcommunity.com/market/listings/{cfg['appid']}/{requests.utils.quote(name)}"}]},
        timeout=15)

now = int(time.time())
for it in cfg["items"]:
    name = it["name"]
    rec = data["items"].setdefault(name, {"history": [], "state": "ok"})
    rec["below"], rec["above"] = it.get("below"), it.get("above")
    try:
        p = fetch(name)
    except Exception as e:
        print("error", name, e); continue
    if not p:
        print("no data", name); continue
    price = p["price"]
    state = "low" if it.get("below") and price <= it["below"] else \
            "high" if it.get("above") and price >= it["above"] else "ok"
    if state != "ok" and rec["state"] != state:   # alert only when crossing, not every run
        discord(name, state, p, it["below"] if state == "low" else it["above"])
    rec.update(state=state, price=price, text=p["text"], volume=p["volume"])
    rec["history"] = (rec["history"] + [[now, price]])[-MAX_POINTS:]
    print(name, price, state)
    time.sleep(4)

# drop items removed from the watchlist
names = {i["name"] for i in cfg["items"]}
data["items"] = {k: v for k, v in data["items"].items() if k in names}
data["updated"] = now
json.dump(data, open("data.json", "w"))
