# Hướng dẫn chạy demo trên Windows

## Chuẩn bị (làm một lần, trước buổi thuyết trình)

1. Mở **cmd** hoặc **Windows Terminal**, vào thư mục code:
   ```
   cd /d F:\thong-ke\final-project
   ```
2. Kiểm tra đã có thư viện (máy đã có thì bỏ qua):
   ```
   pip install numpy matplotlib
   ```
3. Chạy thử toàn bộ, không dừng giữa chừng (khoảng 30 giây):
   ```
   python demo.py k --nhanh
   ```
   Thấy dòng "Hết kịch bản demo" là được. Nếu màn hình hiện ký tự lạ kiểu `←[32m`, thêm `--khongmau`.
4. Phóng to chữ terminal (Ctrl + lăn chuột) để cả phòng đọc được; nên để cửa sổ rộng ít nhất 100 cột.

## Khi thuyết trình

```
python demo.py k
```

Chương trình chạy lần lượt 7 bước theo thứ tự slide (đánh số "x / 22"), mỗi lần nhấn **Enter** thì sang bước tiếp:

| Bước | Ứng với slide | Nói gì khi màn hình hiện |
| --- | --- | --- |
| 1 | 10 (W1) | Bảng d và hạng, hai d âm có hạng 2 và 1 nên W⁻ = 3. Bảng Wilcoxon n = 10 cho W_α = {W⁻ ≤ 10}, 3 ≤ 10 nên bác bỏ H0. Biểu đồ phân phối chính xác: chỉ 5/1024 khả năng ≥ 52, p = 0,0049 |
| 2 | 11 (W2) | 12 người, loại 2 cặp d = 0, có hạng trùng. W = min(W⁺, W⁻) = 2 ≤ 8 nên bác bỏ H0 |
| 3 | 12 (W3) | n = 25 > 20 nên dùng xấp xỉ chuẩn. Ba nhóm hạng trùng làm V giảm còn 1380,5; Z = 2,301 > 1,96, p = 0,0214 |
| 4 | 16 (M1) | Huấn luyện 2 mô hình ngay tại chỗ, 2 dòng ●/○ là kết quả ghép cặp, chỉ các cặp lệch b = 3, c = 26 có ích; k = −4,085, dạng χ² = 16,690 > 3,841 |
| 5 | 17–18 (M2, M3) | M2: McNemar bác bỏ, công thức hai tỷ lệ độc lập thì không. M3: biểu đồ B(8; 0,5), bản chính xác p = 0,0703 chấp nhận H0, Z không hiệu chỉnh lại bác bỏ (sai) |
| 6 | 20 | Mô phỏng khoảng 15–30 giây, in bảng Type I (0,049 / 0,049 / 0,025) và bảng power, tự mở đồ thị power.png |
| 7 | 21 | 11 phép kiểm tra đều đúng, không dùng hàm kiểm định có sẵn |

Muốn chạy riêng một phần: `python demo.py` rồi chọn số trên menu, hoặc gõ thẳng `python demo.py 3` (chạy W3).
Mục **8** cho phép nhập số liệu bất kỳ nếu thầy cô muốn thử: Wilcoxon nhập hai dãy số cách nhau bằng dấu cách
(số thập phân dùng `6,5` hay `6.5` đều được; n ≤ 20 tự dùng bản chính xác, n > 20 dùng xấp xỉ chuẩn),
McNemar nhập 4 số `a b c d`.

## Ghi chú khi bị hỏi

- **W2 có hạng trùng:** bảng Wilcoxon cho W ≤ 8; phân phối chính xác (tính đúng với hạng trùng) cho miền chặt hơn W ≤ 6, p = 0,0078. Cả hai cách đều bác bỏ H0, demo in cả hai.
- **W3:** slide chỉ cho các con số tổng hợp (W⁺ = 248, nhóm trùng 2, 2, 3), nên dữ liệu thô 25 yêu cầu trong code được dựng sao cho ra đúng các con số đó.

## Các lệnh khác

```
python test_basic.py    # 11 phép kiểm tra
python examples.py      # lời giải đầy đủ 6 ví dụ
python simulate.py      # chỉ phần mô phỏng
```
