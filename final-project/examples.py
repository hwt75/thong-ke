"""6 ví dụ (3 Wilcoxon + 3 McNemar) cho bài tập cuối khoá IT5208.

Chạy:  python examples.py
Mỗi ví dụ in lời giải theo khung của vở [tr. 27]:
  Cặp giả thuyết → Chọn thống kê → Giá trị quan sát k → Miền bác bỏ W_α → Kết luận.
"""
import math
import numpy as np

from core import fmt, norm_ppf
from wilcoxon import wilcoxon_signed_rank
from mcnemar import mcnemar, table_from_pairs


def line():
    print("\n" + "-" * 78 + "\n")


# ---------------------------------------------------------------------------
# W1. Thời gian chạy code cũ và code tối ưu trên 10 bộ input (n nhỏ → chính xác)
# ---------------------------------------------------------------------------
def example_w1():
    old = [125, 140, 98, 210, 160, 175, 132, 188, 149, 201]   # ms, phiên bản cũ
    new = [118, 131, 101, 190, 148, 170, 121, 175, 150, 182]   # ms, phiên bản tối ưu
    print("W1. Thời gian chạy (ms) của cùng 10 bộ input trên code cũ (X) và code tối ưu (Y).")
    print("    Với α = 0,05, code tối ưu có chạy nhanh hơn không?")
    print("    X:", old)
    print("    Y:", new)
    r = wilcoxon_signed_rank(old, new, alternative="greater", alpha=0.05, method="exact")
    print(r.report(conclusion_h1="Code tối ưu chạy nhanh hơn.",
                   conclusion_h0="Chưa có cơ sở nói code tối ưu nhanh hơn."))
    return r


# ---------------------------------------------------------------------------
# W2. Điểm 30 SV trước/sau buổi ôn tập (có d_i = 0 và hạng trùng → xấp xỉ chuẩn)
# ---------------------------------------------------------------------------
def example_w2():
    before = [5.0, 6.5, 3.5, 8.0, 7.0, 5.5, 5.5, 6.5, 5.5, 5.5, 7.0, 6.5, 6.0, 6.0, 6.0,
              5.0, 5.5, 6.5, 6.0, 4.0, 5.5, 7.0, 5.5, 6.0, 7.0, 8.5, 5.0, 8.0, 4.5, 6.0]
    after = [4.5, 8.0, 4.5, 9.5, 6.5, 6.5, 5.5, 6.5, 6.5, 6.5, 7.5, 6.5, 5.5, 7.5, 7.0,
             6.0, 7.5, 6.0, 8.5, 7.0, 7.0, 8.0, 5.5, 7.0, 7.0, 9.0, 5.0, 8.5, 6.0, 6.0]
    print("W2. Điểm bài kiểm tra của 30 SV trước (Y) và sau (X) buổi ôn tập (thang 10, bước 0,5).")
    print("    Với α = 0,05, buổi ôn tập có làm điểm tăng không?")
    r = wilcoxon_signed_rank(after, before, alternative="greater", alpha=0.05, method="normal")
    print(r.report(conclusion_h1="Buổi ôn tập làm điểm tăng.",
                   conclusion_h0="Chưa có cơ sở nói điểm tăng."))
    return r


# ---------------------------------------------------------------------------
# W3. Một mẫu: thời gian phản hồi server so với mốc 200 ms, có ngoại lai
# ---------------------------------------------------------------------------
T_TABLE = {13: {0.95: 1.771, 0.975: 2.160}, 14: {0.95: 1.761, 0.975: 2.145}}   # bảng tra Student, t^{(n-1)}_p


def example_w3():
    times = [213, 207, 225, 218, 231, 204, 222, 216, 209, 236, 228, 211, 40, 198, 219]
    m0 = 200
    print("W3. 15 lần đo thời gian phản hồi (ms) của một API. Một lần trúng cache chỉ mất 40 ms.")
    print(f"    Với α = 0,05, thời gian phản hồi điển hình có vượt {m0} ms không?")
    print("    Dữ liệu:", times)
    r = wilcoxon_signed_rank(times, m0=m0, alternative="greater", alpha=0.05, method="exact")
    print(r.report(conclusion_h1=f"Thời gian phản hồi điển hình vượt {m0} ms.",
                   conclusion_h0=f"Chưa có cơ sở nói vượt {m0} ms."))

    # So sánh: kiểm định kỳ vọng một mẫu, σ chưa biết, n < 30 [tr. 29]
    n = len(times)
    xbar = sum(times) / n
    s = math.sqrt(sum((x - xbar) ** 2 for x in times) / (n - 1))
    k = (xbar - m0) / s * math.sqrt(n)
    t_crit = T_TABLE[n - 1][0.95]
    print("\n  Đối chiếu – kiểm định kỳ vọng một mẫu, trường hợp 2 [tr. 29]:")
    print(f"  x̄ = {fmt(xbar, 3)}; s = {fmt(s, 3)}; k = (x̄ - {m0})/s · √n = {fmt(k, 4)}")
    print(f"  W_α = (t^{{{n - 1}}}_{{0,95}}; +∞) = ({fmt(t_crit, 3)}; +∞) → "
          + ("k ∈ W_α → bác bỏ H0" if k > t_crit else "k ∉ W_α → chấp nhận H0"))
    print("  → Một giá trị ngoại lai kéo x̄ xuống và làm s rất lớn, nên t-test không phát hiện được;")
    print("    Wilcoxon chỉ dùng hạng nên ít bị ảnh hưởng bởi ngoại lai.")
    return r


# ---------------------------------------------------------------------------
# M1. So sánh hai mô hình phân loại trên cùng tập test (ứng dụng kinh điển trong ML)
# ---------------------------------------------------------------------------
def _make_data(rng, n):
    X = rng.normal(0, 1, (n, 2))
    y = ((0.6 * X[:, 0] ** 2 + X[:, 1]) > 0.3).astype(int)   # biên quyết định cong
    flip = rng.random(n) < 0.08                               # 8% nhãn nhiễu
    y[flip] = 1 - y[flip]
    return X, y


def _logistic_fit(X, y, lr=0.1, iters=3000):
    Xb = np.c_[np.ones(len(X)), X]
    w = np.zeros(Xb.shape[1])
    for _ in range(iters):  # gradient descent cho log-likelihood (MLE, [tr. 21])
        p = 1 / (1 + np.exp(-Xb @ w))
        w -= lr * Xb.T @ (p - y) / len(y)
    return w


def _logistic_predict(w, X):
    return (np.c_[np.ones(len(X)), X] @ w > 0).astype(int)


def _knn_predict(Xtr, ytr, X, k=7):
    dist = ((X[:, None, :] - Xtr[None, :, :]) ** 2).sum(-1)
    idx = np.argsort(dist, axis=1)[:, :k]
    return (ytr[idx].mean(axis=1) > 0.5).astype(int)


def train_m1(seed=2026):
    """Huấn luyện 2 mô hình trên 300 mẫu, dự đoán 150 mẫu test.
    Trả về (correct_lr, correct_knn): vector 0/1, 1 = mô hình dự đoán đúng mẫu đó."""
    rng = np.random.default_rng(seed)
    Xtr, ytr = _make_data(rng, 300)
    Xte, yte = _make_data(rng, 150)
    w = _logistic_fit(Xtr, ytr)
    correct_lr = (_logistic_predict(w, Xte) == yte).astype(int)
    correct_knn = (_knn_predict(Xtr, ytr, Xte) == yte).astype(int)
    return correct_lr, correct_knn


def example_m1(seed=2026):
    correct_lr, correct_knn = train_m1(seed)
    print("M1. Hai mô hình cùng dự đoán 150 mẫu test: Logistic Regression (lần 1) và k-NN, k = 7 (lần 2).")
    print(f"    Độ chính xác: LR = {fmt(correct_lr.mean(), 3)}, k-NN = {fmt(correct_knn.mean(), 3)}.")
    print("    Với α = 0,05, độ chính xác hai mô hình có khác nhau không? (1 = dự đoán đúng)")
    a, b, c, d = table_from_pairs(correct_lr, correct_knn)
    r = mcnemar(a, b, c, d, alternative="two-sided", alpha=0.05, method="z", correction=True)
    print(r.report(labels=("LR", "kNN"),
                   conclusion_h1="Độ chính xác hai mô hình khác nhau (k-NN tốt hơn vì b < c).",
                   conclusion_h0="Chưa có cơ sở nói hai mô hình khác nhau."))
    return r


# ---------------------------------------------------------------------------
# M2. Bài thuốc giảm đau [tr. 35] viết lại ở dạng cặp: cùng 400 người, trước/sau dùng thuốc
# ---------------------------------------------------------------------------
def example_m2():
    # Lần 1: chưa dùng thuốc; Lần 2: đã dùng thuốc; 1 = lên cơn đau
    a, b, c, d = 40, 23, 7, 330
    alpha = 0.025
    print("M2. Theo dõi CÙNG 400 bệnh nhân: tháng chưa dùng thuốc có 63 người lên cơn đau,")
    print("    tháng dùng thuốc có 47 người. Với α = 0,025, thuốc có giảm tỷ lệ lên cơn đau không?")
    r = mcnemar(a, b, c, d, alternative="greater", alpha=alpha, method="z", correction=True)
    print(r.report(labels=("Trước", "Sau"),
                   conclusion_h1="Thuốc làm giảm tỷ lệ lên cơn đau.",
                   conclusion_h0="Chưa có cơ sở nói thuốc làm giảm tỷ lệ."))

    # Đối chiếu: dùng nhầm kiểm định hai tỷ lệ độc lập [tr. 35]
    n1 = n2 = a + b + c + d
    m1, m2 = a + b, a + c
    f1, f2 = m1 / n1, m2 / n2
    fbar = (m1 + m2) / (n1 + n2)
    k = (f1 - f2) / math.sqrt(fbar * (1 - fbar) * (1 / n1 + 1 / n2))
    u = norm_ppf(1 - alpha)
    print("\n  Đối chiếu – nếu dùng nhầm kiểm định hai tỷ lệ cho hai mẫu ĐỘC LẬP [tr. 35]:")
    print(f"  f1 = {fmt(f1)}; f2 = {fmt(f2)}; f̄ = {fmt(fbar)}; k = (f1 - f2)/√(f̄(1-f̄)(1/n1+1/n2)) = {fmt(k, 4)}")
    print(f"  W_α = (u_{{0,975}}; +∞) = ({fmt(u, 3)}; +∞) → "
          + ("k ∈ W_α → bác bỏ H0" if k > u else "k ∉ W_α → chấp nhận H0"))
    print("  → Công thức [tr. 35] bỏ qua việc 2 lần đo là của cùng một người, nên phương sai bị ước")
    print("    lượng quá lớn và không phát hiện được hiệu quả. McNemar chỉ dùng các cặp thay đổi (b, c).")
    return r


# ---------------------------------------------------------------------------
# M3. 20 SV đạt/trượt bài thi thử trước/sau khoá học, b + c = 8 nhỏ → dùng bản chính xác
# ---------------------------------------------------------------------------
def example_m3():
    # Lần 1: trước khoá học; Lần 2: sau khoá học; 1 = đạt
    a, b, c, d = 9, 1, 7, 3
    print("M3. 20 SV thi thử trước và sau khoá học: 9 SV đạt cả hai lần, 3 SV trượt cả hai,")
    print("    1 SV đạt trước nhưng trượt sau, 7 SV trượt trước nhưng đạt sau.")
    print("    Với α = 0,05, tỷ lệ đạt trước và sau khoá học có khác nhau không?")
    r = mcnemar(a, b, c, d, alternative="two-sided", alpha=0.05, method="exact")
    print(r.report(labels=("Trước", "Sau"),
                   conclusion_h1="Tỷ lệ đạt thay đổi sau khoá học.",
                   conclusion_h0="Chưa đủ cơ sở nói tỷ lệ đạt thay đổi (mẫu quá nhỏ)."))
    print(f"  Tính tay p-value theo công thức Bernoulli [tr. 6–7]: B ~ B(8; 0,5)")
    print(f"  p = 2·P(B ≤ 1) = 2·(C_8^0 + C_8^1)/2^8 = 2·9/256 = {fmt(2 * 9 / 256, 4)}")

    rz = mcnemar(a, b, c, d, alternative="two-sided", alpha=0.05, method="z", correction=False)
    print("\n  Đối chiếu – nếu dùng xấp xỉ chuẩn không hiệu chỉnh:")
    print(f"  k = (b - c)/√(b + c) = {fmt(rz.k, 4)}; W_α = {rz.region} → "
          + ("k ∈ W_α → bác bỏ H0" if rz.reject else "k ∉ W_α → chấp nhận H0"))
    print("  → Hai cách cho kết luận ngược nhau. Khi b + c nhỏ, xấp xỉ chuẩn không đáng tin,")
    print("    phải dùng bản chính xác.")
    return r


if __name__ == "__main__":
    try:
        import sys
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for f in (example_w1, example_w2, example_w3, example_m1, example_m2, example_m3):
        f()
        line()
