import time, requests, yfinance as yf, pandas as pd, threading, os
from datetime import datetime
from flask import Flask
import pytz

BOT_TOKEN = "9177656219:AAFy4fKBroar-PFRyRfS31ssJttovm65F4U"
CHAT_ID = "7966252141"
EAT = pytz.timezone("Africa/Nairobi")
PAIRS = {"XAUUSD": "GC=F", "EURUSD": "EURUSD=X", "GBPUSD": "GBPUSD=X", "USDJPY": "USDJPY=X", "BTCUSD": "BTC-USD", "US30": "^DJI", "NAS100": "^IXIC"}
last_signal_time = {}

# Fake website for Render to keep it alive
app = Flask(__name__)
@app.route('/')
def home():
    return "ITALIAN FX IS RUNNING - ALL TIME 24/7"

def send_telegram(msg):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"}, timeout=10)
    except Exception as e: print(e)

def get_data(t):
    try:
        df = yf.download(t, period="2d", interval="5m", progress=False, auto_adjust=True)
        if df.empty: return None
        if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
        return df.dropna()
    except: return None

def check_signal(pair, df):
    if len(df) < 50: return None
    price = float(df['Close'].iloc[-1])
    rh = float(df.tail(36)['High'].max()); rl = float(df.tail(36)['Low'].min())
    low3 = float(df.tail(3)['Low'].min()); high3 = float(df.tail(3)['High'].max())
    c1 = df.iloc[-3]; c3 = df.iloc[-1]
    bull_fvg = float(c1['High']) < float(c3['Low'])
    bear_fvg = float(c1['Low']) > float(c3['High'])
    ema50 = float(df['Close'].ewm(span=50, adjust=False).mean().iloc[-1])
    if low3 < rl and price > rl and price > ema50 and bull_fvg:
        risk = price - low3 or price*0.001
        return {"dir":"BUY","price":price,"sl":low3,"tp1":price+risk*2,"tp2":price+risk*3,"setup":"Sweep Low + BOS + FVG","entry":(price-risk*0.6, price-risk*0.382)}
    if high3 > rh and price < rh and price < ema50 and bear_fvg:
        risk = high3 - price or price*0.001
        return {"dir":"SELL","price":price,"sl":high3,"tp1":price-risk*2,"tp2":price-risk*3,"setup":"Sweep High + BOS + FVG","entry":(price+risk*0.382, price+risk*0.6)}
    return None

def scanner():
    send_telegram("✅ *ITALIAN FX Scanner Started*\nMode: *ALL TIME - 24/7*\nScanning every 5 min")
    print("Started", flush=True)
    while True:
        now = datetime.now(EAT)
        print(f"Scan {now.strftime('%H:%M:%S')}", flush=True)
        for pair, ticker in PAIRS.items():
            df = get_data(ticker)
            if df is None: continue
            price = float(df['Close'].iloc[-1]); sig = check_signal(pair, df)
            last = last_signal_time.get(pair)
            can = True
            if last and (now-last).total_seconds()/60 < 60: can=False
            if sig and can:
                e = "🟢" if sig["dir"]=="BUY" else "🔴"
                msg = f"*{e} ITALIAN FX - {sig['dir']} {pair}*\n⏰ {now.strftime('%H:%M EAT')}\n📊 {sig['setup']}\n💰 Price: `{sig['price']:.5f}`\n🎯 Entry: `{sig['entry'][0]:.5f} - {sig['entry'][1]:.5f}`\n🛑 SL: `{sig['sl']:.5f}`\n✅ TP1: `{sig['tp1']:.5f}`\n✅ TP2: `{sig['tp2']:.5f}`"
                send_telegram(msg); last_signal_time[pair]=now
            else: print(f"{pair} {price:.5f} No Setup", flush=True)
        time.sleep(300)

# Start scanner in background, start website in front
threading.Thread(target=scanner, daemon=True).start()
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
