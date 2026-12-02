# Test Summary Report: Kasir Sentra

| Atribut | Nilai |
| --- | --- |
| Proyek | Kasir Sentra, aplikasi POS single-page |
| Dokumen | Laporan hasil pengujian |
| Versi | 1.0 |
| Tanggal eksekusi | 2 Desember 2026 |
| Penulis | QA Engineer |
| Status | Draft untuk siklus perbaikan pertama |

## 1. Ringkasan

Pengujian dilakukan terhadap alur login, katalog, keranjang, promo, PPN, checkout tunai dan QRIS, pengurangan stok, riwayat, serta persistensi data. Sebanyak 20 test case dijalankan pada Chrome dan viewport mobile 375 px. Hasilnya: 16 lulus dan 4 gagal.

Empat kegagalan masih terbuka dan perlu diperbaiki sebelum rilis.

## 2. Lingkungan

| Komponen | Nilai |
| --- | --- |
| URL | `http://127.0.0.1:8081` |
| Browser | Google Chrome terbaru |
| Viewport | 1440 x 900 dan 375 x 812 |
| Sistem operasi | Windows 11 |
| Automation | Playwright JavaScript |
| Server | `python -m http.server 8081 --bind 127.0.0.1` |

## 3. Metrik Eksekusi

| Metrik | Nilai |
| --- | --- |
| Total test case | 20 |
| Passed | 16 |
| Failed | 4 |
| Pass rate | 80% |
| Test case prioritas High | 13 |
| High lulus | 10 |
| High gagal | 3 |
| Test case prioritas Med | 5 |
| Med lulus | 4 |
| Med gagal | 1 |
| Test case prioritas Low | 2 |
| Low lulus | 1 |
| Low gagal | 1 |

## 4. Defect Density

| Severity | Jumlah bug | Persentase dari total bug |
| --- | --- | --- |
| Critical | 1 | 25% |
| High | 1 | 25% |
| Medium | 1 | 25% |
| Low | 1 | 25% |
| **Total** | **4** | **100%** |

Turunan metrik:

| Metrik | Nilai |
| --- | --- |
| Defect per test case | 4 / 20 = 0,20 |
| Defect per High test case | 3 / 13 = 0,23 |
| Bug terbuka | 4 |
| Bug Critical atau High terbuka | 2 |

## 5. Defect terbuka

| Bug ID | Severity | Ringkasan | Test case terkait |
| --- | --- | --- | --- |
| BUG-001 | Critical | Kuantitas negatif menurunkan total belanja | TC-009 |
| BUG-002 | High | HEMAT10 tetap aktif setelah subtotal turun di bawah Rp 50.000 | TC-013 |
| BUG-003 | Medium | Selisih Rp 1 pada PPN antara ringkasan dan struk | TC-019 |
| BUG-004 | Low | Nama panjang merusak kartu di 375 px | TC-020 |

## 6. Yang sudah terverifikasi

- Login admin dan kasir beserta pesan error spesifik.
- Pembatasan role kasir terhadap menu admin dan tombol void.
- Pencarian nama dan SKU, serta filter kategori.
- Badge stok hijau, kuning, dan merah.
- Penolakan kuantitas 0 dan kuantitas melebihi stok.
- Promo `POTONG5K` dan penolakan `EXPIRED2025`.
- Batas bawah `HEMAT10` pada Rp 49.500 dan batas tepat Rp 50.000.
- Uang pas, uang lebih, dan tombol Bayar disabled saat uang kurang.
- Metode QRIS.
- Pengurangan stok dan persistensi data setelah refresh.
- Riwayat transaksi tetap tersimpan.

## 7. Keterbatasan

- Payment gateway QRIS sungguhan tidak diuji karena aplikasi hanya menyimulasikan metode ini.
- Firefox, Edge, dan Safari belum dieksekusi.
- Uji beban dan konkurensi checkout belum dilakukan.
- Cetak fisik ke printer thermal belum diuji.

## 8. Rekomendasi Rilis

**Status: Tidak direkomendasikan untuk rilis produksi.**

Alasan:

1. BUG-001 memungkinkan total belanja menjadi negatif. Ini berdampak langsung pada penerimaan kas.
2. BUG-002 membuat diskon tetap aktif meskipun syaratnya tidak terpenuhi.

Tindakan sebelum rilis:

1. Perbaiki BUG-001 dan BUG-002, lalu jalankan ulang TC-009 dan TC-013.
2. Perbaiki BUG-003 dan samakan angka PPN di ringkasan serta struk.
3. Perbaiki BUG-004 bila target rilis mencakup viewport mobile.
4. Jalankan ulang seluruh 20 test case. Target pass rate minimal 95% dengan tanpa bug Critical atau High.
5. Tambahkan eksekusi Firefox dan Edge sebelum rilis final.

## 9. Tanda tangan

| Peran | Nama | Tanggal |
| --- | --- | --- |
| QA Engineer | ________________ | 2 Desember 2026 |
| Developer | ________________ | ________________ |
| Product Owner | ________________ | ________________ |
