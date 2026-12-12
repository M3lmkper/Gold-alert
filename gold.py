import json, os, datetime
import urllib.request, urllib.parse

THRESHOLD = float(os.environ.get("THRESHOLD_PERCENT", "1"))
STATE = "state.json"

EG_URLS = [
    "https://raw.githubusercontent.com/ahmedsalah7066-spec/egypt-gold-prices/main/data/latest.json",
    "https://cdn.jsdelivr.net/gh/ahmedsalah7066-spec/egypt-gold-prices@main/data/latest.json",
]

def get(url):
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.load(r)

def send(text):
    url = f"https://api.telegram.org/bot{os.environ['TG_TOKEN']}/sendMessage"
    data = urllib.parse.urlencode(
        {"chat_id": os.environ["TG_CHAT"], "text": text}
    ).encode()
    urllib.request.urlopen(url, data, timeout=20)

def egypt_prices():
    """يرجع بيانات الصاغة المصرية، أو None إذا لم تتوفر سعرًا محليًا حقيقيًا."""
    for url in EG_URLS:
        try:
            d = get(url)
            if d.get("sourceType") != "local":
                continue  # سعر عالمي محوّل، لا نريده
            if not d.get("gold") or not d.get("goldSell"):
                continue
            return d
        except Exception:
            continue
    return None

price = float(get("https://api.gold-api.com/price/XAU")["price"])

try:
    state = json.load(open(STATE))
except FileNotFoundError:
    state = {}

base = state.get("baseline")
if base is None:
    state["baseline"] = price
else:
    pct = (price - base) / base * 100
    if abs(pct) >= THRESHOLD:
        text = f"الذهب {pct:+.2f}%\nالأوقية: {price:.2f}$"
        eg = egypt_prices()
        if eg:
            text += "\n\nالجرام في مصر (بيع / شراء):"
            for k in ("24", "21", "18"):
                if k in eg["goldSell"] and k in eg["gold"]:
                    text += f"\nعيار {k}: {eg['goldSell'][k]:,.0f} / {eg['gold'][k]:,.0f} ج"
            text += f"\nالمصدر: {eg.get('source', 'iSagha')} — {eg.get('updatedAt', '')[:16].replace('T', ' ')}"
        else:
            text += "\n\nلم أجد سعر الجرام بالجنيه من مصدر مصري حاليًا."
        send(text)
        state["baseline"] = price

state["date"] = datetime.date.today().isoformat()
json.dump(state, open(STATE, "w"))