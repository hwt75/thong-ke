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

Chương trình chạy lần lượt 6 bước theo thứ tự slide, mỗi lần nhấn **Enter** thì sang bước tiếp:

| Bước | Ứng với slide | Nói gì khi màn hình hiện |
| --- | --- | --- |
| 1 | 18 | 11 phép kiểm tra đều đúng, không dùng hàm kiểm định có sẵn |
| 2 | 9 | Bảng d và hạng, W+ = 52, biểu đồ phân phối chính xác: chỉ 5/1024 khả năng ≥ 52 nên p = 0,0049 |
| 3 | 10 | W2 k = 3,745 bác bỏ H0. W3: Wilcoxon bác bỏ, t-test bỏ sót; nhấn Enter để thử bỏ giá trị 40 ms thì t-test mới phát hiện |
| 4 | 14 | Huấn luyện 2 mô hình ngay tại chỗ, 2 dòng ●/○ là kết quả ghép cặp, chỉ các cặp lệch b, c có ích; k = −4,085 |
| 5 | 15–16 | M2: McNemar bác bỏ, công thức hai tỷ lệ độc lập thì không. M3: biểu đồ B(8; 0,5), bản chính xác và Z cho kết luận ngược nhau |
| 6 | 19–20 | Mô phỏng khoảng 15–30 giây, in lại đúng hai bảng trên slide và tự mở đồ thị power.png |

Muốn chạy riêng một phần: `python demo.py` rồi chọn số trên menu (ví dụ `2` là W1).
Mục **7** cho phép nhập số liệu bất kỳ nếu thầy cô muốn thử: Wilcoxon nhập hai dãy số cách nhau bằng dấu cách
(số thập phân dùng `6,5` hay `6.5` đều được), McNemar nhập 4 số `a b c d`.

## Các lệnh cũ vẫn dùng được

```
python test_basic.py    # 11 phép kiểm tra
python examples.py      # lời giải đầy đủ 6 ví dụ
python simulate.py      # chỉ phần mô phỏng
```
