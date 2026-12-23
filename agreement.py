"""Bland-Altman: why r = 0.98 does not mean two assays agree.

Correlation asks whether two methods rank samples the same way. Agreement asks
whether you can swap one for the other. A method that reads double the true
value correlates perfectly with the truth and agrees with it not at all.
"""
import numpy as np
from scipy import stats


def simulate_methods(rng, n=200, true_mean=10.0, true_sd=3.0, bias=0.0,
                     proportional=0.0, error_a=0.4, error_b=0.4):
    """Two assays measuring the same samples.

    bias          constant offset of method B
    proportional  extra multiplicative drift of B with concentration
                  (0 = none, 0.1 = B reads 10% high per unit of true value
                  relative to the mean)
    """
    truth = rng.normal(true_mean, true_sd, size=n)
    a = truth + rng.normal(0, error_a, size=n)
    b = (truth * (1 + proportional) + bias
         + rng.normal(0, error_b, size=n))
    return truth, a, b


def bland_altman(a, b):
    """Mean difference (the bias) and the 95% limits of agreement.

    The limits are where 95% of differences between the two methods fall. They
    are a description of how far apart the methods get, not a test.
    """
    a, b = np.asarray(a, float), np.asarray(b, float)
    diff = b - a
    mean = (a + b) / 2
    bias = float(diff.mean())
    sd = float(diff.std(ddof=1))
    lower, upper = bias - 1.96 * sd, bias + 1.96 * sd
    # Standard errors from Bland & Altman (1986).
    n = len(diff)
    se_bias = sd / np.sqrt(n)
    se_limit = sd * np.sqrt(3.0 / n)
    t = stats.t.ppf(0.975, n - 1)
    return dict(mean=mean, diff=diff, bias=bias, sd_diff=sd,
                lower_limit=lower, upper_limit=upper,
                limit_width=float(upper - lower),
                bias_ci=(bias - t * se_bias, bias + t * se_bias),
                lower_ci=(lower - t * se_limit, lower + t * se_limit),
                upper_ci=(upper - t * se_limit, upper + t * se_limit))


def proportional_bias_test(ba):
    """Regress the difference on the mean. A non-zero slope means the gap
    between the methods depends on the concentration, which the limits of
    agreement alone would hide."""
    result = stats.linregress(ba["mean"], ba["diff"])
    return dict(slope=float(result.slope), pvalue=float(result.pvalue),
                intercept=float(result.intercept))


def within_tolerance(ba, tolerance):
    """Share of samples where the two methods differ by less than a clinically
    chosen amount. This is the question agreement studies are really asking."""
    return float((np.abs(ba["diff"]) <= tolerance).mean())
