# Bài tập cuối khoá IT5208: Wilcoxon Signed-Rank Test + McNemar's Test

Code Python tự cài đặt hai kiểm định. Không dùng hàm kiểm định có sẵn (`scipy.stats.wilcoxon`,
`statsmodels ... mcnemar`, ...). Chỉ cần `numpy` (ví dụ M1, mô phỏng) và `matplotlib` (vẽ biểu đồ).

## Cách chạy

```
python test_basic.py   # kiểm tra bằng các giá trị tính tay (vài giây)
python examples.py     # 6 ví dụ, in lời giải theo khung của vở [tr. 27]
python simulate.py     # mô phỏng sai lầm loại 1 và lực kiểm định, tạo power.png (~20 giây)
```

## Các file

| File | Nội dung |
| --- | --- |
| `core.py` | Φ(x) qua `math.erf`, phân vị u_p, nhị thức B(n; p), xếp hạng có hạng trùng, miền bác bỏ chuẩn |
| `wilcoxon.py` | `wilcoxon_signed_rank(x, y=None, m0=0, alternative, alpha, method)`: bản chính xác (quy hoạch động) và xấp xỉ chuẩn có hiệu chỉnh hạng trùng |
| `mcnemar.py` | `mcnemar(a, b, c, d, alternative, alpha, method, correction)` và `table_from_pairs`: bản Z và bản nhị thức chính xác |
| `examples.py` | 6 ví dụ W1–W3, M1–M3 |
| `simulate.py` | Kiểm chứng bằng Monte Carlo, so sánh Wilcoxon với t-test cặp |
| `test_basic.py` | Kiểm tra với giá trị tính tay, bảng giá trị tới hạn |

## 6 ví dụ

| # | Bối cảnh | Bản dùng | Điểm nhấn |
| --- | --- | --- | --- |
| W1 | Thời gian chạy code cũ/tối ưu, 10 input | Wilcoxon chính xác | Giải tay được trên slide (W+ = 52 ≥ 45) |
| W2 | Điểm 30 SV trước/sau ôn tập | Wilcoxon xấp xỉ chuẩn | Bỏ 7 cặp d = 0, ba nhóm hạng trùng |
| W3 | Thời gian phản hồi API so với 200 ms | Wilcoxon một mẫu, chính xác | Có ngoại lai: Wilcoxon bác bỏ H0, t-test [tr. 29] thì không |
| M1 | Logistic Regression và k-NN trên cùng 150 mẫu test | McNemar Z | Ứng dụng kinh điển trong ML |
| M2 | Thuốc giảm đau, cùng 400 bệnh nhân trước/sau | McNemar Z | Công thức hai tỷ lệ [tr. 35] dùng nhầm thì không phát hiện được |
| M3 | 20 SV đạt/trượt trước/sau khoá học | McNemar chính xác | b + c = 8: bản chính xác và xấp xỉ cho kết luận ngược nhau |

## Công thức chính

Wilcoxon: d_i = x_i − y_i, bỏ d_i = 0, xếp hạng |d_i|, W+ = tổng hạng của d_i > 0.
E[W+] = n(n+1)/4, V[W+] = n(n+1)(2n+1)/24 − Σ(t³ − t)/48, Z = (W+ − E[W+])/√V[W+] ~ N(0,1).

McNemar: chỉ dùng hai ô lệch b, c. Z = (b − c)/√(b + c) ~ N(0,1) (χ² = Z² ~ χ²(1)),
hiệu chỉnh liên tục (|b − c| − 1)/√(b + c); bản chính xác b ~ B(b + c; 0,5).
