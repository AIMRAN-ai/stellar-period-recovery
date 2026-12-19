"""Run with python -m unittest discover -s tests -v."""

import ast
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pandas as pd

import analysis as a
import stellar as s


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(17)
        self.clean = s.simulate_curve(s.T, 3, 0.5, 0, self.rng)

    def test_clean_flux(self):
        expected = 1 + 0.03 * np.sin(2 * np.pi * s.T / 3 + 0.5)
        np.testing.assert_allclose(self.clean, expected, atol=1e-14)

    def test_seed_and_pairing(self):
        first = s.curves(15, 2)
        repeat = s.curves(15, 2)
        self.assertEqual(len(first), 6)
        for key, (p, phase, sigma, flux) in first.items():
            np.testing.assert_array_equal(flux, repeat[key][3])
            self.assertEqual((p, phase), first[key[:3] + "-1"][:2])
            self.assertEqual(sigma, s.NOISE[int(key[-1]) - 1])
        self.assertFalse(np.array_equal(first["S01-1"][3], first["S01-2"][3]))
        self.assertNotEqual(first["S01-1"][0], s.curves(16, 1)["S01-1"][0])

    def test_fft_offset_and_frequency_units(self):
        self.assertAlmostEqual(s.estimate_fft(s.T, self.clean + 100), 3)
        self.assertAlmostEqual(s.estimate_fft(s.T * 2, self.clean), 6)

    def test_fft_rejects_gaps(self):
        with self.assertRaises(ValueError):
            s.estimate_fft(np.delete(s.T, 4), np.delete(self.clean, 4))

    def test_fft_excludes_out_of_band_peak(self):
        y = self.clean + 2 * np.sin(2 * np.pi * 3 * s.T)
        self.assertAlmostEqual(s.estimate_fft(s.T, y), 3)

    def test_grid_phase_invariance(self):
        for phase in (0, 0.51, np.pi / 2):
            y = s.simulate_curve(s.T, 2.73, phase, 0, self.rng)
            self.assertAlmostEqual(s.estimate_regression(s.T, y, [2.72, 2.73, 2.74]), 2.73)

    def test_design_coefficients(self):
        coeff = [1, 0.03 * np.cos(0.5), 0.03 * np.sin(0.5)]
        np.testing.assert_allclose(s.design(s.T, 3) @ coeff, self.clean)

    def test_bad_data(self):
        for t, y in [(s.T, self.clean[:-1]), (s.T, np.ones_like(s.T)),
                     (s.T, self.clean * np.nan), (s.T[::-1], self.clean),
                     (s.T[:3], self.clean[:3]), (np.zeros_like(s.T), self.clean)]:
            for method in s.METHODS.values():
                with self.subTest(method=method.__name__), self.assertRaises(ValueError):
                    method(t, y)

    def test_evaluation_scores_truth_separately(self):
        data = s.evaluate({"example": (4, 0.5, 0, self.clean)})
        self.assertEqual(set(data.method), set(s.METHODS))
        np.testing.assert_allclose(data.estimate_days, 3)
        np.testing.assert_allclose(data.error_days, 1)
        np.testing.assert_allclose(data.error_pct, 25)

    def test_standalone_notebook_matches_library(self):
        # Keep the notebook usable on its own, including on Colab.
        nb = json.loads((a.ROOT / "stellar_period_recovery.ipynb").read_text(encoding="utf-8"))
        notebook = {ast.dump(node) for cell in nb["cells"] if cell["cell_type"] == "code"
                    for node in ast.parse("".join(cell["source"])).body}
        for node in ast.parse(Path(s.__file__).read_text(encoding="utf-8")).body:
            if isinstance(node, (ast.Assign, ast.FunctionDef)):
                self.assertIn(ast.dump(node), notebook, f"Library differs at line {node.lineno}")


class StatisticsTests(unittest.TestCase):
    def test_wilson_edges(self):
        self.assertAlmostEqual(a.wilson(40, 40)[0], 91.2378, places=3)
        self.assertAlmostEqual(a.wilson(0, 40)[1], 8.7622, places=3)
        self.assertAlmostEqual(a.wilson(5, 10)[0], 100 - a.wilson(5, 10)[1])
        with self.assertRaises(ValueError):
            a.wilson(0, 0)

    def test_grid_limit(self):
        np.testing.assert_allclose(a.grid_limits([3, 6.75]), [0, 100 / 9], atol=1e-12)

    def test_bootstrap_constant(self):
        draws = np.array([[0, 0], [0, 1], [1, 1]])
        np.testing.assert_allclose(a.median_ci(np.array([7, 7]), draws), [7, 7])

    def test_paired_resampling_and_inclusive_threshold(self):
        df = pd.DataFrame([dict(star=i, sigma=sigma, method=name, error_pct=i + offset)
                           for i in range(1, 7) for sigma in s.NOISE
                           for name, offset in zip(a.METHODS, (0, -1))])
        df["true_days"] = 3
        stats, paired, _ = a.analyze(df.sample(frac=1, random_state=1), reps=100)
        self.assertEqual(stats.iloc[0].within_5pct, 5)
        np.testing.assert_allclose(paired[["median_fft_minus_ls_pp", "low_pp", "high_pp"]], 1)
        with self.assertRaises(ValueError):
            a.analyze(df.iloc[1:])

    def test_corrupt_exports(self):
        df, _ = a.read_benchmark()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            for bad in [df.iloc[1:], pd.concat([df, df.iloc[:1]]), df.assign(error_pct=0)]:
                bad.to_csv(path, index=False)
                with self.assertRaises(ValueError):
                    a.read_benchmark(path)

    def test_original_summary_and_reproducibility(self):
        df, _ = a.read_benchmark()
        first = a.analyze(df, reps=250)
        second = a.analyze(df.iloc[::-1], reps=250)
        for left, right in zip(first, second):
            pd.testing.assert_frame_equal(left, right)
        ref = pd.read_csv(a.RESULTS / "period_recovery_summary.csv")
        merged = first[0].merge(ref, on=["method", "sigma", "n"], validate="one_to_one")
        self.assertEqual(len(merged), 6)
        np.testing.assert_allclose(merged.median_pct, merged.median_error_pct)
        np.testing.assert_allclose(merged.recovery_pct_x, merged.recovery_pct_y)
