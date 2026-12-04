import os, requests, time, hmac, hashlib, json

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
API_KEY = os.getenv("DELTA_API_KEY")
API_SECRET = os.getenv("DELTA_API_SECRET")

# DEMO SERVER - Real paisa nahi lagega
BASE = "https://cdn-ind.testnet.deltaex.org"
SYMBOL = "SLVONUSD"
SIZE = 1

def send_telegram(msg):
    if not BOT_TOKEN or not CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, json={"chat_id": CHAT_ID, "text": msg}, timeout=10)
    except Exception as e:
        print("Telegram Error:", e)

def sign(method, path, query="", body=""):
    timestamp = str(int(time.time()))
    message = method + timestamp + path + query + body
    signature = hmac.new(API_SECRET.encode(), message.encode(), hashlib.sha256).hexdigest()
    return timestamp, signature

def get_product_id():
    try:
        r = requests.get(f"{BASE}/v2/products", timeout=15)
        data = r.json()
        for p in data.get("result", []):
            if p.get("symbol") == SYMBOL:
                print("Product ID:", p["id"])
                return p["id"]
    except Exception as e:
        print("Product Error:", e)
    return None

def place_order(product_id, side, size, price=None, order_type="market_order"):
    path = "/v2/orders"
    body_dict = {
        "product_id": product_id,
        "size": size,
        "side": side,
        "order_type": order_type,
    }
    if price:
        body_dict["limit_price"] = str(price)
    body = json.dumps(body_dict)
    timestamp, signature = sign("POST", path, "", body)
    headers = {
        "api-key": API_KEY,
        "timestamp": timestamp,
        "signature": signature,
        "Content-Type": "application/json"
    }
    try:
        r = requests.post(f"{BASE}{path}", headers=headers, data=body, timeout=15)
        print("Order Result:", r.status_code, r.text[:800])
        return r.json()
    except Exception as e:
        print("Order Error:", e)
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

def get_price():
    try:
        r = requests.get(f"{BASE}/v2/tickers/{SYMBOL}", timeout=10)
        data = r.json()
        if data.get("success"):
            return float(data["result"]["close"])
    except Exception as e:
        print("Price Error:", e)
    return None

# --- MAIN ---
send_telegram("✅ TEST - Demo Bot Telegram se jud gaya")

candles = get_candles()
price = get_price()
print(f"Candles: {len(candles)} Price: {price}")

if not candles or len(candles) < 20:
    send_telegram(f"⚪ SILVER {SYMBOL}\nPrice: ${price}\nData kam hai, Trade nahi liya.")
else:
    closes = [float(c["close"]) for c in candles]
    last = closes[-1]
    avg20 = sum(closes[-20:]) / 20

    if last > avg20:
        side = "buy"
        signal = "🟢 BUY"
        sl = round(last - 0.25, 2)
        target = round(last + 0.25, 2)
    else:
        side = "sell"
        signal = "🔴 SELL"
        sl = round(last + 0.25, 2)
        target = round(last - 0.25, 2
