# Bland-Altman Assay Agreement

> The two assays that agree worst here have the highest correlations. r = 0.985, and the new method reads 1.2 units high on every sample.

## Demo Output

![Demo](figures/demo.png)

Produced from four simulated assay pairs by `demo.py`: the scatter plot that makes them all look fine, Bland-Altman plots for two of them, and the width of the limits of agreement with each pair's correlation written above it.

## Why This Exists

Method-comparison papers still report a correlation coefficient and an R². Both answer "do the two methods rank samples the same way?", which is almost never the question. The question is "can I use B instead of A?", and that needs the distribution of the *differences*. Bland and Altman made this point in 1983 and it remains one of the most-cited papers in medicine, largely because the mistake keeps happening.

## How It Works

| Function | What it does |
|----------|--------------|
| `simulate_methods` | Two assays with configurable constant bias, proportional drift and noise |
| `bland_altman` | Mean difference and the 95% limits of agreement, with their confidence intervals |
| `proportional_bias_test` | Regresses the difference on the mean, to catch bias that varies with concentration |
| `within_tolerance` | The share of samples where the two differ by less than an amount you have decided matters |

## Results

300 samples per scenario, with a clinical tolerance of 1 unit on a measurement averaging 10:

| Scenario | Pearson r | Mean bias | 95% limits of agreement | Within 1 unit |
|----------|-----------|-----------|-------------------------|---------------|
| interchangeable | 0.979 | -0.047 | -1.13 to +1.03 | **93.3%** |
| constant offset | 0.984 | +1.501 | +0.44 to +2.57 | 17.3% |
| proportional drift | 0.985 | +1.226 | -0.01 to +2.46 | 36.7% |
| noisy but unbiased | 0.882 | -0.096 | -3.16 to +2.97 | 49.3% |

Sort that table by correlation and you get exactly the wrong order. The only pair you could actually swap — 93% of samples within tolerance — has the *lowest* correlation of the three unbiased-looking ones. The constant-offset method, which is wrong by 1.5 units on every single sample, scores r = 0.984 and R² = 0.969.

Correlation cannot see a constant offset at all, because shifting every value by the same amount does not change how the two rank samples. It is also inflated by a wide range of true values: measure a range twice as broad and r rises, with no change in how well the methods agree.

One extra finding, and it is a caution about the method rather than about the assays. The "noisy but unbiased" pair shows a proportional-bias slope of 0.139 with p < 0.0001 — a highly significant proportional bias between two methods that differ only in how noisy they are. That is an artefact of the test, not a property of the assays: the x-axis is the mean of both methods, so it contains both errors, and the covariance between the difference and the mean is (Var(error_B) - Var(error_A))/2. With error SDs of 1.6 and 0.4 that predicts a slope of about 0.12, and 0.139 was observed. When one method is much noisier, the proportional-bias regression will find something whether or not anything is there.

## When NOT to Use This

- **When a reference method exists.** If A is a gold standard, you are measuring error, not agreement; regress B on A (with errors-in-variables if A is noisy too) and report calibration.
- **Without a pre-specified tolerance.** Limits of agreement are a description. "Are these limits acceptable?" is a clinical or biological question that has to be answered before you see them.
- **With few samples.** The limits are estimated from an SD, so they are unstable; the demo reports their confidence intervals for this reason. Below about 50 samples they are little more than a gesture.
- **With skewed or concentration-dependent differences.** Log-transform first and report ratio limits, or model the relationship explicitly.
- **Reading the proportional-bias test literally when the methods differ in precision.** See above.

## The Uncomfortable Truth

Reporting r = 0.98 for a method comparison is not a weak form of evidence for agreement — it is evidence of nothing in particular, and the three worst methods here all beat the good one on it. The replacement takes one line of arithmetic and a scatter plot of differences against means. Forty years after Bland and Altman wrote it down, the reason the correlation still gets reported is that it is the number that looks best.

## Further Reading

- Altman D. G. & Bland J. M. "Measurement in medicine: the analysis of method comparison studies." The Statistician (1983).
- Bland J. M. & Altman D. G. "Statistical methods for assessing agreement between two methods of clinical measurement." The Lancet (1986).
- Lin L. I. "A concordance correlation coefficient to evaluate reproducibility." Biometrics (1989).
- Bland J. M. & Altman D. G. "Measuring agreement in method comparison studies." Statistical Methods in Medical Research (1999).
- Ludbrook J. "Statistical techniques for comparing measurers and methods of measurement: a critical review." Clinical and Experimental Pharmacology and Physiology (2002).
