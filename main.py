import os, requests, time

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
DELTA_KEY = os.getenv("DELTA_API_KEY")
DELTA_SECRET = os.getenv("DELTA_API_SECRET")

BASE = "https://api.india.delta.exchange"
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
        print("Ticker:", data)
        if data.get("success"):
            return float(data["result"]["close"])
    except Exception as e:
        print("Price Error:", e)
    return None

def get_candles():
    try:
        end = int(time.time())
        start = end - (100 * 15 * 60)
        r = requests.get(f"{BASE}/v2/history/candles", params={
            "resolution": "15",
            "symbol": SYMBOL,
            "start": start,
            "end": end
        }, timeout=15)
        data = r.json()
        print("Candles API:", str(data)[:500])
        if data.get("success"):
            return data["result"]
    except Exception as e:
        print("Candle Error:", e)
    return []

candles = get_candles()
print(f"Candles: {len(candles)}")
price = get_price()
print(f"Price: {price}")

if not candles or len(candles) < 20:
    if price:
        send_telegram(f"⚪ SILVER {SYMBOL}\nPrice: ${price}\nStatus: Data kam hai, sirf price bhej raha hu.\nCandles: {len(candles)}")
    else:
        send_telegram(f"❌ SILVER {SYMBOL}\nDelta se price bhi nahi aa raha.\nAPI Key / India API check karo.")
    print("Data kam hai - price wala message bhej diya")
else:
    closes = [float(c["close"]) for c in candles]
    last = closes[-1]
    avg20 = sum(closes[-20:]) / 20
    if last > avg20:
        signal = "🟢 BUY - Price Avg se upar hai"
    elif last < avg20:
        signal = "🔴 SELL - Price Avg se neeche hai"
    else:
        signal = "⚪ WAIT"
    send_telegram(f"📊 SILVER {SYMBOL}\nPrice: ${last}\nAvg20: ${round(avg20,2)}\nSignal: {signal}")
    print("Signal bhej diya:", signal)
