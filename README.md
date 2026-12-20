# Stellar period recovery in 30 days

How long does it take a star’s brightness to repeat? That time is its **period**. This experiment simulates stars with known periods, adds measurement noise, and tests how closely two methods can recover the original timing.

**Least squares recovered 40 of 40 periods at each noise level. The fast Fourier transform (FFT) recovered 32 of 40.** A recovery means the estimate was within 5% of the true period. The FFT missed the same eight stars every time because its available period choices were too far from their true values.

![Recovery by star from S01 through S40. At all three noise levels, least squares recovered every star and the FFT missed S09, S10, S14, S15, S19, S23, S33 and S40.](figures/recovery_by_star.png)

[Research report (PDF)](output/pdf/stellar_period_recovery.pdf) · [Research notebook](stellar_period_recovery.ipynb) · [Testing notebook](testing_results.ipynb) · [Offline results (HTML)](testing_results.html)

[Illustrated README for offline viewing](README.html) · [Test outcomes](results/unit_tests.csv) · [All 240 estimates](results/period_estimates.csv)

## Figures and downloadable results

All nine research figures are displayed inline throughout this README and are also available in the [figures directory](figures/). The saved numerical results and validation evidence are accessible below:

| Output | Open on GitHub |
| :--- | :--- |
| All 240 period estimates | [Individual estimates](results/period_estimates.csv) |
| Recovery and median error by noise level | [Summary table](results/period_recovery_summary.csv) |
| Error distributions and uncertainty intervals | [Uncertainty statistics](results/uncertainty.csv) |
| FFT grid limitations | [Grid limits](results/fft_grid_limits.csv) |
| Paired estimator comparisons | [Paired errors](results/paired_errors.csv) |
| Automated test outcomes | [Unit tests](results/unit_tests.csv) |
| Independent numerical validation | [Estimate checks](results/estimate_checks.csv) |
| Complete illustrated research output | [Report PDF](output/pdf/stellar_period_recovery.pdf) |
| Executed notebook outputs | [Testing notebook](testing_results.ipynb) · [Offline HTML](testing_results.html) |

To verify local image paths, PNG headers, and required result exports after cloning, run:

```bash
python scripts/check_readme_assets.py
```

This check verifies file existence and PNG headers; it does not guarantee visual appearance in every browser or rerun the scientific calculations. For computational reproducibility use `python verify.py` and `python -m unittest discover -s tests -v`.

## Reading a light curve

Follow the smooth curve from the first peak to the next. The time between them is three days. A single noisy reading can sit above either peak, so both methods use the whole sequence to estimate the period.

![A simulated light curve with a three-day gap marked between successive peaks and noisy measurements scattered around the signal.](figures/period_explained.png)

## Results by noise level

Both methods received the same brightness measurements for each star. The experiment used **40 stars × 3 noise levels = 120 light curves**. A light curve is a record of brightness over time. Two estimates per curve gave [240 individual results](results/period_estimates.csv).

The table shows the median absolute error in days and as a percentage of the true period. Lower errors mean closer estimates. The last two columns count stars out of 40.

| Noise σ | Method | Median error (days) | Median error (%) | Within 1% | Within 5% |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 0.003 | FFT | 0.06698 | 2.394% | 4 | 32 |
| 0.003 | Least squares | 0.00185 | **0.068%** | 40 | **40** |
| 0.015 | FFT | 0.06698 | 2.394% | 4 | 32 |
| 0.015 | Least squares | 0.00753 | **0.204%** | 40 | **40** |
| 0.030 | FFT | 0.06698 | 2.453% | 4 | 32 |
| 0.030 | Least squares | 0.01164 | **0.365%** | 35 | **40** |

*σ measures the typical size of the added noise. The three levels correspond to 10%, 50% and 100% of the brightness signal’s amplitude.* [Notebook summary](results/period_recovery_summary.csv) · [Error statistics](results/uncertainty.csv)

![Median percentage error increases from 0.068% to 0.365% for least squares and from 2.394% to 2.453% for the FFT.](figures/error_by_noise.png)

**What the recovery rate hides.** As noise increased, the median least-squares error rose from about 2.7 to 16.8 minutes. All 40 estimates still met the 5% target. Tightening the target to 1% exposed the change, with five stars falling outside that limit at the highest noise level.

## Why the FFT missed eight stars

This FFT implementation looks for whole numbers of cycles in the 30-day window. Four cycles correspond to a period of 7.5 days and five cycles to 6 days. It cannot return a period between them. Least squares tests periods every 0.005 day, so it has many more choices in that gap.

![For S10 the allowed FFT periods of 6 and 7.5 days both lie outside the 5% band. The least-squares estimate of 6.795 days falls inside it.](figures/period_grid.png)

For S10, estimates from **6.448 to 7.126 days** meet the target, rounding the endpoints to three decimals. The orange points show the two nearest FFT choices. The teal marks show the much finer least-squares grid.

### The same gap in frequency space

![At low noise, the FFT selects a frequency near the true value for S01 and a visibly displaced frequency for S10.](figures/fft_spectra.png)

The dashed line marks the true frequency in cycles per day. The orange dot marks the strongest allowed bin. Each dot represents a frequency the FFT can select, called a **bin**. For S01, the selected bin almost coincides with the line. For S10, even the closest available period misses the 5% target.

### S01 · The closest fit

![On S01-1 the teal least-squares fit follows the dashed true brightness curve throughout the observation window.](figures/successful_fit.png)

The gray points are simulated observations. The teal curve repeats every **3.33000 days**, almost exactly matching the true **3.32992 days**. The difference is about seven seconds per cycle (0.0025% error). The FFT also recovered this star, estimating 3.33333 days.

### S10 · The largest error

![On S10-1 the orange curve fitted at the FFT period drifts away from the dashed true curve near both ends of the window.](figures/worst_case.png)

At the same low noise level, S10 repeated every **6.78694 days**. The FFT selected **7.50000 days** (10.5064% error). Least squares found **6.79500 days** (0.1188% error). The orange peaks drift away from the observed peaks because the estimated cycle is too long.

The [grid calculation for all 40 stars](results/fft_grid_limits.csv) shows that eight stars had no FFT bin within 5% of the true period. Those eight stars account for **all 24 FFT misses** across the three noise levels. For this sample, 80% was the highest recovery rate possible on that grid.

## How often was each method closer?

![At the highest noise level, 32 FFT estimates and all 40 least-squares estimates fall inside the shaded 5% band.](figures/period_accuracy.png)

Each point represents one star. The diagonal marks a perfect estimate. The horizontal groups on the left appear because the FFT assigns the same period to several stars. At the highest noise level, the FFT came closer for S01 and S02, while least squares came closer for the other 38 stars.

For each curve, subtract the least-squares percentage error from the FFT percentage error. A positive difference favors least squares. Least squares came closer on **118 of 120 curves**. The table reports the median of the **paired differences** in percentage points, with 95% bootstrap confidence intervals.

| Noise σ | FFT closer | Least squares closer | Ties | Median difference | 95% interval |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.003 | 0 | 40 | 0 | 2.334 | 1.754–3.328 |
| 0.015 | 0 | 40 | 0 | 2.210 | 1.564–2.912 |
| 0.030 | 2 | 38 | 0 | 2.005 | 1.333–2.435 |

[Paired results](results/paired_errors.csv) · [Individual estimates and errors](results/period_estimates.csv)

### What changes with a stricter target?

![Cumulative recovery curves at all three noise levels. At the highest noise, 35 least-squares estimates and four FFT estimates meet a 1% limit.](figures/error_distribution.png)

Choose an error limit on the horizontal axis, then read the percentage of stars meeting it on the vertical axis. The dotted line marks the primary 5% target. At the highest noise level, **87.5%** of least-squares estimates and **10%** of FFT estimates met the stricter 1% target.

### Full error distribution and 95% confidence intervals

All values below are percentages of the true period. The middle 50% spans the 25th to 75th percentiles. The 90th percentile gives the error limit met by about nine in ten stars.

| Noise σ | Method | 95% interval for median | Middle 50% | 90th percentile | Maximum |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 0.003 | FFT | 1.798–3.372 | 1.413–3.840 | 7.033 | 10.506 |
| 0.003 | Least squares | 0.037–0.095 | 0.024–0.118 | 0.146 | 0.241 |
| 0.015 | FFT | 1.798–3.372 | 1.413–3.840 | 7.033 | 10.506 |
| 0.015 | Least squares | 0.138–0.363 | 0.112–0.380 | 0.558 | 0.770 |
| 0.030 | FFT | 1.798–3.372 | 1.413–3.840 | 7.319 | 10.506 |
| 0.030 | Least squares | 0.261–0.477 | 0.216–0.630 | 1.043 | 1.600 |

At each noise level, the **95% Wilson interval** for recovery within 5% was **65.24%–89.50%** for FFT (32/40) and **91.24%–100%** for least squares (40/40).

[The analysis](analysis.py) uses 10,000 bootstrap draws with seed 2029 for the median errors and paired differences. Each draw samples 40 stars with replacement, keeping all six estimates for each star together. The interval endpoints are the 2.5th and 97.5th percentiles of the resulting medians.

These intervals describe uncertainty in the group statistics under this simulation. They cannot tell us the uncertainty of a single star’s period. [Full statistics at original precision](results/uncertainty.csv)

## Experimental design

The [research notebook](stellar_period_recovery.ipynb) generates every input locally. It uses 10 development stars (seed 2027) to check the code, then scores 40 separate stars (seed 2028). Each star keeps the same true period and starting phase across three independent draws of Gaussian noise.

| Experiment setting | Value |
| :--- | :--- |
| Observation times | 300 measurements every 0.1 day (2.4 hours), from day 0 through day 29.9 |
| Brightness signal | A single sine wave centered on 1 with amplitude 0.03 |
| True period and phase | Uniformly sampled from 0.7 to 7.5 days and from 0 to 2π radians, respectively |
| Noise standard deviation | 0.003, 0.015 or 0.030 in normalized brightness units |
| Search range | 0.5 to 8 days for both methods |

Each [estimator](stellar.py) receives only the observation times and brightness values. The true period enters the calculation when scoring the estimates.

- **FFT** subtracts the mean brightness, measures the strength of each available frequency, and selects the strongest of 57 allowed bins. The period is the reciprocal of that frequency.
- **Least squares** fits a constant, sine and cosine at each of 1,501 trial periods. It selects the period with the smallest sum of squared differences between fitted and observed brightness.

The absolute percentage error is `100 × |estimated period − true period| / true period`. For example, a star with a true period of 4 days counts as recovered for any estimate from 3.8 through 4.2 days.

> **The search grids differ.** Least squares had a finer grid, so this experiment cannot separate the benefit of finer spacing from the effect of the fitting method. Testing both methods at identical frequencies would address that question. Real observations with gaps, changing signals, multiple periods or correlated noise remain untested.

## Verification

The [testing notebook](testing_results.ipynb) reproduced all 240 saved estimates within the numerical tolerance below. It used different calculations on the same simulated curves and search grids. This checks the implementation. The comparison with the known periods above measures accuracy.

| Check | Result | Evidence |
| :--- | :--- | :--- |
| Simulation, estimators and statistics | **16 passed**, 0 failed, 0 skipped | [Test outcomes](results/unit_tests.csv) · [Test code](tests/test_stellar.py) |
| FFT against direct Fourier sums | **120/120** within 10⁻¹⁰ day | [Numerical checks](results/estimate_checks.csv) |
| Least squares against QR projections | **120/120** within 10⁻¹⁰ day | [Numerical checks](results/estimate_checks.csv) |

## Viewing the figures

Open **README.md** in Markdown preview with the **figures** folder beside it. For GitHub, upload the contents of this project folder together, preserving folder names and capitalization. Each plot uses a relative path such as `figures/recovery_by_star.png`.

To share just one file, download [README.html](README.html) and open it in a browser. All nine illustrations are embedded. Links to the notebooks, PDF and data still need the accompanying project files.

## Reproduce the results in JupyterLab

To read the results without installing Python, open [the PDF](output/pdf/stellar_period_recovery.pdf) or download [the HTML results](testing_results.html) and open the file in a browser.

### Windows PowerShell

Run commands from the folder containing both notebooks. For a fresh installation, use Python 3.12 and the [pinned dependencies](requirements.txt). Skip this first block if the project environment is already installed.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Launch JupyterLab with both notebooks.

```powershell
.\.venv\Scripts\jupyter-lab.exe stellar_period_recovery.ipynb testing_results.ipynb
```

1. In `stellar_period_recovery.ipynb`, choose **Restart Kernel and Run All Cells**. Wait for the six summary rows and the two example fits, then save. This refreshes two CSV files and three figures.
2. In `testing_results.ipynb`, run all cells the same way and save. The notebook compares the recalculated statistics with the supplied CSVs, displays the original plots and writes the two test logs. Expect 16 passing tests and 240 matching estimates.

### Command-line checks, report generation and Google Colab

The following commands rerun the research calculations, check the exports, run the tests and regenerate the statistical tables, three diagnostic plots and a PDF. The last command exports the saved testing notebook to HTML.

```powershell
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe report.py
.\.venv\Scripts\python.exe readme_figures.py
.\.venv\Scripts\python.exe -m nbconvert --to html --no-input testing_results.ipynb
```

[verify.py](verify.py) runs the research cells without a browser. [report.py](report.py) uses [analysis.py](analysis.py) and [charts.py](charts.py) to rebuild the report. [readme_figures.py](readme_figures.py) draws the period and grid illustrations. If you change the experiment, review the fixed claims in the report and README, including the opening recovery chart, before sharing the results.

For **Google Colab**, upload the standalone [research notebook](stellar_period_recovery.ipynb), select a CPU runtime, and choose **Run all**. Download the `results` and `figures` folders before the session ends. The testing notebook and report scripts also require the supporting project files.
