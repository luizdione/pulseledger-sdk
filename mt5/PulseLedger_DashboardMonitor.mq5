//+------------------------------------------------------------------+
//|                                PulseLedger_DashboardMonitor.mq5  |
//|                                             PulseLedger Research |
//|                                            https://pulseledger.io |
//+------------------------------------------------------------------+
//| Read-only MetaTrader 5 Expert Advisor example showing how to     |
//| consume PulseLedger's 100% public-domain pre-market macro &      |
//| tail-risk telemetry without parsing JSON.                        |
//|                                                                  |
//| Setup:                                                           |
//|   1. Copy PulseLedger.mqh into MQL5\Include\                     |
//|   2. Tools -> Options -> Expert Advisors -> Allow WebRequest:    |
//|      https://pulseledger.io                                      |
//|                                                                  |
//| Strictly informational telemetry (CVM-20 / SEC safe harbor).     |
//| This example NEVER sends orders — all execution rules remain     |
//| 100% under the trader's own Expert Advisor control.              |
//+------------------------------------------------------------------+
#property copyright "PulseLedger Research"
#property link      "https://pulseledger.io"
#property version   "1.00"
#property strict

#include <PulseLedger.mqh>

input string InpMarket      = "BR";   // Market: US, BR, UK, EU, CN
input string InpApiKey      = "";     // Optional X-API-Key (free during Phase 1 Open Audit)
input int    InpRefreshMins = 60;     // Refresh interval in minutes

datetime g_lastFetch = 0;

void RefreshTelemetry()
{
   PulseLedgerSnapshot pl;
   if(!PulseLedger_Fetch(InpMarket, pl, InpApiKey))
   {
      Comment("PulseLedger: waiting for WebRequest (whitelist https://pulseledger.io in MT5 Options).");
      return;
   }

   string status = StringFormat(
      "PulseLedger Audited Telemetry (%s | %s)\n"
      "Volatility & Tail-Risk : %.1f / 100 (%s)\n"
      "Macro Pressure         : %.0f / 100 (%s | %d/4 pillars)\n"
      "OOS 26Y Expected 1d Rng: %.2f%% | CVaR 5%%: %.2f%%\n"
      "Inverse-Vol Scale Ref  : %.2f (5d Velocity: %+.1f | %s)\n"
      "Pre-Market SHA-256     : %s... (Chain: %s | Block #%d)\n"
      "Informational telemetry only — not investment advice.",
      pl.market, pl.trading_date,
      pl.risk_score, pl.risk_band,
      pl.macro_score, pl.macro_band, pl.active_pillars,
      pl.oos_range_1d_pct, pl.oos_cvar5_pct,
      pl.inv_vol_scale_ref, pl.velocity_5d, pl.momentum,
      StringSubstr(pl.sha256, 0, 16), (pl.chain_valid ? "VALID" : "CHECK"), pl.seq
   );
   Comment(status);
   PrintFormat("[PulseLedger] %s %s Risk=%.1f (%s) Macro=%.0f InvVolRef=%.2f SHA=%s",
               pl.market, pl.trading_date, pl.risk_score, pl.risk_band,
               pl.macro_score, pl.inv_vol_scale_ref, StringSubstr(pl.sha256, 0, 12));
}

int OnInit()
{
   RefreshTelemetry();
   g_lastFetch = TimeCurrent();
   EventSetTimer(MathMax(60, InpRefreshMins * 60));
   return(INIT_SUCCEEDED);
}

void OnDeinit(const int reason)
{
   EventKillTimer();
   Comment("");
}

void OnTimer()
{
   RefreshTelemetry();
   g_lastFetch = TimeCurrent();
}

void OnTick()
{
   // Read-only telemetry monitor; plug pl.inv_vol_scale_ref or pl.risk_band
   // into your own risk-budgeting routine inside your Expert Advisor.
}
//+------------------------------------------------------------------+
