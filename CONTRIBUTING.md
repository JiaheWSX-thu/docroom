# Contributing to Docroom

Docroom prioritizes correctness, reversibility and file fidelity over aggressive compression.

## Before proposing a change

1. Keep each change focused on one policy, runtime, validation or documentation concern.
2. Do not add real user documents, credentials, personal data or internal materials to the repository or test fixtures.
3. Do not widen compression eligibility for source facts, structure-sensitive originals or sensitive material without adding a concrete regression case.
4. Preserve the separation between official Headroom capabilities and Docroom's policy layer.

## Required verification

Run the relevant checks from the skill root before submitting a change:

```bash
python scripts/validate_runtime.py
python scripts/validate_policy.py config/defaults.yaml
python scripts/validate_manifest.py templates/compression-manifest.json
```

Document the environment, the command output and any behavior change. If a change affects an Office, HTML, image, citation or file-writing boundary, update `tests/TEST_PLAN.md` and the matching reference contract.

## Attribution and scope

Retain the existing copyright header in Docroom-authored scripts and the upstream Headroom attribution. Do not copy Headroom source code into this repository unless its license and attribution requirements are separately satisfied.
