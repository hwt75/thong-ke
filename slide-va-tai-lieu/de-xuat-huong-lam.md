# Đề xuất hướng làm bài tập cuối khoá: Wilcoxon + McNemar

Dec 2, 2026 · @Tuan

## Đề bài và kết luận

Đề tài đã được giao sẵn là **Wilcoxon Signed-Rank Test + McNemar's test**, nên "hướng làm" ở đây là cách chọn dữ liệu, cách cài đặt và cách kể chuyện khi thuyết trình. Nên chọn **Hướng A (một bối cảnh IT xuyên suốt, dữ liệu dạng cặp)**, bổ sung phần kiểm chứng bằng mô phỏng của Hướng B ở mức nhẹ.

Nội dung `F:\thong-ke\final-project.txt` yêu cầu:

1. Giới thiệu (Introduction).
2. Khác biệt so với các kiểm định phi tham số khác, khi nào nên dùng.
3. Giải thích chi tiết cách thực hiện kiểm định.
4. Ít nhất **3 ví dụ cho mỗi phương pháp** (tức ≥ 6 ví dụ).
5. Code Python và demo, **không được dùng hàm có sẵn thực hiện kiểm định** (như `scipy.stats.wilcoxon`, `statsmodels ... mcnemar`).
6. Nộp `<group_name>.zip` (slide + code) lên Teams **trước buổi thuyết trình 1 ngày**. Nhóm đăng ký sau không được trùng đề tài nhóm trước.

## Kiến thức nền và chỗ nối với vở IT5208

Cả hai kiểm định đều dành cho **dữ liệu dạng cặp** (cùng một đối tượng đo hai lần) và trình bày được đúng khung 5 bước của vở \[tr. 27\]: Cặp giả thuyết → Chọn thống kê Z → Giá trị quan sát k → Miền bác bỏ W\_α → k ∈ W\_α thì bác bỏ H₀. Vở chưa dạy hai kiểm định này, nên slide cần ghi rõ phần nào lấy từ vở, phần nào là kiến thức bổ sung.

### Wilcoxon signed-rank (dữ liệu định lượng, cặp)

Tính d\_i = x\_i − y\_i (hoặc d\_i = x\_i − m₀ cho bài một mẫu), bỏ các d\_i = 0, còn n cặp. Xếp hạng |d\_i| từ nhỏ đến lớn, trùng nhau thì lấy hạng trung bình. W⁺ là tổng hạng của các d\_i > 0. H₀: trung vị của d bằng 0 (phân phối d đối xứng quanh 0).

Dưới H₀, mỗi hạng r\_i mang dấu + với xác suất 1/2 độc lập, nên W⁺ = Σ r\_i·B\_i với B\_i \~ B(1; 0,5). Từ công thức kỳ vọng và phương sai của tổng BNN độc lập \[tr. 9–10, 12–13\]:

```latex
E[W^+] = \frac{n(n+1)}{4}, \qquad V[W^+] = \frac{n(n+1)(2n+1)}{24} - \sum \frac{t^3 - t}{48}
```

(t là số phần tử của mỗi nhóm hạng trùng). Khi n đủ lớn (thường n ≥ 20–25) dùng xấp xỉ chuẩn, miền bác bỏ giống hệt bảng ở \[tr. 28\]:

```latex
Z = \frac{W^+ - E[W^+]}{\sqrt{V[W^+]}} \sim N(0,1)
```

Khi n nhỏ, tính **phân phối chính xác** của W⁺: P(W⁺ = w) = (số tập con của {1,…,n} có tổng w) / 2ⁿ, đếm bằng quy hoạch động. Đây là phần "tự code" có giá trị nhất.

Đối chiếu để làm mục "khi nào dùng": t-test cặp chính là kiểm định một mẫu trường hợp 2 \[tr. 29\] áp lên d\_i, cần d \~ phân phối chuẩn. Wilcoxon không cần chuẩn, chỉ cần đối xứng, nên dùng khi n nhỏ, có ngoại lai hoặc dữ liệu thứ bậc.

### McNemar (dữ liệu nhị phân, cặp)

Mỗi đối tượng cho hai kết quả có/không, xếp vào bảng 2×2: a (có, có), **b (có, không)**, **c (không, có)**, d (không, không). Chỉ hai ô lệch b, c mang thông tin. H₀: p₁ = p₂, tương đương dưới H₀ có b \~ B(b + c; 0,5) \[tr. 6–7, 12–13\]. Thống kê theo kiểu vở:

```latex
Z = \frac{b - c}{\sqrt{b + c}} \sim N(0,1), \qquad \chi^2 = Z^2 = \frac{(b-c)^2}{b+c} \sim \chi^2(1)
```

Có hiệu chỉnh liên tục: Z = (|b − c| − 1)/√(b + c). Khi b + c nhỏ (dưới khoảng 25) dùng **bản chính xác**: p-value = 2·P(B ≤ min(b, c)) với B \~ B(b + c; 0,5), tính bằng công thức Bernoulli \[tr. 6–7\].

Đối chiếu: kiểm định hai tỷ lệ ở \[tr. 35\] giả định hai nhóm **độc lập**. Nếu cùng 200 người được đo trước và sau, công thức \[tr. 35\] sai, phải dùng McNemar. Đây là ví dụ "khi nào dùng" rất dễ hiểu cho lớp.

## Ba hướng làm

|  | A. Một bối cảnh IT xuyên suốt | B. Nặng về thuật toán và mô phỏng | C. Bám sát bài mẫu, dữ liệu công khai |
| --- | --- | --- | --- |
| Ý tưởng | Kể một câu chuyện: so sánh hai phiên bản thuật toán / hai mô hình ML trên cùng bộ test | Tập trung vào phân phối chính xác, xấp xỉ chuẩn và kiểm chứng bằng mô phỏng Monte Carlo | Dùng các bộ dữ liệu kinh điển trong giáo trình, giải tay từng bước |
| Dữ liệu | Tự đo: thời gian chạy code cũ/mới; kết quả đúng/sai của 2 classifier trên cùng tập test (sklearn, ví dụ Iris, Breast Cancer) | Dữ liệu sinh ngẫu nhiên từ nhiều phân phối (chuẩn, mũ, Cauchy) và vài bộ thật | Bảng số liệu nhỏ trong sách/bài báo (huyết áp trước/sau, khảo sát ủng hộ trước/sau tranh luận) |
| Phương pháp trong vở | Khung kiểm định \[tr. 27\]; một mẫu trường hợp 2 trên d\_i \[tr. 29\]; hai tỷ lệ \[tr. 35\] làm đối chứng | Như A, thêm E, V của tổng BNN \[tr. 9–10\], phân phối nhị thức \[tr. 12–13\], sai lầm loại 1, loại 2 \[tr. 27\] | Khung kiểm định \[tr. 27\], công thức Bernoulli \[tr. 6–7\] |
| Điểm mạnh | Ví dụ gần ngành, demo sống động, dễ trả lời câu "khi nào dùng" | Thể hiện hiểu sâu, code được kiểm chứng mà không cần hàm có sẵn | Nhanh, ít rủi ro, số liệu có đáp số để đối chiếu |
| Điểm yếu | Phải tự sinh dữ liệu, cần giải thích cách thu | Khó thuyết trình cho lớp, dễ lạc đề | Giống các nhóm khác, ít điểm nhấn |
| Độ khó | Trung bình | Khó | Dễ |
| Thời gian (nhóm 3–4 người) | 7–10 ngày | 10–14 ngày | 4–6 ngày |

### Các bước chung (áp dụng cho cả ba hướng)

1. Viết hàm nền tự cài: xếp hạng có hạng trùng, hàm phân phối chuẩn Φ qua `math.erf`, hàm nhị thức qua `math.comb`.
2. Cài Wilcoxon: bản chính xác (quy hoạch động) và bản xấp xỉ chuẩn có hiệu chỉnh hạng trùng; hỗ trợ hai phía, phải, trái.
3. Cài McNemar: bản Z (có/không hiệu chỉnh liên tục) và bản nhị thức chính xác.
4. In kết quả đúng khung vở: H₀/H₁, thống kê, k, W\_α, kết luận (kèm p-value).
5. Giải tay ít nhất 1 ví dụ mỗi phương pháp trên slide, rồi chạy code cho ra cùng số.
6. Làm slide, đóng gói zip, nộp trước 1 ngày.

## Đề xuất nên chọn: Hướng A, thêm kiểm chứng mô phỏng

Hướng A cân bằng tốt nhất giữa độ khó và điểm nhấn: ví dụ gần ngành IT, đủ 6 ví dụ, và một slide mô phỏng (lấy từ B) chứng minh code tự viết đúng mà không cần hàm có sẵn.

### 6 ví dụ gợi ý

| # | Phương pháp | Bối cảnh | Cỡ mẫu | Bản dùng | Ý nhấn mạnh |
| --- | --- | --- | --- | --- | --- |
| W1 | Wilcoxon | Thời gian chạy (ms) code cũ và code tối ưu trên 10 bộ input | n = 10 | Chính xác | Giải tay đầy đủ trên slide |
| W2 | Wilcoxon | Điểm 30 SV trước/sau ôn tập, có điểm trùng và d\_i = 0 | n = 30 | Xấp xỉ chuẩn, hiệu chỉnh hạng trùng | Loại d\_i = 0, hạng trung bình |
| W3 | Wilcoxon một mẫu | Thời gian phản hồi server có vài giá trị ngoại lai, so với mức 200 ms | n = 15 | Chính xác | t-test \[tr. 29\] cho kết luận khác vì ngoại lai |
| M1 | McNemar | Hai classifier (ví dụ Logistic Regression và Decision Tree) đúng/sai trên cùng tập test | \~150 mẫu | Z, có hiệu chỉnh liên tục | Ứng dụng kinh điển trong ML |
| M2 | McNemar | 200 người lên cơn đau trước/sau dùng thuốc (đổi bài \[tr. 35\] sang dạng cặp) | n = 200 | Z | So sánh với kết quả sai nếu dùng công thức \[tr. 35\] |
| M3 | McNemar | 20 SV đạt/trượt bài thi thử trước/sau khoá học, b + c = 8 | n = 20 | Nhị thức chính xác | Vì sao b + c nhỏ thì không dùng Z |

### Cấu trúc code (Python thuần, chỉ dùng `math`, `numpy`; `matplotlib` cho hình)

- `core.py`: `rank_with_ties`, `norm_cdf` (qua `math.erf`), `binom_pmf`, `binom_cdf`.
- `wilcoxon.py`: `wilcoxon_signed_rank(x, y=None, m0=0, alternative=..., method="exact"|"normal")`, phân phối chính xác bằng quy hoạch động.
- `mcnemar.py`: `mcnemar(b, c, method="exact"|"z", correction=True)` và hàm dựng bảng 2×2 từ hai vector đúng/sai.
- `simulate.py`: mô phỏng 10.000 lần dưới H₀ để thấy tỷ lệ bác bỏ ≈ α = 0,05, và so lực kiểm định (1 − β) giữa Wilcoxon và t-test khi dữ liệu chuẩn / có đuôi nặng.
- `demo.ipynb`: chạy 6 ví dụ, in theo khung vở.

### Dàn slide (\~20 slide, 15–20 phút)

1. Giới thiệu: dữ liệu cặp là gì, vì sao cần phi tham số (2 slide).
2. Wilcoxon: ý tưởng, các bước, E\[W⁺\], V\[W⁺\], bản chính xác (4 slide).
3. So sánh với sign test, Mann–Whitney U (mẫu độc lập), t-test cặp (1 bảng).
4. McNemar: bảng 2×2, vì sao chỉ b và c, Z, bản nhị thức (3 slide).
5. So sánh với χ² độc lập, Fisher exact, kiểm định hai tỷ lệ \[tr. 35\], Cochran's Q (1 bảng).
6. 6 ví dụ (6 slide), mô phỏng (1 slide), demo code trực tiếp, kết luận.

### Lịch gợi ý (tính ngược từ ngày nộp)

1. Ngày 1–2: đăng ký đề ngay (đề ai đăng ký trước thì được), đọc tài liệu, chia việc.
2. Ngày 3–5: viết `core`, `wilcoxon`, `mcnemar`, giải tay W1 và M3 để đối chiếu.
3. Ngày 6–7: tạo dữ liệu 6 ví dụ, mô phỏng, notebook demo.
4. Ngày 8–9: làm slide, tập thuyết trình.
5. Ngày 10: đóng gói `<group_name>.zip`, nộp Teams trước buổi thuyết trình 1 ngày.

## Lưu ý và câu nên hỏi giảng viên

- [x] Kiểm tra đề "Wilcoxon + McNemar" đã được nhóm mình đăng ký chưa; nếu chưa thì đăng ký ngay.
- [x] Hỏi có được dùng `scipy.stats.norm.cdf`, `scipy.stats.binom` không (hàm phân phối, không phải hàm kiểm định). An toàn nhất là tự cài bằng `math.erf` và `math.comb` như trên.
- [x] Hỏi có được dùng `scipy.stats.wilcoxon` chỉ để đối chiếu trong file test riêng không. Nếu không, dùng mô phỏng và ví dụ có đáp số trong sách để kiểm chứng.
- [x] Hỏi thời lượng thuyết trình, số thành viên nhóm và ngày thuyết trình (đề không ghi).

Về trình bày: vở IT5208 chưa có Wilcoxon, McNemar, χ² và bảng tra đầy đủ \[tr. 1–35\]. Trên slide nên ghi rõ "kiến thức bổ sung ngoài vở" cho các phần này, và dùng đúng ký hiệu của vở (u\_{1−α/2}, k, W\_α) cho phần giống nhau. Giá trị phân vị vở đã cho: u\_{0,95} = 1,645; u\_{0,975} = 1,96; u\_{0,995} = 2,576.
