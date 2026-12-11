"""Quick 5-market telemetry + USxBR spread + local SHA-256 verification demo."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pulseledger import PulseLedgerClient  # noqa: E402


def main() -> None:
    pl = PulseLedgerClient()
    print("=== PulseLedger 5-Market Pre-Market Snapshot ===\n")
    for mkt in ("US", "BR", "UK", "EU", "CN"):
        feed = pl.bot_feed(mkt)
        risk = feed["risk"]
        macro = feed["macro"]
        env = feed["empirical_envelope"]
        ok, blocks = pl.verify_chain(mkt)
        print(
            f"[{mkt}] {feed['trading_date']} | Risk={risk['score']:5.1f} ({risk['band']:<14}) "
            f"| Macro={macro['score']:3.0f}/100 | InvVolRef={env['inverse_vol_scale_reference']:.2f} "
            f"| SHA256={'OK' if ok else 'FAIL'} ({blocks} blk)"
        )

    print("\n=== US x Brazil Cross-Border Differential ===")
    cb = pl.cross_border()
    sp = cb["spreads"]
    print(
        f"Joint Regime: {sp['joint_regime']} | Risk Spread (BR-US): {sp['risk_spread_br_minus_us']:+.1f} "
        f"| Real-Rate Diff (BR-US): {sp['real_rate_diff_br_minus_us_pct']:+.2f} pp"
    )


if __name__ == "__main__":
    main()
