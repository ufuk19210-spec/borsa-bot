import os, requests, yfinance as yf, pandas as pd
from datetime import datetime

TOKEN = os.environ["9032515377:AAFEOzlXyPt4kbOf8HsJw7E569jkSMux_5U"]
CHAT_ID = os.environ[""8235255814"]
SEMBOLLER = ["AEFES.IS", "ULKER.IS", "FROTO.IS"]

def analiz(sembol):
    df = yf.download(sembol, period="1y", interval="1d",
                     progress=False, auto_adjust=True)
    c = df["Close"]
    if isinstance(c, pd.DataFrame):
        c = c.iloc[:, 0]
    c = c.dropna()
    sma20 = c.rolling(20).mean().iloc[-1]
    sma50 = c.rolling(50).mean().iloc[-1]
    d = c.diff()
    k = d.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    z = (-d.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rsi = (100 - 100 / (1 + k / z)).iloc[-1]
    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    sig = macd.ewm(span=9, adjust=False).mean()
    t = 1 if sma20 > sma50 else -1
    m = 1 if macd.iloc[-1] > sig.iloc[-1] else -1
    r = 1 if rsi < 35 else (-1 if rsi > 65 else 0)
    top = t + m + r
    karar = "AL" if top >= 2 else ("SAT" if top <= -2 else "BEKLE")
    emoji = {"AL": "🟢", "SAT": "🔴", "BEKLE": "🟡"}[karar]
    return (f"{emoji} {sembol.replace('.IS','')}: {karar}\n"
            f"Fiyat {c.iloc[-1]:.2f} TL | RSI {rsi:.0f} | Oy {top:+d}")

satirlar = [f"📊 Borsa sinyalleri {datetime.now():%d.%m.%Y}\n"]
for s in SEMBOLLER:
    try:
        satirlar.append(analiz(s))
    except Exception:
        satirlar.append(f"⚠️ {s}: veri alınamadı")
satirlar.append("\nYatırım tavsiyesi değildir.")
mesaj = "\n\n".join(satirlar)

r = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                  data={"chat_id": CHAT_ID, "text": mesaj})
print(mesaj, r.status_code)