import os, requests, time

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

BASE = "https://api.india.delta.exchange"
CDN = "https://cdn.india.deltaex.org"
SYMBOL = "SLVONUSD"

def send_telegram(msg):
    if not BOT_TOKEN or not CHAT_ID:
        print("Telegram Secrets missing")
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        r = requests.post(url, json={"chat_id": CHAT_ID, "text": msg}, timeout=10)
        print("Telegram:", r.status_code, r.text[:200])
    except Exception as e:
        print("Telegram Error:", e)

def get_price():
    try:
        r = requests.get(f"{BASE}/v2/tickers/{SYMBOL}", timeout=10)
        data = r.json()
        if data.get("success"):
            return float(data["result"]["close"])
    except Exception as e:
        print("Price Error:", e)
    return None

def get_candles():
    end = int(time.time())
    start = end - (100 * 15 * 60)
    params = {"resolution": "15m", "symbol": SYMBOL, "start": start, "end": end}
    # Try 1 - India API
    for url in [f"{BASE}/v2/history/candles", f"{CDN}/v2/history/candles"]:
        try:
            r = requests.get(url, params=params, timeout=15)
            data = r.json()
            print(f"Candles from {url}:", str(data)[:300])
            if data.get("success") and data.get("result"):
                return data["result"]
        except Exception as e:
            print("Candle Error:", url, e)
    return []

candles = get_candles()
print(f"Candles: {len(candles)}")
price = get_price()
print(f"Price: {price}")

if not candles or len(candles) < 20:
    if price:
        send_telegram(f"⚪ SILVER {SYMBOL}\nPrice: ${price}\nStatus: Data kam hai, sirf price bhej raha hu.\nCandles: {len(candles)}")
    else:
        send_telegram(f"❌ SILVER {SYMBOL}\nDelta se price bhi nahi aa raha.")
else:
    closes = [float(c["close"]) for c in candles]
    last = closes[-1]
    avg20 = sum(closes[-20:]) / 20
    # Entry / SL / Target - 30 Min style, chota profit jaldi exit
   
