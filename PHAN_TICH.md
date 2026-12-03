# Phân tích và thiết kế: sinh mã quà tặng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `clean_chars` | `chars`: `str` | `list[str]` gồm các ký tự in hoa, không khoảng trắng, không trùng, xếp tăng dần (VD: `"AB12"` → `['1', '2', 'A', 'B']`) | Bẫy 1 (`" b a 1 a "`): `['1', 'A', 'B']`; chuỗi rỗng `""`: `[]` |
| `count_codes` | `chars`: `str`, `length`: `int` | `int`: số mã hợp lệ dài `length` (VD: `("AB12", 3)` → `36`) | Bẫy 2 (`length == 0`): `1`. Bẫy 3 (`("7", 3)`): `0`. Bẫy 4 (`("0123456789", 12)`): `313810596090` (tính trong `< 1s`) |
| `generate_codes` | `chars`: `str`, `length`: `int` | `list[str]`: mọi mã hợp lệ xếp tăng dần theo từ điển (VD: `("AB12", 2)` → 12 mã) | Bẫy 2 (`length == 0`): `[""]`. Bẫy 3 (`("7", 3)`): `[]`. Bẫy 5 (độ dài `0..4`): độ dài list bằng `count_codes`, xếp tăng dần |
| `codes_message` | `chars`: `str`, `length`: `int` | `"Đã sinh <k> mã, ví dụ: <3 mã đầu>"` | Bẫy 2 (`length <= 0` hoặc `chars` rỗng): `"Cấu hình mã không hợp lệ."`. Bẫy 3 (`total == 0`): `"Không sinh được mã nào với cấu hình này."`. Bẫy 4 (`total > 100000`): `"Có <total> mã, vượt giới hạn 100000 mã mỗi lần sinh."` |

## 2. Ba câu hỏi kiểm tra; độ sâu call stack; hàm viết bằng vòng lặp

| Hàm | Cơ sở | Phần ghép | Tiến về cơ sở | Độ sâu lớn nhất |
|---|---|---|---|---|
| `_count(n, length)` | `length < 0` → `0`; `length == 0` → `1`; `n == 0` → `0`; `length == 1` → `n` | `(n - 1) * _count(n, length - 1)` | `length` giảm `1` sau mỗi lời gọi (`length - 1`) | `L` (tối đa vài chục trong ngữ cảnh sinh mã dài `8..12`) |
| `_generate(cleaned, length)` | `length < 0` → `[]`; `length == 0` → `[""]`; `cleaned` rỗng → `[]` | Lấy `smaller = _generate(cleaned, length - 1)`, ghép thêm từng `ch` khác `code[-1]` vào cuối mỗi `code` | `length` giảm `1` sau mỗi lời gọi (`length - 1`) | `L` (chỉ gọi khi tổng số mã `<= 100.000`, nên `L` nhỏ, tối đa ~17 với 2 ký tự) |

- **Hàm viết bằng vòng lặp (`clean_chars`, vòng lặp trong `_generate`)**:
  - `clean_chars` chỉ là duyệt một chuỗi tuyến tính để lọc khoảng trắng, viết hoa và loại trùng rồi sắp xếp — dùng vòng lặp/comprehension đơn giản, trực quan, không tốn khung ngăn xếp (call stack) thừa.
  - Trong `_generate`, ở mỗi tầng độ dài `length`, việc duyệt `smaller` và `cleaned` để ghép chuỗi bằng vòng lặp giúp rõ ràng phần "ghép" theo từng tầng độ dài thay vì lồng thêm một hàm đệ quy phụ theo chỉ số.

## 3. Công thức đệ quy cho số mã; liệt kê tay độ dài 2

Gọi `n` là số ký tự phân biệt sau khi làm sạch (`n = len(clean_chars(chars))`) và `L` là độ dài mã:
- `C(n, 0) = 1` (mã rỗng `""`)
- `C(n, 1) = n` (mọi ký tự đều hợp lệ)
- Với `L >= 2`: mỗi mã hợp lệ dài `L - 1` có ký tự cuối cố định; ta có thể nối thêm bất kỳ ký tự nào trong `n - 1` ký tự còn lại (khác ký tự cuối đó). Do đó:
  $$C(n, L) = (n - 1) \times C(n, L - 1)$$

**Kiểm tra với `"AB12"` (`n = 4`, bộ ký tự `['1', '2', 'A', 'B']`)**:
- `L = 1`: `C(4, 1) = 4`
- `L = 2`: `C(4, 2) = 3 × 4 = 12`
- `L = 3`: `C(4, 3) = 3 × 12 = 36`

**Liệt kê tay độ dài 2**:
`12`, `1A`, `1B`, `21`, `2A`, `2B`, `A1`, `A2`, `AB`, `B1`, `B2`, `BA` → đúng **12 mã**.

## 4. Quá trình generate_codes("AB1", 2); vì sao thứ tự tăng dần

1. `clean_chars("AB1")` → `['1', 'A', 'B']`.
2. `_generate(['1', 'A', 'B'], 2)` gọi `_generate(['1', 'A', 'B'], 1)` → gọi `_generate(['1', 'A', 'B'], 0)` trả về `[""]`.
3. Tầng `L = 1`: nối từng ký tự trong `['1', 'A', 'B']` vào `""` → `['1', 'A', 'B']`.
4. Tầng `L = 2`: với mỗi `code` trong `['1', 'A', 'B']`, lần lượt nối `ch` trong `['1', 'A', 'B']` (bỏ qua nếu `ch == code[-1]`):
   - `code = "1"` + `'A'`, `'B'` → `"1A"`, `"1B"`
   - `code = "A"` + `'1'`, `'B'` → `"A1"`, `"AB"`
   - `code = "B"` + `'1'`, `'A'` → `"B1"`, `"BA"`
   - Kết quả: `['1A', '1B', 'A1', 'AB', 'B1', 'BA']`.

**Vì sao thứ tự kết quả tự động tăng dần?** Vì quy nạp theo độ dài `L`: danh sách `smaller` (độ dài `L - 1`) đã xếp tăng dần theo từ điển, và bộ ký tự `cleaned` cũng đã xếp tăng dần. Khi ta duyệt `code` theo thứ tự tăng dần của `smaller` (tiền tố nhỏ đứng trước) và với mỗi `code` lại duyệt `ch` theo thứ tự tăng dần của `cleaned` (hậu tố nhỏ đứng trước), mọi chuỗi `code + ch` tạo ra chắc chắn đúng thứ tự từ điển tăng dần mà không cần `sort()` lại.

## 5. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ |
|---|---|---|
| `count_codes` | `O(k log k + L)` (với `k` là độ dài chuỗi `chars` ban đầu để làm sạch; phần đệ quy chỉ tốn `O(L)`) | `O(k + L)` (list ký tự sạch + call stack sâu `L`) |
| `generate_codes` | `O(n · M)` trong đó `M ≈ n · (n - 1)^(L - 1)` là tổng số mã sinh ra (bùng nổ theo hàm mũ `O(n^L)`) | `O(M · L)` để lưu `M` chuỗi dài `L` |

**Vì sao `codes_message` phải gọi `count_codes` trước?** Vì `count_codes` chỉ thực hiện `L` phép nhân (`O(L)`), chạy tức thì ngay cả với `L = 12`, `n = 10` (`313.810.596.090` mã). Nhờ đếm trước, hệ thống từ chối ngay các cấu hình vượt `100.000` mã mà không cần gọi `generate_codes`, tránh tràn RAM và treo máy chủ.

## Nghiên cứu mở rộng

`itertools.product`: hàm sinh tích Descartes toàn bộ $n^L$ bộ ký tự (kể cả những bộ có ký tự đứng cạnh nhau giống nhau), sau đó mới lọc bỏ các chuỗi vi phạm quy tắc. Thử nghiệm trên bộ 10 ký tự `"0123456789"`:

| Độ dài | Số mã | Giống nhau? | generate_codes (giây) | product + lọc (giây) | Số bộ product xét |
|---|---|---|---|---|---|
| 3 | 810 | Có | 0.0001 | 0.0004 | 1.000 |
| 4 | 7.290 | Có | 0.0007 | 0.0048 | 10.000 |
| 5 | 65.610 | Có | 0.0052 | 0.0451 | 100.000 |

Phiên bản Python và máy đo: Python 3.13.13 (Windows)

Cách chọn cho hệ thống và lý do: Chọn `generate_codes` kết hợp `count_codes` kiểm tra ngưỡng trước, vì `generate_codes` cắt tỉa ngay các nhánh trùng ký tự cạnh nhau từ tầng thấp (không sinh ra các bộ thừa như `itertools.product`) nên chạy nhanh hơn ~7–9 lần ở độ dài 4–5, đồng thời không dùng thư viện ngoài quy định của bài.

Nguồn đã đọc:

1. Python Software Foundation, *itertools — Functions creating iterators for efficient looping (`itertools.product`)*: https://docs.python.org/3/library/itertools.html#itertools.product
2. Python Software Foundation, *Built-in Functions (`sorted`)*: https://docs.python.org/3/library/functions.html#sorted
