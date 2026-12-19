"""Figures for the 40-star benchmark, also embedded as vector graphics in the report."""

import numpy as np

import analysis as a
import stellar as s

INK = "#142e45"
MUTED = "#486173"
TEAL = "#006b70"
RUST = "#b4461b"
GRID = "#d7e1e6"
COLORS = (RUST, TEAL)


def panel(fig, y, height, i, n=2):
    gap = 0.063
    w = (0.79 - (n - 1) * gap) / n
    ax = fig.add_axes([0.139 + i * (w + gap), y, w, height])
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(GRID)
    ax.tick_params(length=0, pad=5, labelsize=8, colors=MUTED)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, lw=0.6)
    return ax


def accuracy(fig, y, height, df):
    noisy = df[df.sigma == max(s.NOISE)]
    for i, (name, color) in enumerate(zip(a.METHODS, COLORS)):
        ax = panel(fig, y, height, i)
        group = noisy[noisy.method == name]
        x = np.linspace(0, 8)
        ax.fill_between(x, x * 0.95, x * 1.05, color="#e0e8ee")
        ax.plot(x, x, color=MUTED, lw=0.8, ls="--")
        ax.scatter(group.true_days, group.estimate_days, s=23, c=color,
                   edgecolor="white", linewidth=0.5, zorder=3)
        ticks = [0, 2, 4, 6, 8]
        ax.set(xlim=(0, 8.05), ylim=(0, 8.05), xticks=ticks, yticks=ticks,
               xlabel="True period (days)")
        if i == 0:
            ax.set_ylabel("Estimated period (days)")
        count = (group.error_pct <= 5).sum()
        ax.set_title(f"{name}    {count}/40 within 5%", color=color, pad=9, loc="left")
        ax.set_aspect("equal", adjustable="box")


def distributions(fig, y, height, df):
    for i, sigma in enumerate(s.NOISE):
        ax = panel(fig, y, height, i, 3)
        ax.axvline(5, color=MUTED, ls=":", lw=1.1)
        for name, color in zip(a.METHODS, COLORS):
            errors = np.sort(df.loc[(df.method == name) & (df.sigma == sigma), "error_pct"])
            x = np.r_[0, errors, 11]
            ax.step(x, np.r_[0, np.arange(1, len(errors) + 1) * 100 / len(errors), 100],
                    where="post", color=color, lw=1.6, label=name)
        ax.set(xlim=(-0.12, 11), ylim=(0, 105), xticks=[0, 1, 5, 10],
               yticks=[0, 25, 50, 75, 100], xlabel="Error limit (%)")
        if i == 0:
            ax.set_ylabel("Stars within limit (%)")
        else:
            ax.tick_params(labelleft=False)
        if i == 2:
            ax.legend(frameon=False, fontsize=7.4, loc="lower right", handlelength=1.3)
        ax.set_title(f"σ = {sigma:.3f}", loc="left", pad=7)


def spectra(fig, y, height, sample):
    freq = np.fft.rfftfreq(len(s.T), s.T[1] - s.T[0])
    for i, key in enumerate(("S01-1", "S10-1")):
        ax = panel(fig, y, height, i)
        period, _, _, flux = sample[key]
        amp = 2 * np.abs(np.fft.rfft(flux - flux.mean())) / len(flux)
        peak = 1 / s.estimate_fft(s.T, flux)
        keep = (freq >= a.fft_bins()[0]) & (freq < 0.45)
        ax.vlines(freq[keep], 0, amp[keep], color="#849baa", lw=1.6)
        ax.scatter(freq[keep], amp[keep], s=16, color="#849baa", zorder=3)
        ax.axvline(1 / period, color=TEAL, ls="--", lw=1.4, label="True frequency")
        ax.scatter(peak, amp[np.argmin(abs(freq - peak))], s=35,
                   color=RUST, zorder=4, label="Selected bin")
        ax.set(xlim=(0.11, 0.45), ylim=(0, 0.034), xticks=[0.15, 0.25, 0.35, 0.45],
               yticks=[0, 0.01, 0.02, 0.03], xlabel="Frequency (cycles per day)")
        ax.set_title(f"{key}    {period:.3f} d → {1 / peak:.3f} d", loc="left", pad=9)
        if i == 0:
            ax.set_ylabel("FFT amplitude (flux)")
        else:
            ax.legend(frameon=False, fontsize=7.6, loc="upper right", handlelength=1.5)
