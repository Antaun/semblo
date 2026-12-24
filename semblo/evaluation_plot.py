"""Draw the evaluation chart."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def plot_precision(runs, scores, labels, path):
    """Grouped bars: precision at 5 overall and per category, one bar per method."""
    category = runs.drop_duplicates("query").set_index("query").category
    means = scores.groupby(category[scores.index]).mean()
    means = pd.concat([scores.mean().to_frame("all phrases").T, means])
    ax = (means[list(labels)] * 100).rename(columns=labels).plot.bar(
        figsize=(8, 4.5), color=["#2233b8", "#ff7a59"], rot=0, width=0.75)
    for bars in ax.containers:
        ax.bar_label(bars, fmt="%.0f%%", padding=2, fontsize=9)
    ax.set_ylim(0, 110)
    ax.set_ylabel("relevant results in the top 5 (%)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=2, fontsize=9)
    ax.figure.tight_layout()
    ax.figure.savefig(path, dpi=160)
    plt.close(ax.figure)
