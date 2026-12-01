# Phân tích và thiết kế: khung giờ cao điểm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `parse_hour(text)` | `text: str` (chuỗi thời điểm dạng `"HH:MM"`) | `int` từ `0` đến `23` (vd `"20:15"` -> `20`) | - Bẫy 1 (`" 09:05 "`): xóa khoảng trắng hai đầu vẫn trả về `9`<br>- Bẫy 2 (`"24:10"`, `"07:60"`, `"9:05"`, `"ab:cd"`, `""`, `"12-30"`, `"123:4"`): trả về `None`, không báo lỗi dừng chương trình |
| `count_by_hour(times)` | `times: list[str]` (danh sách các chuỗi thời điểm) | `tuple[list[int], int]` gồm list đúng 24 số nguyên (`counts[h]` là số đơn ở giờ `h`) và số dòng lỗi | - Bẫy 1: tính vào ô giờ tương ứng sau `strip()`<br>- Bẫy 2: không cộng vào ô nào, tăng bộ đếm `invalid_count` lên `1`<br>- Bẫy 5 (`[]` hoặc toàn dòng lỗi): trả về `([0]*24, len(times))` |
| `peak_hour_message(times)` | `times: list[str]` (danh sách các chuỗi thời điểm) | `str`: `"Giờ cao điểm: HH:00 - HH:59 (X đơn). Bỏ qua Y dòng lỗi."` | - Bẫy 3 (hai giờ cùng cao nhất, vd `13` và `08` đều 2 đơn): chọn giờ sớm hơn (`08:00 - 08:59`)<br>- Bẫy 4 (giờ 0 hoặc 8): định dạng đủ 2 chữ số (`00:00 - 00:59`, `08:00 - 08:59`)<br>- Bẫy 5 (không có đơn hợp lệ / `[]`): `"Chưa có đơn hàng hợp lệ. Bỏ qua Y dòng lỗi."` |

## 2. Vì sao 24 ô đếm là đủ; các ô khác 0 sau kịch bản chạy thử

- Vì một ngày chỉ có đúng 24 khung giờ cố định từ `0` đến `23`, và bài toán chỉ cần biết **số lượng đơn** trong mỗi khung giờ chứ không cần lưu danh sách mã hay chi tiết từng đơn. Mỗi đơn hợp lệ chỉ cần tăng `counts[hour] += 1` ngay khi duyệt qua một lần.
- Sau khi xử lý `times = ["20:15", " 09:05 ", "20:47", "13:30", "24:10", "21:02", "07:60", "20:59", "9:05", "13:01", "21:40"]` (11 dòng, gồm 3 dòng lỗi `"24:10"`, `"07:60"`, `"9:05"`), các ô khác 0 trong mảng 24 phần tử là:

| Giờ | Số đơn |
|---|---|
| 09 | 1 |
| 13 | 2 |
| 20 | 3 |
| 21 | 2 |

(Các ô giờ còn lại từ 0..23 đều bằng `0`; tổng số đơn hợp lệ = `8`, số dòng lỗi = `3`).

## 3. Các bước kiểm tra trong `parse_hour`

Thứ tự các bước kiểm tra trong `parse_hour(text)`:
1. Kiểm tra kiểu dữ liệu là chuỗi `str`; nếu không phải, trả về `None`.
2. Gọi `cleaned = text.strip()` để xóa khoảng trắng hai đầu (xử lý Bẫy 1 như `" 09:05 "`).
3. Kiểm tra độ dài `len(cleaned) == 5` và ký tự giữa `cleaned[2] == ":"`. Nếu sai, trả về `None`.
4. Tách `hour_part = cleaned[:2]` và `minute_part = cleaned[3:]`, kiểm tra cả hai đều là 2 chữ số ASCII (`isascii()` và `isdigit()`). Nếu sai, trả về `None`.
5. Ép kiểu `hour = int(hour_part)` và `minute = int(minute_part)`, kiểm tra miền giá trị `0 <= hour <= 23` và `0 <= minute <= 59`. Nếu thỏa, trả về `hour`; ngược lại trả về `None`.

**Vì sao phải kiểm tra độ dài và dấu `:` (cũng như toàn bộ là chữ số) trước khi gọi `int()`?**
- Nếu không kiểm tra độ dài trước, các chuỗi ngắn như `""` hoặc `"9:0"` sẽ gây lỗi `IndexError` khi truy cập `cleaned[2]` hoặc cắt sai vị trí; các chuỗi như `"9:05"` (4 ký tự) hay `"123:4"` (dấu `:` ở sai vị trí) có thể bị nhận nhầm nếu tách chuỗi tùy tiện.
- Nếu không kiểm tra dấu `:` và ký tự số trước khi gọi `int()`, các chuỗi chứa chữ cái hoặc ký tự lạ như `"ab:cd"`, `"12-30"`, `"+9:05"`, `"1 :05"` sẽ làm `int()` ném ngoại lệ `ValueError` (gây dừng chương trình) hoặc chấp nhận dấu `+`, `-`, khoảng trắng vốn sai định dạng `"HH:MM"`.

## 4. Mã giả của `peak_hour_message`

```text
HÀM peak_hour_message(times):
    (counts, invalid_count) <- count_by_hour(times)

    best_hour <- 0
    best_count <- counts[0]

    VÒNG LẶP hour TỪ 1 ĐẾN 23:
        NẾU counts[hour] > best_count THÌ   // Dùng dấu > nghiêm ngặt (không dùng >=)
            best_count <- counts[hour]
            best_hour <- hour
        KẾT THÚC NẾU
    KẾT THÚC VÒNG LẶP

    NẾU best_count == 0 THÌ
        TRẢ VỀ "Chưa có đơn hàng hợp lệ. Bỏ qua " + invalid_count + " dòng lỗi."
    KẾT THÚC NẾU

    TRẢ VỀ "Giờ cao điểm: " + định_dạng_2_chữ_số(best_hour) + ":00 - "
           + định_dạng_2_chữ_số(best_hour) + ":59 (" + best_count
           + " đơn). Bỏ qua " + invalid_count + " dòng lỗi."
KẾT THÚC HÀM
```

**Chỗ bảo đảm chọn khung giờ sớm hơn khi bằng nhau:** Vòng lặp duyệt `hour` tăng dần từ `0` đến `23` và chỉ cập nhật `best_hour` khi `counts[hour] > best_count` (dấu lớn hơn hẳn `>`). Do đó nếu gặp một giờ muộn hơn có cùng số đơn bằng `best_count`, điều kiện `>` là sai nên `best_hour` (giờ sớm hơn) được giữ nguyên.

## 5. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `parse_hour` | O(1) (xử lý chuỗi tối đa 5 ký tự sau `strip` nếu chuỗi đầu vào có độ dài hằng số; xét theo độ dài chuỗi đầu vào `L` là O(L)) | O(1) (hoặc O(L) cho chuỗi `strip`) |
| `count_by_hour` | O(n) (duyệt `n` dòng đúng 1 lần) | O(1) (chỉ dùng list cố định 24 số nguyên và biến đếm) |
| `peak_hour_message` | O(n) (`O(n)` cho `count_by_hour` + `O(24) = O(1)` để tìm max) | O(1) (chỉ dùng mảng 24 ô và vài biến đơn) |

So với cách lưu tất cả các giờ vào một list rồi sắp xếp:
- **Về thời gian:** Cách 24 ô đếm chỉ duyệt qua dữ liệu đúng một lần mất **O(n)**; cách lưu vào list rồi sắp xếp mất **O(n log n)**, chậm hơn rõ rệt khi `n` lên tới hàng trăm nghìn đơn.
- **Về bộ nhớ phụ:** Cách 24 ô đếm chỉ tốn **O(1)** (cố định 24 ô bất kể 10 đơn hay 500.000 đơn); cách lưu tất cả giờ vào list tốn **O(n)** bộ nhớ, tăng tuyến tính theo số lượng đơn.

## 6. Thêm khung giờ vắng nhất

- **Cần thêm vào thiết kế:** Không cần tạo thêm mảng hay lưu danh sách đơn mới — ta dùng lại chính mảng `counts` 24 ô đã có. Sau khi có `counts`, duyệt `hour` từ `0` đến `23`, chỉ xét các giờ có `counts[hour] > 0` để tìm `min_count` và `quietest_hour` (dùng điều kiện `counts[hour] < min_count` để ưu tiên giờ sớm hơn nếu bằng nhau; nếu không có giờ nào có đơn thì không có giờ vắng nhất).
- **Độ phức tạp có thay đổi không?** **Không.** Vòng lặp quét 24 ô đếm tốn thêm `O(24) = O(1)` thời gian và chỉ dùng thêm vài biến đơn (`min_hour`, `min_count`) nên độ phức tạp tổng thể vẫn là thời gian **O(n)** và bộ nhớ phụ **O(1)**.
