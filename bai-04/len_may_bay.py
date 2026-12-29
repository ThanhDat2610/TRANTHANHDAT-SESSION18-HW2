"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]
MSG_BAD_TICKET = "Mã vé phải có dạng VJ và 4 chữ số"
MSG_BAD_GROUP = "Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường"
MSG_BAD_SEAT = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    cleaned = str(text).strip().upper()
    if len(cleaned) < 2:
        raise ValueError(MSG_BAD_SEAT)
    row_text, letter = cleaned[:-1], cleaned[-1]
    if letter not in "ABCDEF" or not (row_text.isascii() and row_text.isdigit()):
        raise ValueError(MSG_BAD_SEAT)
    row = int(row_text)
    if not 1 <= row <= 40:
        raise ValueError(MSG_BAD_SEAT)
    return row, letter


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    target = str(name).strip().lower()
    for index, group_name in enumerate(GROUPS):
        if group_name.lower() == target:
            return index
    raise ValueError(MSG_BAD_GROUP)


def _boarding_key(passenger):
    """Khóa so sánh: nhóm tăng dần, hàng giảm dần (-row), chữ ghế tăng dần."""
    row, letter = parse_seat(passenger[2])
    return group_rank(passenger[1]), -row, letter


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    code = str(ticket).strip().upper()
    if len(code) != 6 or not code.startswith("VJ") or not (code[2:].isascii() and code[2:].isdigit()):
        raise ValueError(MSG_BAD_TICKET)
    if any(item[0].strip().upper() == code for item in passengers):
        raise ValueError(f"Hành khách đã check-in: {code}")

    rank = group_rank(group)
    row, letter = parse_seat(seat)
    canonical_seat = f"{row}{letter}"
    if any(item[2].strip().upper() == canonical_seat for item in passengers):
        raise ValueError(f"Ghế {canonical_seat} đã có người")

    passengers.append([code, GROUPS[rank], canonical_seat])
    return code


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    copied = [item[:] for item in passengers]
    for i in range(1, len(copied)):
        current = copied[i]
        current_key = _boarding_key(current)
        j = i - 1
        while j >= 0 and _boarding_key(copied[j]) > current_key:
            copied[j + 1] = copied[j]
            j -= 1
        copied[j + 1] = current
    return copied


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    waiting_count = len(passengers)
    msg_bad_count = f"Số khách phải từ 1 đến {waiting_count}"
    try:
        count = int(str(k_text).strip())
    except ValueError as error:
        raise ValueError(msg_bad_count) from error
    if not 1 <= count <= waiting_count:
        raise ValueError(msg_bad_count)

    # Xác định mã vé cần mời rồi cập nhật trực tiếp danh sách chờ
    invited_tickets = [item[0] for item in boarding_order(passengers)[:count]]
    invited_set = set(invited_tickets)
    passengers[:] = [item for item in passengers if item[0] not in invited_set]
    return invited_tickets
