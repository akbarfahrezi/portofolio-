# Test Plan: Kasir Sentra

| Atribut | Nilai |
| --- | --- |
| Proyek | Kasir Sentra, aplikasi POS single-page |
| Dokumen | Test plan |
| Versi | 1.0 |
| Tanggal | 2 Desember 2026 |
| Penulis | QA Engineer |
| Status | Final untuk siklus pengujian pertama |

## 1. Objective

Tujuan pengujian ini adalah memastikan alur kasir berjalan sesuai spesifikasi, perhitungan uang dan diskon akurat, stok berkurang tepat setelah transaksi, dan pembatasan akses per role berfungsi.

Fokus utama:

1. Autentikasi dan pembatasan akses admin serta kasir.
2. Kalkulasi keranjang, diskon, PPN, dan kembalian.
3. Pengurangan stok setelah checkout.
4. Validasi promo, termasuk kode kadaluarsa.
5. Persistensi data setelah halaman dimuat ulang.

## 2. Scope

### 2.1 In-Scope

| Modul | Yang diuji |
| --- | --- |
| Auth | Login admin dan kasir, field kosong, username salah, password salah, role-based access |
| Katalog | Pencarian nama dan SKU, filter kategori, badge stok, tombol tambah pada stok 0 |
| Cart | Tambah, kurang, input manual, batas atas stok, kuantitas negatif dan desimal |
| Promo | `HEMAT10`, `POTONG5K`, `EXPIRED2025`, kode tidak dikenali |
| PPN | Toggle include PPN 11% dan pengaruhnya pada total |
| Checkout | Tunai, uang pas, uang lebih, uang kurang, QRIS, struk digital |
| Stok | Pengurangan otomatis, tambah, edit, hapus produk |
| Riwayat | Pencarian ID, filter status, void transaksi oleh admin |
| Persistensi | Keranjang, produk, transaksi, dan sesi setelah refresh |
| UI | Layout desktop dan viewport mobile 375 px |

### 2.2 Out-of-Scope

- Integrasi payment gateway sungguhan. QRIS hanya disimulasikan sebagai metode bayar.
- Autentikasi server, token JWT, dan manajemen sesi lintas perangkat.
- Basis data sungguhan. Seluruh state memakai `localStorage`.
- Cetak fisik printer thermal. Tombol cetak memakai dialog printer browser.
- Uji beban, uji keamanan penetrasi, dan audit aksesibilitas mendalam.
- Browser Safari dan perangkat iOS fisik.

## 3. Test Environment

| Komponen | Nilai |
| --- | --- |
| Sistem operasi | Windows 11 |
| Server lokal | `python -m http.server 8081 --bind 127.0.0.1` |
| URL | `http://127.0.0.1:8081` |
| Browser utama | Google Chrome terpasang |
| Automation | Playwright JavaScript |
| Viewport desktop | 1440 x 900 |
| Viewport mobile | 375 x 812 |
| Penyimpanan | `localStorage`, kunci `pos-sentra-state-v1` |

### 3.1 Browser Matrix

| Browser | Versi | Platform | Status |
| --- | --- | --- | --- |
| Chrome | Terbaru | Windows desktop | Diuji penuh |
| Firefox | Terbaru | Windows desktop | Direncanakan |
| Edge | Terbaru | Windows desktop | Direncanakan |
| Chrome mobile viewport | 375 px | Emulasi desktop | Diuji terbatas |
| Safari | Terbaru | macOS atau iOS | Tidak diuji |

## 4. Entry Criteria

- File `index.html`, `app.js`, dan `styles.css` tersedia di folder proyek.
- Server statis lokal bisa diakses di `http://127.0.0.1:8081`.
- Delapan produk awal tampil di katalog.
- Akun `admin/admin123` dan `kasir/kasir123` bisa login.
- Atribut `data-testid` tersedia pada elemen interaktif utama.

## 5. Exit Criteria

- Seluruh test case prioritas High lulus.
- Tidak ada bug Critical atau High yang terbuka.
- Perhitungan diskon, PPN, dan kembalian sesuai ekspektasi.
- Pengurangan stok terjadi tepat satu kali per transaksi.
- Tidak ada error console pada alur utama.
- Tidak ada overflow horizontal pada 375, 768, dan 1440 piksel.
- Laporan hasil dan bug report tersedia di repo.

## 6. Risk Assessment

| ID | Risiko | Dampak | Kemungkinan | Mitigasi | Prioritas |
| --- | --- | --- | --- | --- | --- |
| R-01 | Salah hitung kembalian tunai | Pelanggan dirugikan atau kasir kelebihan uang | Medium | Uji uang pas, uang lebih, uang kurang, dan batas desimal | High |
| R-02 | Diskon tetap terpasang setelah item dihapus | Total bayar lebih rendah dari seharusnya | Medium | Ulangi kalkulasi setelah setiap perubahan keranjang | High |
| R-03 | Race condition pengurangan stok | Stok bisa negatif saat dua checkout bersamaan | Low | Uji checkout berurutan dan pastikan stok tidak di bawah 0 | High |
| R-04 | Promo kadaluarsa tetap diterima | Diskon tidak sah | Low | Uji `EXPIRED2025` dan kode tidak dikenali | Medium |
| R-05 | Role kasir mengakses menu admin | Pelanggaran hak akses | Low | Sembunyikan tab dan blokasi aksi void | High |
| R-06 | Data hilang setelah refresh | Kehilangan transaksi dan keranjang | Medium | Uji persistensi `localStorage` tiap siklus | Medium |
| R-07 | PPN dibulatkan berbeda di struk | Selisih Rp 1 antara layar dan cetak | Medium | Samakan fungsi format di layar dan struk | Medium |
| R-08 | Layout kartu rusak di 375 px | Produk sulit dibaca | Medium | Uji viewport mobile dan panjang nama produk | Low |

## 7. Deliverable

- `TEST_PLAN.md`
- `TEST_CASES.md`
- `BUG_REPORTS.md`
- `TEST_SUMMARY_REPORT.md`
- `pages/PosPage.js`
- `tests/pos-e2e.spec.js`
- `playwright.config.js`
