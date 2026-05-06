# 📊 IHSG Session Data Extractor

**Digunakan saat:** User minta data IHSG harian, summary sesi, top net buy/sell, foreign flow.
**Output:** Data IHSG terstruktur + top buy/sell + foreign flow.

---

## 📋 Sumber Data

| Sumber | Data | Status API Key |
|---|---|---|
| **Yahoo Finance** | IHSG index (close, open, high, low, change) | ✅ Bebas, tanpa key |
| **Infovesta** | Top 5 net buy/sell (volume) | ✅ Bebas, tanpa key |
| **Tavily Search** | Top 10 net buy/sell, foreign flow, YTD, price changes | ⚠️ Butuh `TAVILY_API_KEY` |

---

## 🛠 Cara Pakai

```bash
# 1. Closing session (default) — lengkap
python3 skills/ihsg_session/extractor.py closing

# 2. Morning session — data pembukaan
python3 skills/ihsg_session/extractor.py morning

# 3. Format output (mirip briefing)
python3 skills/ihsg_session/extractor.py closing --format

# 4. Output JSON (buat parsing lanjutan)
python3 skills/ihsg_session/extractor.py closing --output json

# 5. Search Tavily langsung
python3 skills/ihsg_session/extractor.py --tavily-search "top net buy sell IHSG"
```

---

## 📦 Output Structure

### Format Briefing
```
📊 IHSG CLOSING SUMMARY
Hari, DD Bulan YYYY

🟢/🔴 IHSG: X,XXX.XX (+X.XX%)
Open: X,XXX | High: X,XXX | Low: X,XXX
Prev Close: X,XXX

📈 TOP 10 NET BUY
┌────┬──────┬───────────┬──────────┬────────┐
│ No │ Kode │ Net Value │ Net Vol  │ Chg %  │
├────┼──────┼───────────┼──────────┼────────┤

📉 TOP 10 NET SELL
...
```

### Output JSON
```json
{
  "session": "closing",
  "date": "2026-05-04",
  "ihsg": {
    "current": 7107.10,
    "change_percent": 0.71,
    "open": 7086.34,
    "high": 7117.19,
    "low": 7049.92
  },
  "top_buy": [...],
  "top_sell": [...],
  "foreign_flow": {...}
}
```

---

## 🔧 Setup API Key (Opsional)

Biar dapet data lengkap (Top 10 net buy/sell + foreign flow + YTD):

```bash
export TAVILY_API_KEY="tvly-xxxxx"
```

Atau daftar gratis di https://app.tavily.com

---

## 🔄 Integrasi ke Qwenpaw Workflow

Gue (Qwenpaw) bisa pake skrip ini buat:

1. **Pre-session briefing** — `python3 skills/ihsg_session/extractor.py morning --format` — tau kondisi IHSG sebelum ngasih rekomendasi saham
2. **Post-session summary** — `python3 skills/ihsg_session/extractor.py closing --format` — buat data pendukung analisis
3. **JSON untuk PDF** — `python3 skills/ihsg_session/extractor.py closing --output json` — data terstruktur bisa digabung ke laporan PDF via Big Pickle

---

## ⚠️ Catatan

- Tanpa Tavily: IHSG + Top 5 buy/sell (volume only) — cukup buat analisis dasar
- Dengan Tavily: Top 10 + foreign flow + YTD + price changes — lengkap
- Data IHSG dari Yahoo Finance → delay ~10-20 menit
- Infovesta scraper → data mungkin terbatas
