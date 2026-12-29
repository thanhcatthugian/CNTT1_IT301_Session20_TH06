"""Chương trình menu dòng lệnh tra bưu gửi VNPost. Chạy: python main.py"""
from buu_gui import Tracker, make_codes, check_code, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPOST - TRA BƯU GỬI EMS =====")
    print("1. Xem bưu gửi trong kho")
    print("2. Nhận bưu gửi")
    print("3. Phát xong bưu gửi")
    print("4. Kiểm tra hàng loạt")
    print("5. Đo so sánh list và set")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    code = make_codes()
    tracker = Tracker(code)
    while True:
        show_menu()
        try:
            decision = int(input("Chọn chức năng (1-6): "))
            match decision:
                case 1:
                    for i in range(len(tracker.codes)):
                        print(f"{i}. {tracker.codes[i]}")
                case 2:
                    id = input("Số hiệu: ").strip().upper()
                    try:
                        data = tracker.add(id)
                        print(f"Đã nhận {data[0]} ở vị trí {data[1]}")
                    except ValueError as a:
                        print(f"Lỗi: {a}")
                case 3:
                    id = input("Số hiệu: ").strip().upper()
                    try:
                        data = tracker.deliver(id)
                        print(f"Đã phát {data}")
                    except ValueError as a:
                        print(f"Lỗi: {a}")
                case 4:
                    id = input("Số hiệu: ").strip().upper()
                    try:
                        found,miss= tracker.batch(id)
                        print(f"Có {len(found)}/{len(found) + len(miss)} số hiệu trong kho")
                        if miss:
                            print(f"Không có: {', '.join(miss)}")
                    except ValueError as a:
                        print(f"Lỗi: {a}")
                case 5:
                    data = benchmark()
                    print("n | list nhị phân (ms) | set (ms) | list (KB) | set (KB)")
                    for i in data:
                        print(f"{i[0]} | {i[1]} | {i[2]} | {i[3]} | {i[4]}")
                case 6:
                    print(f"Kho còn {len(tracker.codes)} bưu gửi. Tạm biệt!")
                    break
                case _:
                    print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
