import os, requests, time

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

print("BOT_TOKEN hai?", bool(BOT_TOKEN))
print("CHAT_ID hai?", bool(CHAT_ID))
print("CHAT_ID value:", CHAT_ID)

BASE = "https://api.india.delta.exchange"
SYMBOL = "SLVONUSD"

def send_telegram(msg):
    print("Telegram bhejne ki koshish...")
    if not BOT_TOKEN or not CHAT_ID:
        print("FAIL: Secrets missing hai")
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        r = requests.post(url, json={"chat_id": CHAT_ID, "text": msg}, timeout=10)
        print("Telegram Result:", r.status_code, r.text[:300])
    except Exception as e:
        print("Telegram Error:", e)

# TEST - Sabse pehle ye bhejo
send_telegram("✅ TEST - Bot Telegram se jud gaya hai, ab signal bhejega")

# Ab Data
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
    try:
        r = requests.get(f"{BASE}/v2/history/candles", params=params, timeout=15)
        data = r.json()
        if data.get("success") and data.get("result"):
            return data["result"]
    except Exception as e:
        print("Candle Error:", e)
    return []

candles = get_candles()
print(f"Candles: {len(candles)}")
price = get_price()
print(f"Price: {price}")

if candles and len(candles) >= 20:
    closes = [float(c["close"]) for c in candles]
    last = closes[-1]
    avg20 = sum(closes[-20:]) / 20
    if last > avg20:
        signal = "🟢 BUY"
        sl = round(last - 0.25, 2)
        target = round(last + 0.25, 2)
    else:
        signal = "🔴 SELL"
        sl = round(last + 0.25, 2)
        target = round(last - 0.25, 2)
    send_telegram(f"✅ SILVER BOT ON - 15 MIN\nSignal: {signal}\nEntry: ${round(last,2)}\nSL: ${sl}\nTarget: ${target}\nPrice: ${round(last,2)}")
else:
    if price:
        send_telegram(f"⚪ SILVER {SYMBOL}\nPrice: ${price}\nCandles: {len(candles)}")
