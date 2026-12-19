"""Regenerate the report and figures from verified per-curve estimates."""

from textwrap import fill

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D

import analysis
from charts import INK, MUTED, TEAL, GRID, accuracy, distributions, spectra

OUTPUT = analysis.ROOT / "output" / "pdf"
FIGURES = analysis.ROOT / "figures"
STYLE = {"font.family": "DejaVu Sans", "font.size": 10, "axes.labelsize": 9,
         "axes.titlesize": 10, "axes.titleweight": "bold", "axes.labelcolor": INK,
         "text.color": INK, "axes.titlecolor": INK, "pdf.fonttype": 42}


def text(fig, top, value, size=10.3, x=48, color=INK, bold=False, serif=False):
    fig.text(x / 612, 1 - top / 792, value, va="top", fontsize=size, color=color,
             linespacing=1.4, weight="bold" if bold else "normal",
             family="DejaVu Serif" if serif else "DejaVu Sans")


def body(fig, top, paragraph):
    text(fig, top, fill(paragraph, width=92, break_on_hyphens=False))


def rule(fig, top):
    fig.add_artist(Line2D([48/612, 564/612], [1-top/792]*2, transform=fig.transFigure,
                          color=GRID, linewidth=0.8))


def page(number, label, title):
    fig = plt.figure(figsize=(8.5, 11))
    text(fig, 31, "STELLAR PERIOD RECOVERY     /     " + label, 8.5, color=TEAL, bold=True)
    text(fig, 31, f"0{number}   /   03", 8.5, x=524, color=MUTED)
    rule(fig, 50)
    text(fig, 65, title, 24, serif=True)
    rule(fig, 744)
    text(fig, 755, "Synthetic light curves    /    40 stars    /    Test seed 2028", 8.3, color=MUTED)
    text(fig, 755, "Period search   0.5–8 days", 8.3, x=450, color=MUTED)
    return fig


def heading(fig, top, title):
    text(fig, top, title, 12, color=TEAL, bold=True)


def table(fig, stats):
    xs = [48, 105, 200, 317, 406, 476]
    for x, title in zip(xs, ["Noise σ", "Method", "Median [95% CI]", "90th pct.", "Within 1%", "Within 5%"]):
        text(fig, 139, title, 8.7, x, MUTED, True)
    for i, r in enumerate(stats.itertuples()):
        top = 160 + i * 19
        if i % 2 == 0:
            rule(fig, top - 5)
        fields = [f"{r.sigma:.3f}", r.method,
                  f"{r.median_pct:.3f} [{r.median_low_pct:.3f}, {r.median_high_pct:.3f}]",
                  f"{r.p90_pct:.3f}", f"{r.within_1pct}/40", f"{r.within_5pct}/40"]
        for x, value in zip(xs, fields):
            text(fig, top, value, 8.7, x)
    rule(fig, 274)


def standalone(name, title, note, plot, data):
    fig = plt.figure(figsize=(8.5, 4.7))
    fig.text(0.06, 0.91, title, fontsize=15, weight="bold")
    fig.text(0.06, 0.835, note, fontsize=9.3, color=MUTED)
    plot(fig, 0.15, 0.57, data)
    fig.savefig(FIGURES / (name + ".png"), dpi=190, bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


def make_report():
    df, sample, stats, paired, grid = analysis.export()
    OUTPUT.mkdir(exist_ok=True, parents=True)
    FIGURES.mkdir(exist_ok=True)
    # Stop if the underlying experiment changes enough to invalidate the interpretation.
    blocked = grid[grid.unavoidable_miss]
    if not (len(blocked) == 8 and (blocked.miss_count == 3).all()
            and grid.miss_count.sum() == 24 and stats.within_5pct.tolist() == [32, 40] * 3
            and stats.within_1pct.tolist() == [4, 40, 4, 40, 4, 35]):
        raise ValueError("Review the report narrative against the new experiment")
    standalone("period_accuracy", "Period estimates at the highest noise level",
               "Each point represents one star at σ = 0.030. The shaded band spans ±5% of the true period.",
               accuracy, df)
    standalone("error_distribution", "How many stars meet each error limit?",
               "Cumulative distributions for 40 stars per panel. The dotted line marks the 5% recovery threshold.",
               distributions, df)
    standalone("fft_spectra", "Two stars on the same Fourier grid",
               "Low-frequency detail at σ = 0.003. Labels give the true period followed by the FFT estimate.",
               spectra, sample)
    path = OUTPUT / "stellar_period_recovery.pdf"
    with PdfPages(path, metadata={"Title": "Stellar period recovery from noisy light curves"}) as pdf:
        fig = page(1, "EXPERIMENT", "Measuring a star’s period in 30 days")
        heading(fig, 112, "Abstract")
        body(fig, 134, "At each of three noise levels, least squares recovered all 40 simulated stellar "
             "periods within 5%. The fast Fourier transform (FFT) recovered 32. For the other eight "
             "stars, even the closest available Fourier bin missed the 5% target.")
        accuracy(fig, 0.455, 0.283, df)
        text(fig, 477, "Figure 1   Estimated periods at σ = 0.030, where the noise standard deviation equals the signal",
             9, color=MUTED)
        text(fig, 490, "amplitude. The dashed line marks exact recovery. The shaded region spans ±5%.", 9, color=MUTED)
        heading(fig, 524, "Methodology")
        body(fig, 547, "Each star has 300 measurements spaced 0.1 day apart. A sinusoid of amplitude 0.03 "
             "oscillates around a normalized flux of 1. Periods and phases are uniform over 0.7 to 7.5 days "
             "and 0 to 2π, respectively. Ten development stars used seed 2027. For each of 40 new stars, "
             "we held period and phase fixed and drew independent Gaussian errors at three noise levels.")
        body(fig, 626, "Both methods received the same observations. The FFT selected the strongest positive "
             "frequency in range after subtracting the mean. Least squares fitted an offset, sine and "
             "cosine at each of 1,501 periods spaced 0.005 day apart. The smallest residual sum of "
             "squares determined the estimate. Neither method used the true period during fitting.")
        pdf.savefig(fig)
        plt.close(fig)

        fig = page(2, "RESULTS", "What the recovery rate leaves out")
        text(fig, 109, "Table 1   Absolute percentage error and counts within two error limits", 10.5, bold=True)
        table(fig, stats)
        text(fig, 284, "Error = 100 × |estimated period − true period| / true period. Noise σ is in normalized flux units.",
             8.9, color=MUTED)
        distributions(fig, 0.39, 0.175, df)
        text(fig, 531, "Figure 2   Each step represents the fraction of stars at or below a given error. The dotted line",
             9, color=MUTED)
        text(fig, 544, "marks the 5% threshold. At 1%, least squares fell from 40 to 35 recoveries as noise increased.",
             9, color=MUTED)
        heading(fig, 577, "Uncertainty across stars")
        f, l = stats.iloc[0], stats.iloc[1]
        body(fig, 599, f"The 95% Wilson intervals for recovery within 5% are {f.recovery_low_pct:.1f}–{f.recovery_high_pct:.1f}% "
             f"for FFT and {l.recovery_low_pct:.1f}–100% for least squares at each noise level. Even 40 successes leave "
             "uncertainty about performance on a new star. The 1% limit is an exploratory comparison.")
        body(fig, 664, "The median intervals use the 2.5th and 97.5th percentiles of 10,000 bootstrap samples "
             "(seed 2029). Each sample draws 40 stars with replacement, keeping both methods and all "
             "noise levels together. The intervals describe sampling uncertainty under this simulation.")
        pdf.savefig(fig)
        plt.close(fig)

        fig = page(3, "INTERPRETATION", "Why the FFT missed eight stars")
        body(fig, 112, "The FFT samples frequencies at multiples of 1/30 cycle per day. At long periods, even "
             "adjacent bins can be far apart in days. These low-noise observations illustrate the effect.")
        spectra(fig, 0.56, 0.195, sample)
        text(fig, 399, "Figure 3   Low-frequency detail at σ = 0.003. Stems show twice the Fourier magnitude divided",
             9, color=MUTED)
        text(fig, 412, "by 300. Each title gives the true period followed by the selected FFT period.", 9, color=MUTED)
        heading(fig, 440, "A gap between available periods")
        body(fig, 462, "S01 nearly completes nine cycles in 30 days. S10 completes about 4.42. Its neighbors "
             "are 6 and 7.5 days, so even the closer choice misses 6.787 days by 10.51%. Least squares "
             "returned 6.795 days. Checking every allowed bin for every star puts the FFT ceiling at "
             "32 recoveries in this sample. The baseline reached that ceiling at all three noise levels.")
        heading(fig, 541, "Paired comparison")
        r = paired.iloc[-1]
        body(fig, 563, f"At the highest noise level, least squares was closer for {int(r.ls_closer)} stars and FFT for "
             f"{int(r.fft_closer)}. Subtracting the least-squares error from the FFT error for each star gave a median "
             f"difference of {r.median_fft_minus_ls_pp:.2f} percentage points (95% bootstrap interval {r.low_pp:.2f} to {r.high_pp:.2f}).")
        heading(fig, 630, "Conclusions")
        body(fig, 652, "The dense period search was more accurate for these regularly sampled sinusoids. "
             "Grid spacing and fitting method changed together. Testing both methods at identical "
             "frequencies would separate those effects. Real data with gaps, multiple periods or "
             "correlated noise may give different results.")
        pdf.savefig(fig)
        plt.close(fig)
    print(path)


if __name__ == "__main__":
    with plt.rc_context(STYLE):
        make_report()
