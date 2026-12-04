import os, requests, time, hmac, hashlib, json
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
DELTA_KEY = os.environ.get("DELTA_API_KEY")
DELTA_SECRET = os.environ.get("DELTA_API_SECRET")
TRADE_MODE = "DEMO" # DEMO ko LIVE mat karna jab tak tu bole nahi

def send(msg):
    try:
        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": msg}, timeout=10)
    except Exception as e: print(e)

def delta_order(side):
    # side = buy ya sell
    if not DELTA_KEY:
        print("Delta Key nahi hai, order nahi lagega"); return
    if TRADE_MODE == "DEMO":
        print(f"DEMO ORDER: {side} SLVONUSD - asli order nahi laga, sirf test")
        send(f"🧪 DEMO {side.upper()} SLVONUSD\nDelta Key mil gayi, par DEMO mode hai isliye asli order nahi laga")
        return
    # LIVE wala code yaha baad me aayega
    print("LIVE mode abhi band hai")

end = int(time.time()); start = end - (300*15*60)
url = f"https://api.india.delta.exchange/v2/history/candles?symbol=SLVONUSD&resolution=15&start={start}&end={end}"
rows = requests.get(url, timeout=20).json().get("result", [])
print("Candles:", len(rows))
if len(rows) < 210: print("Data kam hai"); exit()
closes=[float(x["close"]) for x in rows]; highs=[float(x["high"]) for x in rows]; lows=[float(x["low"]) for x in rows]
price=closes[-1]
def ema(data,p):
    k=2/(p+1); out=[data[0]]
    for v in data[1:]: out.append(v*k+out[-1]*(1-k))
    return out
ha_close=[(float(rows[i]["open"])+highs[i]+lows[i]+closes[i])/4 for i in range(len(rows))]
trs=[max(highs[i]-lows[i], abs(highs[i]-closes[i-1]), abs(lows[i]-closes[i-1])) for i in range(1,len(rows))]
trail=[0]*len(rows); pos=[0]*len(rows)
for i in range(10,len(rows)):
    atr=sum(trs[i-10:i])/10; nl=1.0*atr
    if i==10: trail[i]=ha_close[i]-nl; continue
    pt=trail[i-1]; pc=ha_close[i-1]; cc=ha_close[i]
    if cc>pt and pc>pt: trail[i]=max(pt,cc-nl)
    elif cc<pt and pc<pt: trail[i]=min(pt,cc+nl)
    elif cc>pt: trail[i]=cc-nl
    else: trail[i]=cc+nl
    if pc<pt and cc>pt: pos[i]=1
    elif pc>pt and cc<pt: pos[i]=-1
    else: pos[i]=pos[i-1]
curr,prev=pos[-1],pos[-2]
e200=ema(closes,200)[-1]; e12=ema(closes,12); e26=ema(closes,26)
macd=[a-b for a,b in zip(e12,e26)]; macd_now=macd[-1]; sig=ema(macd,9)[-1]
gains=[]; losses=[]
for i in range(1,len(closes)):
    d=closes[i]-closes[i-1]; gains.append(max(d,0)); losses.append(max(-d,0))
ag=sum(gains[-14:])/14; al=sum(losses[-14:])/14
rsi=100 if al==0 else 100-(100/(1+ag/al))
print(f"Price:{price:.2f} Pos:{curr}/{prev} EMA200:{e200:.2f} MACD:{macd_now:.2f}/{sig:.2f} RSI:{rsi:.1f} DeltaKey:{'YES' if DELTA_KEY else 'NO'}")

if curr==1 and prev!=1 and price>e200 and macd_now>sig and rsi>50:
    send(f"🟢 SILVER BUY PAKKA @ {price:.2f}\nUT(1,10)+EMA200+MACD\n15min SLVONUSD")
    delta_order("buy")
elif curr==-1 and prev!=-1 and price<e200 and macd_now<sig and rsi<50:
    send(f"🔴 SILVER SELL PAKKA @ {price:.2f}\nUT(1,10)+EMA200+MACD\n15min SLVONUSD")
    delta_order("sell")
else:
    print("Koi PAKKA signal nahi / Filter FAIL")
