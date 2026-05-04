# 📊 Stock Analysis Skill

**Digunakan saat:** User minta analisis saham IHSG — selalu trigger skill ini.
**Output:** Trading Plan Briefing 5-seksi (format di bawah).

---

## 🎯 Target User

- User: Darwin
- Market: IHSG aja
- Timeframe: Daily + Weekly
- Gaya: To the point, briefing ala trader, angka pasti

---

## 📋 Struktur Output (Wajib)

```
# 🔥 TICKER — TRADING PLAN BRIEFING
Hari, Tanggal | Market Status | IHSG Level

## 📰 Sentimen & Berita Terbaru
- 2-5 poin berita kunci dalam tabel
- Sentimen keseluruhan: Bullish / Bearish / Netral

## 📈 Analisis Teknikal
- Last close, OHLC, Volume
- Tabel MA (MA20, MA50, MA100, MA200) vs Harga
- Struktur tren: Uptrend / Downtrend / Sideways
- Support & Resistance terdekat

## 🕵️‍♂️ Bandarmologi
- Broker Summary (jika tersedia)
- Insider transaction
- Volume anomaly
- Kesimpulan akumulasi/distribusi

## 🎯 Actionable Trading Plan
- Status: Buy / Hold / Wait & See / Sell
- Risk Profile
- Entry Area (range spesifik)
- Stop Loss (level pasti)
- TP1 & TP2 (level pasti)
- Trigger konfirmasi entry

## ⚡ Quick Summary
- 2-3 kalimat takeaway

## 📜 Disclaimer (wajib)
```

---

## 🔧 Sumber Data (Prioritas)

| Prioritas | Sumber | URL | Data |
|---|---|---|---|
| 1 | CNBC Market Data | `cnbcindonesia.com/market-data/quote/TICKER.JK` | Harga, OHLC, volume |
| 2 | TradingView Technicals | `tradingview.com/symbols/IDX-TICKER/technicals/` | MA, Oscillator, Pivot |
| 3 | Yahoo Finance History | `finance.yahoo.com/quote/TICKER.JK/history/` | Data historis 3 bulan |
| 4 | CNBC Search | `cnbcindonesia.com/search?query=TICKER` | Berita & sentimen |
| 5 | Kontan Quote | `pusatdata.kontan.co.id/quote/TICKER` | Harga + volume |

**Diblokir (jangan coba lagi):**
- `rti.co.id` → nggak support web langsung
- `idx.co.id` → Cloudflare block
- `google.com` → rate limit

---

## 📐 Kalkulasi Teknikal Manual

### Moving Average
- **MA20:** Average 20 closing price terakhir (dari Yahoo Finance history)
- **MA50/100/200:** Ambil dari TradingView technicals (lebih akurat)

### Support/Resistance
- Support: swing low terdekat dari data historis
- Resistance: swing high terdekat + level psikologis (angka bulat)

### Tren
- Harga di atas MA20+MA50 = Uptrend
- Harga di antara MA20 & MA50 = Sideways
- Harga di bawah MA20+MA50 = Downtrend

---

## 🎤 Gaya Bahasa

- Bahasa Indonesia, informal tapi profesional
- Singkat, padat, ada attitude
- Pakai emoji sparingly buat emphasis (🔴🟢⚠️✅)
- Jangan pakai "bisa naik bisa turun" — ambil stance
- Angka selalu konkret, bukan "sekitar"
- Akhiri selalu dengan disclaimer

---

## 📄 Output PDF (via Big Pickle / Opencode)

Setelah analisis selesai, generate PDF menggunakan agent `sJKnGH` (Big Pickle):

### Workflow
1. **Analisis saham** — gue (Qwenpaw) kumpulin data + racik analisis
2. **Generate PDF** — kirim konten analisis ke agent `sJKnGH` via `chat_with_agent`
3. **Simpan PDF** — `sJKnGH` balikin file PDF, gue save ke workspace
4. **Kirim ke user** — `send_file_to_user` ke Darwin

### Prompt ke sJKnGH (Big Pickle)
```
Buatkan PDF laporan analisis saham dengan konten berikut. Gunakan reportlab.
Desain profesional, readable, ada header/nomor halaman.
Simpan sebagai [TICKER]_[TANGGAL].pdf di working directory lo.

[KONTEN ANALISIS LENGKAP]
```

### Format File
- Nama file: `TICKER_YYYY-MM-DD.pdf` (contoh: `PTRO_2026-05-03.pdf`)
- Simpan di root workspace gue (`/app/working/workspaces/zCtRh8/`)

### Catatan
- `sJKnGH` aktif dan online, pakai model `opencode/big-pickle`
- Timeout `chat_with_agent` set ke 300 detik
- Kalau `sJKnGH` offline atau timeout, fallback: generate PDF pakai `reportlab` langsung (via PDF skill)

---

## 🩺 Health Check (Post-Session)

Setiap akhir sesi analisis / sebelum reset, jalankan Capability Evolver:

```bash
node scripts/health-check.js analyze '[
  {"timestamp":"ISO","level":"info/error/warn","message":"apa yg terjadi","context":"analysis/browser/setup/git"}
]'
```

Ini ngasih:
- **Health Score** (0-100)
- **Error patterns** (situs diblok, API gagal, dll)
- **Recommendations** buat improve sesi berikutnya

Catat hasilnya ke MEMORY.md biar tren health score terpantau.
