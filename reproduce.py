"""Rebuild Kaggle S6E12 submission 60322859 from goodpjw2008's Part 4 scores."""

import argparse
import csv
import hashlib
import io
import math
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "v2_gp_new.csv"
SOURCE = ROOT / ".tmp" / "source" / "submission_stack_p4.csv"
REBUILT = ROOT / ".tmp" / ARCHIVE.name
NOTEBOOK = "goodpjw2008/s6e12-part-4-265-oof-gentf-bag-lb-0-84600/47"
INPUT_SHA256 = "8e116baa232b985f9f219f8b2d82e5ce663006fb7854a0f80eafd783b4c6cc7f"
OUTPUT_SHA256 = "61c0d8858ac83ea2e09ff47b9aa9582ce5210a7325921d3da045d4578377946a"
FIRST_ID = 699_689
N_ROWS = 299_867


def checked_bytes(path, expected):
    data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f"{path} has SHA-256 {actual}, expected {expected}")
    return data


def ranked_csv(data, first_id, n_rows):
    """Keep the competition order and replace unique scores with 1-based rank / N."""
    rows = csv.reader(io.StringIO(data.decode("utf-8"), newline=""), strict=True)
    if next(rows, None) != ["id", "attrition"]:
        raise ValueError("Expected the CSV header id,attrition")
    scores = []
    for expected_id, (employee_id, value) in enumerate(rows, start=first_id):
        if employee_id != str(expected_id):
            raise ValueError(f"Expected ID {expected_id}, found {employee_id}")
        score = float(value)
        if not math.isfinite(score) or not 0 <= score <= 1:
            raise ValueError(f"Invalid probability for ID {employee_id}")
        scores.append(score)
    if len(scores) != n_rows:
        raise ValueError(f"Expected {n_rows} rows, found {len(scores)}")
    if len(set(scores)) != n_rows:
        raise ValueError("Unexpected ties in the source scores")

    order = sorted(range(n_rows), key=scores.__getitem__)
    ranks = [0] * n_rows
    for rank, index in enumerate(order, start=1):
        ranks[index] = rank
    result = io.StringIO(newline="")
    result.write("id,attrition\n")
    for employee_id, rank in enumerate(ranks, start=first_id):
        result.write(f"{employee_id},{rank / n_rows:.10f}\n")
    return result.getvalue().encode("ascii")


def download():
    SOURCE.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "kaggle", "kernels", "output", NOTEBOOK,
            "--file-pattern", "^submission_stack_p4[.]csv$",
            "-p", str(SOURCE.parent), "--force", "--quiet",
        ],
        check=True,
    )
    return SOURCE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify", action="store_true", help="Check the submitted CSV offline")
    mode.add_argument("--download", action="store_true", help="Fetch Part 4 v47 with the Kaggle CLI and rebuild")
    mode.add_argument("--source", type=Path, help="Rebuild from a local submission_stack_p4.csv")
    args = parser.parse_args()

    archived = checked_bytes(ARCHIVE, OUTPUT_SHA256)
    if args.verify:
        print(f"Verified {ARCHIVE.name} ({len(archived):,} bytes)\nSHA-256 {OUTPUT_SHA256}")
        return

    path = download() if args.download else args.source
    source = checked_bytes(path, INPUT_SHA256)
    rebuilt = ranked_csv(source, FIRST_ID, N_ROWS)
    if rebuilt != archived:
        raise ValueError("Rebuilt bytes differ from the submitted CSV")
    REBUILT.parent.mkdir(parents=True, exist_ok=True)
    REBUILT.write_bytes(rebuilt)
    print(f"Exact match for all {N_ROWS:,} rows. Wrote {REBUILT.relative_to(ROOT)}")
    print(f"SHA-256 {OUTPUT_SHA256}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error, subprocess.CalledProcessError) as exc:
        sys.exit(f"Reproduction failed: {exc}")
