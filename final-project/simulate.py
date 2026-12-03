"""Kiểm chứng code bằng mô phỏng Monte Carlo (Slide 19 và Slide 20).

1. Sai lầm loại I [tr. 27]: khi H0 đúng, tỷ lệ bác bỏ phải ≈ α (bản chính xác: ≤ α).
2. Lực kiểm định 1 - β: so sánh Wilcoxon với t-test cặp [tr. 29] khi d có phân phối chuẩn
   và khi d có đuôi nặng t(2) (hay có ngoại lai).

Toàn bộ dùng một bộ sinh số ngẫu nhiên seed = 2026 và chạy theo đúng thứ tự dưới đây,
nên lần nào chạy cũng ra đúng các con số trên slide.

Chạy:  python simulate.py      (khoảng 15–30 giây; tạo file power.png)
"""
import math
import sys

import numpy as np

from core import fmt
from wilcoxon import wilcoxon_signed_rank
from mcnemar import mcnemar

ALPHA = 0.05
SEED = 2026
T19_095 = 1.729          # t^{19}_{0,95}, bảng tra Student (n = 20)
REPS_TYPE1 = 4000
REPS_POWER = 2000
SHIFTS = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
DISTS = ("chuẩn", "t(2)")

# Số liệu đã đưa lên slide, để đối chiếu khi demo
SLIDE19 = {"w_exact": 0.0485, "w_normal": 0.0488, "m_exact": 0.0253, "m_zraw": 0.0387}  # 0,0387 = 155/4000 = 0,03875
SLIDE20 = {"chuẩn": [(0.046, 0.045), (0.205, 0.217), (0.513, 0.530), (0.804, 0.825), (0.961, 0.971), (0.996, 0.997)],
           "t(2)": [(0.042, 0.044), (0.144, 0.119), (0.343, 0.247), (0.553, 0.413), (0.738, 0.562), (0.863, 0.688)]}


def type1_wilcoxon(rng, n, method, reps=REPS_TYPE1, tick=None):
    rej = 0
    for _ in range(reps):
        d = rng.normal(0, 1, n)       # H0 đúng: d đối xứng quanh 0
        rej += wilcoxon_signed_rank(list(d), alternative="two-sided", alpha=ALPHA, method=method).reject
        if tick:
            tick()
    return rej / reps


def type1_mcnemar(rng, n, p_change, method, reps=REPS_TYPE1, tick=None):
    rej = 0
    for _ in range(reps):
        # H0 đúng: mỗi cặp lệch là (1,0) hoặc (0,1) với cùng xác suất p_change/2
        u = rng.random(n)
        b = int((u < p_change / 2).sum())
        c = int(((u >= p_change / 2) & (u < p_change)).sum())
        if tick:
            tick()
        if b + c == 0:
            continue
        if method == "z_raw":   # xấp xỉ chuẩn, không hiệu chỉnh liên tục
            r = mcnemar(0, b, c, n - b - c, alpha=ALPHA, method="z", correction=False)
        else:
            r = mcnemar(0, b, c, n - b - c, alpha=ALPHA, method=method)
        rej += r.reject
    return rej / reps


def t_test_greater(d):
    """t-test một phía cho trung bình của d (kiểm định kỳ vọng, trường hợp 2 [tr. 29])."""
    n = len(d)
    k = d.mean() / d.std(ddof=1) * math.sqrt(n)
    return k > T19_095


def power(rng, shift, dist, reps=REPS_POWER, n=20, tick=None):
    rw = rt = 0
    for _ in range(reps):
        if dist == "chuẩn":
            d = rng.normal(0, 1, n)
        else:  # Student t(2): đuôi nặng, hay có ngoại lai
            d = rng.standard_t(2, n)
        d = d + shift
        rw += wilcoxon_signed_rank(list(d), alternative="greater", alpha=ALPHA, method="exact").reject
        rt += t_test_greater(d)
        if tick:
            tick()
    return rw / reps, rt / reps


TOTAL_STEPS = 4 * REPS_TYPE1 + len(DISTS) * len(SHIFTS) * REPS_POWER


def run_all(tick=None):
    """Chạy cả hai phần theo đúng thứ tự (để khớp số liệu trên slide). Trả về dict kết quả."""
    rng = np.random.default_rng(SEED)
    res = {
        "w_exact": type1_wilcoxon(rng, 10, "exact", tick=tick),
        "w_normal": type1_wilcoxon(rng, 30, "normal", tick=tick),
        "m_exact": type1_mcnemar(rng, 40, 0.3, "exact", tick=tick),
        "m_zraw": type1_mcnemar(rng, 40, 0.3, "z_raw", tick=tick),
        "power": {},
    }
    for dist in DISTS:
        res["power"][dist] = [power(rng, s, dist, tick=tick) for s in SHIFTS]
    return res


def _r3(v, nd=3):
    return fmt(v, nd, True).replace(",", ".")


def plot_power(results, path="power.png"):
    """Vẽ lại đồ thị Slide 20. Trả về đường dẫn file, hoặc None nếu không có matplotlib."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    import logging
    from matplotlib import font_manager
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    have = {f.name for f in font_manager.fontManager.ttflist}
    family = [f for f in ("Segoe UI", "Arial", "DejaVu Sans") if f in have] or ["sans-serif"]
    ORANGE, NAVY, BG, GRID, SOFT = "#A8520F", "#14213D", "#F7F6F1", "#E3E0D6", "#4A5568"
    plt.rcParams.update({
        "font.family": family, "mathtext.fontset": "stix",
        "axes.facecolor": BG, "figure.facecolor": BG, "axes.edgecolor": "#C9C5B8",
        "axes.labelcolor": SOFT, "xtick.color": NAVY, "ytick.color": NAVY,
    })
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), sharey=True)
    titles = {"chuẩn": r"$\bf{Normal:}$  $d \sim \mathcal{N}(\Delta, 1)$  $(n = 20)$",
              "t(2)": r"$\bf{Heavy}$-$\bf{Tailed:}$  $d \sim \Delta + t(2)$  $(n = 20)$"}
    for ax, dist in zip(axes, DISTS):
        pw = [r[0] for r in results["power"][dist]]
        pt = [r[1] for r in results["power"][dist]]
        ax.plot(SHIFTS, pw, "o-", color=ORANGE, lw=2.6, ms=8, label="Wilcoxon signed-rank", zorder=3)
        ax.plot(SHIFTS, pt, "s--", color=NAVY, lw=2.4, ms=8, label="Paired t-test", zorder=3)
        ax.axhline(ALPHA, color="#9AA0AA", lw=1, ls=":")
        ax.set_title(titles[dist], color=NAVY, fontsize=13)
        ax.set_xlabel(r"Location Shift  $\Delta$", fontsize=12)
        ax.set_xticks(SHIFTS)
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.grid(color=GRID, lw=0.8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        if dist == "t(2)":
            i = SHIFTS.index(0.8)
            ax.plot([0.8, 0.8], [pt[i], pw[i]], ":", color=ORANGE, lw=2)
            ax.annotate(f"Δ = 0.8:\n{_r3(pw[i])} vs {_r3(pt[i])}\n(+{_r3((pw[i] - pt[i]) * 100, 1)}% Power)",
                        xy=(0.8, pw[i]), xytext=(0.15, 0.80), color=ORANGE, fontsize=10, fontweight="bold",
                        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=ORANGE),
                        arrowprops=dict(arrowstyle="->", color=ORANGE, connectionstyle="arc3,rad=-0.15"))
        else:
            ax.annotate(rf"$\Delta = 0$: Power $= \alpha \approx {_r3(pw[0])}$", xy=(0, pw[0]), xytext=(0.18, 0.08),
                        color=SOFT, fontsize=10, arrowprops=dict(arrowstyle="->", color=SOFT))
    axes[0].set_ylabel(r"Statistical Power  $(1 - \beta)$", fontsize=12)
    axes[0].legend(frameon=False, fontsize=11, loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)
    return path


class Progress:
    """Thanh tiến trình đơn giản trên một dòng."""

    def __init__(self, total, width=40):
        self.total, self.width, self.done, self.last = total, width, 0, -1

    def __call__(self):
        self.done += 1
        pct = self.done * 100 // self.total
        if pct != self.last:
            self.last = pct
            fill = self.width * self.done // self.total
            sys.stdout.write(f"\r   [{'█' * fill}{'·' * (self.width - fill)}] {pct:3d}%")
            sys.stdout.flush()
            if self.done == self.total:
                sys.stdout.write("\n")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(f"Mô phỏng Monte Carlo, seed = {SEED} ...")
    r = run_all(Progress(TOTAL_STEPS))
    print("\n1) Sai lầm loại I (α = 0,05, 4.000 lần lặp) — tỷ lệ bác bỏ H0 khi H0 đúng   [Slide 19]")
    print(f"   Wilcoxon chính xác, n = 10        : {fmt(r['w_exact'], 4, True)} = {round(r['w_exact'] * REPS_TYPE1)}/4000  (≤ 0,05 do phân phối rời rạc)")
    print(f"   Wilcoxon xấp xỉ chuẩn, n = 30     : {fmt(r['w_normal'], 4, True)} = {round(r['w_normal'] * REPS_TYPE1)}/4000")
    print(f"   McNemar nhị thức chính xác, n = 40: {fmt(r['m_exact'], 4, True)} = {round(r['m_exact'] * REPS_TYPE1)}/4000  (≤ 0,05, thận trọng)")
    print(f"   McNemar Z không hiệu chỉnh, n = 40: {fmt(r['m_zraw'], 4, True)} = {round(r['m_zraw'] * REPS_TYPE1)}/4000  (chỉ là xấp xỉ)")
    print("\n2) Lực kiểm định 1 - β, n = 20, H1: Md > 0, 2.000 mẫu mỗi điểm   [Slide 20]")
    print("   Độ dịch Δ   Chuẩn: Wilc.  Chuẩn: t-test   t(2): Wilc.  t(2): t-test")
    for i, s in enumerate(SHIFTS):
        (wn, tn), (wt, tt) = r["power"]["chuẩn"][i], r["power"]["t(2)"][i]
        print(f"   {fmt(float(s), 1, True):>7}   {fmt(wn, 3, True):>12}  {fmt(tn, 3, True):>13}  {fmt(wt, 3, True):>12}  {fmt(tt, 3, True):>12}")
    path = plot_power(r)
    print(f"\nĐã lưu biểu đồ {path}" if path else "\n(Không có matplotlib, bỏ qua vẽ biểu đồ)")
