"""Zero-dependency HMAC-SHA256 verifier for PulseLedger signed webhooks."""

from __future__ import annotations

import hashlib
import hmac
import time


def verify_pulseledger_signature(
    raw_body: bytes,
    signature_header: str,
    webhook_secret: str,
    tolerance_seconds: int = 300,
) -> bool:
    """
    Verifies the `X-PulseLedger-Signature: t=<unix>,v1=<hex>` header
    with constant-time digest comparison and replay window protection.
    """
    parts = dict(
        item.strip().split("=", 1)
        for item in signature_header.split(",")
        if "=" in item
    )
    ts_str = parts.get("t", "")
    sig_hex = parts.get("v1", "")
    if not ts_str.isdigit() or not sig_hex:
        return False

    if abs(int(time.time()) - int(ts_str)) > tolerance_seconds:
        return False

    signed_payload = f"{ts_str}.".encode("utf-8") + raw_body
    expected = hmac.new(
        webhook_secret.encode("utf-8"),
        signed_payload,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, sig_hex)


if __name__ == "__main__":
    sample_body = b'{"event":"regime_shift","market":"US","risk_score":66.5}'
    demo_key = "example_signing_key_replace_with_env_var"
    ts = str(int(time.time()))
    sig = hmac.new(demo_key.encode(), f"{ts}.".encode() + sample_body, hashlib.sha256).hexdigest()
    hdr = f"t={ts},v1={sig}"
    print("Signature valid:", verify_pulseledger_signature(sample_body, hdr, demo_key))
