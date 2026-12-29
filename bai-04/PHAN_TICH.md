# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự lên máy bay | `choice = "1"` (`str`), danh sách `passengers` (`list[list[str]]`) | Từng dòng `<stt>. <mã vé> \| <nhóm> \| ghế <ghế>`, không làm thay đổi `passengers` | Bẫy 5 (hết khách chờ): `Không còn khách chờ` |
| 2. Check-in hành khách | `ticket` (`str`), `group` (`str`), `seat` (`str`) | Chuẩn hóa hoa/thường (`vj1007` → `VJ1007`, `thường` → `Thường`, `25d` → `25D`), thêm vào `passengers`, in `Đã check-in <mã>` | Sai mã vé: `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`<br>Trùng mã vé (kể cả viết thường): `Lỗi: Hành khách đã check-in: <mã>`<br>Sai nhóm: `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`<br>Sai ghế: `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`<br>Trùng ghế (kể cả viết thường): `Lỗi: Ghế <ghế> đã có người` |
| 3. Mời khách lên máy bay | `k_text` (`str`) | Lấy `k` khách đầu theo `boarding_order(passengers)`, xóa khỏi `passengers`, in `Mời lên máy bay: <mã>, <mã>` | Hết khách chờ: `Không còn khách chờ`<br>`k <= 0`, `k > len(passengers)`, hoặc không phải số nguyên: `Lỗi: Số khách phải từ 1 đến <n>` |
| 4. Thoát | `choice = "4"` (`str`) | In `Còn <n> khách chờ. Tạm biệt!` và kết thúc vòng lặp | — |
| Nhập menu sai | `choice` khác `"1"`–`"4"` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

```text
1. Khởi tạo danh sách passengers = make_passengers().
2. Lặp vô hạn:
   a. Gọi show_menu() và đọc choice từ người dùng.
   b. Nếu choice == "1":
      - Gọi ordered = boarding_order(passengers) (bản chép đã sắp xếp).
      - Nếu ordered rỗng thì in "Không còn khách chờ".
      - Ngược lại in lần lượt "<i>. <mã> | <nhóm> | ghế <ghế>".
   c. Nếu choice == "2":
      - Đọc ticket, group, seat.
      - Gọi check_in(passengers, ticket, group, seat) trong try/except ValueError.
      - Thành công: in "Đã check-in <mã>".
      - Lỗi: in "Lỗi: <thông báo lỗi>".
   d. Nếu choice == "3":
      - Nếu passengers rỗng thì in "Không còn khách chờ" và quay lại đầu vòng lặp.
      - Đọc k_text.
      - Gọi board(passengers, k_text) trong try/except ValueError.
      - Thành công: in "Mời lên máy bay: <mã 1>, <mã 2>, ...".
      - Lỗi: in "Lỗi: <thông báo lỗi>".
   e. Nếu choice == "4":
      - In "Còn <len(passengers)> khách chờ. Tạm biệt!" và thoát vòng lặp.
   f. Trường hợp còn lại:
      - In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.".
```

## 3. Khóa so sánh ba tiêu chí

Mỗi hành khách `[mã_vé, nhóm, ghế]` được ánh xạ sang một bộ (tuple) gồm 3 phần tử bằng hàm `_boarding_key(passenger)`:

```python
(group_rank(passenger[1]), -row, letter)
```

Trong Python, hai tuple được so sánh tuần tự từng phần tử từ trái sang phải theo thứ tự **tăng dần**:

1. `group_rank(nhóm)`: trả về `0` (`Hỗ trợ đặc biệt`), `1` (`SkyBoss`), hoặc `2` (`Thường`) — giá trị nhỏ đứng trước nên đúng thứ tự ưu tiên.
2. `-row`: đổi dấu số hàng (từ `1..40` thành `-1..-40`). Vì so sánh tăng dần nên `-31 < -12 < -2 < -1`, do đó hàng lớn (cuối máy bay) tự động đứng trước hàng nhỏ mà không cần viết logic so sánh riêng hay đảo ngược danh sách.
3. `letter`: ký tự chữ ghế từ `'A'` đến `'F'`, so sánh tăng dần theo bảng mã ASCII nên `'31A'` đứng trước `'31F'`.

Cách thiết kế này gom trọn 3 tiêu chí (tăng – giảm – tăng) vào một phép so sánh tuple duy nhất `key_a > key_b`.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước

1. Tạo bản chép độc lập `copied = [item[:] for item in passengers]` để không sửa danh sách gốc.
2. Duyệt `i` từ `1` đến `len(copied) - 1`:
   - Lưu `current = copied[i]` và `current_key = _boarding_key(current)`.
   - Đặt `j = i - 1`.
   - Trong khi `j >= 0` và `_boarding_key(copied[j]) > current_key`:
     - Dịch phần tử `copied[j]` sang phải: `copied[j + 1] = copied[j]`.
     - Giảm `j = j - 1`.
   - Chèn `current` vào vị trí `copied[j + 1]`.
3. Trả về `copied`.

### Lưu đồ

```mermaid
flowchart TD
    A["Bắt đầu"] --> B["copied = bản chép passengers"]
    B --> C["i = 1"]
    C --> D{"i < len(copied)?"}
    D -- "Không" --> E["Trả về copied"]
    D -- "Có" --> F["Lưu current = copied[i], current_key, j = i - 1"]
    F --> G{"j >= 0 và _boarding_key(copied[j]) > current_key?"}
    G -- "Có" --> H["Dịch copied[j] sang copied[j + 1], giảm j"]
    H --> G
    G -- "Không" --> I["Chèn current vào copied[j + 1], tăng i"]
    I --> D
    E --> J["Kết thúc"]
```

### Chạy tay trên 6 khách mẫu

Danh sách ban đầu từ `make_passengers()`:

| Mã vé | Nhóm | Ghế | Khóa `(rank, -row, letter)` |
|---|---|---|---|
| `VJ1001` | Thường | `12C` | `(2, -12, 'C')` |
| `VJ1002` | SkyBoss | `2A` | `(1, -2, 'A')` |
| `VJ1003` | Thường | `31F` | `(2, -31, 'F')` |
| `VJ1004` | Hỗ trợ đặc biệt | `18B` | `(0, -18, 'B')` |
| `VJ1005` | Thường | `31A` | `(2, -31, 'A')` |
| `VJ1006` | SkyBoss | `1C` | `(1, -1, 'C')` |

Các bước chèn:

| Bước (`i`) | Phần tử xét (`current` / khóa) | Dịch chuyển | Mảng `copied` sau bước |
|---|---|---|---|
| Ban đầu | — | — | `[VJ1001, VJ1002, VJ1003, VJ1004, VJ1005, VJ1006]` |
| `i = 1` | `VJ1002` `(1, -2, 'A')` | `VJ1001` `(2, -12, 'C')` > `(1, -2, 'A')` → dịch `VJ1001` sang phải | `[VJ1002, VJ1001, VJ1003, VJ1004, VJ1005, VJ1006]` |
| `i = 2` | `VJ1003` `(2, -31, 'F')` | `VJ1001` `(2, -12, 'C')` > `(2, -31, 'F')` → dịch `VJ1001`; dừng ở `VJ1002` `(1, -2, 'A')` | `[VJ1002, VJ1003, VJ1001, VJ1004, VJ1005, VJ1006]` |
| `i = 3` | `VJ1004` `(0, -18, 'B')` | Dịch lần lượt `VJ1001`, `VJ1003`, `VJ1002` sang phải (đều lớn hơn) | `[VJ1004, VJ1002, VJ1003, VJ1001, VJ1005, VJ1006]` |
| `i = 4` | `VJ1005` `(2, -31, 'A')` | Dịch `VJ1001` `(2, -12, 'C')`, rồi dịch `VJ1003` `(2, -31, 'F')`; dừng ở `VJ1002` `(1, -2, 'A')` | `[VJ1004, VJ1002, VJ1005, VJ1003, VJ1001, VJ1006]` |
| `i = 5` | `VJ1006` `(1, -1, 'C')` | Dịch `VJ1001`, `VJ1003`, `VJ1005` (đều có `rank = 2`); dừng ở `VJ1002` `(1, -2, 'A')` vì `(1, -2, 'A') < (1, -1, 'C')` | `[VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001]` |

Kết quả cuối cùng: `VJ1004` → `VJ1002` → `VJ1006` → `VJ1005` → `VJ1003` → `VJ1001`.
Danh sách `passengers` ban đầu giữ nguyên thứ tự check-in.
