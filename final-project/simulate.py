"""Kiểm chứng code bằng mô phỏng Monte Carlo (không cần hàm kiểm định có sẵn).

1. Sai lầm loại 1 [tr. 27]: khi H0 đúng, tỷ lệ bác bỏ phải ≈ α (bản chính xác: ≤ α).
2. Lực kiểm định 1 - β: so sánh Wilcoxon với t-test cặp [tr. 29] khi d có phân phối chuẩn
   và khi d có đuôi nặng (có ngoại lai).

Chạy:  python simulate.py      (khoảng 1–2 phút; tạo file power.png)
"""
import math
import numpy as np

from core import fmt
from wilcoxon import wilcoxon_signed_rank
from mcnemar import mcnemar

ALPHA = 0.05
T19_095 = 1.729          # t^{19}_{0,95}, bảng tra Student (n = 20)
rng = np.random.default_rng(2026)


def type1_wilcoxon(n, method, reps=4000):
    rej = 0
    for _ in range(reps):
        d = rng.normal(0, 1, n)       # H0 đúng: d đối xứng quanh 0
        rej += wilcoxon_signed_rank(list(d), alternative="two-sided", alpha=ALPHA, method=method).reject
    return rej / reps


def type1_mcnemar(n, p_change, method, reps=4000):
    rej = 0
    for _ in range(reps):
        # H0 đúng: mỗi cặp lệch là (1,0) hoặc (0,1) với cùng xác suất p_change/2
        u = rng.random(n)
        b = int((u < p_change / 2).sum())
        c = int(((u >= p_change / 2) & (u < p_change)).sum())
        if b + c == 0:
            continue
        if method == "z_raw":   # xấp xỉ chuẩn, không hiệu chỉnh liên tục
            r = mcnemar(0, b, c, n - b - c, alpha=ALPHA, method="z", correction=False)
        else:
            r = mcnemar(0, b, c, n - b - c, alpha=ALPHA, method=method)
        rej += r.reject
    return rej / reps


def t_test_greater(d):
    n = len(d)
    k = d.mean() / d.std(ddof=1) * math.sqrt(n)
    return k > T19_095


def power(shift, dist, reps=2000, n=20):
    rw = rt = 0
    for _ in range(reps):
        if dist == "chuẩn":
            d = rng.normal(0, 1, n)
        else:  # Student t(2): đuôi nặng, hay có ngoại lai
            d = rng.standard_t(2, n)
        d = d + shift
        rw += wilcoxon_signed_rank(list(d), alternative="greater", alpha=ALPHA, method="exact").reject
        rt += t_test_greater(d)
    return rw / reps, rt / reps


if __name__ == "__main__":
    print("1) Sai lầm loại 1 (α = 0,05) — tỷ lệ bác bỏ H0 khi H0 đúng")
    print(f"   Wilcoxon chính xác, n = 10 : {fmt(type1_wilcoxon(10, 'exact'), 4)}  (≤ 0,05 do phân phối rời rạc)")
    print(f"   Wilcoxon xấp xỉ,   n = 30 : {fmt(type1_wilcoxon(30, 'normal'), 4)}")
    print(f"   McNemar chính xác, n = 40 : {fmt(type1_mcnemar(40, 0.3, 'exact'), 4)}  (≤ 0,05, thận trọng)")
    print(f"   McNemar Z không hiệu chỉnh, n = 40 (b + c ≈ 12)  : "
          f"{fmt(type1_mcnemar(40, 0.3, 'z_raw'), 4)}  (chỉ là xấp xỉ)")

    print("\n2) Lực kiểm định 1 - β, n = 20, H1: trung vị d > 0")
    shifts = [0, 0.2, 0.4, 0.6, 0.8, 1.0]
    results = {}
    for dist in ("chuẩn", "đuôi nặng t(2)"):
        results[dist] = [power(s, dist) for s in shifts]
        print(f"   d ~ {dist}:")
        for s, (pw, pt) in zip(shifts, results[dist]):
            print(f"     dịch chuyển {fmt(s, 1)}: Wilcoxon {fmt(pw, 3)}   t-test {fmt(pt, 3)}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
        for ax, dist in zip(axes, results):
            ax.plot(shifts, [r[0] for r in results[dist]], "o-", label="Wilcoxon")
            ax.plot(shifts, [r[1] for r in results[dist]], "s--", label="t-test cặp")
            ax.axhline(ALPHA, color="gray", lw=0.8, ls=":")
            ax.set_title(f"d ~ {dist}, n = 20")
            ax.set_xlabel("Độ dịch chuyển của trung vị")
            ax.grid(alpha=0.3)
        axes[0].set_ylabel("Lực kiểm định 1 - β")
        axes[0].legend()
        fig.tight_layout()
        fig.savefig("power.png", dpi=150)
        print("\nĐã lưu biểu đồ power.png")
    except ImportError:
        print("\n(Không có matplotlib, bỏ qua vẽ biểu đồ)")
