# Phân tích và thiết kế: tồn kho Coolmate

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Tra tồn theo mã** | Lựa chọn `"1"` (`str`), mã SKU (`str`, không phân biệt hoa thường) | `<SKU>: tồn <số lượng>` (ví dụ: `AT-BASIC-M: tồn 120`) | - **Bẫy 1 (tồn bằng 0):** vẫn tra được, in `QL-JOG-L: tồn 0`.<br>- **Bẫy 2 (mã chưa từng nhập):** `Lỗi: Không có mã <SKU>`. |
| **2. Nhập kho** | Lựa chọn `"2"` (`str`), dòng hàng `"SKU xSỐ"` (`str`) | `Đã nhập <số lượng> <SKU>. Tồn: <tồn mới>` (mã mới thì tự tạo, mã cũ thì cộng dồn) | - **Bẫy 5 (nhập sai):** SKU ngắn hơn 3 hoặc dài hơn 15 ký tự, chứa khoảng trắng/`_`, thiếu ` x`, số lượng `<= 0` hoặc `> 10000` → `Lỗi: Dòng hàng sai dạng: <dòng>`. |
| **3. Xuất kho** | Lựa chọn `"3"` (`str`), dòng hàng `"SKU xSỐ"` (`str`) | `Đã xuất <số lượng> <SKU>. Tồn: <tồn còn lại>` | - **Bẫy 1 (tồn bằng 0 / không đủ hàng):** `Lỗi: Không đủ hàng <SKU> (còn <k>)`.<br>- **Bẫy 2 (mã chưa có):** `Lỗi: Không có mã <SKU>`.<br>- **Bẫy 5 (nhập sai dòng hàng):** `Lỗi: Dòng hàng sai dạng: <dòng>`. |
| **4. Chọn giải pháp sổ tồn** | Lựa chọn `"4"` (`str`), lựa chọn menu phụ `"1"` hoặc `"2"` (`str`) | `Đang dùng giải pháp <1/2>, giữ <k> mã.` | - **Bẫy 3 (đổi giải pháp giữa chừng):** mọi mã SKU và số tồn được giữ nguyên nhờ hàm `switch()`.<br>- **Bẫy 5 (menu phụ sai):** `Lựa chọn không hợp lệ.` |
| **5. Đo so sánh hai giải pháp** | Lựa chọn `"5"` (`str`), tự dùng `SIZES = (2000, 4000, 8000)` | Bảng 3 cột `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` | - **Bẫy 4 (bảng băm lớn dần):** `StockV2` tự động nhân đôi số ô khi hệ số tải vượt `0,75`. |
| **6. Thoát** | Lựa chọn `"6"` (`str`) | `Sổ tồn có <k> mã. Tạm biệt!` và kết thúc vòng lặp | - **Bẫy 5 (menu chính sai):** `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` và in lại menu. |

## 2. Luồng chương trình

```text
1. Khởi tạo kho mẫu: store = make_store(StockV1) gồm 6 mã SKU ban đầu.
2. Lặp vô hạn:
   a. In menu chính (chức năng 1 -> 6).
   b. Đọc lựa chọn từ bàn phím (loại bỏ khoảng trắng thừa).
   c. Nếu chọn "1": đọc SKU -> chuẩn hóa in hoa -> gọi store.stock.qty(sku) -> in tồn hoặc bắt ValueError in "Lỗi: <thông báo>".
   d. Nếu chọn "2": đọc dòng hàng -> gọi parse(text) kiểm tra định dạng -> gọi store.stock.add(sku, qty) -> in tồn mới hoặc bắt ValueError.
   e. Nếu chọn "3": đọc dòng hàng -> gọi parse(text) -> gọi store.stock.take(sku, qty) -> in tồn còn lại hoặc bắt ValueError.
   f. Nếu chọn "4": hiện menu phụ (1: StockV1, 2: StockV2) -> gọi switch(store, cls) sao chép toàn bộ cặp (sku, tồn) sang giải pháp mới.
   g. Nếu chọn "5": gọi benchmark((2000, 4000, 8000)) -> in bảng thời gian chạy (ms) của StockV1 và StockV2.
   h. Nếu chọn "6": in "Sổ tồn có <k> mã. Tạm biệt!" và thoát vòng lặp.
   i. Trường hợp khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
```

## 3. Số đo trên máy của bạn

| n | giải pháp 1 (ms) | giải pháp 2 (ms) |
|---|---|---|
| 2000 | 320.7 | 16.9 |
| 4000 | 1409.1 | 35.8 |
| 8000 | 5019.9 | 82.8 |

## 4. Giải pháp 1

**Ý tưởng:**
Lưu tồn kho bằng một `list` các cặp `[sku, số lượng]`. Mỗi thao tác `add`, `take`, `qty` đều phải duyệt tuần tự qua `self._rows` từ đầu đến khi gặp đúng mã SKU (hoặc hết danh sách).

**Hình dữ liệu sau khi tạo kho mẫu (6 mã):**

```text
self._rows = [
    ["AT-BASIC-M", 120],
    ["AT-BASIC-L", 80],
    ["QJ-SHORT-M", 45],
    ["TAT-COTTON", 300],
    ["AK-GIO-XL", 12],
    ["QL-JOG-L", 0]
]
```

**Mã giả:**

```text
hàm _find_index(sku):
    cho i từ 0 đến len(_rows) - 1:
        nếu _rows[i][0] == sku: trả về i
    trả về -1

hàm add(sku, qty):
    idx = _find_index(chuẩn hóa sku)
    nếu idx != -1: cộng qty vào _rows[idx][1], trả về tồn mới
    ngược lại: thêm [sku, qty] vào cuối _rows, trả về qty
```

**Số cặp bị duyệt mỗi thao tác:**
Trung bình `n/2` cặp và xấu nhất `n` cặp (khi mã nằm cuối `list` hoặc chưa có trong kho). Độ phức tạp thời gian là `O(n)` mỗi thao tác, khiến `workload(n)` tốn `O(n^2)`.

## 5. Giải pháp 2 (các ô của bảng băm)

**Ý tưởng:**
Cài đặt bảng băm dùng phương pháp nối kết (chaining), không dùng `dict` hay `set` của Python. Hàm băm tính tổng đa thức `h = (h * 31 + ord(ch)) % capacity` để ánh xạ mã SKU vào chỉ số ô từ `0` đến `capacity - 1`. Khi thêm mã mới làm hệ số tải `(size + 1) / capacity > 0.75`, bảng băm tự động nhân đôi `capacity` và băm lại toàn bộ các cặp sang mảng ô mới.

**Hình dữ liệu sau khi tạo kho mẫu (6 mã):**
Ban đầu `_capacity = 8`, khi thêm đến mã thứ 6 (`6 / 8 = 0.75 <= 0.75`) nên bảng vẫn giữ 8 ô:

```text
_buckets (8 ô, size = 6, hệ số tải = 0.75):
  [0]: []
  [1]: [...]  (chứa cặp có hash % 8 == 1)
  [2]: [...]  (chứa cặp có hash % 8 == 2)
  ...
  [7]: [...]  (chứa cặp có hash % 8 == 7)
```

*(Khi thêm mã thứ 7, `7 / 8 = 0.875 > 0.75` nên bảng sẽ tự mở rộng lên `_capacity = 16` ô và phân bố lại 7 cặp vào 16 ô.)*

**Mã giả:**

```text
hàm _index(sku, capacity):
    h = 0
    với mỗi ký tự ch trong sku:
        h = (h * 31 + ord(ch)) % capacity
    trả về h

hàm _resize():
    new_capacity = _capacity * 2
    new_buckets = mảng new_capacity list rỗng
    với mỗi cặp [sku, qty] trong _buckets cũ:
        thêm cặp vào new_buckets[_index(sku, new_capacity)]
    cập nhật _capacity và _buckets

hàm add(sku, qty):
    tìm cặp trong _buckets[_index(sku)]
    nếu có: cộng qty, trả về tồn mới
    nếu (size + 1) / capacity > 0.75: gọi _resize()
    thêm [sku, qty] vào _buckets[_index(sku)], tăng size, trả về qty
```

**Số cặp bị duyệt mỗi thao tác:**
Vì hệ số tải luôn được giữ `<= 0.75`, mỗi ô trung bình chứa chưa tới 1 cặp. Do đó mỗi thao tác `add`, `take`, `qty` chỉ duyệt trung bình `O(1)` cặp (chỉ xấu nhất `O(n)` nếu mọi khóa đều va chạm vào cùng 1 ô).

## 6. So sánh 5 tiêu chí và lựa chọn

| Tiêu chí | Giải pháp 1 (`StockV1` - list) | Giải pháp 2 (`StockV2` - hash table) |
|---|---|---|
| Thời gian (Big-O) | `add`, `take`, `qty`: `O(n)`; `workload`: `O(n^2)` | `add`, `take`, `qty`: trung bình `O(1)`; `workload`: `O(n)` |
| Bộ nhớ phụ (Big-O) | `O(n)` (gọn, chỉ lưu mảng các cặp) | `O(n)` (tốn thêm mảng `_buckets` rỗng để giữ hệ số tải `<= 0.75`) |
| Số đo thực tế | Chậm dần theo bậc 2: `n=2000` (`320.7 ms`) → `n=4000` (`1409.1 ms`, gấp ~4.4x) → `n=8000` (`5019.9 ms`, gấp ~3.6x) | Tăng tuyến tính rất nhanh: `n=2000` (`16.9 ms`) → `n=4000` (`35.8 ms`, gấp ~2.1x) → `n=8000` (`82.8 ms`, gấp ~2.3x); nhanh hơn 60 lần ở `n=8000` |
| Dễ đọc, dễ bảo trì | Rất ngắn, đơn giản, không cần viết hàm băm hay `_resize` | Dài hơn, cần cẩn thận với hàm băm, hệ số tải và bước băm lại (`_resize`) |
| Phù hợp với bối cảnh | Chỉ hợp với kho nhỏ vài chục đến vài trăm mã | Rất phù hợp với kho Coolmate lớn dần lên hàng chục/trăm nghìn mã SKU |

**Lựa chọn:**
Chọn Giải pháp 2 (`StockV2`) cho hệ thống thực tế vì khi số mã tăng gấp đôi, thời gian chạy chỉ tăng khoảng 2 lần (tuyến tính) thay vì tăng gấp 4 lần (bậc hai) như `StockV1`. Ở mức `n = 8000`, `StockV2` đã nhanh hơn khoảng 60 lần (`82.8 ms` so với `5019.9 ms`).

**Nếu được dùng `dict` của Python thì chọn gì, vì sao?**
Chắc chắn sẽ chọn `dict` có sẵn của Python. Vì `dict` được viết bằng ngôn ngữ C tối ưu sẵn (dùng compact hash table, quản lý bộ nhớ và hàm băm SipHash an toàn, ít va chạm), tốc độ thực tế nhanh hơn nhiều so với `StockV2` tự cài bằng Python thuần, code ngắn gọn hơn rất nhiều, dễ bảo trì và còn tự động giữ nguyên thứ tự chèn của các mã SKU.
