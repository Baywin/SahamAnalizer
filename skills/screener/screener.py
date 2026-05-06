"""
=======================================================
  SCREENER TRADING SAHAM - AUTO REFRESH MODE + TELEGRAM
=======================================================
Kriteria Filter:
  1. Volume > 200.000.000
  2. Volume > 1x Volume MA20
  3. Volume > 1.5x Volume MA10
  4. Volume > 2x Volume MA5
  5. 1-Day Price Return > 3%

Mode: One-shot (default) | Auto-refresh (--auto) | Telegram (--telegram)
Data Source: yfinance (Yahoo Finance)
=======================================================
"""

import yfinance as yf
import pandas as pd
import numpy as np
import time
import os
import signal
import sys
import json
import subprocess
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings("ignore")

# ─── KONFIGURASI ──────────────────────────────────────────

WATCHLIST = [
    "BBCA.JK", "BBRI.JK", "BMRI.JK", "BBNI.JK",
    "TLKM.JK", "ASII.JK", "UNVR.JK", "ICBP.JK",
    "INDF.JK", "KLBF.JK", "HMSP.JK", "GGRM.JK",
    "PGAS.JK", "ANTM.JK", "PTBA.JK", "INCO.JK",
    "ADRO.JK", "MDKA.JK", "MEDC.JK", "BUMI.JK",
    "SMGR.JK", "INTP.JK", "EXCL.JK", "ISAT.JK",
    "MNCN.JK", "EMTK.JK", "GOTO.JK", "BUKA.JK",
    "ACES.JK", "MAPI.JK", "LSIP.JK", "AALI.JK",
    "CPIN.JK", "JPFA.JK", "SIDO.JK", "MYOR.JK",
    "WIKA.JK", "PTPP.JK", "WSKT.JK", "ADHI.JK",
    "JSMR.JK", "SSIA.JK", "BSDE.JK", "SMRA.JK",
    "PWON.JK", "CTRA.JK", "LPKR.JK",
]

MIN_VOLUME         = 200_000_000
VOLUME_MA20_MULT   = 1.0
VOLUME_MA10_MULT   = 1.5
VOLUME_MA5_MULT    = 2.0
MIN_PRICE_RETURN   = 3.0
LOOKBACK_DAYS      = 60
INTERVAL_MENIT     = 15
MARKET_OPEN_HOUR   = 9
MARKET_OPEN_MIN    = 0
MARKET_CLOSE_HOUR  = 15
MARKET_CLOSE_MIN   = 50
ONLY_WEEKDAYS      = True
LOG_DIR            = "screening_logs"
SAVE_CSV           = True
TELEGRAM_BOT_TOKEN = "8527575835:AAEBEfU6FF_8rMhcZWXOO6ZljdqFQnPAZLA"
TELEGRAM_CHAT_ID   = "7618577171"

# ─── UTILITY ──────────────────────────────────────────────

def now_wib():
    return datetime.utcnow() + timedelta(hours=7)

def is_market_open():
    now = now_wib()
    if ONLY_WEEKDAYS and now.weekday() >= 5:
        return False
    mo = now.replace(hour=MARKET_OPEN_HOUR,  minute=MARKET_OPEN_MIN,  second=0)
    mc = now.replace(hour=MARKET_CLOSE_HOUR, minute=MARKET_CLOSE_MIN, second=0)
    return mo <= now <= mc

def fmt_vol(n):
    if n >= 1_000_000_000: return f"{n/1_000_000_000:.2f}B"
    if n >= 1_000_000:     return f"{n/1_000_000:.2f}M"
    return f"{n:,.0f}"

# ─── CORE SCREENER ────────────────────────────────────────

def download_data(ticker):
    end = datetime.today()
    start = end - timedelta(days=LOOKBACK_DAYS)
    try:
        df = yf.download(ticker, start=start, end=end, progress=False, auto_adjust=True)
        if df.empty or len(df) < 25: return None
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except:
        return None

def calc_metrics(df, ticker_name):
    try:
        vol = df["Volume"]; close = df["Close"]
        vt = float(vol.iloc[-1])
        vm5  = float(vol.iloc[-6:-1].mean())
        vm10 = float(vol.iloc[-11:-1].mean())
        vm20 = float(vol.iloc[-21:-1].mean())
        pt  = float(close.iloc[-1])
        pp  = float(close.iloc[-2])
        pr  = (pt - pp) / pp * 100
        return {"ticker": ticker_name, "volume_today": vt,
                "vol_ma5": vm5, "vol_ma10": vm10, "vol_ma20": vm20,
                "price_today": pt, "price_return": pr}
    except:
        return None

def check_criteria(m):
    return all([
        m["volume_today"] > MIN_VOLUME,
        m["volume_today"] > VOLUME_MA20_MULT * m["vol_ma20"],
        m["volume_today"] > VOLUME_MA10_MULT * m["vol_ma10"],
        m["volume_today"] > VOLUME_MA5_MULT  * m["vol_ma5"],
        m["price_return"]  > MIN_PRICE_RETURN,
    ])

# ─── TELEGRAM ─────────────────────────────────────────────

def send_tg(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    cmd = f'curl -s -X POST "{url}" -d "chat_id={TELEGRAM_CHAT_ID}" -d "parse_mode=Markdown" --data-urlencode "text={text}"'
    subprocess.run(cmd, shell=True, capture_output=True)

def format_tg_report(results, scan_time):
    if not results:
        return (
            f"📊 *SCREENER SAHAM*\n"
            f"🕐 {scan_time.strftime('%d %b %Y %H:%M')} WIB\n"
            f"━━━━━━━━━━━━━━━━━\n"
            f"❌ Tidak ada saham lolos 5 kriteria.\n"
            f"━━━━━━━━━━━━━━━━━\n"
            f"⚙️ Vol >200jt | >MA20 | >1.5xMA10 | >2xMA5 | Ret >3%"
        )
    lines = [
        f"📊 *SCREENER SAHAM*",
        f"🕐 {scan_time.strftime('%d %b %Y %H:%M')} WIB",
        f"━━━━━━━━━━━━━━━━━",
        f"✅ *{len(results)} saham lolos filter*\n"
    ]
    for r in results:
        lines.append(
            f"▫️ *{r['ticker']}*  {r['price_today']:,.0f}  "
            f"{r['price_return']:+.2f}%  |  Vol {fmt_vol(r['volume_today'])}  "
            f"MA5x{r['volume_today']/r['vol_ma5']:.1f}"
        )
    lines.append(f"━━━━━━━━━━━━━━━━━\n⚙️ Vol >200jt | >MA20 | >1.5xMA10 | >2xMA5 | Ret >3%")
    return "\n".join(lines)

# ─── SCAN ─────────────────────────────────────────────────

def run_scan(scan_id=0, send_tg_flag=False):
    t0 = now_wib()
    if scan_id == 0:
        print(f"  📊 SCREENER  |  {t0.strftime('%Y-%m-%d %H:%M:%S')} WIB\n")

    results = []
    failed  = []
    for i, t in enumerate(WATCHLIST, 1):
        print(f"  [{i:02d}/{len(WATCHLIST)}] {t:<12}", end="\r")
        df = download_data(t)
        if df is None: failed.append(t); continue
        m = calc_metrics(df, t)
        if m is None: failed.append(t); continue
        if check_criteria(m): results.append(m)

    print(" " * 32)
    if not results:
        print("\n  ⚠️  Tidak ada saham lolos semua kriteria.\n")
    else:
        results.sort(key=lambda x: x["price_return"], reverse=True)
        print(f"\n  🎯 LOLOS: {len(results)} saham\n")

    if send_tg_flag:
        send_tg(format_tg_report(results, t0))
        print(f"  📱 Report terkirim ke Telegram!\n")

    return results

# ─── ─── ─── ─── ─── ─── ─── ─── ─── ─── ─── ─── ─── ───

if __name__ == "__main__":
    try:
        import yfinance, pandas, numpy
    except:
        subprocess.check_call([sys.executable, "-m", "pip", "install",
                               "yfinance", "pandas", "numpy", "-q"])

    if "--auto" in sys.argv:
        print("\n" + "=" * 52)
        print("  🤖 SCREENER BOT AKTIF — AUTO MODE")
        print(f"  Interval: {INTERVAL_MENIT} menit | Jam: 09:00-15:50 WIB")
        print(f"  Telegram: ✅ report otomatis | Stop: Ctrl+C")
        print("=" * 52 + "\n")
        signal.signal(signal.SIGINT, lambda s,f: (print("\n  🛑 Bot dihentikan.\n"), sys.exit(0)))
        sid = 0
        while True:
            if not is_market_open():
                print(f"  🔴 Market TUTUP ({now_wib().strftime('%H:%M')} WIB)\n")
                for _ in range(60, 0, -1):
                    print(f"\r  ⏳ Cek ulang: {_:02d}s  |  WIB: {now_wib().strftime('%H:%M:%S')}", end="", flush=True)
                    time.sleep(1)
                print()
                continue
            sid += 1
            run_scan(sid, send_tg_flag=True)
            print(f"  Tunggu {INTERVAL_MENIT} menit...\n")
            for _ in range(INTERVAL_MENIT*60, 0, -1):
                print(f"\r  ⏳ Scan berikutnya: {_//60:02d}:{_%60:02d}  |  {now_wib().strftime('%H:%M:%S')} WIB", end="", flush=True)
                time.sleep(1)
            print()
    elif "--json" in sys.argv:
        r = run_scan()
        print(json.dumps({
            "timestamp": now_wib().isoformat(),
            "scanned": len(WATCHLIST),
            "passed": len(r),
            "results": [{"ticker": s["ticker"], "price": s["price_today"],
                         "return_pct": round(s["price_return"],2),
                         "volume": int(s["volume_today"]),
                         "ma5x": round(s["volume_today"]/s["vol_ma5"],2)} for s in r]
        }, indent=2))
    else:
        run_scan(send_tg_flag=True)
