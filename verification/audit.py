"""Recheck all saved witnesses, parser controls, and data/dead_end_ledger.csv.

Run from the repository root:
    python3 verification/audit.py          # verify and write data/dead_end_ledger.csv
    python3 verification/audit.py --check  # verify and assert CSV matches byte-for-byte
"""
import csv
import hashlib
import io
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent.parent
VERIFY_PY = ROOT / "verification" / "verify.py"
WITNESS_DIR = ROOT / "witnesses"
SAT_LOG_DIR = ROOT / "data" / "sat_logs"
LEDGER_PATH = ROOT / "data" / "dead_end_ledger.csv"

HEADER = (
    "m n k method restriction conflict_limit diameter rc_published_ub "
    "src_published_ub comparator rc_and_src_exact verifier_or_outcome "
    "witness sha256"
).split()


def run_audit(check_only=False):
    rows = []
    seen = set()

    def record(m, n, k, method, restriction="", limit="", outcome="PASS", filename=""):
        d = m // 2 + n // 2
        assert k == d, f"Expected k == D={d}, got {k}"
        odd = int((m % 2 == 1) and (n % 2 == 1))
        if outcome == "PASS" or filename:
            rel_path = Path("witnesses", filename)
            abs_path = ROOT / rel_path
            seen.add(abs_path)
            test = subprocess.run(
                [sys.executable, str(VERIFY_PY), str(m), str(n), str(k), str(abs_path)],
                capture_output=True,
                text=True,
            )
            msg = (test.stdout + test.stderr).strip()
            if outcome == "REJECT":
                if test.returncode != 1 or msg != "REJECT no rainbow geodesic 0->12 at distance 2":
                    raise RuntimeError(f"Unexpected negative result: {msg}")
            elif test.returncode != 0 or f"colors={d}/{d} D={d} ordered={m * n * (m * n - 1)} " not in msg:
                raise RuntimeError(f"Unexpected positive result for {rel_path}: {msg}")
            print(rel_path.as_posix(), msg, flush=True)
            digest = hashlib.sha256(abs_path.read_bytes()).hexdigest()
            value = d if outcome == "PASS" else ""
            witness_col = rel_path.as_posix()
        else:
            msg = outcome
            witness_col = digest = value = ""
        # Published upper bound is D + 1 for BOTH rc and src on odd-by-odd tori >= 5:
        # Wei, Xu and Wang (2018, Thm 1.2) for src (and hence rc);
        # Rocha and Almeida (2017) for rc.
        comparator = (
            "Wei-Xu-Wang 2018 Thm 1.2; Rocha-Almeida 2017"
            if odd
            else "Liang 2012; Li-Li-Liu 2011 Cor 2"
        )
        rows.append([
            m, n, k, method, restriction, limit, d,
            d + odd, d + odd,
            comparator, value, msg, witness_col, digest,
        ])

    for m, name in [(4, "control"), (4, "redundant"), (6, "six"), (6, "corrupt")]:
        record(
            m, m, m, "calibration",
            outcome="REJECT" if name == "corrupt" else "PASS",
            filename=name + ".edges",
        )

    for name in ["run", "mixed", "extra", "restricted", "inversion"]:
        for line in (SAT_LOG_DIR / f"{name}.log").read_text(encoding="ascii").splitlines():
            if line.startswith("PASS"):
                continue
            match = re.fullmatch(
                r"(\d+)x(\d+) k=(\d+) shift=(\d+),(\d+) limit=(\d+) status=(\d+)",
                line,
            )
            if not match:
                raise ValueError(f"Unrecognized log line: {line}")
            m, n, k, a, b, limit, res = map(int, match.groups())
            label = {"restricted": "_pal", "inversion": "_inv"}.get(name, "")
            fixed = label[1:] or (f"shift({a},{b})" if a or b else "none")
            outcome = {
                10: "PASS",
                0: "UNKNOWN conflict cap",
                20: "solver UNSAT restricted only, uncertified",
            }[res]
            filename = f"{m}x{n}_{k}_{a}_{b}{label}.edges" if res == 10 else ""
            record(m, n, k, "SAT " + name, fixed, limit, outcome, filename)

    record(
        13, 13, 12, "SAT", "shift(1,1)", 20000,
        "driver stopped for memory control, result not collected",
    )

    for n in range(5, 22, 2):
        record(n, n, n - 1, "diagonal formula", "shift(1,1)", filename=f"square{n}.edges")

    assert set(WITNESS_DIR.glob("*.edges")) == seen, "Witness set mismatch"

    with TemporaryDirectory() as tmp:
        data = (WITNESS_DIR / "six.edges").read_text(encoding="ascii").splitlines()
        controls = [
            ("missing", data[:-1]),
            ("duplicate", data + [data[0]]),
            ("nonedge", ["0 12 1"] + data[1:]),
            ("palette", ["0 6 6"] + data[1:]),
            ("order", ["6 0 1"] + data[1:]),
        ]
        for tag, lines in controls:
            target = Path(tmp, "invalid")
            target.write_text("\n".join(lines) + "\n", encoding="ascii")
            proc = subprocess.run(
                [sys.executable, str(VERIFY_PY), "6", "6", "6", str(target)],
                capture_output=True,
                text=True,
            )
            if proc.returncode != 1 or not proc.stderr.startswith("REJECT"):
                raise RuntimeError(f"Parser control failed: {tag}")
            print("parser", tag, proc.stderr.strip())

    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(rows)
    rendered = buf.getvalue()

    if check_only:
        existing = LEDGER_PATH.read_text(encoding="ascii")
        if existing != rendered:
            raise RuntimeError("data/dead_end_ledger.csv does not match regenerated output")
        print(f"CHECK OK: {LEDGER_PATH.relative_to(ROOT)} matches regenerated output exactly")
    else:
        LEDGER_PATH.write_text(rendered, encoding="ascii")
        print(f"WROTE {LEDGER_PATH.relative_to(ROOT)}")

    odd_rows = [r for r in rows if (r[0] % 2 == 1 and r[1] % 2 == 1)]
    assert len(odd_rows) == 28, f"Expected 28 odd-by-odd rows, got {len(odd_rows)}"
    assert all(r[7] == r[6] + 1 and r[8] == r[6] + 1 for r in odd_rows)
    print(f"{len(rows)} attempt rows ({len(odd_rows)} odd-by-odd at D+1), {len(seen)} witness files")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled (do not pass -O)")
    run_audit(check_only="--check" in sys.argv[1:])
