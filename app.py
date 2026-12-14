import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime
import pytz

st.set_page_config(page_title="Italian FX", page_icon="📈", layout="centered")
TELEGRAM_LINK = "https://t.me/ItalianFX"

st.markdown("<h1 style='text-align:center; color:#FFD700;'>ITALIAN FX</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;'>Live Signals + Chart | ALL TIME - 24/7 | EAT</p>", unsafe_allow_html=True)

PAIRS = {"XAUUSD": "GC=F", "EURUSD": "EURUSD=X", "GBPUSD": "GBPUSD=X", "USDJPY": "USDJPY=X", "BTCUSD": "BTC-USD", "US30": "^DJI", "NAS100": "^IXIC"}
selected = st.selectbox("Choose Pair", list(PAIRS.keys()))

def get_data(t):
    try:
        df = yf.download(t, period="1d", interval="5m", progress=False, auto_adjust=True)
        if df.empty: return None
        if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
        return df
    except: return None

if st.button("🔄 Refresh Signals"): st.rerun()
df = get_data(PAIRS[selected])
if df is not None:
    price = float(df['Close'].iloc[-1])
    ema50 = float(df['Close'].ewm(span=50, adjust=False).mean().iloc[-1])
    rh = float(df.tail(36)['High'].max()); rl = float(df.tail(36)['Low'].min())
    c1,c2,c3 = st.columns(3)
    c1.metric("Price", f"{price:.5f}")
    c2.metric("Range High (3h)", f"{rh:.5f}")
    c3.metric("Range Low (3h)", f"{rl:.5f}")
    st.write("---")
    st.subheader(f"{selected} - Signal (All Time)")
    if price > ema50:
        st.success(f"🟢 BULLISH BIAS - Above EMA50")
        risk = price - rl
        st.write(f"**Watch BUY:** Sweep Low + BOS + FVG")
        st.write(f"**SL:** `{rl:.5f}` | **TP1:** `{price + risk*2:.5f}` | **TP2:** `{price + risk*3:.5f}`")
    else:
        st.error(f"🔴 BEARISH BIAS - Below EMA50")
        risk = rh - price
        st.write(f"**Watch SELL:** Sweep High + BOS + FVG")
        st.write(f"**SL:** `{rh:.5f}` | **TP1:** `{price - risk*2:.5f}` | **TP2:** `{price - risk*3:.5f}`")
    st.write("---")
    st.subheader(f"{selected} Chart - 5m Today")
    st.line_chart(df['Close'])
    st.dataframe(df.tail(5)[['Open','High','Low','Close']].round(5))
    st.write("---")
    st.subheader("Join Us")
    st.link_button("📲 Join Telegram For Signals", TELEGRAM_LINK, use_container_width=True)
    st.markdown(f"<p style='text-align:center; font-size:12px;'>Last Updated: {datetime.now(pytz.timezone('Africa/Nairobi')).strftime('%H:%M:%S EAT')}</p>", unsafe_allow_html=True)
else:
    st.warning("No data - Tap Refresh")
