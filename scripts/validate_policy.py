#!/usr/bin/env python3
# Copyright © 2026 Ethanjhli. All rights reserved.
"""Policy self-check for the Docroom skill.

This initializer-retained helper performs an offline static check of a
`defaults.yaml` file. It makes no network calls, does not invoke Headroom, and
never modifies files. Prefer `validate_manifest.py` to validate a manifest.
"""

from __future__ import annotations

import sys
from pathlib import Path

REQUIRED_LITERALS = (
    "mode: \"explicit_mcp_only\"",
    "transparent_proxy: false",
    "memory: false",
    "learn: false",
    "auto_context_injection: false",
    "require_native_core: true",
    "require_measured_non_passthrough_compression: true",
    "require_positive_token_savings: true",
    "require_successful_roundtrip_retrieval: true",
    "deny_classifications: [\"C\", \"D\", \"E\"]",
)


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).parents[1] / "config" / "defaults.yaml"
    try:
        content = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"Cannot read defaults file: {exc}", file=sys.stderr)
        return 2

    missing = [literal for literal in REQUIRED_LITERALS if literal not in content]
    if missing:
        print("Policy self-check failed:", file=sys.stderr)
        for literal in missing:
            print(f"- missing safety setting: {literal}", file=sys.stderr)
        return 1

    print("Policy self-check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
