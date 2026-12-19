"""Simulation and period estimators shared with the standalone teaching notebook."""

import numpy as np
import pandas as pd

T = np.arange(300) * 0.1
BOUNDS = (0.5, 8.0)
GRID = np.linspace(*BOUNDS, 1501)
NOISE = (0.003, 0.015, 0.030)
DEV_SEED, TEST_SEED = 2027, 2028


def simulate_curve(t, period, phase, sigma, rng):
    clean = 1 + 0.03 * np.sin(2 * np.pi * t / period + phase)
    return clean + rng.normal(0, sigma, size=t.shape)


def curves(seed, count):
    rng = np.random.default_rng(seed)
    samples = {}
    for star in range(count):
        period = rng.uniform(0.7, 7.5)
        phase = rng.uniform(0, 2 * np.pi)
        for level, sigma in enumerate(NOISE):
            flux = simulate_curve(T, period, phase, sigma, rng)
            samples[f"S{star+1:02d}-{level+1}"] = (period, phase, sigma, flux)
    return samples


def validate(t, flux):
    if t.ndim != 1 or t.shape != flux.shape or len(t) < 4:
        raise ValueError("Expected matching vectors with at least four samples")
    if not (np.isfinite(t).all() and np.isfinite(flux).all()):
        raise ValueError("Nonfinite observation")
    if np.any(np.diff(t) <= 0) or np.ptp(flux) == 0:
        raise ValueError("Expected increasing times and varying flux")


def estimate_fft(t, flux):
    validate(t, flux)
    dt = np.diff(t)
    if not np.allclose(dt, dt[0]):
        raise ValueError("FFT requires uniform sampling")
    freq = np.fft.rfftfreq(len(t), dt[0])
    allowed = (freq >= 1 / BOUNDS[1]) & (freq <= 1 / BOUNDS[0])
    if not allowed.any():
        raise ValueError("No frequency in range")
    power = np.abs(np.fft.rfft(flux - flux.mean()))
    return 1 / freq[allowed][np.argmax(power[allowed])]


def design(t, period):
    angle = 2 * np.pi * t / period
    return np.column_stack((np.ones_like(t), np.sin(angle), np.cos(angle)))


def estimate_regression(t, flux, trials=GRID):
    validate(t, flux)
    best_score = np.inf
    for p in trials:
        X = design(t, p)
        beta = np.linalg.lstsq(X, flux, rcond=None)[0]
        residual = flux - X @ beta
        score = residual @ residual
        if score < best_score:
            best_score, best_period = score, p
    return best_period


METHODS = {"FFT": estimate_fft, "Least squares": estimate_regression}


def evaluate(samples):
    rows = []
    for key, (truth, phase, sigma, flux) in samples.items():
        for method, estimate in METHODS.items():
            value = estimate(T, flux)
            assert BOUNDS[0] <= value <= BOUNDS[1]
            error = abs(value - truth)
            rows.append(dict(curve_id=key, method=method, sigma=sigma,
                             phase_rad=phase, true_days=truth, estimate_days=value,
                             error_days=error, error_pct=100 * error / truth))
    return pd.DataFrame(rows)
