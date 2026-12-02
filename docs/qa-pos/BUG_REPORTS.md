# Bug Reports: Kasir Sentra

Empat contoh bug yang ditemukan selama pengujian siklus pertama. Semua berasal dari eksekusi test case di `TEST_CASES.md`.

## BUG-001

| Field | Nilai |
| --- | --- |
| Bug ID | BUG-001 |
| Title | Kuantitas negatif lewat input manual menurunkan total belanja |
| Severity | Critical |
| Priority | High |
| Status | Open |
| Environment | Chrome 1440 x 900, Windows 11, server lokal port 8081 |
| Module | Cart |

### Steps to Reproduce

1. Login sebagai `kasir`.
2. Tambah `PRD-001` ke keranjang sehingga subtotal Rp 18.000.
3. Ubah input kuantitas menjadi `-2`.
4. Amati subtotal dan tombol Bayar.

### Actual Result

Subtotal berubah menjadi negatif. Total bayar ikut turun. Tombol Bayar tetap aktif.

### Expected Result

Aplikasi menolak nilai negatif, menampilkan pesan "Kuantitas minimal 1", dan mengembalikan kuantitas ke nilai sebelumnya.

### Root Cause Analysis (Hypothetical)

Handler `change` membaca nilai input dengan `Number()` tanpa memeriksa tanda minus sebelum mengalikannya dengan harga. Validasi hanya berada pada tombol plus dan minus, sehingga jalur input manual lolos.

### Proposed Fix

Tambahkan pengecekan `Number.isInteger(qty) && qty >= 1` sebelum memperbarui `state.cart`, dan kembalikan nilai lama jika validasi gagal.

---

## BUG-002

| Field | Nilai |
| --- | --- |
| Bug ID | BUG-002 |
| Title | Promo HEMAT10 tetap terpasang setelah subtotal turun di bawah Rp 50.000 |
| Severity | High |
| Priority | High |
| Status | Open |
| Environment | Chrome 1440 x 900, Windows 11, server lokal port 8081 |
| Module | Promo |

### Steps to Reproduce

1. Login sebagai `admin`.
2. Susun keranjang sehingga subtotal Rp 92.500.
3. Terapkan promo `HEMAT10`. Diskon menjadi Rp 9.250.
4. Hapus `PRD-005` sehingga subtotal turun menjadi Rp 18.000.
5. Amati baris diskon dan total bayar.

### Actual Result

Diskon Rp 9.250 tetap terpasang meskipun subtotal sudah jauh di bawah syarat minimal Rp 50.000.

### Expected Result

Promo dicopot otomatis, diskon kembali Rp 0, dan total bayar dihitung ulang dari subtotal baru.

### Root Cause Analysis (Hypothetical)

State promo disimpan sekali saat tombol Pakai ditekan. Fungsi penghapusan item hanya menghapus entri keranjang dan merender ulang tampilan, tanpa memanggil ulang validasi syarat promo.

### Proposed Fix

Pindahkan validasi promo ke dalam fungsi kalkulasi total. Jika `promo.code === 'HEMAT10'` dan subtotal kurang dari 50.000, hapus promo dari state sebelum menghitung diskon.

---

## BUG-003

| Field | Nilai |
| --- | --- |
| Bug ID | BUG-003 |
| Title | Selisih Rp 1 antara PPN di ringkasan dan di struk cetak |
| Severity | Medium |
| Priority | Med |
| Status | Open |
| Environment | Chrome 1440 x 900, Windows 11, dialog print browser |
| Module | Checkout |

### Steps to Reproduce

1. Login sebagai `admin`.
2. Tambah `PRD-001` dan `PRD-005`, subtotal Rp 92.500.
3. Centang Include PPN 11%.
4. Amati angka PPN di ringkasan, lalu bayar tunai dengan uang pas.
5. Bandingkan dengan angka PPN pada struk digital dan hasil cetak.

### Actual Result

Ringkasan menampilkan PPN Rp 10.175, sedangkan struk cetak menampilkan Rp 10.176 akibat pembulatan yang berbeda.

### Expected Result

Kedua tampilan memakai satu sumber nilai yang sudah dibulatkan, sehingga angkanya identik.

### Root Cause Analysis (Hypothetical)

Ringkasan memformat angka mentah dengan `toLocaleString`, sementara struk menghitung ulang PPN dari nilai diskon yang sudah dibulatkan. Tidak ada fungsi pembulatan tunggal yang dipakai bersama.

### Proposed Fix

Bulatkan PPN ke rupiah terdekat saat transaksi dibuat, simpan hasilnya di `transaction.ppn`, lalu tampilkan nilai tersimpan itu di ringkasan dan struk.

---

## BUG-004

| Field | Nilai |
| --- | --- |
| Bug ID | BUG-004 |
| Title | Nama produk panjang merusak layout kartu pada viewport 375 px |
| Severity | Low |
| Priority | Low |
| Status | Open |
| Environment | Chrome viewport 375 x 812, Windows 11 |
| Module | UI Katalog |

### Steps to Reproduce

1. Login sebagai `admin`.
2. Buka Manajemen Stok.
3. Tambah produk dengan nama 80 karakter.
4. Buka Kasir pada viewport 375 px.
5. Amati kartu produk tersebut dan geser halaman ke samping.

### Actual Result

Nama produk tidak terpotong, kartu melebar, dan muncul horizontal scroll pada halaman.

### Expected Result

Nama dipotong dengan ellipsis maksimal dua baris, kartu tetap sesuai lebar kolom, dan tidak ada horizontal scroll.

### Root Cause Analysis (Hypothetical)

Elemen judul kartu tidak memiliki kelas pembatas lebar seperti `truncate` atau `line-clamp-2`. Grid Kartu juga tidak menetapkan `min-w-0`, sehingga konten tekstual mendorong lebar kolom.

### Proposed Fix

Tambahkan `min-w-0` pada artikel kartu dan `line-clamp-2` pada elemen nama produk. Uji ulang pada 320, 375, dan 414 piksel.
