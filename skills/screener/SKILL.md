# 📊 Screener Trading Saham

**Digunakan saat:** User minta scan saham berdasarkan volume & return harian.
**Sumber:** Yahoo Finance (yfinance)

---

## Kriteria Filter

| # | Kriteria | Default |
|---|---|---|
| 1 | Volume > 200 juta | ✅ |
| 2 | Volume > 1x Volume MA20 | ✅ |
| 3 | Volume > 1.5x Volume MA10 | ✅ |
| 4 | Volume > 2x Volume MA5 | ✅ |
| 5 | 1-Day Return > 3% | ✅ |

---

## 🛠 Cara Pakai

```bash
# Scan semua watchlist (47 saham IDX populer)
python3 skills/screener/screener.py

# Output JSON
python3 skills/screener/screener.py --json

# Scan custom ticker
python3 skills/screener/screener.py BBCA.JK BBRI.JK TLKM.JK
```

---

## 📦 Output

### Format Console
```
📊 SCREENER TRADING — 06 May 2026
Saham discan: 47
Lolos filter: 0

Ticker     Close   Return        Vol   MA5x  MA10x  MA20x
```

### Format JSON
```json
{
  "scanned": 47,
  "passed": 0,
  "results": [...],
  "all": [...],
  "timestamp": "2026-05-06T..."
}
```

---

## ⚠️ Catatan

- Semakin banyak kriteria digabung, semakin strict. Default 5 kriteria → jarang lolos.
- Bisa edit `screener.py` bagian konfigurasi buat longgarkan threshold.
- Data dari Yahoo Finance → delay ~15-20 menit.
- Download 47 saham × 60 hari → butuh ~30-60 detik.

---

## 🔄 Integrasi ke Qwenpaw

Gue bisa pake screener buat:
1. **Quick scan** sebelum market open — tau saham mana yg volume breakout
2. **Output JSON** → gabung ke PDF report via Big Pickle
3. **Filter lanjutan** — combine sama data broker summary / teknikal
