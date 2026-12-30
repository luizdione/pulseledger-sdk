"""
PulseLedger Official Zero-Dependency Python Client (v1.1)
=========================================================
100% public-domain central-bank macro & tail-risk telemetry (US & Brazil),
sealed pre-market with SHA-256 hash chain.

Strictly informational statistical telemetry (CVM-20 / SEC publisher safe harbor).
Not investment advice or buy/sell signal — all execution rules remain 100% user-owned.

Usage:
    from pulseledger import PulseLedgerClient

    pl = PulseLedgerClient(api_key=None)  # free during Phase 1 Open Audit
    feed = pl.bot_feed("US")
    print(feed["risk"]["score"], feed["empirical_envelope"]["inverse_vol_scale_reference"])

    spread = pl.cross_border()
    print(spread["spreads"]["joint_regime"], spread["spreads"]["real_rate_diff_br_minus_us_pct"])

    ok, n = pl.verify_chain("US")
    print("SHA-256 Chain Verified:", ok, "blocks:", n)
"""

from __future__ import annotations

import hashlib
import json
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

HASH_GENESIS = "0" * 64


class PulseLedgerClient:
    """Zero-dependency client for PulseLedger API v1 (Python 3.9+)."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://pulseledger.io",
        timeout: int = 15,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _get(self, path: str, params: Optional[Dict[str, str]] = None) -> bytes:
        url = f"{self.base_url}{path}"
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"
        headers = {
            "Accept": "application/json, text/plain, text/csv",
            "User-Agent": "PulseLedger-Python-SDK/1.1",
        }
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        req = urllib.request.Request(url, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return resp.read()

    def _get_json(self, path: str, params: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        return json.loads(self._get(path, params).decode("utf-8"))

    def latest(self, market: str = "US") -> Dict[str, Any]:
        """Latest pre-market sealed 0-100 Risk & Macro snapshot + sub-scores."""
        return self._get_json("/api/v1/latest", {"market": market.upper()})

    def bot_feed(self, market: str = "US") -> Dict[str, Any]:
        """Enriched bot telemetry including 26Y OOS volatility envelope, velocity & persistence."""
        return self._get_json("/api/v1/bot-feed", {"market": market.upper()})

    def cross_border(self) -> Dict[str, Any]:
        """Live US vs. Brazil risk spread & ex-post real interest rate differential."""
        return self._get_json("/api/v1/cross-border")

    def crypto_universe(self) -> Dict[str, Any]:
        """Auditable Top-25 cryptocurrency basket (ex-stablecoins & ex-wrapped) + diagnostics."""
        return self._get_json("/api/v1/crypto-universe")

    def cross_asset(self) -> Dict[str, Any]:
        """Live Real-Economy (US S&P 500) vs. 24/7 Crypto (BTC, ETH, Top-25) liquidity bridge."""
        return self._get_json("/api/v1/cross-asset")

    def history(self, market: str = "US", range_window: str = "1y") -> List[Dict[str, Any]]:
        """Zero-look-ahead daily historical time series (t-1 inputs)."""
        data = self._get_json(
            "/api/v1/history",
            {"market": market.upper(), "range": range_window.lower(), "format": "json"},
        )
        return data.get("points", [])

    def history_csv(self, market: str = "US", range_window: str = "1y") -> str:
        """Download clean CSV time series directly (ready for pandas.read_csv(io.StringIO(...)))."""
        return self._get(
            "/api/v1/history",
            {"market": market.upper(), "range": range_window.lower(), "format": "csv"},
        ).decode("utf-8")

    def verify_chain(self, market: str = "US") -> Tuple[bool, int]:
        """Downloads public SHA-256 ledger and independently verifies every hash locally."""
        payload = self._get_json("/api/public/verify", {"market": market.upper()})
        records = payload.get("records", [])
        expected_prev = HASH_GENESIS
        for idx, rec in enumerate(records, start=1):
            if rec.get("seq") != idx or rec.get("prev_hash") != expected_prev:
                return False, idx - 1
            body = {
                "active_pillars_count": rec["active_pillars_count"],
                "macro_band": rec["macro_band"],
                "macro_score": rec["macro_score"],
                "market": rec["market"],
                "prev_hash": rec["prev_hash"],
                "published_at_utc": rec["published_at_utc"],
                "risk_band": rec["risk_band"],
                "risk_score": rec["risk_score"],
                "seq": rec["seq"],
                "trading_date": rec["trading_date"],
            }
            canonical = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
            computed = hashlib.sha256(canonical).hexdigest()
            if computed != rec.get("hash_sha256"):
                return False, idx - 1
            expected_prev = computed
        return True, len(records)


if __name__ == "__main__":
    client = PulseLedgerClient()
    for mkt in ("US", "BR"):
        bf = client.bot_feed(mkt)
        env = bf["empirical_envelope"]
        print(
            f"[{mkt}] {bf['trading_date']} | Risk={bf['risk']['score']} ({bf['risk']['band']}) | "
            f"Macro={bf['macro']['score']} | OOS_1d={env['oos_expected_range_1d_pct']}% | "
            f"InvVolRef={env['inverse_vol_scale_reference']} | SHA256={bf['sha256'][:12]}..."
        )
    ok_us, n_us = client.verify_chain("US")
    print(f"Independent SHA-256 verification (US): valid={ok_us}, blocks={n_us}")
