# PulseLedger Official Client SDKs (Python · MetaTrader 5 · MCP · Webhooks)

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-pulseledger.io-18181b?style=flat-square)](https://pulseledger.io)
[![UK Edition](https://img.shields.io/badge/UK%20Edition-pulseledger.uk-18181b?style=flat-square)](https://pulseledger.uk)
[![License: MIT](https://img.shields.io/badge/Client%20SDK-MIT-27272a?style=flat-square)](LICENSE)
[![Data: 100% Public Domain](https://img.shields.io/badge/Data-100%25%20Central--Bank%20Public%20Domain-10b981?style=flat-square)](https://pulseledger.io)

**Foresight favors the bold.** Open-source MIT client connectors for **[PulseLedger](https://pulseledger.io)** — a daily 0–100 macro-regime and tail-risk telemetry engine built exclusively on **100% public-domain central-bank data** (zero Cboe VIX / zero Moody's commercial licensing traps) and sealed before market open in an independently verifiable **SHA-256 hash chain**.

> **Open 90-Day Audit Beta (Free Access):** All REST, MetaTrader 5, Python, and MCP endpoints are currently **100% open & free** during our 90-day live prospective audit (`Dec 2026 – Mar 31, 2027`). The public dashboard and SHA-256 verification remain free forever.

---

## Why Bots, Quant Desks & AI Agents Use PulseLedger

1. **Zero Commercial Data-Licensing Risk:** No Cboe VIX, no Moody's, no proprietary vendor lock-in. Safe to ingest into MetaTrader 5 Expert Advisors (especially Brazil B3 `WIN`/`WDO` & Forex), Python trading bots, risk dashboards, and AI agent workflows.
2. **Pre-Market & 24/7 UTC SHA-256 Proof:** Real-economy readings are hashed and chained at `12:00 UTC` (Mon–Fri) and Cryptocurrency 24/7 readings (`BTC`, `ETH`, `CRYPTO25`) at `00:15 UTC` (daily), mirrored publicly at [luizdione/pulseledger-audit-log](https://github.com/luizdione/pulseledger-audit-log).
3. **Blind Out-of-Sample Calibration (Real Economy `2000–2019` IS / `2020–2026` OOS · Crypto 24/7 `2018–2021` IS / `2022–2026` OOS):**

| Market | Benchmark | OOS Spearman (+1d Range) | OOS p-value | Tail Range Monotonicity | Tail CVaR 5% Ratio |
|---|---|---:|---:|---:|---:|
| **US** | S&P 500 | **+0.439** (+0.460 @ 21d) | `5.7e-83` | **2.71×** | **3.34×** |
| **BR** | Ibovespa / B3 | **+0.277** | `1.5e-31` | **2.75×** | **4.41×** |
| **EU** | EURO STOXX 50 | **+0.331** | `4.1e-46` | **2.41×** | Monotonic |
| **CN** | Hang Seng (HK/CN) | **+0.278** (+0.455 @ 21d) | `1.1e-31` | **1.57×** | **1.92×** |
| **UK** | FTSE 100 | **+0.234** | `3.6e-23` | **2.31×** | **2.88×** |
| **BTC** | Bitcoin 24/7 | **+0.340** | `1.1e-50` | **2.23×** | **2.09×** |
| **ETH** | Ethereum 24/7 | **+0.350** | `1.1e-53` | **1.98×** | **1.81×** |
| **CRYPTO25** | Top-25 Ex-Stables (20% cap) | **+0.265** | `9.3e-31` | **1.75×** | **2.17×** |

---

## 1. Python SDK (Zero Dependencies · Python 3.9+)

Copy [`python/pulseledger.py`](python/pulseledger.py) into your project (standard library only):

```python
from pulseledger import PulseLedgerClient

pl = PulseLedgerClient()  # Free during 90-day Open Audit

# Pre-market / 24-7 0-100 telemetry + OOS empirical envelope + 5d velocity
feed = pl.bot_feed("US")  # Supports: US, BR, UK, EU, CN, BTC, ETH, CRYPTO25
print(feed["risk"]["score"], feed["risk"]["band"])
print("Inverse-Vol Reference:", feed["empirical_envelope"]["inverse_vol_scale_reference"])

# Live US vs. Brazil Cross-Border real-rate & stress differential
spread = pl.cross_border()
print(spread["spreads"]["joint_regime"], spread["spreads"]["real_rate_diff_br_minus_us_pct"])

# Live Real Economy x Crypto Macro-Liquidity Bridge & Auditable Top-25 Basket (ex-stablecoins)
bridge = pl.cross_asset()
universe = pl.crypto_universe()
print(bridge["joint_regime"], len(universe["included"]), "included /", len(universe["excluded"]), "excluded")

# Independently verify the entire SHA-256 chain locally
ok, blocks = pl.verify_chain("BTC")
print(f"SHA-256 verified: {ok} ({blocks} blocks)")
```

Run the 5-market demo script:

```bash
python python/examples/check_all_markets.py
```

---

## 2. MetaTrader 5 (MQL5) — Brazil B3 (`WIN`/`WDO`) & Global FX/Indices

Zero nested JSON parsing. Uses PulseLedger's flat `KEY=VALUE` endpoint (`/api/v1/mt5?market=BR|US|UK|EU|CN|BTC|ETH|CRYPTO25`).

1. Copy [`mt5/PulseLedger.mqh`](mt5/PulseLedger.mqh) to `<MT5 Data Folder>\MQL5\Include\PulseLedger.mqh`.
2. In MetaTrader 5: **Tools → Options → Expert Advisors → Allow WebRequest for listed URL** → add `https://pulseledger.io`.
3. Include in your Expert Advisor (see full read-only example [`mt5/PulseLedger_DashboardMonitor.mq5`](mt5/PulseLedger_DashboardMonitor.mq5)):

```mql5
#include <PulseLedger.mqh>

PulseLedgerSnapshot pl;
if (PulseLedger_Fetch("BR", pl)) {
   PrintFormat("PulseLedger %s | Risk=%.1f (%s) | InvVolRef=%.2f | Vel5d=%.1f | SHA=%s",
               pl.market, pl.risk_score, pl.risk_band, pl.inv_vol_scale_ref,
               pl.velocity_5d, StringSubstr(pl.sha256, 0, 12));
   // Apply your own user-controlled risk-budgeting rule using pl.inv_vol_scale_ref
}
```

---

## 3. Native MCP Server for AI Agents (Claude, Cursor, Antigravity, LangGraph)

Connect any Model Context Protocol (MCP) client to our live stateless Streamable-HTTP endpoint (`https://pulseledger.io/mcp` · discovery manifest `https://pulseledger.io/.well-known/mcp.json`):

```json
{
  "mcpServers": {
    "pulseledger": {
      "transport": "streamable-http",
      "url": "https://pulseledger.io/mcp"
    }
  }
}
```

**7 Audited MCP Tools Exposed:**
- `get_regime_snapshot(market)` — 0–100 Risk/Macro + OOS empirical envelope + velocity (`US|BR|UK|EU|CN|BTC|ETH|CRYPTO25`)
- `get_cross_border_spread()` — Live Fed vs. BCB real-rate & systemic stress differential
- `get_macro_crypto_bridge()` — Live Real Economy (`US`) × Crypto (`BTC`, `ETH`, `CRYPTO25`, `ALT23`) macro-liquidity bridge (Fed Net Liquidity, Stablecoin M2, DeFi TVL, Deribit DVOL)
- `get_crypto_universe()` — Auditable Top-25 ex-stablecoins/ex-wrapped basket snapshot & explicit exclusion log
- `get_regime_history(market, range)` — Zero-look-ahead daily history (`1m`, `3m`, `6m`, `1y`, `5y`, `all`)
- `verify_sha256_chain(market)` — Cryptographic SHA-256 chain integrity report
- `get_monthly_audit_report(month)` — Prospective monthly pre-market vs. post-close audit

---

## 4. Signed Webhooks (`HMAC-SHA256`) for n8n, Zapier & Custom Bot Servers

- Signature verification helper (stdlib Python): [`webhooks/verify_hmac_example.py`](webhooks/verify_hmac_example.py)
- Ready-to-import n8n template: [`webhooks/n8n_workflow_example.json`](webhooks/n8n_workflow_example.json)

---

## Resumo em Português (Brasil — B3 / MT5 / Quant)

O **PulseLedger** publica diariamente um termômetro 0–100 de **Volatilidade / Risco de Cauda** e **Pressão Macroeconômica / Macro-Liquidez** para **8 mercados globais** — **5 de Economia Real (`US`, `BR`, `UK`, `EU`, `CN`, selados às 12:00 UTC / 09:00 BRT em dias úteis)** e **3 de Criptomoedas 24/7 (`BTC`, `ETH`, `CRYPTO25` ex-stablecoins/wrapped, selados às 00:15 UTC todos os dias)** — calculado **100% com dados públicos e livres de royalties comerciais** e selado em cadeia criptográfica **SHA-256**.

- **Robôs MetaTrader 5 na B3 (`WIN`/`WDO`):** use [`mt5/PulseLedger.mqh`](mt5/PulseLedger.mqh) para consultar o endpoint plano `/api/v1/mt5?market=BR` e obter `RISK_SCORE`, `RISK_BAND`, `INV_VOL_SCALE_REF` e o spread de juro real EUA × Brasil sem precisar parsear JSON nem pagar royalties do VIX.
- **Painel ao vivo:** [https://pulseledger.io](https://pulseledger.io) · **Edição UK:** [https://pulseledger.uk](https://pulseledger.uk) · **Telegram diário:** [@PulseLedgerIO](https://t.me/PulseLedgerIO)

---

## Regulatory & IP Notice

PulseLedger provides **strictly informational statistical telemetry** derived from public-domain government and central-bank data (SEC informational publisher safe harbor / CVM Resolution No. 20). Nothing in this repository constitutes investment advice, portfolio management, or buy/sell signals. All execution and risk-sizing rules remain 100% under the user's control.

*Only the client connectors in this repository are MIT-licensed. The PulseLedger backend calculation engine, calibration weights, and database infrastructure remain closed proprietary intellectual property (Berne Convention).*
