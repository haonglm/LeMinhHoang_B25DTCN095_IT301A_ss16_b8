"""Chương trình menu dòng lệnh tồn kho Coolmate. Chạy: python main.py"""
from ton_kho import StockV1, StockV2, make_store, parse, switch, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== COOLMATE - TỒN KHO =====")
    print("1. Tra tồn theo mã")
    print("2. Nhập kho")
    print("3. Xuất kho")
    print("4. Chọn giải pháp sổ tồn")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    store = make_store(StockV1)

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            sku_raw = input("Mã SKU: ").strip().upper()
            try:
                count = store.stock.qty(sku_raw)
                print(f"{sku_raw}: tồn {count}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "2":
            text = input("Hàng nhập: ")
            try:
                sku, qty = parse(text)
                new_qty = store.stock.add(sku, qty)
                print(f"Đã nhập {qty} {sku}. Tồn: {new_qty}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            text = input("Hàng xuất: ")
            try:
                sku, qty = parse(text)
                new_qty = store.stock.take(sku, qty)
                print(f"Đã xuất {qty} {sku}. Tồn: {new_qty}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "4":
            print("1. Giải pháp 1 (list các cặp)")
            print("2. Giải pháp 2 (bảng băm chaining tự cài)")
            sub = input("Chọn giải pháp (1-2): ").strip()
            if sub == "1":
                switch(store, StockV1)
                print(f"Đang dùng giải pháp 1, giữ {store.stock.size()} mã.")
            elif sub == "2":
                switch(store, StockV2)
                print(f"Đang dùng giải pháp 2, giữ {store.stock.size()} mã.")
            else:
                print("Lựa chọn không hợp lệ.")

        elif choice == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, ms1, ms2 in benchmark(SIZES):
                print(f"{n} | {ms1} | {ms2}")

        elif choice == "6":
            print(f"Sổ tồn có {store.stock.size()} mã. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()