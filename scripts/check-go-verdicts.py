#!/usr/bin/env python3
"""Check executable Go profile fixtures with a Storeypole binary and Z3."""

from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
CORPUS = ROOT / "conformance"
sys.path.insert(0, str(ROOT / "src"))

from verifiedmark import validate_report  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("storeypole", nargs="?", default="storeypole")
    args = parser.parse_args()
    storeypole = shutil.which(args.storeypole)
    if storeypole is None:
        parser.error(f"Storeypole executable not found: {args.storeypole}")
    storeypole = str(pathlib.Path(storeypole).resolve())

    fixtures = json.loads((CORPUS / "go-verdicts.json").read_text(encoding="utf-8"))["fixtures"]
    failures = 0
    for name, expected in fixtures.items():
        spec = CORPUS / name
        with tempfile.TemporaryDirectory(prefix="verifiedmark-go-") as directory:
            package = pathlib.Path(directory)
            (package / "go.mod").write_text("module example.com/fixture\n\ngo 1.26.0\n", encoding="utf-8")
            shutil.copyfile(spec, package / spec.name)
            if expected["stage"] != "parse":
                source = spec.with_suffix("").with_suffix("")
                shutil.copyfile(source, package / source.name)
            result = subprocess.run(
                [storeypole, "verify", "--json", spec.name], cwd=package, capture_output=True, text=True
            )
        try:
            report = json.loads(result.stdout)
        except json.JSONDecodeError:
            print(f"FAIL {name}: no verification report ({result.stderr.strip()})")
            failures += 1
            continue
        actual = {key: report.get(key) for key in ("passed", "stage")}
        wanted = {key: expected[key] for key in actual}
        expected_exit = 0 if expected["passed"] else 1
        if actual != wanted or result.returncode != expected_exit:
            print(f"FAIL {name}: expected {wanted}, got {actual} (exit {result.returncode})")
            print(report.get("message", ""))
            failures += 1
            continue
        errors = validate_report(report)
        if errors:
            print(f"FAIL {name}: {'; '.join(errors)}")
            failures += 1
            continue
        witness = expected.get("witness")
        if witness and not any(
            diagnostic["stage"] == expected["stage"]
            and all(diagnostic.get("witness", {}).get(key) == value for key, value in witness.items())
            for diagnostic in report["diagnostics"]
        ):
            print(f"FAIL {name}: expected witness {witness}")
            failures += 1
            continue
        print(f"ok {name}: {actual['stage']}")
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
