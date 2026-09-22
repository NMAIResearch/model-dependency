#!/usr/bin/env python3
# AI assistance: OpenAI GPT-6 assisted the correction integration.
"""Apply the reviewed COF correction to an exact original, creating a new file.

The original data and reviewed patch are digest-bound. Only the seven named
rows change; their original bytes remain in hard_results.original.jsonl.
The stored rendered field remains historical, superseded gate metadata.
No model execution, network access or overwrite is supported.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATCH_SHA256 = "3e61ecf74a9fd26bac4760bf7c0d79af2bb54e367ce1888f6961f1b6de9e0213"
ORIGINAL_SHA256 = "d62535d55956034b356355b3ed1cf9587922c863b601bac0548d1ddb7c41ae85"


def corrected_bytes(original, patch_bytes):
    """Validate both frozen inputs before constructing the corrected bytes."""
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("original data identity mismatch")
    if hashlib.sha256(patch_bytes).hexdigest() != PATCH_SHA256:
        raise ValueError("reviewed correction identity mismatch")
    patch = json.loads(patch_bytes)
    if patch["source_data_sha256"] != ORIGINAL_SHA256:
        raise ValueError("patch source identity mismatch")
    lines = original.splitlines(keepends=True)
    seen = set()
    for change in patch["changes"]:
        index = change["line"] - 1
        if index in seen:
            raise ValueError("duplicate correction row")
        seen.add(index)
        row = json.loads(lines[index])
        canonical = json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
        if hashlib.sha256(canonical).hexdigest() != change["original_row_sha256"]:
            raise ValueError("original row identity mismatch")
        for key, value in change["key"].items():
            actual = (row.get("condition") or "a") if key == "condition" else row[key]
            if actual != value:
                raise ValueError("correction key mismatch")
        for key, value in change["original"].items():
            if row[key] != value or type(row[key]) is not type(value):
                raise ValueError("original label metadata mismatch")
        row.update(change["proposed_changes"])
        row["label_correction"] = {
            "id": "COF-2022-CAP-sign-v1",
            "original_line": change["line"],
            "original_row_sha256": change["original_row_sha256"],
            "original_label_metadata": change["original"],
            "rendered_field_status": "historical_gate_metadata_superseded",
            "historical_prompt_recovered": False,
        }
        lines[index] = (json.dumps(row, ensure_ascii=False) + "\n").encode()
    if len(seen) != 7:
        raise ValueError("expected exactly seven corrected rows")
    return b"".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        output = corrected_bytes(args.original.read_bytes(), (HERE / "COF_LABEL_PATCH.json").read_bytes())
        with args.output.open("xb") as stream:
            stream.write(output)
    except (OSError, ValueError, KeyError, IndexError, TypeError) as error:
        print(f"Correction refused: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    print("Created corrected data; original input preserved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
