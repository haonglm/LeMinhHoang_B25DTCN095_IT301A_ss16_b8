"""Sổ tồn kho theo mã SKU của Coolmate, hai giải pháp cùng giao diện."""
import timeit


class StockV1:
    """Giải pháp 1. Lỗi: "Không có mã <SKU>", "Không đủ hàng <SKU> (còn <k>)"."""

    def __init__(self):
        self._rows = []                        # list các cặp [sku, số lượng]

    def _find_index(self, sku):
        for i in range(len(self._rows)):
            if self._rows[i][0] == sku:
                return i
        return -1

    def add(self, sku, qty):
        """Nhập kho qty cái; trả tồn mới."""
        code = sku.strip().upper()
        idx = self._find_index(code)
        if idx != -1:
            self._rows[idx][1] += qty
            return self._rows[idx][1]
        self._rows.append([code, qty])
        return qty

    def take(self, sku, qty):
        """Xuất kho qty cái; trả tồn còn lại."""
        code = sku.strip().upper()
        idx = self._find_index(code)
        if idx == -1:
            raise ValueError(f"Không có mã {code}")
        current = self._rows[idx][1]
        if current < qty:
            raise ValueError(f"Không đủ hàng {code} (còn {current})")
        self._rows[idx][1] = current - qty
        return self._rows[idx][1]

    def qty(self, sku):
        """Tồn của mã; mã chưa từng nhập thì báo lỗi."""
        code = sku.strip().upper()
        idx = self._find_index(code)
        if idx == -1:
            raise ValueError(f"Không có mã {code}")
        return self._rows[idx][1]

    def size(self):
        """Số mã SKU khác nhau."""
        return len(self._rows)

    def pairs(self):
        """List (sku, tồn) theo thứ tự bất kỳ."""
        return [(sku, count) for sku, count in self._rows]


class StockV2:
    """Giải pháp 2: bảng băm chaining tự cài (không dùng dict, set), giữ hệ số tải không quá 0,75."""

    def __init__(self):
        self._capacity = 8
        self._buckets = [[] for _ in range(8)]
        self._size = 0

    def _index(self, sku, capacity=None):
        if capacity is None:
            capacity = self._capacity
        h = 0
        for ch in sku:
            h = (h * 31 + ord(ch)) % capacity
        return h

    def _resize(self):
        new_capacity = self._capacity * 2
        new_buckets = [[] for _ in range(new_capacity)]
        for bucket in self._buckets:
            for pair in bucket:
                new_idx = self._index(pair[0], new_capacity)
                new_buckets[new_idx].append(pair)
        self._capacity = new_capacity
        self._buckets = new_buckets

    def _find_pair(self, sku):
        bucket = self._buckets[self._index(sku)]
        for pair in bucket:
            if pair[0] == sku:
                return pair
        return None

    def add(self, sku, qty):
        """Nhập kho qty cái; trả tồn mới."""
        code = sku.strip().upper()
        pair = self._find_pair(code)
        if pair is not None:
            pair[1] += qty
            return pair[1]

        if (self._size + 1) / self._capacity > 0.75:
            self._resize()

        idx = self._index(code)
        self._buckets[idx].append([code, qty])
        self._size += 1
        return qty

    def take(self, sku, qty):
        """Xuất kho qty cái; trả tồn còn lại."""
        code = sku.strip().upper()
        pair = self._find_pair(code)
        if pair is None:
            raise ValueError(f"Không có mã {code}")
        if pair[1] < qty:
            raise ValueError(f"Không đủ hàng {code} (còn {pair[1]})")
        pair[1] -= qty
        return pair[1]

    def qty(self, sku):
        """Tồn của mã; mã chưa từng nhập thì báo lỗi."""
        code = sku.strip().upper()
        pair = self._find_pair(code)
        if pair is None:
            raise ValueError(f"Không có mã {code}")
        return pair[1]

    def size(self):
        """Số mã SKU khác nhau."""
        return self._size

    def pairs(self):
        """List (sku, tồn) theo thứ tự bất kỳ."""
        result = []
        for bucket in self._buckets:
            for sku, count in bucket:
                result.append((sku, count))
        return result


class Store:
    """Có sẵn. Kho: sổ tồn đang dùng."""

    def __init__(self, stock):
        self.stock = stock


def make_store(cls=StockV1):
    """Có sẵn. Kho mẫu: 6 mã."""
    stock = cls()
    for sku, qty in (("AT-BASIC-M", 120), ("AT-BASIC-L", 80), ("QJ-SHORT-M", 45), ("TAT-COTTON", 300), ("AK-GIO-XL", 12), ("QL-JOG-L", 0)):
        stock.add(sku, qty)
    return Store(stock)


def parse(text):
    """(SKU in hoa, số lượng) từ "SKU xSỐ"; SKU 3 đến 15 ký tự chữ, số, gạch ngang; số lượng 1 đến 10000."""
    raw = text.strip()
    if not raw or " x" not in raw:
        raise ValueError(f"Dòng hàng sai dạng: {raw}")

    parts = raw.rsplit(" x", 1)
    if len(parts) != 2:
        raise ValueError(f"Dòng hàng sai dạng: {raw}")

    sku = parts[0].strip().upper()
    qty_text = parts[1].strip()

    # SKU 3 đến 15 ký tự chữ cái, chữ số hoặc gạch ngang
    valid_sku = (
        3 <= len(sku) <= 15
        and all(ch.isalnum() or ch == "-" for ch in sku)
    )
    if not valid_sku:
        raise ValueError(f"Dòng hàng sai dạng: {raw}")

    if not qty_text.isdigit():
        raise ValueError(f"Dòng hàng sai dạng: {raw}")

    qty = int(qty_text)
    if not (1 <= qty <= 10000):
        raise ValueError(f"Dòng hàng sai dạng: {raw}")

    return sku, qty


def switch(store, cls):
    """Đổi giải pháp, giữ nguyên mọi mã và tồn."""
    new_stock = cls()
    for sku, count in store.stock.pairs():
        new_stock.add(sku, count)
    store.stock = new_stock
    return store


def workload(cls, n):
    """Có sẵn. Nhập n mã, rồi n lần xuất kho và n lần tra."""
    s = cls()
    for i in range(n):
        s.add("SKU%06d" % i, 5)
    for i in range(n):
        s.take("SKU%06d" % ((i * 7919) % n), 1)
        s.qty("SKU%06d" % ((i * 104729) % n))


def benchmark(sizes):
    """Mỗi n: (n, ms giải pháp 1, ms giải pháp 2) của workload."""
    results = []
    for n in sizes:
        t1 = timeit.timeit(lambda: workload(StockV1, n), number=1) * 1000
        t2 = timeit.timeit(lambda: workload(StockV2, n), number=1) * 1000
        results.append((n, round(t1, 1), round(t2, 1)))
    return results