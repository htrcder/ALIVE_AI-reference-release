from pathlib import Path
import subprocess
import sys


def test_compare_v3_baseline_outputs_delta(tmp_path: Path) -> None:
    base = tmp_path / "base.tsv"
    new = tmp_path / "new.tsv"

    base.write_text(
        "idx\tstatus\tcause\treason_detail\tquestion\n"
        "1\tOK\tOK\tx\tq1\n"
        "2\tUNKNOWN\tNO_COORDS\tx\tq2\n",
        encoding="utf-8",
    )
    new.write_text(
        "idx\tstatus\tcause\treason_detail\tquestion\n"
        "1\tOK\tOK\tx\tq1\n"
        "2\tOK\tOK\tx\tq2\n",
        encoding="utf-8",
    )

    out = subprocess.check_output(
        [sys.executable, "-m", "tools.compare_v3_baseline", "--base", str(base), "--new", str(new)],
        text=True,
    )

    assert "cause\tbase\tnew\tdelta" in out
    assert "NO_COORDS\t1\t0\t-1" in out
    assert "OK base=1 new=2 delta=1" in out
