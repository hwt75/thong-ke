# Giải thích đề tài cuối khoá cho cả nhóm: Wilcoxon và McNemar

Dec 2, 2026 · @Tuan

## 1. Đề tài hỏi gì?

Đề tài dạy hai cách trả lời một câu hỏi: **khi đo cùng một người (hay một vật) hai lần, hai lần có thật sự khác nhau không, hay chỉ khác do may rủi?**

Kiểu số liệu "mỗi đối tượng có hai kết quả" gọi là **dữ liệu dạng cặp**. Ví dụ:

- Điểm của 30 bạn **trước** và **sau** buổi ôn tập.
- Thời gian chạy của cùng 10 bộ input trên **code cũ** và **code mới**.
- 150 câu hỏi test, **mô hình A** đúng hay sai, **mô hình B** đúng hay sai.
- 400 bệnh nhân, **trước** và **sau** khi uống thuốc, có lên cơn đau không.

Vì sao lại cần kiểm định? Vì số liệu luôn dao động. Điểm trung bình tăng 0,5 có thể do ôn tập thật, cũng có thể do đề lần sau dễ hơn một chút. Kiểm định cho ta một quy tắc rõ ràng để quyết định: chênh lệch đủ lớn thì kết luận "có thay đổi thật", chưa đủ lớn thì nói "chưa đủ cơ sở".

## 2. Wilcoxon: khi kết quả là con số

Ý tưởng: nếu code mới **không** nhanh hơn thì số lần nhanh hơn và chậm hơn phải ngạng nhau, và mức chênh cũng ngạng nhau. Nếu gần như lần nào cũng nhanh hơn, lại nhanh hơn nhiều, thì đó khó là may rủi.

Ví dụ W1: 10 bộ input chạy trên code cũ và code mới (đơn vị ms).

| Input | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Code cũ | 125 | 140 | 98 | 210 | 160 | 175 | 132 | 188 | 149 | 201 |
| Code mới | 118 | 131 | 101 | 190 | 148 | 170 | 121 | 175 | 150 | 182 |
| Chênh lệch d | 7 | 9 | −3 | 20 | 12 | 5 | 11 | 13 | −1 | 19 |
| Hạng của \|d\| | 4 | 5 | 2 | 10 | 7 | 3 | 6 | 8 | 1 | 9 |

Các bước:

1. **Trừ từng cặp**: d = cũ − mới. d dương nghĩa là code mới nhanh hơn.
2. **Bỏ các cặp có d = 0** (không đổi thì không nói lên gì). Ở đây không có cặp nào.
3. **Xếp hạng theo độ lớn**, bỏ dấu: chênh 1 ms là hạng 1, chênh 20 ms là hạng 10. Hai giá trị bằng nhau thì chia đều hạng (ví dụ cùng đứng thứ 3 và 4 thì mỗi cái hạng 3,5).
4. **Cộng hạng của các cặp dương**, gọi là W⁺. Tổng tất cả hạng là 1 + 2 + … + 10 = 55. Hai cặp âm có hạng 2 và 1, nên W⁺ = 55 − 3 = **52**.
5. **So với ngưỡng**. Nếu chỉ là may rủi, W⁺ thường quanh 55/2 = 27,5. Toán học cho biết với 10 cặp, W⁺ ≥ 45 chỉ xảy ra ngẫu nhiên dưới 5% số lần. 52 ≥ 45, nên kết luận: **code mới nhanh hơn thật**.

Ngưỡng 45 lấy từ đâu? Khi không có thay đổi thật, mỗi hạng có 50% là dương, giống tung đồng xu. Code liệt kê cả 2¹⁰ = 1024 khả năng và đếm xem bao nhiêu khả năng cho W⁺ lớn như vậy. Khi có nhiều cặp (trên 25), thay vì đếm ta dùng phân phối chuẩn, giống các bài kiểm định đã học trong vở \[tr. 28\].

## 3. McNemar: khi kết quả chỉ là có hoặc không

Ý tưởng: người nào hai lần giống nhau thì không nói lên thay đổi. Chỉ cần nhìn những người **đổi** kết quả: bao nhiêu người đổi theo chiều này, bao nhiêu người đổi theo chiều ngược lại.

Ví dụ M2: theo dõi cùng 400 bệnh nhân, tháng chưa uống thuốc và tháng uống thuốc.

|  | Sau: đau | Sau: không đau |
| --- | --- | --- |
| Trước: đau | a = 40 (vẫn đau) | **b = 23 (hết đau)** |
| Trước: không đau | **c = 7 (mới bị đau)** | d = 330 (vẫn khỏe) |

Các bước:

1. **Xếp mọi người vào bảng 4 ô** như trên.
2. **Bỏ qua ô a và d** (không đổi). Chỉ còn b + c = 30 người đổi trạng thái.
3. **Nếu thuốc vô dụng**, 30 người này phải chia khoảng đều, kiểu 15 – 15, giống tung đồng xu 30 lần.
4. **Đo độ lệch**: k = (|b − c| − 1) / √(b + c) = (16 − 1)/√30 = **2,74**.
5. **So với ngưỡng 1,96** (mức 2,5%, lấy như các bài trong vở). 2,74 > 1,96, nên kết luận: **thuốc có tác dụng**.

Khi số người đổi quá ít (dưới khoảng 25), không dùng công thức k mà tính thẳng xác suất tung đồng xu bằng công thức Bernoulli \[tr. 6–7\]. Ví dụ M3 chỉ có 8 người đổi: dùng công thức k thì kết luận "có thay đổi", tính đúng thì lại là "chưa đủ cơ sở".

## 4. Vì sao không dùng luôn công thức trong vở?

Công thức trong vở cần những điều kiện mà dữ liệu cặp hay thiếu:

- **t-test** \[tr. 29\] cần dữ liệu "đẹp" (phân phối chuẩn). Chỉ một giá trị bất thường là đủ làm nó sai. Ví dụ W3: 15 lần đo thời gian phản hồi, có 1 lần chỉ 40 ms. t-test kết luận "không chậm", Wilcoxon kết luận "chậm hơn 200 ms". Wilcoxon đúng vì 13/15 lần đều trên 200 ms.
- **So sánh hai tỷ lệ** \[tr. 35\] cần hai nhóm **người khác nhau**. Nếu đó là cùng một nhóm đo hai lần, công thức này bỏ sót. Ví dụ M2 ở trên: công thức \[tr. 35\] cho k = 1,64 và kết luận "thuốc vô dụng", McNemar cho k = 2,74 và kết luận "thuốc có tác dụng".

Cách chọn nhanh:

| Dữ liệu của bạn | Dùng |
| --- | --- |
| Cùng đối tượng đo hai lần, kết quả là số, dữ liệu đẹp và nhiều | t-test cho hiệu d \[tr. 29\] |
| Cùng đối tượng đo hai lần, kết quả là số, ít mẫu hoặc có giá trị bất thường | **Wilcoxon signed-rank** |
| Cùng đối tượng đo hai lần, kết quả là có/không | **McNemar** |
| Hai nhóm người khác nhau, kết quả là số | Hai mẫu \[tr. 32–34\] hoặc Mann–Whitney |
| Hai nhóm người khác nhau, kết quả là có/không | Hai tỷ lệ \[tr. 35\] |

Một điểm dễ nhầm: "phi tham số" không có nghĩa là không có toán. Nó chỉ có nghĩa là **không cần giả sử dữ liệu theo phân phối chuẩn**.

## 5. Nhóm phải nộp gì và ta làm thế nào

Đề yêu cầu một buổi thuyết trình có: giới thiệu; so sánh với các phương pháp khác; giải thích cách làm; **ít nhất 3 ví dụ mỗi phương pháp**; code Python **tự viết**, không gọi hàm kiểm định có sẵn. Slide và code nén thành `<tên_nhóm>.zip`, nộp Teams **trước buổi thuyết trình 1 ngày**.

Nhóm đã chọn **hướng A**: mọi ví dụ gần với ngành IT, giải theo đúng 5 bước trong vở \[tr. 27\] (đặt giả thuyết → chọn thống kê → tính k → tìm miền bác bỏ → kết luận), rồi chạy mô phỏng hàng nghìn lần để chứng minh code đúng.

| Ví dụ | Câu hỏi | Phương pháp |
| --- | --- | --- |
| W1 | Code mới có chạy nhanh hơn code cũ? | Wilcoxon, giải tay |
| W2 | Ôn tập có làm điểm 30 SV tăng? | Wilcoxon, có hạng trùng |
| W3 | API có chậm hơn 200 ms? | Wilcoxon, có giá trị bất thường |
| M1 | Mô hình máy học nào đoán đúng hơn? | McNemar |
| M2 | Thuốc giảm đau có tác dụng? | McNemar, so với \[tr. 35\] |
| M3 | Tỷ lệ đạt có đổi sau khoá học? | McNemar, mẫu nhỏ |

Đã có sẵn:

- Code: thư mục `F:\thong-ke\final-project` (chạy `python examples.py` để xem 6 ví dụ, cần cài `numpy` và `matplotlib`).
- Slide 15 phút, có ghi chú người nói: [Wilcoxon và McNemar](https://claude.ai/artifact/BX6YEG6TuCikDZgK73ZQxo).

Gợi ý chia việc (điền tên vào):

- [ ] &#91;Tên\]: đăng ký đề tài trên Teams ngay, trước khi nhóm khác chọn
- [ ] &#91;Tên\]: trình bày giới thiệu và Wilcoxon (slide 1–8)
- [ ] &#91;Tên\]: trình bày McNemar (slide 9–14)
- [ ] &#91;Tên\]: trình bày code, chạy demo, kiểm chứng (slide 15–17)
- [ ] &#91;Tên\]: hỏi giảng viên có được dùng hàm phân phối của scipy không; đóng gói zip và nộp
- [ ] Cả nhóm: mỗi người tự giải tay lại W1 và M2 để trả lời được câu hỏi của giảng viên
