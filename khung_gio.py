"""Tìm khung giờ cao điểm đặt hàng của gian hàng trên Shopee."""


def parse_hour(text):
    """Trả về giờ (số nguyên 0..23) của chuỗi thời điểm dạng "HH:MM", hoặc None nếu chuỗi không hợp lệ (xem đề, mục 2.1)."""
    if not isinstance(text, str):
        return None
    cleaned = text.strip()
    if len(cleaned) != 5 or cleaned[2] != ":":
        return None

    hour_part = cleaned[:2]
    minute_part = cleaned[3:]
    # Kiểm tra toàn bộ là chữ số ASCII trước khi ép kiểu int
    if not (hour_part.isascii() and hour_part.isdigit() and minute_part.isascii() and minute_part.isdigit()):
        return None

    hour = int(hour_part)
    minute = int(minute_part)
    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return hour
    return None


def count_by_hour(times):
    """Trả về (list 24 số đếm đơn theo giờ, số dòng không hợp lệ) (xem đề, mục 2.2)."""
    # Cấp phát đúng 24 ô đếm cố định nên bộ nhớ phụ luôn là O(1), không phụ thuộc số đơn
    counts = [0] * 24
    invalid_count = 0
    # Duyệt danh sách đúng 1 lần -> thời gian O(n)
    for time_str in times:
        hour = parse_hour(time_str)
        if hour is None:
            invalid_count += 1
        else:
            counts[hour] += 1
    return counts, invalid_count


def peak_hour_message(times):
    """Trả về thông báo khung giờ cao điểm (xem đề, mục 2.3)."""
    counts, invalid_count = count_by_hour(times)

    best_hour = 0
    best_count = counts[0]
    # Duyệt cố định 24 giờ (O(1)); dùng dấu > nghiêm ngặt để ưu tiên giờ sớm hơn khi bằng nhau
    for hour in range(1, 24):
        if counts[hour] > best_count:
            best_count = counts[hour]
            best_hour = hour

    if best_count == 0:
        return f"Chưa có đơn hàng hợp lệ. Bỏ qua {invalid_count} dòng lỗi."
    return (
        f"Giờ cao điểm: {best_hour:02d}:00 - {best_hour:02d}:59 "
        f"({best_count} đơn). Bỏ qua {invalid_count} dòng lỗi."
    )


if __name__ == "__main__":
    times = ["20:15", " 09:05 ", "20:47", "13:30", "24:10", "21:02", "07:60", "20:59", "9:05", "13:01", "21:40"]
    print("parse_hour(\" 09:05 \"):", parse_hour(" 09:05 "), "| parse_hour(\"24:10\"):", parse_hour("24:10"))
    counts, invalid = count_by_hour(times)
    print("Số đơn lúc 20 giờ:", counts[20], "| số dòng lỗi:", invalid)
    print(peak_hour_message(times))
    print(peak_hour_message(["13:10", "08:00", "13:55", "08:30"]))
    print(peak_hour_message(["00:05", "23:59", "00:40"]))
    print(peak_hour_message(["25:00", "ab:cd"]))
    print(peak_hour_message([]))
