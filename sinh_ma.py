"""Sinh mã quà tặng cho chiến dịch khuyến mãi của ví MoMo."""


LIMIT = 100000


def clean_chars(chars):
    return sorted({ch.upper() for ch in chars if not ch.isspace()})


def _count(n, length):
    if length < 0:
        return 0
    if length == 0:
        return 1
    if n == 0:
        return 0
    if length == 1:
        return n
    return (n - 1) * _count(n, length - 1)


def count_codes(chars, length):
    return _count(len(clean_chars(chars)), length)


def _generate(cleaned, length):
    if length < 0:
        return []
    if length == 0:
        return [""]
    if not cleaned:
        return []
    smaller = _generate(cleaned, length - 1)
    result = []
    for code in smaller:
        for ch in cleaned:
            if not code or code[-1] != ch:
                result.append(code + ch)
    return result


def generate_codes(chars, length):
    return _generate(clean_chars(chars), length)


def codes_message(chars, length):
    cleaned = clean_chars(chars)
    if length <= 0 or not cleaned:
        return "Cấu hình mã không hợp lệ."
    total = count_codes(chars, length)
    if total == 0:
        return "Không sinh được mã nào với cấu hình này."
    if total > LIMIT:
        return f"Có {total} mã, vượt giới hạn {LIMIT} mã mỗi lần sinh."
    codes = generate_codes(chars, length)
    preview = ", ".join(codes[:3])
    return f"Đã sinh {len(codes)} mã, ví dụ: {preview}"


if __name__ == "__main__":
    print(codes_message("AB12", 3))
    print(generate_codes("AB12", 2))
    print(codes_message(" b a 1 a ", 2))
    print(codes_message("7", 3))
    print(codes_message("0123456789", 12))
    print(codes_message("", 4))
    print("Số mã dài 8 từ chữ A-Z và số 0-9:", count_codes("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 8))