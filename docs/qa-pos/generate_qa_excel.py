"""Generate QA_POS_Test_Execution_and_Bug_Log.xlsx for the Kasir Sentra POS project."""

from openpyxl import Workbook
from openpyxl.chart import PieChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUTPUT = "QA_POS_Test_Execution_and_Bug_Log.xlsx"

HEADER_FILL = PatternFill("solid", fgColor="1C1B19")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
TITLE_FONT = Font(color="1C1B19", bold=True, size=16)
SECTION_FILL = PatternFill("solid", fgColor="1F5D4B")
SECTION_FONT = Font(color="FFFFFF", bold=True, size=11)
ZEBRA_FILL = PatternFill("solid", fgColor="F7F6F2")
PASS_FILL = PatternFill("solid", fgColor="D8F0DC")
FAIL_FILL = PatternFill("solid", fgColor="F8D7DA")
BLOCK_FILL = PatternFill("solid", fgColor="FFF2CC")

THIN = Side(style="thin", color="D9D6CD")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP_TOP = Alignment(wrap_text=True, vertical="top")


def style_header(ws, row=1):
    for cell in ws[row]:
        if cell.value is None:
            continue
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = BORDER


def style_body(ws, start_row, end_row, max_col):
    for row in range(start_row, end_row + 1):
        for col in range(1, max_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.border = BORDER
            cell.alignment = WRAP_TOP
            if row % 2 == 0:
                cell.fill = ZEBRA_FILL
        ws.row_dimensions[row].height = 46


def autofit(ws, max_width=52):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        longest = 0
        for cell in col:
            if cell.value is not None:
                longest = max(longest, len(str(cell.value)))
        ws.column_dimensions[letter].width = min(max(longest + 2, 12), max_width)


def add_status_formatting(ws, cell_range, top_row):
    column = cell_range.split(":")[0][0]
    for value, fill in (("Pass", PASS_FILL), ("Fail", FAIL_FILL), ("Blocked", BLOCK_FILL)):
        formula = f'${column}{top_row}="{value}"'
        ws.conditional_formatting.add(
            cell_range,
            FormulaRule(formula=[formula], fill=fill),
        )


TEST_CASES = [
    ("TC-001", "Auth", "Login admin berhasil", "Aplikasi dibuka, localStorage kosong",
     "Isi username admin; isi password admin123; klik Masuk", "admin / admin123",
     "Masuk berhasil, label Administrator, tab Stok dan Laporan terlihat", "Sesuai", "High", "Positive", "Pass"),
    ("TC-002", "Auth", "Login kasir dan pembatasan role", "Aplikasi dibuka, localStorage kosong",
     "Login sebagai kasir; amati navigasi; coba akses menu admin", "kasir / kasir123",
     "Tab Stok dan Laporan tersembunyi, tombol void tidak tersedia", "Sesuai", "High", "Positive", "Pass"),
    ("TC-003", "Auth", "Validasi kredensial invalid", "Aplikasi dibuka",
     "Klik Masuk tanpa field; isi username saja; username salah; password salah", "kosong, ghost/x, admin/salah",
     "Muncul pesan spesifik dan pengguna tidak masuk", "Sesuai", "High", "Negative", "Pass"),
    ("TC-004", "Katalog", "Pencarian SKU dan filter kategori", "Login sebagai admin",
     "Cari PRD-007; cari Teh; klik filter Minuman", "PRD-007, Teh, Minuman",
     "Pencarian dan filter menampilkan produk yang tepat", "Sesuai", "Med", "Positive", "Pass"),
    ("TC-005", "Katalog", "Badge stok dan produk habis", "Katalog tampil",
     "Amati badge PRD-001, PRD-002, PRD-004, PRD-007; coba klik produk habis", "PRD-001/002/004/007",
     "Hijau, kuning, merah Habis; tombol PRD-004 disabled", "Sesuai", "Med", "Boundary", "Pass"),
    ("TC-006", "Cart", "BVA stok minimum 1", "PRD-007 memiliki stok 1",
     "Tambah PRD-007 sekali; coba increment lagi", "PRD-007, qty 1 lalu 2",
     "Qty 1 berhasil, qty 2 ditolak dengan pesan stok", "Sesuai", "High", "Boundary", "Pass"),
    ("TC-007", "Cart", "Input kuantitas 0 ditolak", "PRD-001 ada di keranjang",
     "Ubah qty menjadi 0; trigger perubahan", "0",
     "Muncul error minimal 1 dan qty kembali ke nilai sebelumnya", "Sesuai", "High", "Negative", "Pass"),
    ("TC-008", "Cart", "Input kuantitas melebihi stok", "PRD-002 stok 3 di keranjang",
     "Ubah qty menjadi 4; trigger perubahan", "4",
     "Ditolak dengan pesan stok hanya 3", "Sesuai", "High", "Boundary", "Pass"),
    ("TC-009", "Cart", "Input kuantitas negatif", "PRD-001 ada di keranjang",
     "Ubah qty menjadi -2; lihat subtotal dan tombol Bayar", "-2",
     "Ditolak, qty kembali ke 1, subtotal tidak berubah", "Subtotal menjadi negatif dan tombol Bayar tetap aktif", "High", "Negative", "Fail"),
    ("TC-010", "Cart", "Input kuantitas desimal", "PRD-001 ada di keranjang",
     "Ubah qty menjadi 1.5; trigger perubahan", "1.5",
     "Nilai desimal dinormalisasi tanpa merusak total", "Dinormalisasi menjadi 1, total tetap benar", "Med", "Boundary", "Pass"),
    ("TC-011", "Promo", "HEMAT10 di bawah minimum ditolak", "Subtotal Rp 49.500",
     "Masukkan HEMAT10; klik Pakai", "Rp 49.500",
     "Alert minimal Rp 50.000, promo tidak terpasang", "Sesuai", "High", "Boundary", "Pass"),
    ("TC-012", "Promo", "HEMAT10 tepat di batas diterima", "Subtotal Rp 50.000",
     "Masukkan HEMAT10; lihat diskon", "Rp 50.000",
     "Promo aktif, diskon Rp 5.000", "Sesuai", "High", "Boundary", "Pass"),
    ("TC-013", "Promo", "HEMAT10 setelah item dihapus", "HEMAT10 terpasang, subtotal di atas Rp 50.000",
     "Hapus item sampai subtotal Rp 49.500; lihat diskon", "HEMAT10, Rp 49.500",
     "Promo dicopot, diskon kembali Rp 0", "Promo tetap terpasang dengan diskon lama", "High", "Negative", "Fail"),
    ("TC-014", "Promo", "POTONG5K tanpa minimum", "Keranjang Rp 4.500",
     "Masukkan POTONG5K; lihat diskon", "Rp 4.500",
     "Potongan dibatasi maksimal Rp 4.500", "Sesuai", "High", "Positive", "Pass"),
    ("TC-015", "Promo", "Kode kadaluarsa ditolak", "Keranjang tidak kosong",
     "Masukkan EXPIRED2025; klik Pakai", "EXPIRED2025",
     "Alert error kadaluarsa, promo tidak berubah", "Sesuai", "Med", "Negative", "Pass"),
    ("TC-016", "Checkout", "Pembayaran tunai tiga kondisi", "Keranjang Rp 18.000",
     "Bayar uang pas; uang lebih; uang kurang", "18000, 50000, 10000",
     "Sukses, kembalian benar, uang kurang disabled", "Sesuai", "High", "Positive", "Pass"),
    ("TC-017", "Checkout", "Pembayaran QRIS", "Keranjang berisi dua produk",
     "Pilih QRIS; klik Bayar; lihat struk", "QRIS",
     "Tombol aktif, struk tampil, kembalian Rp 0", "Sesuai", "Med", "Positive", "Pass"),
    ("TC-018", "Persistensi", "Data bertahan setelah refresh", "Transaksi sukses dilakukan",
     "Refresh halaman; cek keranjang, stok, riwayat", "1 transaksi",
     "Stok dan riwayat tetap tersimpan", "Sesuai", "High", "Positive", "Pass"),
    ("TC-019", "Checkout", "Pembulatan PPN 11% di struk", "Subtotal Rp 92.500, PPN aktif",
     "Bandingkan PPN di ringkasan dan struk cetak", "Rp 92.500, 11%",
     "Angka PPN identik di layar dan struk", "Selisih Rp 1 antara ringkasan dan struk", "Med", "Positive", "Fail"),
    ("TC-020", "UI", "Nama produk panjang di 375 px", "Produk dengan nama 80 karakter",
     "Buka katalog pada 375 px; amati kartu", "Nama 80 karakter",
     "Teks terpotong rapi, tanpa horizontal scroll", "Kartu melebar dan muncul horizontal scroll", "Low", "Negative", "Fail"),
]

BUGS = [
    ("BUG-001", "TC-009", "Kuantitas negatif menurunkan total belanja", "Cart", "Critical", "High",
     "Chrome 1440x900, Windows 11",
     "Tambah PRD-001; ubah qty menjadi -2; lihat subtotal",
     "Subtotal negatif, tombol Bayar aktif", "Qty ditolak dan subtotal tetap positif",
     "Handler change tidak memvalidasi tanda minus sebelum mengalikan harga", "Open"),
    ("BUG-002", "TC-013", "HEMAT10 tetap aktif setelah subtotal turun", "Promo", "High", "High",
     "Chrome 1440x900, Windows 11",
     "Pasang HEMAT10; hapus item sampai subtotal Rp 49.500",
     "Diskon lama tetap terpasang", "Promo dicopot otomatis, diskon Rp 0",
     "Validasi syarat promo hanya dijalankan saat tombol Pakai ditekan", "Open"),
    ("BUG-003", "TC-019", "Selisih Rp 1 pada PPN antara layar dan struk", "Checkout", "Medium", "Med",
     "Chrome 1440x900, dialog print",
     "Aktifkan PPN; bayar; bandingkan angka PPN",
     "Ringkasan Rp 10.175, struk Rp 10.176", "Keduanya memakai nilai PPN yang sama",
     "Tidak ada fungsi pembulatan tunggal yang dipakai bersama", "Open"),
    ("BUG-004", "TC-020", "Nama panjang merusak kartu di viewport 375 px", "UI", "Low", "Low",
     "Chrome 375x812, Windows 11",
     "Tambah produk bernama 80 karakter; buka katalog di 375 px",
     "Kartu melebar dan horizontal scroll muncul", "Teks terpotong dan kartu tetap dalam grid",
     "Judul kartu tidak punya line-clamp dan grid tidak punya min-w-0", "Open"),
]

AUTOMATION = [
    ("AUT-001", "Kasir tidak melihat tab admin", "login, isTabVisible", "tests/pos-e2e.spec.js", "Pass", "Role kasir"),
    ("AUT-002", "Transaksi HEMAT10 dan stok berkurang", "addProductToCart, applyPromo, checkoutCash, getReceiptTotal", "tests/pos-e2e.spec.js", "Pass", "Subtotal 92.500 menjadi 83.250"),
    ("AUT-003", "Produk stok 0 tidak bisa ditambah", "isAddButtonDisabled", "tests/pos-e2e.spec.js", "Pass", "PRD-004"),
    ("AUT-004", "Tombol bayar disabled saat uang kurang", "cashInput, isCheckoutDisabled", "tests/pos-e2e.spec.js", "Pass", "Uang 10.000 dari total 18.000"),
    ("AUT-005", "Promo kadaluarsa memunculkan alert", "applyPromo", "tests/pos-e2e.spec.js", "Pass", "EXPIRED2025"),
]


def build_summary(wb):
    ws = wb.active
    ws.title = "Summary_Dashboard"
    ws.sheet_view.showGridLines = False

    ws.merge_cells("A1:C1")
    ws["A1"] = "QA Test Execution & Bug Log"
    ws["A1"].font = TITLE_FONT
    ws["A1"].alignment = Alignment(vertical="center")

    def section(row, title):
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
        cell = ws.cell(row=row, column=1, value=title)
        cell.fill = SECTION_FILL
        cell.font = SECTION_FONT
        cell.alignment = Alignment(vertical="center")

    def header(row):
        for col, value in enumerate(("Metrik", "Nilai", "Rumus"), start=1):
            cell = ws.cell(row=row, column=col, value=value)
            cell.fill = HEADER_FILL
            cell.font = HEADER_FONT
            cell.border = BORDER
            cell.alignment = Alignment(vertical="center")

    section(3, "Eksekusi Test Case")
    header(4)
    rows = [
        (5, "Total Test Cases", "=COUNTA(Test_Cases!$A$2:$A$21)", "COUNTA(Test_Cases!A2:A21)"),
        (6, "Passed", '=COUNTIF(Test_Cases!$K$2:$K$21,"Pass")', 'COUNTIF(Test_Cases!K2:K21,"Pass")'),
        (7, "Failed", '=COUNTIF(Test_Cases!$K$2:$K$21,"Fail")', 'COUNTIF(Test_Cases!K2:K21,"Fail")'),
        (8, "Blocked", '=COUNTIF(Test_Cases!$K$2:$K$21,"Blocked")', 'COUNTIF(Test_Cases!K2:K21,"Blocked")'),
        (9, "Not Run", '=COUNTIF(Test_Cases!$K$2:$K$21,"Not Run")', 'COUNTIF(Test_Cases!K2:K21,"Not Run")'),
        (10, "Pass Rate", "=IF(B5=0,0,B6/B5)", "B6/B5"),
    ]
    for row, label, formula, note in rows:
        ws.cell(row=row, column=1, value=label)
        ws.cell(row=row, column=2, value=formula)
        ws.cell(row=row, column=3, value=note)
        for col in range(1, 4):
            ws.cell(row=row, column=col).border = BORDER
            ws.cell(row=row, column=col).alignment = WRAP_TOP
        if row % 2 == 0:
            for col in range(1, 4):
                ws.cell(row=row, column=col).fill = ZEBRA_FILL
    ws["B10"].number_format = "0.0%"

    section(12, "Bugs berdasarkan Severity")
    header(13)
    severities = [
        (14, "Critical", '=COUNTIF(Bug_Reports!$E$2:$E$5,"Critical")'),
        (15, "High", '=COUNTIF(Bug_Reports!$E$2:$E$5,"High")'),
        (16, "Medium", '=COUNTIF(Bug_Reports!$E$2:$E$5,"Medium")'),
        (17, "Low", '=COUNTIF(Bug_Reports!$E$2:$E$5,"Low")'),
    ]
    for row, label, formula in severities:
        ws.cell(row=row, column=1, value=label)
        ws.cell(row=row, column=2, value=formula)
        ws.cell(row=row, column=3, value=f'COUNTIF(Bug_Reports!E2:E5,"{label}")')
        for col in range(1, 4):
            ws.cell(row=row, column=col).border = BORDER

    section(19, "Bugs berdasarkan Status")
    header(20)
    statuses = [
        (21, "Open", '=COUNTIF(Bug_Reports!$L$2:$L$5,"Open")'),
        (22, "In Progress", '=COUNTIF(Bug_Reports!$L$2:$L$5,"In Progress")'),
        (23, "Resolved", '=COUNTIF(Bug_Reports!$L$2:$L$5,"Resolved")'),
        (24, "Closed", '=COUNTIF(Bug_Reports!$L$2:$L$5,"Closed")'),
    ]
    for row, label, formula in statuses:
        ws.cell(row=row, column=1, value=label)
        ws.cell(row=row, column=2, value=formula)
        ws.cell(row=row, column=3, value=f'COUNTIF(Bug_Reports!L2:L5,"{label}")')
        for col in range(1, 4):
            ws.cell(row=row, column=col).border = BORDER

    chart = PieChart()
    chart.title = "Status Eksekusi Test Case"
    labels = Reference(ws, min_col=1, min_row=6, max_row=9)
    data = Reference(ws, min_col=2, min_row=6, max_row=9)
    chart.add_data(data, titles_from_data=False)
    chart.set_categories(labels)
    chart.height = 7.5
    chart.width = 12
    ws.add_chart(chart, "E4")

    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["C"].width = 46
    ws.freeze_panes = "A4"


def build_test_cases(wb):
    ws = wb.create_sheet("Test_Cases")
    headers = ["Test ID", "Module", "Scenario Title", "Pre-condition", "Test Steps", "Test Data",
               "Expected Result", "Actual Result", "Priority", "Type", "Status"]
    ws.append(headers)
    for row in TEST_CASES:
        ws.append(row)

    style_header(ws)
    style_body(ws, 2, 21, len(headers))
    autofit(ws)

    dropdown = DataValidation(type="list", formula1='"Pass,Fail,Blocked,Not Run"', allow_blank=False)
    dropdown.error = "Pilih salah satu: Pass, Fail, Blocked, Not Run"
    dropdown.errorTitle = "Status tidak valid"
    ws.add_data_validation(dropdown)
    dropdown.add("K2:K21")

    add_status_formatting(ws, "K2:K21", 2)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:K21"


def build_bug_reports(wb):
    ws = wb.create_sheet("Bug_Reports")
    headers = ["Bug ID", "Related Test ID", "Title", "Module", "Severity", "Priority", "Environment",
               "Steps to Reproduce", "Actual Result", "Expected Result", "Root Cause (Hypothetical)", "Status"]
    ws.append(headers)
    for row in BUGS:
        ws.append(row)

    style_header(ws)
    style_body(ws, 2, 5, len(headers))
    autofit(ws)

    dropdown = DataValidation(type="list", formula1='"Open,In Progress,Resolved,Closed"', allow_blank=False)
    ws.add_data_validation(dropdown)
    dropdown.add("L2:L5")

    for value, fill in (("Critical", FAIL_FILL), ("High", FAIL_FILL), ("Medium", BLOCK_FILL)):
        ws.conditional_formatting.add(
            "E2:E5",
            FormulaRule(formula=[f'$E2="{value}"'], fill=fill),
        )

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:L5"


def build_automation(wb):
    ws = wb.create_sheet("Automation_Coverage")
    headers = ["Scenario ID", "Scenario", "Page Object Method", "Test File", "Status", "Notes"]
    ws.append(headers)
    for row in AUTOMATION:
        ws.append(row)

    style_header(ws)
    style_body(ws, 2, 6, len(headers))
    autofit(ws)
    add_status_formatting(ws, "E2:E6", 2)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:F6"


def main():
    wb = Workbook()
    build_summary(wb)
    build_test_cases(wb)
    build_bug_reports(wb)
    build_automation(wb)
    wb.save(OUTPUT)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
