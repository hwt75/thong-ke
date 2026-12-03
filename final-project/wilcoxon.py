"""Kiểm định dấu-hạng Wilcoxon (Wilcoxon signed-rank test) — tự cài đặt.

Dùng cho dữ liệu dạng cặp (x_i, y_i) hoặc một mẫu so với giá trị m0.
H0: trung vị của d = x - y (hoặc x - m0) bằng 0, phân phối d đối xứng quanh 0.

Hai cách tính:
  * "exact":  phân phối chính xác của W+ dưới H0, đếm bằng quy hoạch động.
  * "normal": xấp xỉ chuẩn Z = (W+ - E[W+]) / sqrt(V[W+]) ~ N(0,1), có hiệu chỉnh hạng trùng.
"""
import math
from dataclasses import dataclass, field

from core import rank_with_ties, norm_cdf, normal_rejection_region, fmt, pfmt

ALT_TEXT = {
    "two-sided": ("trung vị của d = 0", "trung vị của d ≠ 0"),
    "greater": ("trung vị của d = 0", "trung vị của d > 0"),
    "less": ("trung vị của d = 0", "trung vị của d < 0"),
}


def exact_distribution(ranks):
    """Phân phối chính xác của W+ = sum r_i * B_i, B_i ~ B(1; 0,5) độc lập.

    Hạng có thể là số bán nguyên (hạng trùng) nên nhân đôi để thành số nguyên.
    Trả về dict {w: P(W+ = w)}.
    Quy hoạch động: counts[s] = số tập con của các hạng có tổng (nhân đôi) bằng s.
    """
    doubled = [int(round(2 * r)) for r in ranks]
    counts = [1] + [0] * sum(doubled)
    for r in doubled:  # 0/1 knapsack DP: duyệt ngược để mỗi hạng chỉ dùng một lần
        for s in range(len(counts) - 1, r - 1, -1):
            counts[s] += counts[s - r]
    N = 2 ** len(ranks)
    return {s / 2: c / N
            for s, c in enumerate(counts) if c}


def exact_critical_region(dist, alternative, alpha):
    """Miền bác bỏ W_alpha cho W+ (rời rạc): mức thực tế <= alpha."""
    values = sorted(dist)
    lo, hi = None, None
    if alternative in ("less", "two-sided"):
        a = alpha / 2 if alternative == "two-sided" else alpha
        cum = 0.0
        for w in values:  # cộng dồn từ trái
            if cum + dist[w] > a + 1e-15:
                break
            cum += dist[w]
            lo = w
    if alternative in ("greater", "two-sided"):
        a = alpha / 2 if alternative == "two-sided" else alpha
        cum = 0.0
        for w in reversed(values):  # cộng dồn từ phải
            if cum + dist[w] > a + 1e-15:
                break
            cum += dist[w]
            hi = w
    return lo, hi


@dataclass
class WilcoxonResult:
    n_original: int
    n: int                      # số cặp sau khi bỏ d_i = 0
    d: list
    ranks: list
    tie_sizes: list
    w_plus: float
    w_minus: float
    alternative: str
    alpha: float
    method: str
    mean: float = 0.0
    var: float = 0.0
    k: float = None             # giá trị quan sát (xấp xỉ chuẩn)
    p_value: float = 0.0
    region: str = ""
    reject: bool = False
    table_region: str = ""      # cùng miền bác bỏ, viết theo kiểu bảng Wilcoxon (W⁻ hoặc W = min)
    w_table: float = None       # giá trị quan sát theo kiểu bảng
    notes: list = field(default_factory=list)

    def report(self, title="", conclusion_h0="", conclusion_h1=""):
        h0, h1 = ALT_TEXT[self.alternative]
        lines = []
        if title:
            lines.append(f"=== {title} ===")
        lines.append(f"Số cặp ban đầu: {self.n_original}; bỏ {self.n_original - self.n} cặp có d_i = 0 → n = {self.n}")
        lines.append("d_i      : " + "  ".join(fmt(x, 3) for x in self.d))
        lines.append("hạng |d_i|: " + "  ".join(fmt(r, 1) for r in self.ranks))
        if self.tie_sizes:
            lines.append(f"Nhóm hạng trùng (t): {self.tie_sizes}")
        lines.append(f"W+ = {fmt(self.w_plus, 2)};  W- = {fmt(self.w_minus, 2)};  W+ + W- = n(n+1)/2 = {fmt(self.n * (self.n + 1) / 2, 1)}")
        lines.append("- Cặp giả thuyết:  H0: " + h0 + ";  H1: " + h1)
        if self.method == "normal":
            lines.append("- Chọn thống kê:   Z = (W+ - n(n+1)/4) / sqrt(V[W+]) ~ N(0,1)  (n đủ lớn)")
            lines.append(f"  E[W+] = {fmt(self.mean, 3)};  V[W+] = n(n+1)(2n+1)/24 - Σ(t³-t)/48 = {fmt(self.var, 3)}")
            lines.append(f"- Giá trị quan sát: k = {fmt(self.k, 4)}")
            lines.append(f"- Miền bác bỏ:     W_α = {self.region}")
            in_w = "k ∈ W_α" if self.reject else "k ∉ W_α"
        else:
            lines.append("- Chọn thống kê:   W+ với phân phối chính xác dưới H0 (n nhỏ)")
            lines.append(f"- Giá trị quan sát: k = W+ = {fmt(self.w_plus, 2)}")
            lines.append(f"- Miền bác bỏ:     W_α = {self.region}")
            if self.table_region:
                lines.append(f"  Viết theo bảng Wilcoxon: {self.table_region}")
            in_w = "k ∈ W_α" if self.reject else "k ∉ W_α"
        lines.append(f"  (p-value {pfmt(self.p_value)}, α = {fmt(self.alpha, 3)})")
        if self.reject:
            lines.append(f"- {in_w} → bác bỏ H0 → chấp nhận H1. {conclusion_h1}".rstrip())
        else:
            lines.append(f"- {in_w} → chấp nhận H0 (chưa có cơ sở bác bỏ H0). {conclusion_h0}".rstrip())
        for note in self.notes:
            lines.append("  Lưu ý: " + note)
        return "\n".join(lines)


def wilcoxon_signed_rank(x, y=None, m0=0.0, alternative="two-sided", alpha=0.05,
                         method="auto", continuity=False):
    """Kiểm định Wilcoxon dấu-hạng.

    x, y        : hai dãy cặp cùng độ dài (d_i = x_i - y_i). Nếu y = None thì d_i = x_i - m0.
    alternative : "two-sided" (≠), "greater" (d > 0), "less" (d < 0).
    method      : "exact", "normal" hoặc "auto" (exact nếu n <= 20, như Slide 7).
    continuity  : hiệu chỉnh liên tục 0,5 cho xấp xỉ chuẩn.
    """
    if y is None:
        d_all = [xi - m0 for xi in x]
    else:
        if len(x) != len(y):
            raise ValueError("x và y phải cùng số phần tử (dữ liệu cặp)")
        d_all = [xi - yi for xi, yi in zip(x, y)]
    # làm tròn để tránh sai số dấu phẩy động kiểu 0.1 + 0.2
    d_all = [round(di, 10) for di in d_all]
    d = [di for di in d_all if di != 0]
    n = len(d)
    if n == 0:
        raise ValueError("Tất cả d_i = 0, không kiểm định được")

    ranks, tie_sizes = rank_with_ties([abs(di) for di in d])
    w_plus = sum(r for r, di in zip(ranks, d) if di > 0)
    w_minus = sum(r for r, di in zip(ranks, d) if di < 0)

    if method == "auto":
        method = "exact" if n <= 20 else "normal"

    res = WilcoxonResult(len(d_all), n, d, ranks, tie_sizes, w_plus, w_minus,
                         alternative, alpha, method)
    res.mean = n * (n + 1) / 4
    res.var = n * (n + 1) * (2 * n + 1) / 24 - sum(t ** 3 - t for t in tie_sizes) / 48

    if method == "exact":
        dist = exact_distribution(ranks)
        p_le = sum(p for w, p in dist.items() if w <= w_plus + 1e-9)
        p_ge = sum(p for w, p in dist.items() if w >= w_plus - 1e-9)
        if alternative == "greater":
            res.p_value = p_ge
        elif alternative == "less":
            res.p_value = p_le
        else:
            res.p_value = min(1.0, 2 * min(p_le, p_ge))
        lo, hi = exact_critical_region(dist, alternative, alpha)
        parts = []
        if lo is not None:
            parts.append(f"{{W+ ≤ {fmt(lo, 1)}}}")
        if hi is not None:
            parts.append(f"{{W+ ≥ {fmt(hi, 1)}}}")
        res.region = " ∪ ".join(parts) if parts else "∅ (n quá nhỏ, không thể bác bỏ ở mức α này)"
        res.reject = (lo is not None and w_plus <= lo + 1e-9) or (hi is not None and w_plus >= hi - 1e-9)
        # Cùng miền đó viết theo bảng tới hạn (phân phối W+ đối xứng quanh n(n+1)/4):
        total = n * (n + 1) / 2
        if alternative == "greater" and hi is not None:
            res.w_table = w_minus
            res.table_region = f"W⁻ = {fmt(w_minus, 1)}, W_α = {{W⁻ ≤ {fmt(total - hi, 1)}}}"
        elif alternative == "less" and lo is not None:
            res.w_table = w_plus
            res.table_region = f"W⁺ = {fmt(w_plus, 1)}, W_α = {{W⁺ ≤ {fmt(lo, 1)}}}"
        elif alternative == "two-sided" and lo is not None:
            res.w_table = min(w_plus, w_minus)
            res.table_region = f"W = min(W⁺, W⁻) = {fmt(res.w_table, 1)}, W_α = {{W ≤ {fmt(lo, 1)}}}"
        if tie_sizes:
            res.notes.append("có hạng trùng: phân phối chính xác tính theo đúng các hạng quan sát (hoán vị dấu).")
    elif method == "normal":
        diff = w_plus - res.mean
        if continuity and diff != 0:
            diff -= 0.5 * math.copysign(1, diff)
        res.k = diff / math.sqrt(res.var)
        res.region, in_region = normal_rejection_region(alternative, alpha)
        res.reject = in_region(res.k)
        if alternative == "greater":
            res.p_value = 1 - norm_cdf(res.k)
        elif alternative == "less":
            res.p_value = norm_cdf(res.k)
        else:
            res.p_value = 2 * (1 - norm_cdf(abs(res.k)))
        if n <= 20:
            res.notes.append("n ≤ 20: xấp xỉ chuẩn kém chính xác, nên dùng method='exact'.")
    else:
        raise ValueError("method phải là 'exact', 'normal' hoặc 'auto'")
    return res
