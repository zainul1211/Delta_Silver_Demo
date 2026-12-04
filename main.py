import os, requests, time, hmac, hashlib, json

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
API_KEY = os.getenv("DELTA_API_KEY")
API_SECRET = os.getenv("DELTA_API_SECRET")

BASE = "https://cdn-ind.testnet.deltaex.org"
SYMBOL = "SLVONUSD"
SIZE = 1

def send_telegram(msg):
    if not BOT_TOKEN or not CHAT_ID:
        return
    url = "https://api.telegram.org/bot" + BOT_TOKEN + "/sendMessage"
    try:
        requests.post(url, json={"chat_id": CHAT_ID, "text": msg}, timeout=10)
    except Exception as e:
        print("Telegram Error:", e)

def sign(method, path, body):
    ts = str(int(time.time()))
    msg = method + ts + path + body
    sig = hmac.new(API_SECRET.encode(), msg.encode(), hashlib.sha256).hexdigest()
    return ts, sig

def get_product_id():
    try:
        r = requests.get(BASE + "/v2/products", timeout=15)
        data = r.json()
        for p in data.get("result", []):
            if p.get("symbol") == SYMBOL:
                return p["id"]
    except Exception as e:
        print("Product Error:", e)
    return None

def place_order(pid, side, size, price=None, otype="market_order"):
    path = "/v2/orders"
    d = {"product_id": pid, "size": size, "side": side, "order_type": otype}
    if price:
        d["limit_price"] = str(price)
    body = json.dumps(d)
    ts, sig = sign("POST", path, body)
    headers = {"api-key": API_KEY, "timestamp": ts, "signature": sig, "Content-Type": "application/json"}
    try:
        r = requests.post(BASE + path, headers=headers, data=body, timeout=15)
        print("Order:", r.status_code, r.text[:500])
        return r.json()
    except Exception as e:
        print("Order Error:", e)
        return None

def get_candles():
    end = int(time.time())
    start = end - (100 * 15 * 60)
    params = {"resolution": "15m", "symbol": SYMBOL, "start": start, "end": end}
    try:
        r = requests.get(BASE + "/v2/history/candles", params=params, timeout=15)
        data = r.json()
        if data.get("success"):
            return data.get("result", [])
    except Exception as e:
        print("Candle Error:", e)
    return []

def get_price():
    try:
        r = requests.get(BASE + "/v2/tickers/" + SYMBOL, timeout=10)
        data = r.json()
        if data.get("success"):
            return float(data["result"]["close"])
    except Exception as e:
        print("Price Error:", e)
    return 0

candles = get_candles()
price = get_price()
print("Candles:", len(candles), "Price:", price)
send_telegram("TEST - Demo Bot jud gaya")

if len(candles) < 20:
    send_telegram("Data kam hai, Trade nahi liya. Price: " + str(price))
else:
    closes = []
    for c in candles:
        closes.append(float(c["close"]))
    last = closes[-1]
    avg20 = sum(closes[-20:]) / 20
    last2 = round(last, 2)

    if last > avg20:
        side = "buy"
        signal = "BUY"
        sl = round(last - 0.25, 2)
        target = round(last + 0.25, 2)
    else:
        side = "sell"
        signal = "SELL"
        sl = round(last + 0.25, 2)
        target = round(last - 0.25, 2)

    msg1 = "SIGNAL MILA - DEMO\nSignal: " + signal + "\nEntry: " + str(last2) + "\nSL: " + str(sl) + "\nTarget: " + str(target)
    send_telegram(msg1)

    pid = get_product_id()
    if not pid:
        send_telegram("Trade Fail: Product ID nahi mila")
    else:
        res = place_order(pid, side, SIZE)
        if res and res.get("success"):
            oid = res["result"].get("id")
            msg2 = "DEMO ORDER LAG GAYA\nSignal: " + signal + "\nSide: " + side + "\nSize: " + str(SIZE) + "\nEntry: " + str(last2) + "\nOrder ID: " + str(oid)
            send_telegram(msg2)
            sl_side = "sell"
            if side == "buy":
                sl_side = "sell"
            else:
                sl_side = "buy"
            place_order(pid, sl_side, SIZE, price=str(sl), otype="stop_market_order")
        else:
            send_telegram("DEMO ORDER FAIL: " + str(res)[:300])
