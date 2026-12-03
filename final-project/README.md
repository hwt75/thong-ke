# Bài tập cuối khoá IT5208: Wilcoxon Signed-Rank Test + McNemar's Test

Code Python tự cài đặt hai kiểm định. Không dùng hàm kiểm định có sẵn (`scipy.stats.wilcoxon`,
`statsmodels ... mcnemar`, ...). Chỉ cần `numpy` (ví dụ M1, mô phỏng) và `matplotlib` (vẽ biểu đồ).

## Cách chạy

Cần Python 3.8 trở lên, `numpy` và `matplotlib` (`pip install numpy matplotlib`). Mở cmd hoặc
PowerShell trong thư mục này (`cd /d F:\thong-ke\final-project`), rồi:

```
python demo.py          # menu demo, mỗi mục ứng với một slide
python demo.py k        # chạy cả kịch bản 7 bước theo thứ tự slide, Enter để sang bước tiếp
python test_basic.py    # 11 phép kiểm tra bằng giá trị tính tay
python examples.py      # in đầy đủ lời giải 6 ví dụ theo khung 5 bước [tr. 27]
python simulate.py      # mô phỏng Slide 20, vẽ lại power.png (~15–30 giây)
```

Thêm `--nhanh` để không dừng chờ Enter, `--khongmau` nếu terminal hiện ký tự lạ thay cho màu.

## Kịch bản demo (`python demo.py k`)

| Bước | Slide | Nội dung |
| --- | --- | --- |
| 1 | 10 | W1 giải từng bước, vẽ phân phối chính xác của W+, miền {W⁻ ≤ 10}, quan sát W⁻ = 3 |
| 2 | 11 | W2 12 người dùng: loại d = 0, hạng trùng, W = min(W⁺, W⁻) = 2 |
| 3 | 12 | W3 25 yêu cầu API (Redis): n > 20 nên xấp xỉ chuẩn, Z = 2,301, p = 0,0214 |
| 4 | 16 | Huấn luyện Logistic Regression và k-NN, bảng 2×2, McNemar Z và χ² = 16,690 |
| 5 | 17–18 | M2 McNemar so với công thức hai tỷ lệ dùng nhầm; M3 phân phối B(8; 0,5), bản chính xác và Z |
| 6 | 20 | Mô phỏng Monte Carlo seed 2026, bảng Type I, bảng power và đồ thị power.png |
| 7 | 21 | 11 phép kiểm tra tự động, không dùng scipy/statsmodels |
| 8 | — | (chỉ trong menu) Tự nhập số liệu bất kỳ, Wilcoxon hoặc McNemar |

## Các file

| File | Nội dung |
| --- | --- |
| `core.py` | Φ(x) qua `math.erf`, phân vị u_p, nhị thức B(n; p), xếp hạng có hạng trùng, miền bác bỏ chuẩn |
| `wilcoxon.py` | `wilcoxon_signed_rank(x, y=None, m0=0, alternative, alpha, method)`: bản chính xác (quy hoạch động) và xấp xỉ chuẩn có hiệu chỉnh hạng trùng |
| `mcnemar.py` | `mcnemar(a, b, c, d, alternative, alpha, method, correction)` và `table_from_pairs`: bản Z và bản nhị thức chính xác |
| `examples.py` | 6 ví dụ W1–W3, M1–M3 |
| `simulate.py` | Kiểm chứng bằng Monte Carlo: sai lầm loại I, lực kiểm định Wilcoxon so với t-test cặp |
| `test_basic.py` | Kiểm tra với giá trị tính tay, bảng giá trị tới hạn |
| `demo.py` | Demo trình chiếu theo thứ tự slide, có chế độ tự nhập số liệu |

## 6 ví dụ

| # | Bối cảnh | Bản dùng | Điểm nhấn |
| --- | --- | --- | --- |
| W1 | Thời gian chạy code cũ/tối ưu, 10 input | Wilcoxon chính xác, một phía | W⁻ = 3 ≤ 10 (bảng), W+ = 52 ≥ 45 |
| W2 | Điểm hài lòng 12 người dùng trước/sau | Wilcoxon chính xác, hai phía | Có d = 0 và hạng trùng; W = 2 ≤ 8 (bảng) |
| W3 | Độ trễ 25 yêu cầu API trước/sau Redis | Wilcoxon xấp xỉ chuẩn (n > 20) | Hạng trùng t = 2, 2, 3; Z = 2,301; p = 0,0214 |
| M1 | Logistic Regression và k-NN trên cùng 150 mẫu test | McNemar Z / χ² | Ứng dụng kinh điển trong ML |
| M2 | Thuốc giảm đau, cùng 400 bệnh nhân trước/sau | McNemar Z | Công thức hai tỷ lệ [tr. 35] dùng nhầm thì không phát hiện được |
| M3 | 20 SV đạt/trượt trước/sau khoá học | McNemar chính xác | b + c = 8: bản chính xác và xấp xỉ cho kết luận ngược nhau |

Quy tắc chọn bản: Wilcoxon chính xác khi n ≤ 20, xấp xỉ chuẩn khi n > 20; McNemar chính xác khi b + c < 25.

## Công thức chính

Wilcoxon: d_i = x_i − y_i, bỏ d_i = 0, xếp hạng |d_i|, W+ = tổng hạng của d_i > 0.
E[W+] = n(n+1)/4, V[W+] = n(n+1)(2n+1)/24 − Σ(t³ − t)/48, Z = (W+ − E[W+])/√V[W+] ~ N(0,1).

McNemar: chỉ dùng hai ô lệch b, c. Z = (b − c)/√(b + c) ~ N(0,1) (χ² = Z² ~ χ²(1)),
hiệu chỉnh liên tục (|b − c| − 1)/√(b + c); bản chính xác b ~ B(b + c; 0,5).
