"""Place this script beside the six CSV files and run python3 plot_ratios.py."""
import csv
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt


def mean_ratio(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        rows = csv.DictReader(source)
        return mean(float(row["ratio"]) for row in rows)


def main():
    directory = Path(__file__).resolve().parent 
    lambdas = [0.5, 1.0, 1.5]
    width = 0.36
    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    groups = [
        ([1, 2, 3], r"$\ell=n/5$", -width / 2, "steelblue"), #3975A8
        ([4, 5, 6], r"$\ell=\sqrt{n}$", width / 2, "skyblue"),
    ]
    for files, label, offset, color in groups:
        values = [mean_ratio(directory / f"data/{i}ratio_path_summary.csv") for i in files]
        positions = [i + offset for i in range(len(lambdas))]
        bars = ax.bar(positions, values, width, label=label, color=color)
        ax.bar_label(bars, fmt="%.2f", padding=3)

    ax.set_xticks(range(len(lambdas)), [str(value) for value in lambdas])
    ax.set_xlabel(r"$\lambda$")
    ax.set_ylabel("Mean trial ratio (hops per common-subsequence vertex)")
    ax.set_title("Geodesic / Common Subpath")
    fig.suptitle("n = 1,000,000 vertices   ·   m = 30   ·   61 paths   ·   30 trials")
    ax.legend(loc="upper left", bbox_to_anchor=(1, 1))
    ax.margins(y=0.15)
    output = directory / "average_ratios.png"
    fig.savefig(output, dpi=200)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
