"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = code_text.strip().upper()
    if not code.startswith("VP") or len(code) < 6 or not (code[2:].isascii() and code[2:].isdigit()):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    for tx in book:
        if tx[0] == code:
            raise ValueError(f"Mã {code} đã có trong sổ")

    raw_amount = amount_text.strip()
    try:
        amount = int(raw_amount)
    except ValueError:
        raise ValueError("Số tiền phải là số nguyên dương")
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """(số giao dịch, tổng tiền)."""
    total_amount = 0
    for tx in book:
        total_amount += tx[1]
    return len(book), total_amount


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_system = []
    only_bank = []
    diff_amount = []

    # Với mỗi giao dịch ở hệ thống, tìm tuần tự trong sao kê ngân hàng -> O(n * m)
    for sys_code, sys_amount in system:
        found = False
        for bank_code, bank_amount in bank:
            if bank_code == sys_code:
                found = True
                if sys_amount != bank_amount:
                    diff_amount.append((sys_code, sys_amount, bank_amount))
                break
        if not found:
            only_system.append(sys_code)

    # Tìm các giao dịch chỉ có ở ngân hàng -> O(m * n)
    for bank_code, _ in bank:
        found = False
        for sys_code, _ in system:
            if sys_code == bank_code:
                found = True
                break
        if not found:
            only_bank.append(bank_code)

    only_system.sort()
    only_bank.sort()
    diff_amount.sort()
    return only_system, only_bank, diff_amount


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    # Sắp xếp trên hai bản sao để không làm thay đổi sổ gốc -> O(n log n + m log m)
    sys_sorted = sorted(system)
    bank_sorted = sorted(bank)

    only_system = []
    only_bank = []
    diff_amount = []

    # Duyệt đồng thời hai sổ đã sắp xếp bằng hai con trỏ -> O(n + m)
    i = 0
    j = 0
    sys_len = len(sys_sorted)
    bank_len = len(bank_sorted)

    while i < sys_len and j < bank_len:
        sys_code, sys_amount = sys_sorted[i]
        bank_code, bank_amount = bank_sorted[j]
        if sys_code == bank_code:
            if sys_amount != bank_amount:
                diff_amount.append((sys_code, sys_amount, bank_amount))
            i += 1
            j += 1
        elif sys_code < bank_code:
            only_system.append(sys_code)
            i += 1
        else:
            only_bank.append(bank_code)
            j += 1

    # Phần còn lại của sổ nào chưa duyệt hết thuộc nhóm "chỉ có ở" sổ đó
    while i < sys_len:
        only_system.append(sys_sorted[i][0])
        i += 1
    while j < bank_len:
        only_bank.append(bank_sorted[j][0])
        j += 1

    return only_system, only_bank, diff_amount


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        ms_v1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number) * 1000 / number
        ms_v2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number) * 1000 / number
        rows.append((n, ms_v1, ms_v2))
    return rows
