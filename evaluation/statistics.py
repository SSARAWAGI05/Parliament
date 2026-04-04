"""
Statistical Analysis Module

Provides publication-grade statistical testing and effect size computation
for comparing debate configurations.

Uses scipy.stats for:
    - Paired t-tests
    - Mann-Whitney U tests
    - Cohen's d effect size
    - Bootstrap confidence intervals
"""

import math
import random


###############################################################
# COHEN'S D
###############################################################

def cohens_d(group_a, group_b):
    """
    Compute Cohen's d effect size between two groups.

    Returns:
        Float effect size. Interpretation:
        0.2 = small, 0.5 = medium, 0.8 = large
    """

    if len(group_a) < 2 or len(group_b) < 2:
        return 0.0

    mean_a = sum(group_a) / len(group_a)
    mean_b = sum(group_b) / len(group_b)

    var_a = sum((x - mean_a) ** 2 for x in group_a) / (len(group_a) - 1)
    var_b = sum((x - mean_b) ** 2 for x in group_b) / (len(group_b) - 1)

    pooled_std = math.sqrt((var_a + var_b) / 2)

    if pooled_std == 0:
        return 0.0

    return round((mean_a - mean_b) / pooled_std, 4)


def effect_size_label(d):
    """Interpret Cohen's d value."""

    d = abs(d)

    if d < 0.2:
        return "negligible"
    elif d < 0.5:
        return "small"
    elif d < 0.8:
        return "medium"
    else:
        return "large"


###############################################################
# BOOTSTRAP CONFIDENCE INTERVAL
###############################################################

def bootstrap_ci(data, n_iterations=1000, ci=0.95, statistic=None):
    """
    Compute bootstrap confidence interval for a statistic.

    Args:
        data:           List of numeric values
        n_iterations:   Number of bootstrap samples
        ci:             Confidence level (e.g., 0.95)
        statistic:      Function to compute (default: mean)

    Returns:
        Tuple (lower, upper, point_estimate)
    """

    if statistic is None:
        statistic = lambda x: sum(x) / len(x) if x else 0

    if len(data) < 2:
        val = statistic(data) if data else 0
        return (val, val, val)

    estimates = []

    for _ in range(n_iterations):
        sample = random.choices(data, k=len(data))
        estimates.append(statistic(sample))

    estimates.sort()

    alpha = 1 - ci
    lower_idx = int(alpha / 2 * n_iterations)
    upper_idx = int((1 - alpha / 2) * n_iterations)

    point = statistic(data)

    return (
        round(estimates[lower_idx], 4),
        round(estimates[min(upper_idx, len(estimates) - 1)], 4),
        round(point, 4),
    )


###############################################################
# T-TEST (INDEPENDENT SAMPLES)
###############################################################

def independent_ttest(group_a, group_b):
    """
    Perform an independent samples t-test.

    Returns:
        Dict with t_statistic, p_value, significant (at 0.05)
    """

    try:
        from scipy.stats import ttest_ind
        t_stat, p_val = ttest_ind(group_a, group_b, equal_var=False)
        return {
            "t_statistic": round(float(t_stat), 4),
            "p_value": round(float(p_val), 6),
            "significant": bool(p_val < 0.05),
        }
    except ImportError:
        return _manual_ttest(group_a, group_b)
    except Exception:
        return {"t_statistic": 0, "p_value": 1.0, "significant": False}


def _manual_ttest(group_a, group_b):
    """Fallback t-test without scipy."""

    n_a, n_b = len(group_a), len(group_b)

    if n_a < 2 or n_b < 2:
        return {"t_statistic": 0, "p_value": 1.0, "significant": False}

    mean_a = sum(group_a) / n_a
    mean_b = sum(group_b) / n_b

    var_a = sum((x - mean_a) ** 2 for x in group_a) / (n_a - 1)
    var_b = sum((x - mean_b) ** 2 for x in group_b) / (n_b - 1)

    se = math.sqrt(var_a / n_a + var_b / n_b)

    if se == 0:
        return {"t_statistic": 0, "p_value": 1.0, "significant": False}

    t_stat = (mean_a - mean_b) / se

    return {
        "t_statistic": round(t_stat, 4),
        "p_value": None,  # cannot compute without scipy
        "significant": None,
        "note": "Install scipy for p-value computation",
    }


###############################################################
# MANN-WHITNEY U TEST
###############################################################

def mann_whitney_u(group_a, group_b):
    """
    Perform Mann-Whitney U test (non-parametric alternative to t-test).

    Returns:
        Dict with U_statistic, p_value, significant
    """

    try:
        from scipy.stats import mannwhitneyu
        u_stat, p_val = mannwhitneyu(group_a, group_b, alternative="two-sided")
        return {
            "U_statistic": round(float(u_stat), 4),
            "p_value": round(float(p_val), 6),
            "significant": bool(p_val < 0.05),
        }
    except ImportError:
        return {"U_statistic": 0, "p_value": None, "note": "Install scipy"}
    except Exception:
        return {"U_statistic": 0, "p_value": 1.0, "significant": False}


###############################################################
# FULL COMPARISON BETWEEN TWO CONDITIONS
###############################################################

def compare_conditions(summaries_a, summaries_b, metric_keys=None):
    """
    Perform full statistical comparison between two experimental conditions.

    Args:
        summaries_a:  List of comparison summary dicts for condition A
        summaries_b:  List of comparison summary dicts for condition B
        metric_keys:  List of metric keys to compare (default: all numeric)

    Returns:
        Dict mapping metric_key → {ttest, mann_whitney, cohens_d, bootstrap_a, bootstrap_b}
    """

    if metric_keys is None:
        metric_keys = [
            "factual_accuracy",
            "hallucination_rate",
            "citation_density",
            "evidence_grounding_ratio",
            "rebuttal_rate",
            "avg_speech_length",
            "type_token_ratio",
            "regeneration_rate",
        ]

    results = {}

    for key in metric_keys:

        values_a = [s.get(key, 0) for s in summaries_a if isinstance(s.get(key), (int, float))]
        values_b = [s.get(key, 0) for s in summaries_b if isinstance(s.get(key), (int, float))]

        if len(values_a) < 2 or len(values_b) < 2:
            results[key] = {
                "insufficient_data": True,
                "n_a": len(values_a),
                "n_b": len(values_b),
            }
            continue

        results[key] = {
            "mean_a": round(sum(values_a) / len(values_a), 4),
            "mean_b": round(sum(values_b) / len(values_b), 4),
            "ttest": independent_ttest(values_a, values_b),
            "mann_whitney": mann_whitney_u(values_a, values_b),
            "cohens_d": cohens_d(values_a, values_b),
            "effect_size": effect_size_label(cohens_d(values_a, values_b)),
            "bootstrap_ci_a": bootstrap_ci(values_a),
            "bootstrap_ci_b": bootstrap_ci(values_b),
        }

    return results


###############################################################
# FORMAT RESULTS TABLE
###############################################################

def format_results_table(comparison_results):
    """
    Format statistical comparison results as a readable table string.

    Args:
        comparison_results: Output of compare_conditions()

    Returns:
        Formatted string table
    """

    lines = []
    header = f"{'Metric':<30} {'Mean A':>10} {'Mean B':>10} {'Cohen d':>10} {'p-value':>10} {'Sig?':>6}"
    lines.append(header)
    lines.append("-" * len(header))

    for key, data in comparison_results.items():

        if data.get("insufficient_data"):
            lines.append(f"{key:<30} {'N/A':>10} {'N/A':>10} {'N/A':>10} {'N/A':>10} {'N/A':>6}")
            continue

        mean_a = f"{data['mean_a']:.4f}"
        mean_b = f"{data['mean_b']:.4f}"
        d = f"{data['cohens_d']:.4f}"

        ttest = data.get("ttest", {})
        p_val = ttest.get("p_value")
        sig = ttest.get("significant")

        p_str = f"{p_val:.4f}" if p_val is not None else "N/A"
        sig_str = "Yes" if sig else ("No" if sig is not None else "N/A")

        lines.append(f"{key:<30} {mean_a:>10} {mean_b:>10} {d:>10} {p_str:>10} {sig_str:>6}")

    return "\n".join(lines)
