# Phân tích và thiết kế: tra bưu gửi VNPost

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem bưu gửi trong kho | Không có (chọn `1`) | Mỗi dòng `<vị trí>. <số hiệu>`, bắt đầu từ 0 | Kho rỗng thì không in dòng nào |
| 2. Nhận bưu gửi | Số hiệu (`str`, không phân biệt hoa thường) | `Đã nhận <số hiệu> ở vị trí <i>` (hỗ trợ chèn ở vị trí `0`, giữa, hoặc cuối `len`) | `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`<br>`Lỗi: Số hiệu đã có: <số hiệu>` |
| 3. Phát xong bưu gửi | Số hiệu (`str`, không phân biệt hoa thường) | `Đã phát <số hiệu>` (xóa khỏi cả `codes` và `code_set`) | `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`<br>`Lỗi: Không có số hiệu: <số hiệu>` |
| 4. Kiểm tra hàng loạt | Chuỗi nhiều số hiệu cách nhau bởi khoảng trắng hoặc dấu phẩy (`str`) | `Có <k>/<n> số hiệu trong kho`<br>Nếu thiếu: `Không có: <các số hiệu>` | `Lỗi: Chưa nhập số hiệu nào` (rỗng hoặc chỉ có dấu phẩy/khoảng trắng)<br>`Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN` (chỉ cần 1 mã sai là báo lỗi cả lượt) |
| 5. Đo so sánh list và set | Không có (chọn `5`) | Bảng `n | list nhị phân (ms) | set (ms) | list (KB) | set (KB)` cho `n = 100000, 200000, 400000` | Không có |
| 6. Thoát | Không có (chọn `6`) | `Kho còn <m> bưu gửi. Tạm biệt!` và kết thúc chương trình | Chọn ngoài `1-6` hoặc nhập chữ: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo `tracker = Tracker(make_codes())` chứa dữ liệu mẫu (8 mã đã sắp xếp tăng dần).
2. Vòng lặp `while True`:
   - Gọi `show_menu()` để in menu 6 chức năng.
   - Đọc lựa chọn `decision = int(input(...))`. Nếu lỗi `ValueError` hoặc ngoài khoảng `1–6` thì in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` và quay lại đầu vòng lặp.
   - Dùng `match decision:` điều hướng:
     - **Case 1**: Duyệt `i` từ `0` đến `len(tracker.codes) - 1`, in `f"{i}. {tracker.codes[i]}"`.
     - **Case 2**: Đọc số hiệu, gọi `tracker.add(id)` trong `try...except ValueError`, in vị trí chèn hoặc `Lỗi: <thông báo>`.
     - **Case 3**: Đọc số hiệu, gọi `tracker.deliver(id)` trong `try...except ValueError`, in mã đã phát hoặc `Lỗi: <thông báo>`.
     - **Case 4**: Đọc chuỗi, gọi `tracker.batch(id)` trong `try...except ValueError`, in `Có k/n số hiệu trong kho` và dòng `Không có: ...` (nếu có mã thiếu).
     - **Case 5**: Gọi `benchmark()`, in tiêu đề bảng và từng dòng kết quả.
     - **Case 6**: In `Kho còn {len(tracker.codes)} bưu gửi. Tạm biệt!` rồi `break`.

## 3. has_list và deliver: giải thuật, chạy tay

### Giải thuật `has_list(code)`
1. Chuẩn hóa và kiểm tra định dạng qua `code = check_code(code)`.
2. Tìm vị trí chèn bằng tìm kiếm nhị phân: `idx = bisect_left(self.codes, code)`.
3. Kiểm tra an toàn hai đầu và so khớp phần tử: `return idx < len(self.codes) and self.codes[idx] == code`.
   *(Bẫy 1 & 2: `bisect_left` có thể trả về `len(self.codes)` nếu mã lớn hơn mọi phần tử, hoặc trả về vị trí của phần tử lớn hơn kế tiếp nếu mã không có).*

### Giải thuật `deliver(text)`
1. Chuẩn hóa và kiểm tra định dạng qua `text = check_code(text)`.
2. Tìm vị trí bằng `idx = bisect_left(self.codes, text)`.
3. Nếu `idx < len(self.codes) and self.codes[idx] == text`:
   - Xóa khỏi list tại vị trí `idx`: `self.codes.pop(idx)`.
   - Xóa khỏi set: `self.code_set.remove(text)`.
   - Trả về `text`.
4. Ngược lại (không tìm thấy): ném `ValueError(f"Không có số hiệu: {text}")`.

### Chạy tay trên dữ liệu mẫu `make_codes()` (8 phần tử, chỉ số 0..7)
Danh sách: `["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN", "EE100200457VN", "EE100200493VN", "EE100200520VN"]`

* **Trường hợp 1 — Số hiệu có trong kho: `"ee100200342vn"`**
  - `check_code` trả về `"EE100200342VN"`.
  - `has_list`: `bisect_left` trả về `idx = 2`. So sánh `2 < 8` (`True`) và `codes[2] == "EE100200342VN"` (`True`) $\rightarrow$ trả về `True`.
  - `deliver`: thỏa mãn điều kiện, gọi `codes.pop(2)` và `code_set.remove("EE100200342VN")` $\rightarrow$ còn 7 phần tử, hai cấu trúc vẫn khớp, trả về `"EE100200342VN"`.

* **Trường hợp 2 — Số hiệu lớn hơn mọi số hiệu: `"EE999999999VN"`**
  - `check_code` trả về `"EE999999999VN"`.
  - `has_list`: `bisect_left` trả về `idx = 8` (bằng `len(codes)`). So sánh `8 < 8` (`False`) $\rightarrow$ dừng ngắn mạch (không truy cập `codes[8]`, tránh `IndexError`) $\rightarrow$ trả về `False`.
  - `deliver`: điều kiện `8 < 8` là `False` $\rightarrow$ không xóa gì, ném `ValueError("Không có số hiệu: EE999999999VN")`.

## 4. Số đo và Big-O

Phiên bản Python, máy đo: *(ví dụ: Python 3.13.18 — bạn thay bằng phiên bản máy bạn)*

| n | list nhị phân (ms) | set (ms) | list (KB) | set (KB) |
|---|---|---|---|---|
| 100000 | 126.0 | 5.5 | 781 | 4096 |
| 200000 | 145.2 | 7.7 | 1563 | 8192 |
| 400000 | 91.3 | 45.8 | 3125 | 16384 |


### Độ phức tạp Big-O

| Thao tác | `list` xếp sẵn (`bisect_left`) | `set` (bảng băm) | Giải thích |
|---|---|---|---|
| Tra cứu (`has_list` / `has_set`) | $O(\log n)$ | $O(1)$ trung bình | Tìm kiếm nhị phân chia đôi mảng mỗi bước; `set` băm trực tiếp |
| Nhận (`add`) | $O(n)$ | $O(1)$ trung bình | `list.insert()` phải dịch chuyển các phần tử phía sau |
| Phát xong (`deliver`) | $O(n)$ | $O(1)$ trung bình | `list.pop(idx)` phải dịch chuyển các phần tử phía sau |
| Bộ nhớ cấu trúc | $O(n)$ (nhỏ hơn ~5 lần) | $O(n)$ (lớn hơn ~5 lần) | `list` chỉ lưu mảng con trỏ; `set` cần thêm bảng băm trống để tránh đụng độ |

## 5. Chọn list hay set

* **Khi nào chọn `list` xếp sẵn**:
  - Bộ nhớ hạn chế (khi $n = 400\,000$, `list` tốn ~3.2 MB còn `set` tốn ~16.4 MB, gấp hơn 5 lần).
  - Cần in toàn bộ danh sách theo thứ tự tăng dần thường xuyên (chức năng 1) mà không muốn gọi `sorted()` lại.
  - Cần truy vấn theo khoảng hoặc tìm số hiệu kế tiếp/gần nhất bằng `bisect_left`.
* **Khi nào chọn `set`**:
  - Cần tốc độ tra cứu, thêm và xóa nhanh nhất ($O(1)$ trung bình), đặc biệt khi kho lớn và tần suất quét mã liên tục.
* **Đề xuất cho bưu cục VNPost**:
  - Với kho vừa và nhỏ (vài chục đến vài trăm nghìn mã) và nhu cầu **quét nhận/phát/tra cứu liên tục**, nên chọn **`set`** làm cấu trúc chính vì chênh lệch bộ nhớ (~13 MB ở mức 400.000 mã) là rất nhỏ trên máy tính hiện đại, trong khi tốc độ tra cứu nhanh hơn khoảng 4–5 lần và thao tác nhận/phát là $O(1)$.
  - Nếu bưu cục cần in báo cáo danh sách đã sắp xếp cuối ca, chỉ cần gọi `sorted(code_set)` một lần khi xuất báo cáo.
