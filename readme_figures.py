"""Regenerate the two explanatory figures for the README."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
navy, teal, rust = "#11293e", "#006e73", "#b14414"
plt.rcParams.update({"text.color":navy, "axes.labelcolor":navy, "xtick.color":navy,
                     "ytick.color":navy, "axes.spines.top":False,"axes.spines.right":False,
                     "axes.edgecolor":"#bacbd6","font.size":12})

def canvas(title, note):
    fig = plt.figure(figsize=(10,4.2))
    fig.text(.05,.89,title,weight="bold",size=18)
    fig.text(.05,.81,note,color="#40596e",size=11.8)
    return fig

def save(fig,name):
    fig.savefig(root / "figures" / (name + ".png"),dpi=165,facecolor="white")
    plt.close(fig)

fig=canvas("A period is the time between repeating peaks",
           "The line shows a three-day signal. Dots show what a noisy instrument might record.")
ax=fig.add_axes([.11,.16,.84,.56])
t=np.linspace(0,9,901)
def model(x):
    return 1+.03*np.sin(2*np.pi*x/3)
x=t[::10]
ax.scatter(x,model(x)+np.random.default_rng(42).normal(0,.009,len(x)),
           s=22,color="#8397aa",alpha=.8)
ax.plot(t,model(t),color=teal,lw=2.6)
for p in (.75,3.75):
    ax.plot([p,p],[1.03,1.061],ls=":",color=rust)
    ax.scatter(p,1.03,color=rust,zorder=4)
ax.annotate("",(.75,1.056),(3.75,1.056),arrowprops=dict(arrowstyle="<->",color=rust,lw=1.7))
ax.text(2.25,1.060,"3 days",color=rust,ha="center",weight="bold")
ax.set(xlim=(0,9),ylim=(.945,1.074),yticks=[.97,1,1.03],xticks=range(10),
       xlabel="Time (days)",ylabel="Normalized flux")
ax.grid(axis="y",alpha=.2)
save(fig,"period_explained")

with open(root/"results"/"period_estimates.csv",encoding="utf8") as f:
    rows={r["method"]:r for r in csv.DictReader(f) if r["curve_id"]=="S10-1"}
truth=float(rows["FFT"]["true_days"])
fit=float(rows["Least squares"]["estimate_days"])
fig=canvas("Why S10 falls between two Fourier bins",
           "The shaded band contains every estimate within 5% of the true period.")
ax=fig.add_axes([.19,.18,.75,.56])
ax.axvspan(.95*truth,1.05*truth,color="#d9f1ed")
ax.axvline(truth,color=navy,ls="--",lw=1.3)
ax.text(truth,1.57,f"True period   {truth:.3f} d",ha="center",weight="bold")
ax.hlines([0,1],5.78,7.72,color="#b6c9d6")
ax.scatter([6,7.5],[1,1],s=88,color=rust,zorder=4)
for p,txt in [(6,"6.0 d"),(7.5,"7.5 d")]:
    ax.text(p,1.15,txt,color=rust,ha="center",weight="bold")
grid=np.arange(5.78,7.721,.005)
ax.vlines(grid,-.055,.055,color=teal,lw=.55)
ax.scatter(fit,0,s=105,edgecolor="white",color=teal,zorder=4)
ax.text(fit,.18,f"Fit   {fit:.3f} d",ha="center",color=teal,weight="bold")
ax.set(xlim=(5.75,7.75),ylim=(-.35,1.82),yticks=[0,1],yticklabels=["Least squares","FFT"],
       xticks=[6,6.5,7,7.5],xlabel="Candidate period (days)")
ax.spines["left"].set_visible(False)
ax.tick_params(axis="y",length=0,pad=8)
save(fig,"period_grid")

