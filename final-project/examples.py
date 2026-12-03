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
# W2. Điểm hài lòng 12 người dùng trước/sau cập nhật giao diện (có d_i = 0, hạng trùng)
# ---------------------------------------------------------------------------
W2_BEFORE = [6, 5, 7, 4, 8, 6, 5, 7, 6, 4, 7, 5]     # X: trước cập nhật (thang 1–10)
W2_AFTER = [8, 7, 7, 6, 7, 8, 6, 9, 6, 7, 8, 8]      # Y: sau cập nhật


def example_w2():
    print("W2. Điểm hài lòng (1–10) của 12 người dùng trước (X) và sau (Y) khi cập nhật giao diện.")
    print("    Với α = 0,05 (hai phía), điểm hài lòng có thay đổi không?  (d_i = y_i − x_i)")
    print("    X:", W2_BEFORE)
    print("    Y:", W2_AFTER)
    r = wilcoxon_signed_rank(W2_AFTER, W2_BEFORE, alternative="two-sided", alpha=0.05, method="exact")
    print(r.report(conclusion_h1="Điểm hài lòng thay đổi (tăng lên).",
                   conclusion_h0="Chưa có cơ sở nói điểm hài lòng thay đổi."))
    print("  Bảng Wilcoxon thông thường (không có hạng trùng), n = 10, hai phía α = 0,05: W ≤ 8.")
    print("  Vì W = 2 ≤ 8 nên tra bảng cũng cho cùng kết luận.")
    return r


# ---------------------------------------------------------------------------
# W3. Độ trễ 25 yêu cầu API trước/sau khi bật Redis Cache (n > 20 → xấp xỉ chuẩn)
# ---------------------------------------------------------------------------
W3_BEFORE = [236, 190, 176, 200, 182, 194, 195, 253, 198, 245, 215, 231, 159,
             242, 193, 161, 221, 218, 187, 186, 208, 168, 232, 240, 241]   # X: ms, chưa bật cache
W3_AFTER = [229, 205, 166, 208, 138, 158, 200, 241, 195, 247, 185, 204, 147,
            262, 176, 183, 239, 193, 199, 138, 175, 128, 210, 226, 236]    # Y: ms, đã bật cache


def example_w3():
    print("W3. Độ trễ (ms) của 25 yêu cầu API trước (X) và sau (Y) khi bật Redis Cache.")
    print("    Với α = 0,05 (hai phía), độ trễ có thay đổi không?  (d_i = x_i − y_i)")
    print("    X:", W3_BEFORE)
    print("    Y:", W3_AFTER)
    r = wilcoxon_signed_rank(W3_BEFORE, W3_AFTER, alternative="two-sided", alpha=0.05, method="auto")
    print(r.report(conclusion_h1="Độ trễ API thay đổi (giảm vì W+ > E[W+]).",
                   conclusion_h0="Chưa có cơ sở nói độ trễ thay đổi."))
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
    print(f"  Dạng χ²: χ² = (|b − c| − 1)²/(b + c) = {fmt(r.k ** 2, 3)} > χ²(0,05; 1) = 3,841 → cùng kết luận.")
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
