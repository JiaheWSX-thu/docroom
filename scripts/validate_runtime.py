#!/usr/bin/env python3
# Copyright © 2026 Ethanjhli. All rights reserved.
"""Verify the official Docroom runtime with synthetic data only.

The probe never reads user files, sends network traffic, starts a proxy,
enables memory/learn/wrap, or changes configuration. It intentionally uses the
local Headroom MCP server's CCR store for one process-local roundtrip and exits
non-zero unless native compression, positive token savings and exact retrieval
all work.
"""

from __future__ import annotations

import asyncio
import json
import sys

MIN_VERSION = (0, 31, 0)


def parse_version(value: str) -> tuple[int, int, int]:
    parts = value.split("+", 1)[0].split("-", 1)[0].split(".")
    return tuple(int(part) for part in parts[:3])  # type: ignore[return-value]


def has_ccr_marker(value: object) -> bool:
    if isinstance(value, str):
        lowered = value.lower()
        return "<<ccr:" in lowered or "_ccr_dropped" in lowered
    if isinstance(value, list):
        return any(has_ccr_marker(item) for item in value)
    if isinstance(value, dict):
        return any(has_ccr_marker(item) for item in value.values())
    return False


def main() -> int:
    try:
        import headroom
        import headroom._core  # noqa: F401
        from headroom.ccr.mcp_server import HeadroomMCPServer
    except Exception as exc:
        print(f"FAIL runtime_import: {type(exc).__name__}: {exc}")
        return 2

    if parse_version(headroom.__version__) < MIN_VERSION:
        print(f"FAIL version: expected >= {MIN_VERSION}, got {headroom.__version__}")
        return 3

    payload = {
        "kind": "synthetic_docroom_runtime_probe",
        "source_locator": "synthetic://docroom/runtime-probe",
        "fidelity": "nonstrict",
        "must_retrieve_before_factual_use": True,
        "records": [
            {
                "id": f"probe-{index:03d}",
                "category": "repeatable_diagnostic",
                "status": "ok",
                "message": "Synthetic diagnostic entry for native SmartCrusher verification only.",
            }
            for index in range(80)
        ],
    }
    original_text = json.dumps(payload, ensure_ascii=False)

    try:
        server = HeadroomMCPServer(check_proxy=False)
        result = server._compress_content(original_text)
        compressed_payload = json.loads(result["compressed"])
        retrieved = asyncio.run(server._retrieve_content(result["hash"]))
        exact_roundtrip = retrieved.get("original_content") == original_text
    except Exception as exc:
        print(f"FAIL compression_or_retrieval: {type(exc).__name__}: {exc}")
        return 4

    metadata_preserved = (
        compressed_payload.get("kind") == payload["kind"]
        and compressed_payload.get("source_locator") == payload["source_locator"]
        and compressed_payload.get("fidelity") == payload["fidelity"]
        and compressed_payload.get("must_retrieve_before_factual_use") is True
    )
    report = {
        "version": headroom.__version__,
        "original_tokens": result["original_tokens"],
        "compressed_tokens": result["compressed_tokens"],
        "tokens_saved": result["tokens_saved"],
        "savings_percent": result["savings_percent"],
        "transforms": result["transforms"],
        "ccr_marker_present": has_ccr_marker(compressed_payload),
        "metadata_preserved": metadata_preserved,
        "exact_roundtrip": exact_roundtrip,
    }
    passed = (
        result["tokens_saved"] > 0
        and result["compressed_tokens"] < result["original_tokens"]
        and metadata_preserved
        and exact_roundtrip
    )
    print(("PASS " if passed else "FAIL ") + json.dumps(report, ensure_ascii=False))
    return 0 if passed else 5


if __name__ == "__main__":
    raise SystemExit(main())
