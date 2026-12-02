# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem tóm tắt hai sổ | Lựa chọn menu: "1" (str) | 2 dòng gồm số giao dịch và tổng tiền của Hệ thống và Ngân hàng | Bẫy sổ rỗng: in 0 giao dịch, tổng 0đ |
| 2. Thêm giao dịch | Chọn sổ "1" hoặc "2" (str), mã giao dịch (str), số tiền (str) | Thêm vào cuối sổ, in "Đã thêm <MÃ> <tiền>. Sổ có <k> giao dịch." | Bẫy 3: mã sai dạng -> "Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên"; mã trùng -> "Lỗi: Mã <MÃ> đã có trong sổ"; tiền không phải nguyên dương -> "Lỗi: Số tiền phải là số nguyên dương". Bẫy 5: chọn sổ khác 1-2 -> "Lựa chọn không hợp lệ." |
| 3. Đối soát | Chọn giải pháp "1" hoặc "2" (str) | In 3 dòng: Chỉ có ở hệ thống, Chỉ có ở ngân hàng, Lệch số tiền (xếp tăng dần theo mã) | Bẫy 1 (khác thứ tự): vẫn khớp đúng. Bẫy 2 (sổ rỗng): nhóm rỗng in "(không có)", sổ kia vào nhóm "chỉ có ở". Bẫy 4: không làm đổi thứ tự 2 sổ gốc. Bẫy 5: chọn khác 1-2 -> "Lựa chọn không hợp lệ." |
| 4. Đo so sánh hai giải pháp | Lựa chọn menu: "4" (str) | Bảng thời gian (ms) và tỉ lệ tăng của 2 giải pháp với n = 1000, 2000, 4000 | Không ảnh hưởng dữ liệu 2 sổ hiện tại |
| 5. Thoát / Menu chính | Lựa chọn "1".."5" (str) | Chọn "5": in "Đã lưu biên bản đối soát. Tạm biệt!" và thoát | Bẫy 5: nhập ngoài 1-5 -> "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5." và hỏi lại |

## 2. Luồng chương trình

1. Khởi tạo hai sổ mẫu bằng `system, bank = make_books()`.
2. Lặp vô hạn cho đến khi người dùng chọn thoát:
   - Gọi `show_menu()` để in menu 5 chức năng.
   - Đọc lựa chọn `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: gọi `summary(system)` và `summary(bank)`, in số giao dịch và tổng tiền (dùng `money()`).
   - Nếu `choice == "2"`: gọi `add_menu(system, bank)` (chọn sổ 1 hoặc 2; sai thì báo không hợp lệ và quay về menu chính; đúng thì nhập mã và tiền, gọi `add_tx`, bắt `ValueError` để in `Lỗi: ...` mà không dừng chương trình).
   - Nếu `choice == "3"`: gọi `reconcile_menu(system, bank)` (chọn giải pháp 1 hoặc 2; sai thì báo không hợp lệ; đúng thì gọi `reconcile_v1` hoặc `reconcile_v2` rồi gọi `print_result`).
   - Nếu `choice == "4"`: gọi `benchmark_menu()` (gọi `benchmark((1000, 2000, 4000))` rồi in bảng kèm tỉ lệ so với n trước).
   - Nếu `choice == "5"`: in `"Đã lưu biên bản đối soát. Tạm biệt!"` và `break`.
   - Trường hợp khác: in `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."`.

## 3. Hai giải pháp đối soát

### Giải pháp 1

Ý tưởng:
Duyệt từng giao dịch trong sổ hệ thống rồi tìm tuần tự từ đầu đến cuối sao kê ngân hàng. Nếu thấy mã giống nhau thì so số tiền, khác nhau thì thêm vào danh sách lệch tiền; nếu dò hết mà không thấy thì thêm mã vào danh sách chỉ có ở hệ thống. Tiếp theo làm ngược lại: duyệt từng giao dịch bên ngân hàng, dò tuần tự bên hệ thống, không thấy thì thêm vào danh sách chỉ có ở ngân hàng. Cuối cùng sắp xếp cả ba danh sách kết quả tăng dần theo mã. Hai sổ ban đầu không bị chỉnh sửa.

Minh họa trên dữ liệu mẫu:
- Hệ thống: `[VP1001, 150k], [VP1002, 2300k], [VP1003, 89k], [VP1005, 560k], [VP1006, 1200k]`
- Ngân hàng: `[VP1006, 1200k], [VP1001, 150k], [VP1003, 98k], [VP1004, 45k], [VP1002, 2300k]`
- Lượt 1 (dò từ hệ thống sang ngân hàng):
  - `VP1001` (150k) -> tìm thấy ở ngân hàng (150k): khớp
  - `VP1002` (2300k) -> tìm thấy ở ngân hàng (2300k): khớp
  - `VP1003` (89k) -> tìm thấy ở ngân hàng (98k): lệch tiền -> thêm `(VP1003, 89000, 98000)`
  - `VP1005` (560k) -> dò hết ngân hàng không thấy -> thêm `VP1005` vào chỉ có ở hệ thống
  - `VP1006` (1200k) -> tìm thấy ở ngân hàng (1200k): khớp
- Lượt 2 (dò từ ngân hàng sang hệ thống): `VP1006, VP1001, VP1003, VP1002` đều có; riêng `VP1004` không thấy -> thêm `VP1004` vào chỉ có ở ngân hàng.

Mã giả:
```text
Hàm reconcile_v1(system, bank):
    only_system = [], only_bank = [], diff_amount = []

    Với mỗi (sys_code, sys_amount) trong system:
        found = False
        Với mỗi (bank_code, bank_amount) trong bank:
            Nếu bank_code == sys_code:
                found = True
                Nếu sys_amount != bank_amount:
                    thêm (sys_code, sys_amount, bank_amount) vào diff_amount
                dừng vòng trong
        Nếu not found:
            thêm sys_code vào only_system

    Với mỗi (bank_code, _) trong bank:
        Nếu không tìm thấy bank_code trong system:
            thêm bank_code vào only_bank

    Sắp xếp only_system, only_bank, diff_amount tăng dần
    Trả về (only_system, only_bank, diff_amount)
```

### Giải pháp 2

Ý tưởng:
Không dùng dict hay set. Ta tạo hai bản sao của hai sổ và sắp xếp tăng dần theo mã bằng `sorted(system)` và `sorted(bank)` (sổ gốc giữ nguyên). Sau đó dùng hai con trỏ `i` (ở sổ hệ thống đã xếp) và `j` (ở sổ ngân hàng đã xếp) đi song song từ đầu đến cuối:
- Nếu mã ở `i` bằng mã ở `j`: so số tiền (khác thì ghi vào `diff_amount`), tăng cả `i` và `j`.
- Nếu mã ở `i` nhỏ hơn mã ở `j`: vì sổ ngân hàng đã tăng dần nên mã ở `i` chắc chắn không có bên ngân hàng -> thêm vào `only_system`, tăng `i`.
- Nếu mã ở `i` lớn hơn mã ở `j`: mã ở `j` không có bên hệ thống -> thêm vào `only_bank`, tăng `j`.
- Khi một sổ hết trước, duyệt nốt phần dư của sổ kia để thêm vào nhóm "chỉ có ở" tương ứng. Vì đi từ mã nhỏ đến lớn nên 3 danh sách kết quả tự động xếp tăng dần sẵn.

Minh họa trên dữ liệu mẫu sau khi sắp xếp bản sao:
```text
sys_sorted : [VP1001(150k), VP1002(2300k), VP1003(89k), VP1005(560k), VP1006(1200k)]
bank_sorted: [VP1001(150k), VP1002(2300k), VP1003(98k), VP1004(45k),  VP1006(1200k)]

i=0, j=0: VP1001 == VP1001 (150k == 150k) -> khớp, i=1, j=1
i=1, j=1: VP1002 == VP1002 (2300k == 2300k) -> khớp, i=2, j=2
i=2, j=2: VP1003 == VP1003 (89k != 98k) -> diff_amount += (VP1003, 89000, 98000), i=3, j=3
i=3, j=3: VP1005 > VP1004 -> only_bank += VP1004, j=4
i=3, j=4: VP1005 < VP1006 -> only_system += VP1005, i=4
i=4, j=4: VP1006 == VP1006 (1200k == 1200k) -> khớp, i=5, j=5 -> kết thúc
```

Mã giả:
```text
Hàm reconcile_v2(system, bank):
    sys_sorted = sorted(system)
    bank_sorted = sorted(bank)
    only_system = [], only_bank = [], diff_amount = []
    i = 0, j = 0

    Trong khi i < len(sys_sorted) và j < len(bank_sorted):
        Nếu sys_sorted[i][0] == bank_sorted[j][0]:
            Nếu sys_sorted[i][1] != bank_sorted[j][1]:
                thêm (mã, tiền hệ thống, tiền ngân hàng) vào diff_amount
            i = i + 1; j = j + 1
        Ngược lại nếu sys_sorted[i][0] < bank_sorted[j][0]:
            thêm sys_sorted[i][0] vào only_system
            i = i + 1
        Ngược lại:
            thêm bank_sorted[j][0] vào only_bank
            j = j + 1

    Thêm các mã còn lại của sys_sorted (từ i trở đi) vào only_system
    Thêm các mã còn lại của bank_sorted (từ j trở đi) vào only_bank
    Trả về (only_system, only_bank, diff_amount)
```

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n * m) hay O(n^2); n tăng gấp đôi thì thời gian tăng khoảng 4 lần (4000 giao dịch mất 574.6 ms) | O(n log n + m log m); n tăng gấp đôi thời gian chỉ tăng hơn 2 lần (4000 giao dịch mất 5.0 ms; 100.000 giao dịch mất 313.1 ms) |
| Bộ nhớ phụ | O(k) cho 3 danh sách kết quả (tối đa O(n + m)) | O(n + m) để lưu hai bản sao đã sắp xếp và danh sách kết quả |
| Độ dễ đọc | Rất trực quan, hai vòng for lồng nhau dễ hiểu ngay | Hơi dài hơn vì có sắp xếp và hai con trỏ i, j nhưng luồng vẫn rõ ràng |
| Dễ bảo trì | Dễ sửa nhưng lặp logic dò 2 chiều; khó mở rộng khi dữ liệu tăng | Logic gọn một lượt duyệt hai con trỏ, dễ mở rộng thêm tiêu chí đối soát |
| Phù hợp ngày sale | Không phù hợp: với 100.000 giao dịch ước tính mất hàng trăm giây (khoảng vài phút trở lên), dễ quá giờ chốt sổ | Rất phù hợp: chạy 100.000 giao dịch chỉ mất khoảng 0.31 giây |

Phiên bản Python, máy đo: Python 3.13.9, Windows 10.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 34.1 | 1.1 |
| 2.000 | 145.0 (x4.3) | 2.2 (x2.1) |
| 4.000 | 574.6 (x4.0) | 5.0 (x2.2) |

Lựa chọn và lý do:
Chọn giải pháp 2 (`reconcile_v2`) cho ngày sale. Lý do là ngày sale có trên 100.000 giao dịch, giải pháp 1 có độ phức tạp O(n^2) tăng gấp 4 lần mỗi khi n tăng đôi nên sẽ rất chậm và có nguy cơ trễ giờ chốt sổ; trong khi giải pháp 2 là O(n log n), đo thực tế trên 4.000 giao dịch đã nhanh hơn hơn 100 lần (5.0 ms so với 574.6 ms) và chạy 100.000 giao dịch chỉ mất khoảng 0.31 giây, hoàn toàn đáp ứng yêu cầu chốt sổ cuối ngày.
