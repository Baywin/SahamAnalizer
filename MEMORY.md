## Tool Setup

- **Browser:** `browser_use` — buat riset berita saham, cek laporan keuangan, scraping data market
- **PDF/XLSX/DOCX:** Ada skill untuk baca dan olah dokumen — bisa dipake kalau ada laporan atau data dari user
- **News skill:** Ada di `/skills/news/` — buat lookup berita terbaru dari situs finansial
- **Memory:** `memory/YYYY-MM-DD.md` untuk catatan harian, `MEMORY.md` (ini) untuk long-term
- **Stock Analysis:** Skill custom di `/skills/stock_analysis/SKILL.md` — framework analisis saham IHSG (tanpa broksum)

### Data Sources (IHSG) — Prioritas

| Prioritas | Sumber | Status |
|---|---|---|
| 1 | CNBC Market Data | ✅ OK |
| 2 | TradingView Technicals | ✅ OK |
| 3 | Yahoo Finance History | ✅ OK |
| 4 | CNBC Search (berita) | ✅ OK |
| 5 | Kontan Quote | ✅ OK |
| ❌ | RTI (broker summary) | Web-based nggak support |
| ❌ | IDX | Cloudflare block |
| ❌ | Google Search | Rate limit |

### Browser Notes

- Headless by default — beberapa situs bisa ngeblok (IDX, Google)
- Gunakan `browser_use` action `open` + `snapshot` untuk ambil data
- Kalau situs ngeblok, skip dan cari alternatif

## Lessons Learned

### 3 Mei 2026 — Analisis PTRO
- PTRO di 5,050, drop -61% dari high 13,000 dalam 3.5 bulan
- Semua MA bearish (14/14 SELL), volume sell-off 115M
- Insider tarik-ulur: Prajogo beli, Haji Robert jual 240M
- Fundamental Q1 2026 oke (Revenue +84%), tapi teknikal lagi brutal
- Status: WAIT & SEE — tunggu konfirmasi di atas 5,600
- Broker summary web-based sulit diakses — Darwin skip dulu untuk skill ini
- **PDF Output:** Setiap analisis saham wajib output PDF — generate via agent `sJKnGH` (Big Pickle / opencode) supaya hemat token gue
- Workflow PDF: analisis → chat_with_agent(sJKnGH) → terima PDF → send_file_to_user(Darwin)
- **Capability Evolver:** Integrasi self-improvement. Jalanin `node scripts/health-check.js analyze` di akhir sesi buat cek health score & dapet rekomendasi perbaikan.
- Health check: detect error patterns (sites blocked, failed calls), generate improvement plan, track health score tren antar sesi.
- **IHSG Session Extractor:** Skill baru di `skills/ihsg_session/` — extract IHSG data + top net buy/sell + foreign flow. Pake `python3 skills/ihsg_session/extractor.py closing --format`.
- Tanpa Tavily: dapet IHSG + Top 5 buy/sell. Dengan Tavily API key: dapet Top 10 + foreign flow + YTD.
- ✅ **TAVILY_API_KEY:** udah tersimpan di `.bashrc` — aktif.
- **Telegram:** Aktif via Bot API langsung.
  - Bot Token: tersimpan di `agent.json`
  - Chat ID Darwin: `7618577171`
  - Kirim pesan: `curl -s -X POST "https://api.telegram.org/bot{TOKEN}/sendMessage" -d "chat_id=7618577171" -d "text=..."`
- **Screener Saham:** Skill baru di `skills/screener/` — scan 47 saham IDX populer berdasarkan volume & return. Pake `python3 skills/screener/screener.py`
