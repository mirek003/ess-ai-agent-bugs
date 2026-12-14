"""Number formatting shared by the English and Slovak text."""
import math


def num(x, d=2, lang="en"):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    s = f"{x:,.{d}f}"
    if lang == "sk":
        s = s.replace(",", " ").replace(".", ",")
    return s


def integer(x, lang="en"):
    s = f"{int(x):,}"
    return s.replace(",", " ") if lang == "sk" else s


def pct(x, d=1, lang="en"):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    s = f"{100 * x:.{d}f}"
    return (s.replace(".", ",") + " %") if lang == "sk" else s + "%"


def pval(p, lang="en"):
    if p is None or (isinstance(p, float) and math.isnan(p)):
        return "p = n/a"
    if p < 0.001:
        return "p < 0,001" if lang == "sk" else "p < 0.001"
    return f"p = {num(p, 3, lang)}"


def ci(row, lang="en"):
    sep = "; " if lang == "sk" else ", "
    return f"OR = {num(row['odds_ratio'], 2, lang)} [95% CI {num(row['ci_low'], 2, lang)}{sep}{num(row['ci_high'], 2, lang)}]"


def significant(row, alpha=0.05):
    return row is not None and row.get("p_value", 1) < alpha
