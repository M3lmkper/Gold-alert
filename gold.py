import json, os, datetime
import urllib.request, urllib.parse

THRESHOLD = float(os.environ.get("THRESHOLD_PERCENT", "1"))
STATE = "state.json"
OZ = 31.1035

def get(url):
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.load(r)

def send(text):
    url = f"https://api.telegram.org/bot{os.environ['TG_TOKEN']}/sendMessage"
    data = urllib.parse.urlencode(
        {"chat_id": os.environ["TG_CHAT"], "text": text}
    ).encode()
    urllib.request.urlopen(url, data, timeout=20)

price = float(get("https://api.gold-api.com/price/XAU")["price"])

try:
    egp = float(get("https://open.er-api.com/v6/latest/USD")["rates"]["EGP"])
except Exception:
    egp = None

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
        if egp:
            g24 = price / OZ * egp
            text += (
                f"\nعيار 24: {g24:,.0f} ج/غرام"
                f"\nعيار 21: {g24 * 21 / 24:,.0f} ج/غرام"
                f"\n(سعر حسابي تقريبي)"
            )
        send(text)
        state["baseline"] = price

state["date"] = datetime.date.today().isoformat()
json.dump(state, open(STATE, "w"))
