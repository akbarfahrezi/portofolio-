# Test Cases: Kasir Sentra

Versi 1.0, 2 Desember 2026. Total 20 test case dengan rincian 16 lulus dan 4 gagal pada eksekusi pertama. Empat kasus yang gagal dipetakan ke `BUG_REPORTS.md`.

| Test ID | Module | Scenario Title | Pre-condition | Test Steps | Test Data | Expected Result | Priority | Type |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-001 | Auth | Login admin berhasil | Aplikasi dibuka, localStorage kosong | 1. Isi username `admin`. 2. Isi password `admin123`. 3. Klik Masuk. | `admin` / `admin123` | Berhasil masuk, label user `Administrator`, tab Manajemen Stok dan Laporan terlihat | High | Positive |
| TC-002 | Auth | Login kasir dan pembatasan role | Aplikasi dibuka, localStorage kosong | 1. Login sebagai kasir. 2. Amati navigasi. 3. Coba buka tab tersembunyi lewat URL atau DevTools. | `kasir` / `kasir123` | Berhasil masuk, tab Manajemen Stok dan Laporan tidak terlihat, aksi void tidak tersedia | High | Positive |
| TC-003 | Auth | Validasi kredensial invalid | Aplikasi dibuka | 1. Klik Masuk tanpa mengisi field. 2. Isi username saja lalu Masuk. 3. Isi username tidak terdaftar. 4. Isi username benar dengan password salah. | `""`, `admin`, `ghost/x`, `admin/salah` | Muncul pesan spesifik: field wajib diisi, username tidak ditemukan, atau password salah. Tidak masuk ke aplikasi | High | Negative |
| TC-004 | Katalog | Pencarian dan filter kategori | Login sebagai admin, katalog tampil | 1. Isi kolom cari dengan `PRD-007`. 2. Hapus, isi dengan `Teh`. 3. Klik filter Minuman. | `PRD-007`, `Teh`, `Minuman` | Pencarian SKU menampilkan 1 kartu. Pencarian nama menemukan Teh Tarik Dingin. Filter Minuman menampilkan 4 produk | Med | Positive |
| TC-005 | Katalog | Badge stok dan produk habis | Katalog tampil | 1. Amati badge PRD-001, PRD-002, PRD-004, PRD-007. 2. Coba klik tombol produk habis. | `PRD-001`, `PRD-002`, `PRD-004`, `PRD-007` | Hijau untuk stok 25, kuning untuk stok 3 dan 1, merah Habis untuk stok 0. Tombol PRD-004 disabled | Med | Boundary |
| TC-006 | Cart | BVA stok minimum 1 | Produk PRD-007 stok 1 | 1. Tambah PRD-007 sekali. 2. Coba tambah atau increment lagi. | `PRD-007`, qty 1 lalu 2 | Qty 1 berhasil. Qty 2 ditolak dengan pesan stok hanya 1 | High | Boundary |
| TC-007 | Cart | Input kuantitas 0 ditolak | PRD-001 sudah di keranjang | 1. Ubah input qty menjadi `0`. 2. Trigger perubahan. | `0` | Muncul error "Kuantitas minimal 1", qty kembali ke nilai sebelumnya | High | Negative |
| TC-008 | Cart | Input kuantitas melebihi stok ditolak | PRD-002 stok 3 di keranjang | 1. Ubah qty menjadi `4`. 2. Trigger perubahan. | `4` | Muncul error stok hanya 3, qty kembali ke 3 | High | Boundary |
| TC-009 | Cart | Input kuantitas negatif ditolak | PRD-001 sudah di keranjang | 1. Ubah qty menjadi `-2`. 2. Trigger perubahan. 3. Lihat subtotal. | `-2` | Muncul error kuantitas minimal 1, qty kembali ke 1, subtotal tidak berkurang | High | Negative |
| TC-010 | Cart | Input kuantitas desimal ditolak | PRD-001 sudah di keranjang | 1. Ubah qty menjadi `1.5`. 2. Trigger perubahan. | `1.5` | Sistem menolak desimal dan menampilkan pesan bahwa kuantitas harus bilangan bulat | Med | Negative |
| TC-011 | Promo | HEMAT10 di bawah minimum ditolak | Keranjang berisi PRD-001, PRD-002, PRD-007, PRD-003 | 1. Pastikan subtotal Rp 49.500. 2. Masukkan `HEMAT10`. 3. Klik Pakai. | Rp 49.500 | Muncul alert bahwa minimal belanja Rp 50.000, promo tidak terpasang | High | Boundary |
| TC-012 | Promo | HEMAT10 tepat di batas diterima | Admin menambahkan produk `PRD-BVA` harga Rp 5.000 stok 10 | 1. Susun keranjang Rp 50.000. 2. Masukkan `HEMAT10`. 3. Klik Pakai. 4. Lihat diskon. | Rp 50.000 | Promo terpasang, diskon Rp 5.000, total berkurang sesuai batas | High | Boundary |
| TC-013 | Promo | HEMAT10 setelah item dihapus | Promo HEMAT10 terpasang, subtotal di atas Rp 50.000 | 1. Hapus item sampai subtotal Rp 49.500. 2. Lihat status promo dan diskon. | HEMAT10, subtotal Rp 49.500 | Promo dicopot otomatis karena syarat tidak lagi terpenuhi, diskon jadi Rp 0 | High | Negative |
| TC-014 | Promo | POTONG5K tanpa minimum | Keranjang berisi satu PRD-003 seharga Rp 4.500 | 1. Masukkan `POTONG5K`. 2. Klik Pakai. 3. Lihat diskon. | Rp 4.500 | Promo terpasang, potongan dibatasi maksimal Rp 4.500 agar total tidak negatif | High | Positive |
| TC-015 | Promo | Kode kadaluarsa ditolak | Keranjang tidak kosong | 1. Masukkan `EXPIRED2025`. 2. Klik Pakai. | `EXPIRED2025` | Muncul alert error bahwa kode sudah kadaluarsa, promo tidak berubah | Med | Negative |
| TC-016 | Checkout | Pembayaran tunai tiga kondisi | Keranjang berisi PRD-001 Rp 18.000 | 1. Bayar dengan uang pas. 2. Ulangi dengan Rp 50.000. 3. Ulangi dengan Rp 10.000. | `18000`, `50000`, `10000` | Uang pas sukses, kembalian Rp 0. Uang lebih sukses, kembalian Rp 32.000. Uang kurang membuat tombol Bayar disabled | High | Positive |
| TC-017 | Checkout | Pembayaran QRIS | Keranjang berisi dua produk | 1. Pilih QRIS. 2. Klik Bayar. 3. Lihat struk. | QRIS | Tombol Bayar aktif tanpa input uang, struk tampil dengan metode QRIS dan kembalian Rp 0 | Med | Positive |
| TC-018 | Persistensi | Data bertahan setelah refresh | Transaksi sukses dilakukan | 1. Refresh halaman. 2. Lihat keranjang, stok, dan riwayat. 3. Login ulang bila perlu. | 1 transaksi | Keranjang kosong, stok tersimpan berkurang, riwayat transaksi tetap ada | High | Positive |
| TC-019 | Checkout | Pembulatan PPN 11% di struk | Keranjang Rp 92.500, PPN dicentang | 1. Hitung PPN. 2. Bayar. 3. Bandingkan angka PPN di ringkasan dan struk cetak. | Rp 92.500, PPN 11% | PPN Rp 10.175 di layar dan di struk cetak sama persis, tanpa selisih Rp 1 | Med | Positive |
| TC-020 | UI | Nama produk panjang di viewport 375 px | Admin menambah produk dengan nama 80 karakter | 1. Buka katalog pada 375 px. 2. Amati kartu produk. 3. Cek `scrollWidth` dan `innerWidth`. | Nama 80 karakter | Teks terpotong rapi dengan ellipsis, kartu tidak melebar, tidak ada horizontal scroll | Low | Negative |

## Pemetaan bug dari eksekusi pertama

| Test ID | Bug ID |
| --- | --- |
| TC-009 | BUG-001 |
| TC-013 | BUG-002 |
| TC-019 | BUG-003 |
| TC-020 | BUG-004 |
