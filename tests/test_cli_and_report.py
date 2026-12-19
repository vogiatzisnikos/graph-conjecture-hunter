"""End-to-end: `python -m verify` writes, and re-verifies, a confirmed counterexample."""

import json
from decimal import Decimal

from verify.__main__ import main

C17 = "PhCGGC@?G?_@?@??_?G?@_?C"
C13 = "LhCGGC@?G?_@_@"


def test_write_and_reverify_counterexample(tmp_path, capsys):
    src = tmp_path / "c17.g6"
    src.write_text(C17 + "\n")
    out = tmp_path / "cx"
    assert main([str(src), "--conjecture", "graffiti_197", "--write", "--outdir", str(out)]) == 0

    files = sorted((out / "graffiti_197").iterdir())
    assert [f.suffix for f in files] == [".g6", ".json", ".md"]
    g6, js, md = files
    assert g6.read_text().strip() == C17

    data = json.loads(js.read_text())
    assert data["counterexample_readings"] == ["mult_excl", "mult_incl"]
    assert all(p["ok"] for p in data["preconditions"])
    mult = next(r for r in data["readings"] if r["reading"] == "mult_excl")
    assert mult["status"] == "COUNTEREXAMPLE"
    assert Decimal(mult["margin"]["upper_bound"]) < 0
    assert {"python_flint", "flint", "python", "verify"} <= set(data["software"])
    assert "timestamp_utc" in data
    assert "COUNTEREXAMPLE" in md.read_text()

    assert main(["--all", "--outdir", str(out)]) == 0

    # a recorded claim the verifier cannot reproduce must fail the re-check
    data["counterexample_readings"] = ["mult_excl", "distinct_excl"]
    js.write_text(json.dumps(data))
    assert main(["--all", "--outdir", str(out)]) == 1


def test_non_counterexample_is_not_written(tmp_path):
    src = tmp_path / "c13.g6"
    src.write_text(C13 + "\n")
    out = tmp_path / "cx"
    assert main([str(src), "--conjecture", "graffiti_197", "--write", "--outdir", str(out)]) == 1
    assert not out.exists()


def test_bad_input_exit_code(tmp_path):
    src = tmp_path / "bad.g6"
    src.write_text("not graph6\n")
    assert main([str(src), "--conjecture", "graffiti_197"]) == 2
    assert main([str(tmp_path / "c13.g6"), "--conjecture", "no_such_conjecture"]) == 2
