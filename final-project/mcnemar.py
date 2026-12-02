"""Kiểm định McNemar — tự cài đặt.

Dữ liệu nhị phân dạng cặp: mỗi đối tượng có kết quả lần 1 (X) và lần 2 (Y), giá trị 0/1.
Bảng 2x2:
                 Y = 1    Y = 0
      X = 1        a        b
      X = 0        c        d
p1 = P(X = 1) ≈ (a + b)/n,  p2 = P(Y = 1) ≈ (a + c)/n.
H0: p1 = p2  ⇔  hai ô lệch b, c có cùng xác suất  ⇔  b ~ B(b + c; 0,5) (khi biết b + c).

Hai cách tính:
  * "z":     Z = (b - c)/sqrt(b + c) ~ N(0,1)   (χ² = Z² ~ χ²(1)),
             hiệu chỉnh liên tục: Z = (|b - c| - 1)/sqrt(b + c) · dấu(b - c).
  * "exact": dùng trực tiếp phân phối nhị thức B(b + c; 0,5) (công thức Bernoulli).
"""
import math
from dataclasses import dataclass, field

from core import binom_cdf, binom_sf, binom_pmf, norm_cdf, normal_rejection_region, fmt, pfmt

ALT_TEXT = {
    "two-sided": ("p1 = p2", "p1 ≠ p2"),
    "greater": ("p1 = p2", "p1 > p2"),
    "less": ("p1 = p2", "p1 < p2"),
}


def table_from_pairs(first, second):
    """Dựng bảng (a, b, c, d) từ hai vector 0/1 cùng độ dài."""
    if len(first) != len(second):
        raise ValueError("Hai vector phải cùng độ dài")
    a = b = c = d = 0
    for u, v in zip(first, second):
        if u and v:
            a += 1
        elif u and not v:
            b += 1
        elif not u and v:
            c += 1
        else:
            d += 1
    return a, b, c, d


@dataclass
class McNemarResult:
    a: int
    b: int
    c: int
    d: int
    alternative: str
    alpha: float
    method: str
    correction: bool
    k: float = None
    p_value: float = 0.0
    region: str = ""
    reject: bool = False
    notes: list = field(default_factory=list)

    @property
    def n(self):
        return self.a + self.b + self.c + self.d

    def report(self, title="", conclusion_h0="", conclusion_h1="", labels=("Lần 1", "Lần 2")):
        h0, h1 = ALT_TEXT[self.alternative]
        n = self.n
        lines = []
        if title:
            lines.append(f"=== {title} ===")
        l1, l2 = labels
        lines.append(f"Bảng 2x2 ({l1} theo hàng, {l2} theo cột):")
        lines.append(f"              {l2}=1   {l2}=0")
        lines.append(f"   {l1}=1   {self.a:6d}   {self.b:6d}")
        lines.append(f"   {l1}=0   {self.c:6d}   {self.d:6d}      n = {n}")
        lines.append(f"f1 = (a+b)/n = {fmt((self.a + self.b) / n)};  f2 = (a+c)/n = {fmt((self.a + self.c) / n)};  b + c = {self.b + self.c}")
        lines.append("- Cặp giả thuyết:  H0: " + h0 + ";  H1: " + h1)
        if self.method == "z":
            if self.correction:
                lines.append("- Chọn thống kê:   Z = (|b - c| - 1)/sqrt(b + c) · dấu(b - c) ~ N(0,1)  (hiệu chỉnh liên tục)")
            else:
                lines.append("- Chọn thống kê:   Z = (b - c)/sqrt(b + c) ~ N(0,1)")
            lines.append(f"- Giá trị quan sát: k = {fmt(self.k, 4)}   (χ² = k² = {fmt(self.k ** 2, 4)})")
        else:
            lines.append(f"- Chọn thống kê:   b ~ B(b + c; 0,5) = B({self.b + self.c}; 0,5) (chính xác, b + c nhỏ)")
            lines.append(f"- Giá trị quan sát: k = b = {self.b}")
        lines.append(f"- Miền bác bỏ:     W_α = {self.region}")
        lines.append(f"  (p-value {pfmt(self.p_value)}, α = {fmt(self.alpha, 3)})")
        if self.reject:
            lines.append(f"- k ∈ W_α → bác bỏ H0 → chấp nhận H1. {conclusion_h1}".rstrip())
        else:
            lines.append(f"- k ∉ W_α → chấp nhận H0 (chưa có cơ sở bác bỏ H0). {conclusion_h0}".rstrip())
        for note in self.notes:
            lines.append("  Lưu ý: " + note)
        return "\n".join(lines)


def mcnemar(a, b, c, d, alternative="two-sided", alpha=0.05, method="auto", correction=True):
    """Kiểm định McNemar trên bảng 2x2 (a, b, c, d).

    alternative : "two-sided" (p1 ≠ p2), "greater" (p1 > p2 ⇔ b > c), "less" (p1 < p2).
    method      : "z", "exact" hoặc "auto" (exact nếu b + c < 25).
    correction  : hiệu chỉnh liên tục cho bản "z".
    """
    m = b + c
    if m == 0:
        raise ValueError("b + c = 0: không có cặp lệch nào, không kiểm định được")
    if method == "auto":
        method = "exact" if m < 25 else "z"
    res = McNemarResult(a, b, c, d, alternative, alpha, method, correction)

    if method == "z":
        diff = b - c
        if correction and diff != 0:
            diff = math.copysign(max(abs(diff) - 1, 0), diff)
        res.k = diff / math.sqrt(m)
        res.region, in_region = normal_rejection_region(alternative, alpha)
        res.reject = in_region(res.k)
        if alternative == "greater":
            res.p_value = 1 - norm_cdf(res.k)
        elif alternative == "less":
            res.p_value = norm_cdf(res.k)
        else:
            res.p_value = 2 * (1 - norm_cdf(abs(res.k)))
        if m < 25:
            res.notes.append("b + c < 25: xấp xỉ chuẩn kém chính xác, nên dùng method='exact'.")
    elif method == "exact":
        p_le = binom_cdf(b, m)
        p_ge = binom_sf(b, m)
        if alternative == "greater":
            res.p_value = p_ge
        elif alternative == "less":
            res.p_value = p_le
        else:
            res.p_value = min(1.0, 2 * min(p_le, p_ge))
        # miền bác bỏ rời rạc cho b
        a_side = alpha / 2 if alternative == "two-sided" else alpha
        lo = hi = None
        if alternative in ("less", "two-sided"):
            cum = 0.0
            for k in range(0, m + 1):
                if cum + binom_pmf(k, m) > a_side + 1e-15:
                    break
                cum += binom_pmf(k, m)
                lo = k
        if alternative in ("greater", "two-sided"):
            cum = 0.0
            for k in range(m, -1, -1):
                if cum + binom_pmf(k, m) > a_side + 1e-15:
                    break
                cum += binom_pmf(k, m)
                hi = k
        parts = []
        if lo is not None:
            parts.append(f"{{b ≤ {lo}}}")
        if hi is not None:
            parts.append(f"{{b ≥ {hi}}}")
        res.region = " ∪ ".join(parts) if parts else "∅ (b + c quá nhỏ, không thể bác bỏ ở mức α này)"
        res.reject = (lo is not None and b <= lo) or (hi is not None and b >= hi)
    else:
        raise ValueError("method phải là 'z', 'exact' hoặc 'auto'")
    return res
