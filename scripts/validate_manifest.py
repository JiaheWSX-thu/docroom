#!/usr/bin/env python3
# Copyright © 2026 Ethanjhli. All rights reserved.
"""Validate structural requirements of a Headroom compression manifest.

This helper performs no network access, compression, retrieval, cache writes,
or source-file reads. It validates only a manifest JSON file explicitly passed
on the command line.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REQUIRED_TOP_LEVEL = {"manifest_version", "policy_version", "headroom_version", "classification", "fidelity", "origin", "integrity", "headroom"}
REQUIRED_ORIGIN = {"tool", "request_summary", "source_locator", "source_fingerprint", "captured_at"}
REQUIRED_INTEGRITY = {"record_count", "truncated", "must_retrieve_before_factual_use"}
REQUIRED_HEADROOM = {"hash", "compressed_at", "expires_at", "retrieval_status"}


def missing_keys(value: dict, required: set[str]) -> list[str]:
    return sorted(required - set(value))


def validate(manifest: dict) -> list[str]:
    errors: list[str] = []
    errors.extend(f"missing top-level key: {key}" for key in missing_keys(manifest, REQUIRED_TOP_LEVEL))

    classification = manifest.get("classification")
    if classification not in {"A", "B"}:
        errors.append("classification must be A or B; protected C/D/E content cannot be compressed")

    for key, required in (("origin", REQUIRED_ORIGIN), ("integrity", REQUIRED_INTEGRITY), ("headroom", REQUIRED_HEADROOM)):
        value = manifest.get(key)
        if not isinstance(value, dict):
            errors.append(f"{key} must be an object")
            continue
        errors.extend(f"missing {key} key: {item}" for item in missing_keys(value, required))

    integrity = manifest.get("integrity", {})
    if isinstance(integrity, dict) and integrity.get("must_retrieve_before_factual_use") is not True:
        errors.append("must_retrieve_before_factual_use must be true")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: validate_manifest.py <manifest.json>", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Cannot read manifest: {exc}", file=sys.stderr)
        return 2

    if not isinstance(manifest, dict):
        print("Manifest root must be a JSON object", file=sys.stderr)
        return 2

    errors = validate(manifest)
    if errors:
        print("Manifest validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print("Manifest validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
