"""
=======================================================
  SCREENER TRADING SAHAM - KRITERIA VOLUME & RETURN
=======================================================
Kriteria Filter:
  1. Volume > 200.000.000
  2. Volume > 1x Volume MA20
  3. Volume > 1.5x Volume MA10
  4. Volume > 2x Volume MA5
  5. 1-Day Price Return > 3%

Data Source: yfinance (Yahoo Finance)
Supported: IDX (.JK) stocks
=======================================================
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
import json
import sys
warnings.filterwarnings("ignore")

# ========================================
# KONFIGURASI
# ========================================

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


def download_data(ticker, days=LOOKBACK_DAYS):
    """Download data historis dari Yahoo Finance"""
    end_date = datetime.today()
    start_date = end_date - timedelta(days=days)
    try:
        df = yf.download(ticker, start=start_date, end=end_date,
                         progress=False, auto_adjust=True)
        if df.empty or len(df) < 25:
            return None
        # Flatten multi-level columns jika ada
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except Exception as e:
        return None


def calculate_metrics(df):
    """Hitung semua metrik yang diperlukan"""
    if "Volume" not in df.columns or "Close" not in df.columns:
        return None

    vol    = df["Volume"]
    close  = df["Close"]

    vol_today   = float(vol.iloc[-1])
    close_today = float(close.iloc[-1])
    close_yest  = float(close.iloc[-2])
    ret_1d      = (close_today - close_yest) / close_yest * 100

    vol_ma5  = float(vol.iloc[-6:-1].mean())
    vol_ma10 = float(vol.iloc[-11:-1].mean())
    vol_ma20 = float(vol.iloc[-21:-1].mean())

    return {
        "close": close_today,
        "volume": vol_today,
        "return_1d": round(ret_1d, 2),
        "vol_ma5": vol_ma5,
        "vol_ma10": vol_ma10,
        "vol_ma20": vol_ma20,
        "vol_ma5_ratio": round(vol_today / vol_ma5, 2) if vol_ma5 > 0 else 0,
        "vol_ma10_ratio": round(vol_today / vol_ma10, 2) if vol_ma10 > 0 else 0,
        "vol_ma20_ratio": round(vol_today / vol_ma20, 2) if vol_ma20 > 0 else 0,
    }


def check_criteria(m):
    """Cek apakah saham lolos semua kriteria"""
    checks = {
        "vol > 200jt":     m["volume"] > MIN_VOLUME,
        "vol > MA20":      m["vol_ma20_ratio"] > VOLUME_MA20_MULT,
        "vol > 1.5x MA10": m["vol_ma10_ratio"] > VOLUME_MA10_MULT,
        "vol > 2x MA5":    m["vol_ma5_ratio"] > VOLUME_MA5_MULT,
        "return > 3%":     m["return_1d"] > MIN_PRICE_RETURN,
    }
    passed = all(checks.values())
    return passed, checks


def scan(tickers=None, output_json=False):
    """Main scanning function"""
    if tickers is None:
        tickers = WATCHLIST
    
    results = []
    
    for ticker in tickers:
        df = download_data(ticker)
        if df is None:
            continue
        
        m = calculate_metrics(df)
        if m is None:
            continue
        
        passed, checks = check_criteria(m)
        
        entry = {
            "ticker": ticker.replace(".JK", ""),
            "close": m["close"],
            "volume": m["volume"],
            "return_1d": m["return_1d"],
            "vol_ma5_ratio": m["vol_ma5_ratio"],
            "vol_ma10_ratio": m["vol_ma10_ratio"],
            "vol_ma20_ratio": m["vol_ma20_ratio"],
            "passed": passed,
            "checks": checks,
        }
        results.append(entry)
    
    passed_stocks = [r for r in results if r["passed"]]
    
    if output_json:
        return {
            "scanned": len(results),
            "passed": len(passed_stocks),
            "results": passed_stocks,
            "all": results,
            "timestamp": datetime.now().isoformat(),
        }
    
    print(f"\n{'='*55}")
    print(f"  📊 SCREENER TRADING — {datetime.now().strftime('%d %b %Y')}")
    print(f"{'='*55}")
    print(f"  Saham discan: {len(results)}")
    print(f"  Lolos filter: {len(passed_stocks)}")
    print(f"{'='*55}\n")
    
    if not passed_stocks:
        print("  ❌ Tidak ada saham yang lolos semua kriteria")
        return
    
    print(f"{'Ticker':<8} {'Close':>8} {'Return':>8} {'Vol':>12} {'MA5x':>6} {'MA10x':>6} {'MA20x':>6}")
    print(f"{'-'*8} {'-'*8} {'-'*8} {'-'*12} {'-'*6} {'-'*6} {'-'*6}")
    for s in passed_stocks:
        vol_str = f"{s['volume']/1e6:.0f}M"
        print(f"{s['ticker']:<8} {s['close']:>8.0f} {s['return_1d']:>+7.2f}% {vol_str:>12} {s['vol_ma5_ratio']:>5.1f}x {s['vol_ma10_ratio']:>5.1f}x {s['vol_ma20_ratio']:>5.1f}x")
    print()


if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(scan(output_json=True), indent=2))
    elif len(sys.argv) > 1:
        # Custom tickers via arg: python3 screener.py BBCA.JK BBRI.JK
        custom = [t.upper() + ".JK" if not t.endswith(".JK") else t.upper() for t in sys.argv[1:] if not t.startswith("--")]
        scan(custom)
    else:
        scan()
