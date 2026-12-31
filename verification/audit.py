"""Recheck all saved witnesses, parser controls, and data/dead_end_ledger.csv.

Run from the repository root:
    python3 verification/audit.py          # verify and write data/dead_end_ledger.csv
    python3 verification/audit.py --check  # verify and check CSV matches byte-for-byte
"""
import sys

sys.dont_write_bytecode = True

import csv
import hashlib
import io
import os
import re
import subprocess
from tempfile import TemporaryDirectory

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)

from integrity import (
    atomic_write_in_dir_fd,
    decode_strict_utf8_lf,
    get_repo_root,
    parse_strict_int,
    python_subprocess_cmd,
    read_repo_file_bytes,
    require,
    require_int,
    resolve_safe_path,
    split_lf_lines,
    subprocess_env,
    verify_release_integrity,
)

ROOT = get_repo_root(__file__)
VERIFY_PY = f"{ROOT}/verification/verify.py"
WITNESS_DIR = f"{ROOT}/witnesses"
LEDGER_REL = "data/dead_end_ledger.csv"

HEADER = (
    "m n k method restriction conflict_limit diameter rc_published_ub "
    "src_published_ub comparator rc_and_src_exact verifier_or_outcome "
    "witness sha256"
).split()

_LOG_LINE_RE = re.compile(
    r"(\d+)x(\d+) k=(\d+) shift=(\d+),(\d+) limit=(\d+) status=(\d+)",
    re.ASCII,
)


def run_audit(check_only=False, *, repo_root=ROOT):
    require(type(check_only) is bool, "check_only must be a bool")
    safe_root = resolve_safe_path(repo_root, must_exist=True, expect_dir=True)
    verify_py = f"{safe_root}/verification/verify.py"
    witness_dir = f"{safe_root}/witnesses"
    bytes_cache = {}
    rows = []
    seen = set()

    def record(m, n, k, method, restriction="", limit="", outcome="PASS", filename=""):
        require_int(m, "m", min_val=3)
        require_int(n, "n", min_val=3)
        require_int(k, "k", min_val=1)
        d = m // 2 + n // 2
        if k != d:
            raise ValueError(f"Expected k == D={d}, got {k}")
        odd = int((m % 2 == 1) and (n % 2 == 1))
        if outcome == "PASS" or filename:
            rel_posix = f"witnesses/{filename}"
            abs_path = f"{safe_root}/{rel_posix}"
            seen.add(rel_posix)
            raw_witness = read_repo_file_bytes(safe_root, rel_posix, bytes_cache=bytes_cache)
            test = subprocess.run(
                python_subprocess_cmd(verify_py, str(m), str(n), str(k), abs_path),
                capture_output=True,
                text=True,
                env=subprocess_env(),
            )
            msg = (test.stdout + test.stderr).strip()
            if outcome == "REJECT":
                if test.returncode != 1 or msg != "REJECT no rainbow geodesic 0->12 at distance 2":
                    raise ValueError(f"Unexpected negative result: {msg}")
            elif test.returncode != 0 or f"colors={d}/{d} D={d} ordered={m * n * (m * n - 1)} " not in msg:
                raise ValueError(f"Unexpected positive result for {rel_posix}: {msg}")
            print(rel_posix, msg, flush=True)
            digest = hashlib.sha256(raw_witness).hexdigest()
            value = d if outcome == "PASS" else ""
            witness_col = rel_posix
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
        rows.append(
            [
                m,
                n,
                k,
                method,
                restriction,
                limit,
                d,
                d + odd,
                d + odd,
                comparator,
                value,
                msg,
                witness_col,
                digest,
            ]
        )

    for m, name in [(4, "control"), (4, "redundant"), (6, "six"), (6, "corrupt")]:
        record(
            m,
            m,
            m,
            "calibration",
            outcome="REJECT" if name == "corrupt" else "PASS",
            filename=name + ".edges",
        )

    for name in ["run", "mixed", "extra", "restricted", "inversion"]:
        log_rel = f"data/sat_logs/{name}.log"
        log_raw = read_repo_file_bytes(safe_root, log_rel, bytes_cache=bytes_cache)
        log_text = decode_strict_utf8_lf(log_raw, require_trailing_lf=True, ascii_only=True, label=log_rel)
        for line in split_lf_lines(log_text, label=log_rel):
            if line.startswith("PASS"):
                continue
            match = _LOG_LINE_RE.fullmatch(line)
            if not match:
                raise ValueError(f"Unrecognized log line in {log_rel}")
            m, n, k, a, b, limit, res = (parse_strict_int(g, "log_int", min_val=0) for g in match.groups())
            label = {"restricted": "_pal", "inversion": "_inv"}.get(name, "")
            fixed = label[1:] or (f"shift({a},{b})" if a or b else "none")
            outcome_map = {
                10: "PASS",
                0: "UNKNOWN conflict cap",
                20: "solver UNSAT restricted only, uncertified",
            }
            if res not in outcome_map:
                raise ValueError(f"Unexpected solver status code in {log_rel}: {res}")
            outcome = outcome_map[res]
            filename = f"{m}x{n}_{k}_{a}_{b}{label}.edges" if res == 10 else ""
            record(m, n, k, "SAT " + name, fixed, limit, outcome, filename)

    record(
        13,
        13,
        12,
        "SAT",
        "shift(1,1)",
        20000,
        "driver stopped for memory control, result not collected",
    )

    for n in range(5, 22, 2):
        record(n, n, n - 1, "diagonal formula", "shift(1,1)", filename=f"square{n}.edges")

    disk_witnesses = {
        f"witnesses/{fname}" for fname in os.listdir(witness_dir) if fname.endswith(".edges")
    }
    require(disk_witnesses == seen, "Witness set mismatch")

    six_raw = read_repo_file_bytes(safe_root, "witnesses/six.edges", bytes_cache=bytes_cache)
    six_text = decode_strict_utf8_lf(six_raw, require_trailing_lf=True, ascii_only=True, label="witnesses/six.edges")
    data = split_lf_lines(six_text, label="witnesses/six.edges")

    with TemporaryDirectory() as tmp:
        safe_tmp = resolve_safe_path(tmp, must_exist=True, expect_dir=True)
        tmp_flags = (
            os.O_RDONLY
            | getattr(os, "O_DIRECTORY", 0)
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_CLOEXEC", 0)
        )
        controls = [
            ("missing", data[:-1]),
            ("duplicate", data + [data[0]]),
            ("nonedge", ["0 12 1"] + data[1:]),
            ("palette", ["0 6 6"] + data[1:]),
            ("order", ["6 0 1"] + data[1:]),
        ]
        tmp_fd = os.open(safe_tmp, tmp_flags)
        try:
            for tag, lines in controls:
                payload = ("\n".join(lines) + "\n").encode("ascii")
                atomic_write_in_dir_fd(tmp_fd, "invalid", payload)
                target = f"{safe_tmp}/invalid"
                proc = subprocess.run(
                    python_subprocess_cmd(verify_py, "6", "6", "6", target),
                    capture_output=True,
                    text=True,
                    env=subprocess_env(),
                )
                if proc.returncode != 1 or not proc.stderr.startswith("REJECT"):
                    raise ValueError(f"Parser control failed: {tag}")
                print("parser", tag, proc.stderr.strip())
        finally:
            os.close(tmp_fd)

    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(HEADER)
    writer.writerows(rows)
    rendered = buf.getvalue()
    rendered_bytes = rendered.encode("ascii")

    if check_only:
        existing_raw = read_repo_file_bytes(safe_root, LEDGER_REL, bytes_cache=bytes_cache)
        existing = decode_strict_utf8_lf(
            existing_raw, require_trailing_lf=True, ascii_only=True, label=LEDGER_REL
        )
        if existing != rendered:
            raise ValueError("data/dead_end_ledger.csv does not match regenerated output")
        print(f"CHECK OK: {LEDGER_REL} matches regenerated output exactly")
    else:
        data_dir = resolve_safe_path(f"{safe_root}/data", must_exist=True, expect_dir=True)
        dir_flags = (
            os.O_RDONLY
            | getattr(os, "O_DIRECTORY", 0)
            | getattr(os, "O_NOFOLLOW", 0)
            | getattr(os, "O_CLOEXEC", 0)
        )
        data_fd = os.open(data_dir, dir_flags)
        try:
            atomic_write_in_dir_fd(data_fd, "dead_end_ledger.csv", rendered_bytes)
        finally:
            os.close(data_fd)
        bytes_cache[LEDGER_REL] = rendered_bytes
        print(f"WROTE {LEDGER_REL}")

    odd_rows = [r for r in rows if (r[0] % 2 == 1 and r[1] % 2 == 1)]
    if len(odd_rows) != 28:
        raise ValueError(f"Expected 28 odd-by-odd rows, got {len(odd_rows)}")
    require(
        all(r[7] == r[6] + 1 and r[8] == r[6] + 1 for r in odd_rows),
        "Published upper bound column invariant failed",
    )
    print(f"{len(rows)} attempt rows ({len(odd_rows)} odd-by-odd at D+1), {len(seen)} witness files")

    summary = verify_release_integrity(safe_root, bytes_cache=bytes_cache)
    print(f"RELEASE INTEGRITY OK: {summary['files_verified']} files verified")


def main(argv=None):
    args = sys.argv[1:] if argv is None else list(argv)
    if args not in ([], ["--check"]):
        raise ValueError("Usage: python3 verification/audit.py [--check]")
    run_audit(check_only=args == ["--check"])


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        sys.exit(f"ERROR: {exc}")
