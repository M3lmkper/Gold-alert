import json, os, datetime
import urllib.request, urllib.parse

THRESHOLD = float(os.environ.get("THRESHOLD_PERCENT", "1"))
STATE = "state.json"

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
    state = json.load(open(STATE))
except FileNotFoundError:
    state = {}

base = state.get("baseline")
if base is None:
    state["baseline"] = price
else:
    pct = (price - base) / base * 100
    if abs(pct) >= THRESHOLD:
        send(f"الذهب {pct:+.2f}%\nالسعر الآن: {price:.2f}$ للأوقية\nالسابق: {base:.2f}$")
        state["baseline"] = price

state["date"] = datetime.date.today().isoformat()
json.dump(state, open(STATE, "w"))
