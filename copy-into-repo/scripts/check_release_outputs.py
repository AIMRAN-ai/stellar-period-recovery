"""Read-only smoke checks for artifacts after verify.py and report.py."""

import csv
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOISE_LEVELS = (0.003, 0.015, 0.030)
METHODS = {"fft", "least squares"}


def rows(relative_path):
    with (ROOT / relative_path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def noise(value):
    result = float(value)
    for level in NOISE_LEVELS:
        if math.isclose(result, level, abs_tol=1e-12):
            return level
    raise ValueError(f"Unexpected noise level: {value}")


def main():
    estimates = rows("results/period_estimates.csv")
    if len(estimates) != 240 or len({row["curve_id"] for row in estimates}) != 120:
        raise ValueError("Expected 240 estimates for 120 distinct curves")
    by_group = Counter(
        (row["method"].strip().lower(), noise(row["sigma"])) for row in estimates
    )
    expected = {(method, level): 40 for method in METHODS for level in NOISE_LEVELS}
    if dict(by_group) != expected:
        raise ValueError(f"Expected 40 estimates in every method/noise group: {by_group}")
    paired = {(row["curve_id"], row["method"].strip().lower()) for row in estimates}
    if len(paired) != len(estimates):
        raise ValueError("Duplicate method estimates for a curve")

    summary = rows("results/period_recovery_summary.csv")
    summary_keys = {
        (row["method"].strip().lower(), noise(row["sigma"])) for row in summary
    }
    if (
        len(summary) != 6
        or summary_keys != set(expected)
        or any(int(row["n"]) != 40 for row in summary)
    ):
        raise ValueError("Expected six summary groups with n=40")

    for label in (
        "successful_fit",
        "error_by_noise",
        "worst_case",
        "fft_spectra",
        "period_accuracy",
        "error_distribution",
    ):
        path = ROOT / "figures" / f"{label}.png"
        with path.open("rb") as stream:
            if stream.read(8) != b"\x89PNG\r\n\x1a\n":
                raise ValueError(f"Invalid PNG: {path.name}")

    report = ROOT / "output/pdf/stellar_period_recovery.pdf"
    with report.open("rb") as stream:
        if stream.read(5) != b"%PDF-":
            raise ValueError("Report is not a PDF")
    print("Validated 240 estimates, 6 summary groups, 6 figures, and the PDF header.")


if __name__ == "__main__":
    main()
