"""Compare correlation with agreement for four pairs of simulated assays.
Writes figures/demo.png and results/summary.csv."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from agreement import (simulate_methods, bland_altman, proportional_bias_test,
                       within_tolerance)

SEED = 71
N = 300
TOLERANCE = 1.0

SCENARIOS = {
    "interchangeable": dict(bias=0.0, proportional=0.0, error_b=0.4),
    "constant offset": dict(bias=1.5, proportional=0.0, error_b=0.4),
    "proportional drift": dict(bias=0.0, proportional=0.12, error_b=0.4),
    "noisy but unbiased": dict(bias=0.0, proportional=0.0, error_b=1.6),
}


def main():
    os.makedirs("figures", exist_ok=True)
    os.makedirs("results", exist_ok=True)
    rng = np.random.default_rng(SEED)

    results, rows = {}, []
    for name, kwargs in SCENARIOS.items():
        truth, a, b = simulate_methods(rng, N, **kwargs)
        ba = bland_altman(a, b)
        prop = proportional_bias_test(ba)
        r = float(np.corrcoef(a, b)[0, 1])
        results[name] = (a, b, ba, r)
        rows.append(dict(
            scenario=name, pearson_r=r,
            r_squared=r ** 2,
            mean_bias=ba["bias"],
            lower_limit=ba["lower_limit"], upper_limit=ba["upper_limit"],
            limit_width=ba["limit_width"],
            proportional_slope=prop["slope"], proportional_p=prop["pvalue"],
            within_1_unit=within_tolerance(ba, TOLERANCE)))
    df = pd.DataFrame(rows)
    df.to_csv("results/summary.csv", index=False)

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

    ax = axes[0]
    for name, colour in zip(SCENARIOS, ["#4C72B0", "#C44E52", "#55A868", "#DD8452"]):
        a, b, _, r = results[name]
        ax.scatter(a, b, s=8, alpha=0.5, color=colour, label=f"{name} (r = {r:.3f})")
    lim = [2, 20]
    ax.plot(lim, lim, "k--", lw=1, label="perfect agreement")
    ax.set_xlabel("Method A")
    ax.set_ylabel("Method B")
    ax.set_title("All four correlate beautifully")
    ax.legend(fontsize=7.5)
    ax.grid(alpha=0.3)

    ax = axes[1]
    for name, colour in zip(["constant offset", "proportional drift"],
                            ["#C44E52", "#55A868"]):
        _, _, ba, _ = results[name]
        ax.scatter(ba["mean"], ba["diff"], s=10, alpha=0.6, color=colour,
                   label=name)
        ax.axhline(ba["bias"], color=colour, lw=1)
        ax.axhline(ba["lower_limit"], color=colour, ls="--", lw=1)
        ax.axhline(ba["upper_limit"], color=colour, ls="--", lw=1)
    ax.axhline(0, color="k", lw=1)
    ax.set_xlabel("Mean of the two methods")
    ax.set_ylabel("Method B - Method A")
    ax.set_title("Bland-Altman: bias and 95% limits")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    ax = axes[2]
    x = np.arange(len(df))
    ax.bar(x, df.limit_width, color="#4C72B0")
    ax.set_xticks(x, [s.replace(" ", "\n") for s in df.scenario], fontsize=8)
    ax.set_ylabel("Width of the 95% limits of agreement")
    for i, row in df.iterrows():
        ax.text(i, row.limit_width, f"r = {row.pearson_r:.3f}",
                ha="center", va="bottom", fontsize=8)
    ax.set_title("Correlation says nothing about this")
    ax.grid(alpha=0.3, axis="y")

    fig.suptitle("Agreement is not correlation", fontsize=13)
    fig.tight_layout()
    fig.savefig("figures/demo.png", dpi=130)

    print(df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    for name in SCENARIOS:
        _, _, ba, _ = results[name]
        print(f"{name:20s} bias {ba['bias']:+.3f} "
              f"[{ba['bias_ci'][0]:+.3f}, {ba['bias_ci'][1]:+.3f}], "
              f"limits {ba['lower_limit']:+.2f} to {ba['upper_limit']:+.2f}")


if __name__ == "__main__":
    main()
