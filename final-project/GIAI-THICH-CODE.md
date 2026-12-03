---
title: "Giải thích code và cách demo"
subtitle: "Wilcoxon Signed-Rank & McNemar · Nhóm 2 · IT5208"
lang: vi
---

# 1. Tổng quan thư mục `final-project`

| File | Số dòng | Vai trò | Ứng với slide |
| --- | --- | --- | --- |
| `core.py` | ~120 | Hàm nền: phân phối chuẩn, nhị thức, xếp hạng có hạng trùng, in số | 18 |
| `wilcoxon.py` | ~190 | Kiểm định Wilcoxon: bản chính xác (quy hoạch động) và bản xấp xỉ chuẩn | 6, 7, 8, 18 |
| `mcnemar.py` | ~160 | Kiểm định McNemar: bản Z (có/không hiệu chỉnh) và bản nhị thức chính xác | 12, 13 |
| `examples.py` | ~200 | 6 ví dụ W1–W3, M1–M3, in lời giải theo khung 5 bước | 9, 10, 14, 15, 16 |
| `simulate.py` | ~200 | Mô phỏng Monte Carlo: sai lầm loại I và lực kiểm định, vẽ `power.png` | 19, 20 |
| `test_basic.py` | ~40 | 11 phép kiểm tra so với kết quả tính tay | 18 |
| `demo.py` | ~450 | Chương trình demo khi thuyết trình: menu, kịch bản 6 bước, tự nhập số liệu | 21 |
| `power.png` | | Đồ thị lực kiểm định (do `simulate.py` vẽ) | 20 |
| `README.md`, `HUONG-DAN-DEMO.md`, file này | | Hướng dẫn | |

**Quan hệ giữa các file.** Mũi tên đọc là “dùng hàm của”:

```
demo.py ──► examples.py ──► wilcoxon.py ──► core.py
   │            │         └► mcnemar.py ──► core.py
   ├──► simulate.py ──► wilcoxon.py, mcnemar.py, core.py
   └──► test_basic.py (chạy như chương trình con)
```

**Thư viện dùng.** Ba file lõi `core.py`, `wilcoxon.py`, `mcnemar.py` chỉ `import math` (và `dataclasses`
để khai báo kiểu kết quả), đúng như Slide 18 ghi. `numpy` chỉ dùng để sinh dữ liệu ngẫu nhiên (M1 và mô
phỏng) và cài hai mô hình ML ở M1; `matplotlib` chỉ để vẽ `power.png`. Không dùng bất kỳ hàm kiểm định
có sẵn nào (`scipy.stats.wilcoxon`, `statsmodels ... mcnemar`, ...), đúng yêu cầu đề bài.

# 2. Cách demo chi tiết

## 2.1. Chuẩn bị trước buổi thuyết trình

1. Mở **cmd** hoặc **Windows Terminal**, chuyển vào thư mục code:
   `cd /d F:\thong-ke\final-project`
2. Kiểm tra thư viện (máy đã có thì bỏ qua): `pip install numpy matplotlib`
3. Chạy thử toàn bộ không dừng: `python demo.py k --nhanh`. Mất khoảng 30 giây, cuối cùng hiện dòng
   “Hết kịch bản demo”.
4. Phóng to chữ terminal (Ctrl + lăn chuột), để cửa sổ rộng ít nhất 100 cột. Nếu thấy ký tự lạ kiểu
   `←[32m` thay vì màu, thêm `--khongmau` vào cuối lệnh.

## 2.2. Kịch bản khi thuyết trình: `python demo.py k`

Chương trình chạy 6 bước theo thứ tự slide. Trong mỗi bước, mỗi lần nhấn **Enter** hiện thêm một phần,
để người nói kịp giải thích. Tổng thời gian khoảng 4–5 phút.

| Bước | Slide | Màn hình hiện gì | Nói gì |
| --- | --- | --- | --- |
| 1 | 18 | 11 dòng ✔ và “Tất cả kiểm tra đều đúng” | Code tự cài, được kiểm tra bằng các giá trị tính tay và bảng giá trị tới hạn. |
| 2 | 9 | Bảng d, hạng (đỏ là d âm); W+ = 55 − (2 + 1) = 52; biểu đồ phân phối của W+ với miền bác bỏ màu cam và mũi tên ▲ ở 52 | Dưới H0 có 2¹⁰ = 1024 cách gán dấu như nhau. Chỉ 5 cách cho W+ ≥ 52, nên p = 5/1024 = 0,0049 < 0,05, bác bỏ H0. |
| 3 | 10 | W2: n = 23, t = (7, 8, 5), V = 1061, k = 3,745. W3: Wilcoxon bác bỏ, t-test chấp nhận. Enter thêm: bỏ giá trị 40 ms thì t-test mới bác bỏ | Chỉ một ngoại lai làm t-test mất tác dụng; Wilcoxon chỉ nhìn hạng nên vẫn đúng. |
| 4 | 14 | Huấn luyện 2 mô hình (~0,03 giây); hai dòng ●/○ là kết quả đúng/sai của 40 mẫu đầu, dòng dưới đánh dấu b, c; bảng 2×2; k = −4,085 | Mỗi mẫu test cho một cặp kết quả. Cặp giống nhau (a, d) không nói gì; chỉ cặp lệch b, c quyết định. |
| 5 | 15, 16 | M2: McNemar k = 2,739 bác bỏ, công thức hai tỷ lệ k = 1,643 chấp nhận. M3: biểu đồ B(8; 0,5), miền bác bỏ chính xác {0, 8}, miền của Z {0, 1, 7, 8} | Dùng nhầm công thức hai mẫu độc lập thì bỏ sót tác dụng thuốc. Khi b + c nhỏ, Z bác bỏ nhầm vì miền của nó có xác suất thật 0,0703 > 0,05. |
| 6 | 19, 20 | Thanh tiến trình (~15 giây); bảng sai lầm loại I; bảng lực kiểm định; tự mở `power.png` | Code giữ đúng mức α; khi có ngoại lai, Wilcoxon mạnh hơn t-test (0,738 so với 0,562 tại Δ = 0,8). |

## 2.3. Các cách chạy khác

| Lệnh | Tác dụng |
| --- | --- |
| `python demo.py` | Hiện menu, gõ số 1–7 để chạy riêng từng phần, `k` để chạy cả kịch bản, `0` để thoát |
| `python demo.py 2` | Chạy thẳng phần 2 (W1); tương tự cho 1–7 |
| `python demo.py 7` | Tự nhập số liệu (xem 2.4) |
| `python examples.py` | In lời giải đầy đủ 6 ví dụ theo khung 5 bước (dài, để đọc hoặc nộp) |
| `python simulate.py` | Chỉ chạy mô phỏng, in hai bảng, vẽ `power.png` |
| `python test_basic.py` | Chỉ chạy 11 phép kiểm tra |

## 2.4. Tự nhập số liệu (mục 7)

Dùng khi thầy cô muốn thử với số liệu khác:

- **Wilcoxon:** nhập dãy X, cách nhau bằng dấu cách (số thập phân viết `6,5` hay `6.5` đều được). Nhập dãy Y,
  hoặc bấm Enter rồi nhập m₀ nếu là bài một mẫu. Chọn H1 (1: ≠, 2: >, 3: <) và α (Enter để lấy 0,05).
  Chương trình tự chọn bản chính xác khi n ≤ 25, in lời giải 5 bước và vẽ phân phối của W+.
- **McNemar:** nhập 4 số `a b c d`, chọn H1 và α. Chương trình tự chọn bản chính xác khi b + c < 25.

Ví dụ thử nhanh: Wilcoxon với X = `6,5 7 5,5 8 9 4`, Y = `6 6,5 6 7 7,5 4`, H1 = 2; McNemar với `9 1 7 3`
(ra đúng M3).

## 2.5. Sự cố thường gặp

| Hiện tượng | Cách xử lý |
| --- | --- |
| `ModuleNotFoundError: numpy` hoặc `matplotlib` | `pip install numpy matplotlib` |
| Ký tự lạ `←[32m` | Thêm `--khongmau`, hoặc dùng Windows Terminal thay cho cmd cũ |
| Chữ tiếng Việt lỗi font | Dùng Windows Terminal, hoặc gõ `chcp 65001` trước khi chạy |
| Biểu đồ bị vỡ dòng | Kéo rộng cửa sổ terminal hoặc giảm cỡ chữ |
| Đồ thị không tự mở | Mở tay file `power.png` trong thư mục |
| Bấm nhầm Ctrl+C | Chạy lại `python demo.py`, chọn số của phần đang dở |

# 3. Giải thích từng file

## 3.1. `core.py`: các hàm nền

**`norm_cdf(x)`: hàm phân phối chuẩn Φ(x) = P(Z < x).** Dùng công thức
Φ(x) = ½·(1 + erf(x/√2)), trong đó `math.erf` là hàm sai số có sẵn trong thư viện chuẩn.
Dùng để tính p-value của các bản xấp xỉ chuẩn.

**`norm_ppf(p)`: phân vị u_p (ký hiệu của vở), tức số u sao cho Φ(u) = p.** Ví dụ u₀,₉₇₅ = 1,96.
Vì Φ tăng dần, ta tìm u bằng **chia đôi**: bắt đầu với đoạn [−40; 40], lấy điểm giữa `mid`; nếu
Φ(mid) < p thì nghiệm nằm bên phải, ngược lại nằm bên trái; lặp tới khi đoạn ngắn hơn 10⁻¹². Hàm này
thay cho việc tra bảng chuẩn tắc.

**`binom_pmf(k, n, p)`, `binom_cdf`, `binom_sf`: phân phối nhị thức B(n; p).**

- `binom_pmf` là công thức Bernoulli P(B = k) = C(n, k)·pᵏ·(1 − p)ⁿ⁻ᵏ, với `math.comb(n, k)` là tổ hợp.
- `binom_cdf(k, n)` = P(B ≤ k) = cộng `binom_pmf` từ 0 đến k.
- `binom_sf(k, n)` = P(B ≥ k) = cộng từ k đến n.

Dùng cho McNemar bản chính xác (Slide 13, 16).

**`rank_with_ties(values)`: xếp hạng, giá trị bằng nhau nhận hạng trung bình.**

1. Sắp xếp chỉ số theo giá trị tăng dần (`order`).
2. Đi từ trái sang phải; với mỗi giá trị, tìm cả nhóm các giá trị bằng nó (từ vị trí i đến j).
3. Cả nhóm nhận hạng trung bình (i + 1 + j + 1)/2. Nếu nhóm có từ 2 phần tử trở lên thì ghi kích thước t
   của nhóm vào `tie_sizes` (dùng cho công thức hiệu chỉnh phương sai ở Slide 8).

Ví dụ: `[3, 1, 3, 5]` → hạng `[2,5; 1; 2,5; 4]`, `tie_sizes = [2]` (hai số 3 chiếm hạng 2 và 3, trung bình 2,5).

**`fmt(x, nd, keep_zeros)` và `pfmt(p)`: in số kiểu Việt Nam.** Dấu phẩy thập phân, làm tròn “nửa lên” như
khi tính tay (0,0455 → 0,046), để số in ra khớp số trên slide. `pfmt` in p-value; nếu p < 0,0001 thì ghi
“< 0,0001”.

**`normal_rejection_region(alternative, alpha)`: miền bác bỏ cho thống kê Z ~ N(0,1)**, giống bảng ở
[tr. 28] của vở:

| H1 | Miền bác bỏ W_α |
| --- | --- |
| hai phía (≠) | (−∞; −u₁₋α/₂) ∪ (u₁₋α/₂; +∞) |
| phía phải (>) | (u₁₋α; +∞) |
| phía trái (<) | (−∞; −u₁₋α) |

Hàm trả về hai thứ: chuỗi mô tả để in, và một hàm nhỏ kiểm tra “k có thuộc W_α không”.

## 3.2. `wilcoxon.py`: kiểm định Wilcoxon signed-rank

Hàm chính là `wilcoxon_signed_rank(x, y=None, m0=0, alternative, alpha, method)`. Nó đi đúng 5 bước của
Slide 6:

**Bước 1: tính d.** Nếu có y thì dᵢ = xᵢ − yᵢ (dữ liệu cặp); nếu không thì dᵢ = xᵢ − m₀ (bài một mẫu,
như W3). Mỗi dᵢ được làm tròn 10 chữ số để tránh sai số máy kiểu 0,1 + 0,2 ≠ 0,3.

**Bước 2: bỏ dᵢ = 0.** Giữ lại các d khác 0, n là số còn lại (W2: 30 → 23).

**Bước 3: xếp hạng |dᵢ|** bằng `rank_with_ties`.

**Bước 4: W+ và W−.** W+ = tổng hạng của các dᵢ > 0, W− = tổng hạng của các dᵢ < 0. Luôn có
W+ + W− = n(n + 1)/2 (W1: 52 + 3 = 55).

**Bước 5: chọn bản tính.** Với `method="auto"`: n ≤ 25 dùng bản chính xác, ngược lại dùng xấp xỉ chuẩn.
Hàm tính luôn E[W+] = n(n + 1)/4 và V[W+] = n(n + 1)(2n + 1)/24 − Σ(t³ − t)/48 (Slide 8).

### Bản chính xác: `exact_distribution(ranks)`

Đây là phần quan trọng nhất (đoạn code trên Slide 18).

*Ý tưởng.* Dưới H0, mỗi hạng rᵢ mang dấu + với xác suất ½, độc lập nhau. Vậy W+ là tổng của một **tập con**
các hạng, và cả 2ⁿ tập con đều có xác suất như nhau. Do đó
P(W+ = w) = (số tập con có tổng bằng w) / 2ⁿ.

*Vấn đề.* Liệt kê 2ⁿ tập con thì quá chậm khi n lớn (n = 25 có hơn 33 triệu tập con).

*Cách giải: quy hoạch động kiểu bài toán cái túi 0/1.* Gọi `counts[s]` là số tập con có tổng bằng s.

- Ban đầu chưa xét hạng nào: chỉ có tập rỗng, tổng 0, nên `counts = [1, 0, 0, ...]`.
- Lần lượt thêm từng hạng r: mỗi tập con cũ có tổng s sinh ra một tập con mới có tổng s + r (khi chọn thêm r).
  Nên `counts[s] += counts[s − r]`.
- Duyệt s **từ lớn xuống nhỏ** để mỗi hạng chỉ được dùng một lần (nếu duyệt từ nhỏ lên, hạng r có thể bị
  cộng nhiều lần).

*Ví dụ tay với hạng {1, 2, 3}:*

| Sau khi thêm | counts[0..6] |
| --- | --- |
| (chưa có) | 1 0 0 0 0 0 0 |
| hạng 1 | 1 1 0 0 0 0 0 |
| hạng 2 | 1 1 1 1 0 0 0 |
| hạng 3 | 1 1 1 2 1 1 1 |

Tổng 8 = 2³ tập con; P(W+ = 3) = 2/8 (tập {3} và {1, 2}). Đây chính là phép kiểm tra số 4 trong
`test_basic.py`.

*Hạng trùng.* Khi có hạng trùng, hạng có thể là số lẻ nửa (2,5). Code nhân đôi mọi hạng (`2 * r`) để thành
số nguyên rồi mới làm quy hoạch động, cuối cùng chia tổng cho 2. Nhờ vậy bản chính xác vẫn đúng khi có hạng
trùng.

### `exact_critical_region(dist, alternative, alpha)`: tìm miền bác bỏ

Vì W+ rời rạc nên không chọn được miền có xác suất đúng bằng α. Code chọn miền **lớn nhất có xác suất
≤ α** (mức thực tế ≤ α, Slide 7):

- Phía phải: cộng dồn P(W+ = w) từ giá trị lớn nhất đi xuống, dừng ngay trước khi tổng vượt α. Giá trị cuối
  còn nằm trong miền là ngưỡng w_hi, miền là {W+ ≥ w_hi}.
- Phía trái: làm tương tự từ giá trị nhỏ nhất đi lên, được {W+ ≤ w_lo}.
- Hai phía: mỗi bên dùng α/2.

W1 (n = 10, một phía, α = 0,05): miền {W+ ≥ 45}, khớp bảng giá trị tới hạn (phép kiểm tra số 6).

### p-value bản chính xác

Cộng các xác suất ở đuôi: phía phải p = P(W+ ≥ W+ quan sát), phía trái p = P(W+ ≤ W+ quan sát), hai phía
p = 2·min của hai đuôi (không quá 1). W1: P(W+ ≥ 52) = 5/1024 = 0,0049.

### Bản xấp xỉ chuẩn

k = (W+ − E[W+]) / √V[W+], so với miền bác bỏ chuẩn của `normal_rejection_region`. Có tham số
`continuity=True` nếu muốn hiệu chỉnh liên tục 0,5 (mặc định tắt để khớp công thức trên slide). Nếu n < 20,
hàm thêm lưu ý “nên dùng bản chính xác”. W2: k = (260 − 138)/√1061 = 3,745.

### `WilcoxonResult`

Một `dataclass` gom mọi kết quả: n, d, hạng, `tie_sizes`, W+, W−, E, V, k, p-value, miền bác bỏ, `reject`
(True nếu bác bỏ H0). Hàm `report()` in kết quả theo khung 5 bước của vở: cặp giả thuyết → thống kê →
giá trị quan sát k → miền bác bỏ W_α → kết luận.

## 3.3. `mcnemar.py`: kiểm định McNemar

**`table_from_pairs(first, second)`.** Nhận hai dãy 0/1 cùng độ dài (ví dụ đúng/sai của LR và của k-NN
trên từng mẫu test), đếm thành bảng 2×2:

| | Lần 2 = 1 | Lần 2 = 0 |
| --- | --- | --- |
| Lần 1 = 1 | a | b |
| Lần 1 = 0 | c | d |

**`mcnemar(a, b, c, d, alternative, alpha, method, correction)`.** Đặt m = b + c (số cặp lệch). Nếu m = 0
thì báo lỗi vì không có thông tin. Với `method="auto"`: m < 25 dùng bản chính xác, ngược lại dùng bản Z.

*Bản Z (Slide 13, trên).*
Không hiệu chỉnh: k = (b − c)/√(b + c).
Có hiệu chỉnh liên tục (mặc định): k = dấu(b − c)·max(|b − c| − 1, 0)/√(b + c).
Code giữ dấu của b − c (thay vì dùng χ² = k² chỉ cho được hai phía) nên kiểm định được cả phía phải
(p₁ > p₂ ⇔ b > c) và phía trái. χ² = k² được in kèm để đối chiếu.

*Bản chính xác (Slide 13, dưới).* Dưới H0 mỗi cặp lệch rơi vào b hay c với xác suất ½, nên b ~ B(m; 0,5).
p-value: phía phải P(B ≥ b), phía trái P(B ≤ b), hai phía 2·min. Miền bác bỏ tìm giống Wilcoxon: cộng dồn
xác suất nhị thức ở đuôi, dừng trước khi vượt α (hoặc α/2). M3: m = 8, miền {b ≤ 0} ∪ {b ≥ 8},
p = 2·(1 + 8)/256 = 0,0703.

**`McNemarResult`** tương tự `WilcoxonResult`, `report()` in bảng 2×2, f₁ = (a + b)/n, f₂ = (a + c)/n và
khung 5 bước.

## 3.4. `examples.py`: 6 ví dụ

| Hàm | Dữ liệu | Gọi | Kết quả |
| --- | --- | --- | --- |
| `example_w1` | 10 cặp thời gian code cũ/mới (cố định) | Wilcoxon, phía phải, chính xác | W+ = 52 ≥ 45, p = 0,0049 |
| `example_w2` | Điểm 30 SV trước/sau (cố định, bước 0,5) | Wilcoxon, phía phải, xấp xỉ chuẩn | k = 3,745 > 1,645 |
| `example_w3` | 15 lần đo API, có 1 lần 40 ms, m₀ = 200 | Wilcoxon một mẫu + t-test đối chứng | Wilcoxon bác bỏ (p = 0,0051), t-test k = 0,424 < 1,761 |
| `example_m1` | Sinh dữ liệu, huấn luyện LR và k-NN (seed 2026) | McNemar Z có hiệu chỉnh, hai phía | a, b, c, d = 117, 3, 26, 4; k = −4,085 |
| `example_m2` | a, b, c, d = 40, 23, 7, 330 | McNemar Z, phía phải, α = 0,025 + hai tỷ lệ đối chứng | 2,739 bác bỏ; 1,643 chấp nhận |
| `example_m3` | a, b, c, d = 9, 1, 7, 3 | McNemar chính xác + Z không hiệu chỉnh đối chứng | p = 0,0703 chấp nhận; Z = −2,121 bác bỏ nhầm |

**t-test đối chứng ở W3** tính theo công thức kỳ vọng một mẫu, σ chưa biết [tr. 29]:
k = (x̄ − 200)/s·√n, so với t¹⁴₀,₉₅ = 1,761 lấy từ bảng tra (`T_TABLE`). Không dùng hàm t-test có sẵn.

**Hai tỷ lệ đối chứng ở M2** dùng công thức [tr. 35]:
k = (f₁ − f₂)/√(f̄(1 − f̄)(1/n₁ + 1/n₂)). Công thức này coi hai lần đo là hai nhóm người khác nhau, nên
sai với dữ liệu cặp.

**Ví dụ M1 hoạt động thế nào** (`train_m1`):

1. `_make_data`: mỗi điểm có 2 đặc trưng x₁, x₂ ~ N(0, 1); nhãn y = 1 nếu 0,6·x₁² + x₂ > 0,3 (biên
   quyết định là đường cong); 8% nhãn bị đảo ngẫu nhiên để giả lập nhiễu. Sinh 300 điểm huấn luyện,
   150 điểm test.
2. `_logistic_fit`: Logistic Regression huấn luyện bằng gradient descent 3000 vòng, tốc độ học 0,1, tối đa
   hoá log-likelihood (ước lượng hợp lý cực đại). Mô hình chỉ vẽ được biên thẳng, nên sai nhiều hơn.
3. `_knn_predict`: k-NN với k = 7: với mỗi điểm test, tìm 7 điểm huấn luyện gần nhất (khoảng cách
   Euclid), lấy nhãn chiếm đa số. Mô hình này theo được biên cong nên đúng nhiều hơn.
4. Trả về hai dãy 0/1 “mô hình có đoán đúng mẫu này không”. LR đúng 120/150 = 80,0%, k-NN đúng
   143/150 = 95,3%. Hai dãy này ghép cặp theo từng mẫu test, đưa vào `table_from_pairs` rồi `mcnemar`.

Vì cố định `seed = 2026`, lần nào chạy cũng ra đúng bảng 117, 3, 26, 4.

## 3.5. `simulate.py`: mô phỏng Monte Carlo (Slide 19, 20)

**Tại sao cần mô phỏng?** Để chứng minh code đúng mà không cần so với thư viện ngoài: nếu sinh dữ liệu khi
H0 đúng rất nhiều lần, tỷ lệ bác bỏ nhầm phải xấp xỉ α (với bản chính xác thì ≤ α).

**`type1_wilcoxon(rng, n, method)`.** Lặp 4.000 lần: sinh n giá trị d ~ N(0, 1) (đối xứng quanh 0 nên H0
đúng), chạy Wilcoxon hai phía, đếm số lần bác bỏ. Chạy với n = 10 bản chính xác và n = 30 bản xấp xỉ.

**`type1_mcnemar(rng, n, p_change, method)`.** Lặp 4.000 lần với n = 40 người: mỗi người có xác suất 0,15
đổi 1 → 0 (vào b) và 0,15 đổi 0 → 1 (vào c). Hai chiều bằng nhau nên H0 đúng; trung bình b + c = 12.
Chạy bản chính xác và bản Z không hiệu chỉnh.

**`power(rng, shift, dist)`.** Lặp 2.000 lần với n = 20: sinh d ~ N(0, 1) hoặc t(2) (đuôi nặng, hay có
ngoại lai), cộng thêm độ dịch Δ, rồi chạy cả Wilcoxon chính xác một phía và t-test một phía
(`t_test_greater`: k = d̄/s·√n so với t¹⁹₀,₉₅ = 1,729). Tỷ lệ bác bỏ chính là lực kiểm định 1 − β.
Δ = 0 thì H0 đúng, nên lực kiểm định bằng sai lầm loại I.

**`run_all(tick)`.** Chạy tất cả theo **đúng một thứ tự cố định** với một bộ sinh số ngẫu nhiên duy nhất,
`seed = 2026`. Vì vậy mọi lần chạy (máy nào cũng vậy) đều ra đúng các số trên slide. Nếu đổi thứ tự hoặc
chạy riêng một phần thì số sẽ khác đi chút ít, nên demo luôn chạy cả khối. `tick` là hàm được gọi sau mỗi
lần lặp để cập nhật thanh tiến trình (`Progress`).

**`plot_power(results)`.** Vẽ lại đồ thị Slide 20 bằng matplotlib (màu cam Wilcoxon, xanh đậm t-test, chú
thích tại Δ = 0,8), lưu `power.png`.

**Kết quả** (khớp Slide 19–20):

| Phương pháp | Tỷ lệ bác bỏ khi H0 đúng |
| --- | --- |
| Wilcoxon chính xác, n = 10 | 0,0485 (194/4000) |
| Wilcoxon xấp xỉ, n = 30 | 0,0488 (195/4000) |
| McNemar chính xác, n = 40 | 0,0253 (101/4000) |
| McNemar Z không hiệu chỉnh, n = 40 | 0,0388 (155/4000) |

Lưu ý: Slide 19 đang ghi McNemar Z là 0,0387; giá trị đúng là 155/4000 = 0,03875, làm tròn 0,0388.

## 3.6. `test_basic.py`: 11 phép kiểm tra

Hàm `check(tên, điều_kiện)` in “OK” hoặc “SAI”, và dừng chương trình nếu sai.

| # | Kiểm tra | Giá trị đúng (tính tay hoặc bảng) |
| --- | --- | --- |
| 1 | Xếp hạng có trùng `[3, 1, 3, 5]` | `[2,5; 1; 2,5; 4]` |
| 2 | u₀,₉₇₅ | 1,96 |
| 3 | u₀,₉₅ | 1,645 |
| 4 | Phân phối W+ với hạng {1, 2, 3} | 1/8, 1/8, 1/8, 2/8, 1/8, 1/8, 1/8 |
| 5 | Tổng xác suất với n = 15 | 1 |
| 6 | Tới hạn n = 10, một phía, α = 0,05 | W+ ≥ 45 (bảng Wilcoxon) |
| 7 | Tới hạn n = 10, hai phía, α = 0,05 | W+ ≤ 8 hoặc ≥ 47 |
| 8 | Mọi d > 0, n = 10 | p = 1/1024 |
| 9 | P(B ≤ 1), B ~ B(8; 0,5) | 9/256 |
| 10 | McNemar chính xác b = 1, c = 7 | p = 18/256 |
| 11 | McNemar Z có hiệu chỉnh b = 23, c = 7 | k = 15/√30 |

## 3.7. `demo.py`: chương trình demo

**Phần đầu file.**

- `sys.stdout.reconfigure(encoding="utf-8")` để in được tiếng Việt trên Windows.
- `FAST` (tham số `--nhanh`) bỏ qua mọi lần chờ Enter; `COLOR` bật màu trừ khi có `--khongmau` hoặc khi
  đầu ra không phải terminal. Trên Windows, `os.system("")` bật chế độ hiểu mã màu ANSI của cmd.

**Hàm tiện ích.**

| Hàm | Việc làm |
| --- | --- |
| `_c(code)` → `BOLD`, `ORANGE`, `GREEN`, ... | Tô màu chữ bằng mã ANSI |
| `title(slide, text)` | In tiêu đề khung `═══ [Slide 9] ...` |
| `step(text)` | In tiêu đề bước nhỏ `▸ ...` |
| `pause(msg)` | Chờ Enter (bỏ qua nếu `--nhanh`) |
| `verdict(reject, yes, no)` | In kết luận ✔ bác bỏ H0 hoặc ✘ chấp nhận H0 |
| `bars(dist, region_test, mark, label)` | Vẽ phân phối rời rạc bằng ký tự khối ▁▂▃▄▅▆▇█ cao 6 dòng; cột thuộc miền bác bỏ tô cam, giá trị quan sát đánh dấu ▲ |
| `table2x2(a, b, c, d, ...)` | In bảng 2×2, tô đậm hai ô lệch b, c |
| `neg(text)` | Đổi dấu `-` thành dấu trừ `−` cho đẹp |

**Các phần demo.**

| Hàm | Phần | Gọi tới |
| --- | --- | --- |
| `demo_tests` | 1 | Chạy `test_basic.py` như chương trình con (`subprocess`), tô xanh từng dòng OK |
| `demo_w1` | 2 | `wilcoxon_signed_rank`, `exact_distribution`, `exact_critical_region`, `bars`; đếm số tập con = p·2ⁿ |
| `demo_w2_w3` | 3 | `wilcoxon_signed_rank` (W2 xấp xỉ, W3 chính xác) và t-test tính tay; thử lại W3 khi bỏ giá trị 40 ms |
| `demo_m1` | 4 | `examples.train_m1`, `table_from_pairs`, `mcnemar`; in hai dòng ●/○ của 40 mẫu đầu |
| `demo_m2_m3` | 5 | `mcnemar` (Z và chính xác), công thức hai tỷ lệ; vẽ B(8; 0,5) bằng `binom_pmf` và đánh dấu hai miền bác bỏ |
| `demo_simulation` | 6 | `simulate.run_all`, `simulate.Progress`, `simulate.plot_power`; mở `power.png` bằng `os.startfile` |
| `demo_custom` | 7 | `_ask` (hỏi có giá trị mặc định), `_numbers` (đọc dãy số, chấp nhận dấu phẩy thập phân), `_alt` (chọn H1); gọi `wilcoxon_signed_rank` hoặc `mcnemar` với `method="auto"` |

**Điều khiển.** `MENU` là danh sách (phím, mô tả, hàm). `run_script` chạy lần lượt phần 1 → 6 với `pause`
giữa các phần. `main` đọc tham số dòng lệnh: có `k` thì chạy kịch bản, có số thì chạy thẳng phần đó, không
có gì thì hiện menu lặp lại tới khi chọn 0.

# 4. Câu hỏi thầy cô có thể hỏi

**Sao không dùng `scipy.stats.wilcoxon`?** Đề cấm dùng hàm kiểm định có sẵn. Nhóm tự cài từ công thức;
11 phép kiểm tra và mô phỏng chứng minh code đúng.

**Quy hoạch động chạy nhanh cỡ nào?** Có n hạng, mảng `counts` dài khoảng n(n + 1) (vì hạng đã nhân đôi),
nên số phép cộng cỡ n³. Với n = 25 chỉ khoảng 16.000 phép cộng, thay vì liệt kê 2²⁵ ≈ 33 triệu tập con.

**Sao bản chính xác có sai lầm loại I nhỏ hơn 0,05 (0,0485; 0,0253)?** W+ và b là biến rời rạc, không
chọn được miền có xác suất đúng bằng α, nên code chọn miền lớn nhất có xác suất ≤ α. Kiểm định vì thế hơi
thận trọng.

**Sao M1 dùng bản Z còn M3 dùng bản chính xác?** Quy tắc của nhóm: b + c ≥ 25 dùng Z (M1: 29, M2: 30), b + c < 25
dùng nhị thức chính xác (M3: 8). Mục 7 của demo tự chọn theo đúng quy tắc này.

**Hiệu chỉnh liên tục là gì?** b − c là số nguyên nhưng phân phối chuẩn liên tục; trừ 1 khỏi |b − c| bù cho
sai lệch đó (Edwards). M3 cho thấy bỏ hiệu chỉnh khi b + c nhỏ thì bác bỏ nhầm.

**Chạy lại có ra số khác không?** Không. M1 và mô phỏng dùng `seed = 2026` và thứ tự chạy cố định nên luôn
ra đúng các số trên slide.
