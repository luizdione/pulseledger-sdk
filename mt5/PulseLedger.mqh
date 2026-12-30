//+------------------------------------------------------------------+
//|                                                  PulseLedger.mqh |
//|                                             PulseLedger Research |
//|                                            https://pulseledger.io |
//+------------------------------------------------------------------+
//| Official MetaTrader 5 (MQL5) Include for PulseLedger Telemetry   |
//|                                                                  |
//| Setup in MetaTrader 5:                                           |
//|   Tools -> Options -> Expert Advisors -> Allow WebRequest for:   |
//|   https://pulseledger.io                                         |
//|                                                                  |
//| Notice: Strictly informational statistical telemetry (CVM-20 /   |
//| SEC safe harbor). All risk sizing and execution rules remain     |
//| 100% under the user's Expert Advisor control.                    |
//+------------------------------------------------------------------+
#property copyright "PulseLedger Research"
#property link      "https://pulseledger.io"
#property strict

struct PulseLedgerSnapshot
{
   bool     ok;
   bool     chain_valid;
   string   market;
   string   trading_date;
   string   sealed_utc;
   int      seq;
   double   risk_score;
   string   risk_band;
   double   macro_score;
   string   macro_band;
   int      active_pillars;
   double   oos_range_1d_pct;
   double   oos_cvar5_pct;
   double   oos_tail_mult;
   double   inv_vol_scale_ref;
   double   velocity_5d;
   string   momentum;
   int      persistence_days;
   string   sha256;
};

//+------------------------------------------------------------------+
//| Fetch flat KEY=VALUE pre-market telemetry from PulseLedger API   |
//+------------------------------------------------------------------+
bool PulseLedger_Fetch(const string market,
                       PulseLedgerSnapshot &out,
                       const string api_key = "",
                       const string base_url = "https://pulseledger.io",
                       const int timeout_ms = 5000)
{
   ZeroMemory(out);
   out.ok = false;

   string mkt = market;
   StringToUpper(mkt);
   if(mkt != "BR" && mkt != "UK" && mkt != "EU" && mkt != "CN" && mkt != "BTC" && mkt != "ETH" && mkt != "CRYPTO25") mkt = "US";

   string url = base_url + "/api/v1/mt5?market=" + mkt;
   string headers = "Accept: text/plain\r\nUser-Agent: PulseLedger-MT5/1.1\r\n";
   if(StringLen(api_key) > 0)
      headers += "X-API-Key: " + api_key + "\r\n";

   char post_data[];
   char result_data[];
   string result_headers = "";

   ResetLastError();
   int http_code = WebRequest("GET", url, headers, timeout_ms, post_data, result_data, result_headers);
   if(http_code != 200)
   {
      PrintFormat("PulseLedger_Fetch failed: HTTP=%d err=%d url=%s", http_code, GetLastError(), url);
      return false;
   }

   string body = CharArrayToString(result_data, 0, WHOLE_ARRAY, CP_UTF8);
   string lines[];
   int count = StringSplit(body, '\n', lines);

   for(int i = 0; i < count; i++)
   {
      string line = lines[i];
      StringTrimRight(line);
      StringTrimLeft(line);
      int sep = StringFind(line, "=");
      if(sep <= 0) continue;

      string k = StringSubstr(line, 0, sep);
      string v = StringSubstr(line, sep + 1);

      if(k == "MARKET")             out.market = v;
      else if(k == "TRADING_DATE")  out.trading_date = v;
      else if(k == "SEALED_UTC")    out.sealed_utc = v;
      else if(k == "SEQ")           out.seq = (int)StringToInteger(v);
      else if(k == "CHAIN_VALID")   out.chain_valid = (v == "1");
      else if(k == "RISK_SCORE")    out.risk_score = StringToDouble(v);
      else if(k == "RISK_BAND")     out.risk_band = v;
      else if(k == "MACRO_SCORE")   out.macro_score = StringToDouble(v);
      else if(k == "MACRO_BAND")    out.macro_band = v;
      else if(k == "ACTIVE_PILLARS")out.active_pillars = (int)StringToInteger(v);
      else if(k == "OOS_RANGE_1D_PCT") out.oos_range_1d_pct = StringToDouble(v);
      else if(k == "OOS_CVAR5_PCT") out.oos_cvar5_pct = StringToDouble(v);
      else if(k == "OOS_TAIL_MULT") out.oos_tail_mult = StringToDouble(v);
      else if(k == "INV_VOL_SCALE_REF") out.inv_vol_scale_ref = StringToDouble(v);
      else if(k == "VELOCITY_5D" && v != "NA") out.velocity_5d = StringToDouble(v);
      else if(k == "MOMENTUM")      out.momentum = v;
      else if(k == "PERSISTENCE_DAYS") out.persistence_days = (int)StringToInteger(v);
      else if(k == "SHA256")        out.sha256 = v;
   }

   out.ok = (StringLen(out.trading_date) == 10 && StringLen(out.sha256) == 64);
   return out.ok;
}
//+------------------------------------------------------------------+
