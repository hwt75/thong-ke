"""Kiểm tra nhanh bằng các giá trị tính tay (không dùng thư viện kiểm định nào).

Chạy:  python test_basic.py
"""
import sys
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

from core import rank_with_ties, norm_ppf, binom_cdf
from wilcoxon import exact_distribution, exact_critical_region, wilcoxon_signed_rank
from mcnemar import mcnemar


def check(name, cond):
    print(("OK   " if cond else "SAI  ") + name)
    assert cond, name


check("hạng trùng: [3,1,3,5] -> [2.5,1,2.5,4]", rank_with_ties([3, 1, 3, 5]) == ([2.5, 1.0, 2.5, 4.0], [2]))
check("u_0,975 = 1,96", abs(norm_ppf(0.975) - 1.959964) < 1e-5)
check("u_0,95 = 1,645", abs(norm_ppf(0.95) - 1.644854) < 1e-5)
# n = 3: 8 tập con của {1,2,3}, tổng 0,1,2,3,3,4,5,6
dist = exact_distribution([1, 2, 3])
check("phân phối W+ với n = 3", dist == {0: 1/8, 1: 1/8, 2: 1/8, 3: 2/8, 4: 1/8, 5: 1/8, 6: 1/8})
check("tổng xác suất = 1 (n = 15)", abs(sum(exact_distribution(range(1, 16)).values()) - 1) < 1e-12)
# Bảng giá trị tới hạn Wilcoxon: n = 10, một phía α = 0,05 → W ≤ 10 (tức W+ ≥ 45)
lo, hi = exact_critical_region(exact_distribution(range(1, 11)), "greater", 0.05)
check("tới hạn n = 10, một phía 0,05: W+ ≥ 45", hi == 45)
lo, hi = exact_critical_region(exact_distribution(range(1, 11)), "two-sided", 0.05)
check("tới hạn n = 10, hai phía 0,05: W+ ≤ 8 hoặc ≥ 47", (lo, hi) == (8, 47))
r = wilcoxon_signed_rank([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], alternative="greater", method="exact")
check("toàn d > 0, n = 10: p = 1/1024", abs(r.p_value - 1 / 1024) < 1e-15)
check("P(B ≤ 1), B ~ B(8; 0,5) = 9/256", abs(binom_cdf(1, 8) - 9 / 256) < 1e-15)
r = mcnemar(9, 1, 7, 3, method="exact")
check("McNemar chính xác b = 1, c = 7: p = 18/256", abs(r.p_value - 18 / 256) < 1e-15)
r = mcnemar(0, 23, 7, 0, method="z", correction=True)
check("McNemar Z có hiệu chỉnh b = 23, c = 7: k = 15/√30", abs(r.k - 15 / 30 ** 0.5) < 1e-12)
print("\nTất cả kiểm tra đều đúng.")
