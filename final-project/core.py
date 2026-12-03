"""Hàm nền tự cài đặt: phân phối chuẩn, nhị thức, xếp hạng có hạng trùng.

Không dùng bất kỳ hàm kiểm định có sẵn nào (scipy.stats.wilcoxon, statsmodels mcnemar, ...).
Chỉ dùng thư viện chuẩn của Python (`math`, `decimal` để làm tròn khi in).
"""
import math
from decimal import Decimal, ROUND_HALF_UP


# ---------------------------------------------------------------------------
# Phân phối chuẩn N(0,1)
# ---------------------------------------------------------------------------
def norm_cdf(x):
    """Hàm phân phối của N(0,1): Phi(x) = P(Z < x)."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p, tol=1e-12):
    """Phân vị mức p của N(0,1): u_p thoả P(Z < u_p) = p (ký hiệu trong vở).

    Tìm bằng phương pháp chia đôi trên norm_cdf, ví dụ u_{0,975} = 1,96.
    """
    if not 0.0 < p < 1.0:
        raise ValueError("p phải nằm trong (0, 1)")
    lo, hi = -40.0, 40.0
    while hi - lo > tol:
        mid = (lo + hi) / 2.0
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


# ---------------------------------------------------------------------------
# Phân phối nhị thức B(n, p) — công thức Bernoulli P_n(k) = C_n^k p^k (1-p)^(n-k)
# ---------------------------------------------------------------------------
def binom_pmf(k, n, p=0.5):
    if k < 0 or k > n:
        return 0.0
    return math.comb(n, k) * p ** k * (1.0 - p) ** (n - k)


def binom_cdf(k, n, p=0.5):
    """P(B <= k) với B ~ B(n, p)."""
    return sum(binom_pmf(i, n, p) for i in range(0, int(math.floor(k)) + 1))


def binom_sf(k, n, p=0.5):
    """P(B >= k) với B ~ B(n, p)."""
    return sum(binom_pmf(i, n, p) for i in range(int(math.ceil(k)), n + 1))


# ---------------------------------------------------------------------------
# Xếp hạng có hạng trùng (hạng trung bình)
# ---------------------------------------------------------------------------
def rank_with_ties(values):
    """Xếp hạng tăng dần, các giá trị bằng nhau nhận hạng trung bình.

    Trả về (ranks, tie_sizes): ranks[i] là hạng của values[i];
    tie_sizes là danh sách số phần tử t của mỗi nhóm trùng (t >= 2).
    Ví dụ: [3, 1, 3, 5] -> ranks [2.5, 1, 2.5, 4], tie_sizes [2].
    """
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    tie_sizes = []
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg_rank = (i + 1 + j + 1) / 2.0  # trung bình các hạng i+1 .. j+1
        for t in range(i, j + 1):
            ranks[order[t]] = avg_rank
        if j > i:
            tie_sizes.append(j - i + 1)
        i = j + 1
    return ranks, tie_sizes


# ---------------------------------------------------------------------------
# Tiện ích in kết quả theo khung trình bày của vở IT5208 [tr. 27]
# ---------------------------------------------------------------------------
def fmt(x, nd=4, keep_zeros=False):
    """In số kiểu Việt Nam: dấu phẩy thập phân, làm tròn "nửa lên" như khi tính tay
    (0,0455 → 0,046), để số in ra khớp với số trên slide."""
    if isinstance(x, int):
        return str(x)
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    s = f"{q:f}"
    if "." in s and not keep_zeros:
        s = s.rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s.replace(".", ",")


def pfmt(p):
    """In p-value: rất nhỏ thì ghi '< 0,0001'."""
    return "< 0,0001" if p < 1e-4 else "= " + fmt(p, 4)


def normal_rejection_region(alternative, alpha):
    """Miền bác bỏ W_alpha cho thống kê Z ~ N(0,1) như bảng ở [tr. 28].

    Trả về (mô tả, hàm kiểm tra k thuộc W_alpha).
    """
    if alternative == "two-sided":
        u = norm_ppf(1 - alpha / 2)
        desc = f"(-∞; -u_{{{fmt(1 - alpha / 2, 4)}}}) ∪ (u_{{{fmt(1 - alpha / 2, 4)}}}; +∞) = (-∞; -{fmt(u, 3)}) ∪ ({fmt(u, 3)}; +∞)"
        return desc, (lambda k: abs(k) > u)
    u = norm_ppf(1 - alpha)
    if alternative == "greater":
        desc = f"(u_{{{fmt(1 - alpha, 4)}}}; +∞) = ({fmt(u, 3)}; +∞)"
        return desc, (lambda k: k > u)
    if alternative == "less":
        desc = f"(-∞; -u_{{{fmt(1 - alpha, 4)}}}) = (-∞; -{fmt(u, 3)})"
        return desc, (lambda k: k < -u)
    raise ValueError("alternative phải là 'two-sided', 'greater' hoặc 'less'")
