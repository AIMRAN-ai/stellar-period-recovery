# Stellar period recovery

How close can we get to a star’s true period with just 30 days of brightness measurements?

[Read the three-page research report](output/pdf/stellar_period_recovery.pdf) for the experiment, statistical uncertainty and conclusions.

![Median period error by noise level](figures/error_by_noise.png)

The largest miss came from one of the quietest light curves. Star S10 repeats every 6.787 days. The two nearest FFT periods are 6 and 7.5 days, corresponding to five and four cycles in the observation window. On S10-1 the FFT chose 7.5 days, an error of 10.51%. Even a perfectly clean measurement could not put the true period on this grid.

## Review the tests

[Executed testing notebook](testing_results.ipynb) · [Research notebook](stellar_period_recovery.ipynb) · [Offline HTML results](testing_results.html)

All 16 function tests passed. Direct Fourier sums and QR projections independently reproduced 240 saved estimates within 0.0000000001 day. The checks share the simulation and search grids with the original experiment.

- [Individual test results](results/unit_tests.csv) list each test and its outcome.
- [Estimate checks](results/estimate_checks.csv) compare every saved period with its independently calculated value.
- Open `testing_results.html` in a browser for a read-only view. To refresh it, run all cells in `testing_results.ipynb` from the repository root, save the notebook and run `python -m nbconvert --to html --no-input testing_results.ipynb` in the activated environment.

## Results

Each row represents the same 40 simulated stars with a fresh draw of measurement noise. The error columns give the median absolute percentage error. A recovery means the estimate was within 5% of the truth.

| Noise σ | FFT error | Least-squares error | FFT recovered | Least squares recovered |
| ---: | ---: | ---: | ---: | ---: |
| 0.003 | 2.394% | 0.068% | 32/40 | 40/40 |
| 0.015 | 2.394% | 0.204% | 32/40 | 40/40 |
| 0.030 | 2.453% | 0.365% | 32/40 | 40/40 |

Noise increased the typical least-squares error more than fivefold, yet all estimates stayed inside the recovery threshold. Reporting the rate alone would hide that change.

Inspect the [closest fit](figures/successful_fit.png), [largest miss](figures/worst_case.png), [individual estimates](results/period_estimates.csv) and [grouped results](results/period_recovery_summary.csv).

## A closer look at the errors

The [FFT spectra](figures/fft_spectra.png) show two stars at the same noise level. One period falls almost exactly on a Fourier bin. The other sits between two bins. For eight of the 40 stars, every available bin missed the true period by more than 5%. Those same eight stars account for all the FFT misses across the three noise levels. The [grid calculation](results/fft_grid_limits.csv) compares each star’s smallest possible FFT error with its observed errors.

The [period estimates](figures/period_accuracy.png) show the high-noise case. Least squares gave the closer estimate for 38 stars and FFT for two. The median of the 40 paired differences in absolute percentage error (FFT minus least squares) was 2.01 percentage points, with a 95% bootstrap interval of 1.33 to 2.44. See the [paired comparisons](results/paired_errors.csv) for all three noise levels.

The [cumulative error distributions](figures/error_distribution.png) let you read off recovery at other limits. At 1%, least squares recovered 35 of 40 periods at the highest noise level. The original 5% threshold remains the primary measure.

[Uncertainty and distribution statistics](results/uncertainty.csv) include quartiles, the 90th percentile, maximum error and 95% intervals. Recovery intervals use the Wilson score method. Median intervals use 10,000 percentile bootstrap draws with seed 2029. Each draw samples 40 stars with replacement and keeps all six measurements per star together. These intervals describe the simulated population. They do not give an uncertainty for an individual star’s period.

## Run locally

After creating the environment as described below, launch JupyterLab from this folder in PowerShell with

```powershell
.\.venv\Scripts\jupyter-lab.exe testing_results.ipynb
```

Choose **Restart Kernel and Run All Cells** to run the tests. The separate research notebook writes two CSV files and three PNGs relative to its working directory. To rerun the calculations without a browser and check the exported files, use `.\.venv\Scripts\python.exe verify.py`.

For a fresh Windows checkout with Python 3.12 installed, create the environment first.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

In Google Colab, upload [the notebook](stellar_period_recovery.ipynb), select a CPU runtime and choose **Run all**. Download the results and figures folders before the session ends. The experiment generates all inputs locally. The standalone notebook produces the original benchmark. The additional statistics and PDF use the local scripts below.

## Reproduce the report and run the tests

Run these commands from the project root. The first command reruns all notebook calculations and refreshes the benchmark files. The second checks the simulation, fitting functions, exported data and statistical calculations. The third rebuilds the three additional CSVs, three figures and PDF from the per-curve results.

```powershell
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe report.py
```

The [test suite](tests/test_stellar.py) checks that the simulation and estimator code in [stellar.py](stellar.py) stays in sync with the self-contained notebook. The [analysis script](analysis.py) validates the data against the simulation seed before calculating intervals. The [report](report.py) interprets this fixed benchmark. Review its prose if you change the experiment.

## Experimental design

Each light curve has 300 observations separated by 0.1 day. Periods are drawn uniformly from 0.7 to 7.5 days and phases from zero to 2π. Flux oscillates around 1 with amplitude 0.03. The three Gaussian noise levels are 10%, 50% and 100% of that amplitude.

Ten development stars use seed 2027. The reported results use 40 separate stars from seed 2028, yielding 120 paired curves and 240 estimates. Each estimator receives only time and flux. Both search from 0.5 to 8 days.

- **FFT** subtracts the mean and selects the largest allowed Fourier magnitude.
- **Least squares** fits a constant, sine and cosine at 1,501 trial periods and selects the smallest sum of squared residuals.

The denser period grid gives least squares a resolution advantage. A follow-up could hold the frequency grid fixed to isolate the effect of the fitting method. These synthetic stars have a single stable period, regular sampling and independent errors. Gaps, evolving brightness patterns and multiple frequencies remain untested.
