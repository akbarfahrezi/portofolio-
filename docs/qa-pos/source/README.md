# Kasir Sentra

Aplikasi kasir single-page berbasis HTML, Tailwind CSS, dan Vanilla JavaScript. Seluruh data tersimpan di `localStorage`, sehingga tetap ada setelah halaman dimuat ulang.

## Menjalankan

Aplikasi ini tidak butuh build. Buka folder ini lalu jalankan server statis:

```powershell
cd "C:\Users\Swift 3x\Downloads\pos-app"
python -m http.server 8081 --bind 127.0.0.1
```

Lalu buka `http://127.0.0.1:8081`.

Tailwind dimuat dari CDN, jadi koneksi internet diperlukan saat pertama membuka halaman.

## Akun dummy

| Username | Password | Akses |
| --- | --- | --- |
| `admin` | `admin123` | Kasir, Manajemen Stok, Riwayat Transaksi, Void, Laporan |
| `kasir` | `kasir123` | Kasir dan Riwayat Transaksi hari ini |

## Fitur

- Katalog dengan pencarian nama atau SKU dan filter kategori.
- Badge stok: hijau di atas 5, kuning untuk 1 sampai 5, merah "Habis" untuk 0.
- Keranjang dengan tombol plus, minus, dan input kuantitas manual.
- Promo `HEMAT10` dengan minimal belanja Rp 50.000, `POTONG5K` tanpa minimal, dan `EXPIRED2025` yang memunculkan alert error.
- Toggle PPN 11%.
- Pembayaran tunai dengan uang pas, tombol cepat, dan kembalian otomatis. Pembayaran QRIS juga tersedia.
- Struk digital dengan ID `TRX-YYYYMMDD-XXXX` dan tombol cetak atau simpan.
- Manajemen stok untuk admin: tambah, edit, dan hapus produk.
- Riwayat transaksi dengan pencarian ID dan filter status. Admin bisa void transaksi.
- Laporan ringkasan untuk admin.
- Tombol **Reset Data Awal** untuk mengembalikan kondisi awal.

## Data awal

Delapan produk dengan SKU `PRD-001` sampai `PRD-008`, termasuk dua edge case:

- `PRD-002` stok 3, masuk kategori stok rendah.
- `PRD-004` stok 0, tidak bisa ditambahkan ke keranjang.
- `PRD-007` stok 1, batas atas kategori stok rendah.

## Atribut testing

Elemen interaktif memakai `data-testid`, antara lain:

| Elemen | `data-testid` |
| --- | --- |
| Input username | `input-username` |
| Input password | `input-password` |
| Tombol login | `btn-login` |
| Error login | `login-error` |
| Kartu produk | `product-card-PRD-001` |
| Tombol tambah | `btn-add-PRD-001` |
| Input pencarian | `input-search` |
| Filter kategori | `filter-minuman` |
| Item keranjang | `cart-item-PRD-001` |
| Tombol checkout | `btn-checkout` |
| Input promo | `input-promo` |
| Checkbox PPN | `checkbox-ppn` |
| Total struk | `receipt-total` |
| Baris transaksi | `transaction-row-TRX-...` |

## Penyimpanan

Kunci `localStorage`: `pos-sentra-state-v1`.

Untuk menghapus manual dari DevTools:

```js
localStorage.removeItem("pos-sentra-state-v1");
location.reload();
```
