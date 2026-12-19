"""Paired uncertainty estimates and a diagnostic for Fourier grid resolution."""

from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

import stellar

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
METHODS = ("FFT", "Least squares")


def wilson(k, n):
    """Two-sided 95% Wilson score interval, in percentage points."""
    if n < 1 or not 0 <= k <= n:
        raise ValueError("Expected 0 <= k <= n with n positive")
    z = NormalDist().inv_cdf(0.975)
    p = k / n
    center = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return 100 * max(0, center - half), 100 * min(1, center + half)


def fft_bins(t=stellar.T):
    freq = np.fft.rfftfreq(len(t), t[1] - t[0])
    lo, hi = stellar.BOUNDS
    return freq[(freq >= 1 / hi) & (freq <= 1 / lo)]


def grid_limits(truth):
    """Minimum attainable absolute relative error, even with perfect bin selection."""
    periods = 1 / fft_bins()
    return 100 * np.min(abs(periods / np.asarray(truth)[:, None] - 1), axis=1)


def read_benchmark(path=RESULTS / "period_estimates.csv"):
    df = pd.read_csv(path)
    sample = stellar.curves(stellar.TEST_SEED, 40)
    keys = [(key, name) for key in sample for name in METHODS]
    if sorted(zip(df.curve_id, df.method)) != sorted(keys):
        raise ValueError("Missing, duplicate or unexpected star and method combinations")
    for row in df.itertuples():
        truth, phase, sigma, _ = sample[row.curve_id]
        error = abs(row.estimate_days - truth)
        if not (stellar.BOUNDS[0] <= row.estimate_days <= stellar.BOUNDS[1]
                and row.sigma == sigma and np.allclose(
                    [row.true_days, row.phase_rad, row.error_days, row.error_pct],
                    [truth, phase, error, 100 * error / truth], atol=1e-10, rtol=1e-10)):
            raise ValueError(f"Inconsistent measurements for {row.curve_id}")
    df["star"] = df.curve_id.str.split("-").str[0]
    return df, sample


def median_ci(values, draws):
    """Percentile bootstrap interval for a sample median."""
    return np.percentile(np.median(values[draws], axis=1), [2.5, 97.5])


def analyze(df, reps=10000, seed=2029):
    # Each bootstrap draw uses the same star IDs at all noise levels and for both methods.
    wide = df.pivot(index="star", columns=["sigma", "method"], values="error_pct")
    if wide.isna().any().any():
        raise ValueError("Incomplete paired sample")
    n = len(wide)
    draws = np.random.default_rng(seed).integers(n, size=(reps, n))
    rows, paired = [], []
    for sigma in stellar.NOISE:
        errors = wide[sigma]
        for method in METHODS:
            e = errors[method].to_numpy()
            low, high = median_ci(e, draws)
            count = int((e <= 5).sum())
            rlo, rhi = wilson(count, n)
            rows.append(dict(sigma=sigma, method=method, n=n,
                             median_pct=np.median(e), median_low_pct=low, median_high_pct=high,
                             q25_pct=np.percentile(e, 25), q75_pct=np.percentile(e, 75),
                             p90_pct=np.percentile(e, 90), max_pct=e.max(),
                             within_1pct=int((e <= 1).sum()), within_5pct=count,
                             recovery_pct=100 * count / n, recovery_low_pct=rlo,
                             recovery_high_pct=rhi))
        delta = (errors["FFT"] - errors["Least squares"]).to_numpy()
        low, high = median_ci(delta, draws)
        paired.append(dict(sigma=sigma, n=n, median_fft_minus_ls_pp=np.median(delta),
                           low_pp=low, high_pp=high, ls_closer=int((delta > 0).sum()),
                           fft_closer=int((delta < 0).sum()), ties=int((delta == 0).sum())))
    grid = (df[df.method == "FFT"].pivot(index=["star", "true_days"], columns="sigma",
                                         values="error_pct").reset_index())
    grid["best_possible_pct"] = grid_limits(grid.true_days)
    grid["unavoidable_miss"] = grid.best_possible_pct > 5
    grid["miss_count"] = (grid[list(stellar.NOISE)] > 5).sum(axis=1)
    if (grid[list(stellar.NOISE)].min(axis=1) + 1e-9 < grid.best_possible_pct).any():
        raise ValueError("FFT estimate beats the best allowed bin")
    return pd.DataFrame(rows), pd.DataFrame(paired), grid


def export():
    df, sample = read_benchmark()
    stats, paired, grid = analyze(df)
    for name, table in zip(("uncertainty", "paired_errors", "fft_grid_limits"),
                           (stats, paired, grid)):
        table.to_csv(RESULTS / f"{name}.csv", index=False)
    return df, sample, stats, paired, grid


if __name__ == "__main__":
    _, _, stats, paired, grid = export()
    print(stats.round(4).to_string(index=False))
    print(paired.round(4).to_string(index=False))
    print(grid[grid.miss_count > 0].to_string(index=False))
