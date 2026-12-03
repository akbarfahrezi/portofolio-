"""Generate 08-UAT_Document_POS_Web_App.docx for the Kasir Sentra POS project."""

from datetime import date

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

OUTPUT = "08-UAT_Document_POS_Web_App.docx"
NAVY = "1F3864"
LIGHT = "F2F5F9"
WHITE = RGBColor(255, 255, 255)
FONT = "Segoe UI"

MONTHS = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April", 5: "Mei", 6: "Juni",
    7: "Juli", 8: "Agustus", 9: "September", 10: "Oktober", 11: "November", 12: "Desember",
}


def today_id():
    d = date.today()
    return f"{d.day:02d} {MONTHS[d.month]} {d.year}"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=120, start=140, bottom=120, end=140):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for edge, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def format_table(table, widths=None, font_size=9, header=True):
    table.style = "Table Grid"
    table.autofit = False

    for row_index, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.space_before = Pt(0)
                for run in paragraph.runs:
                    run.font.name = FONT
                    run.font.size = Pt(font_size)

            if header and row_index == 0:
                set_cell_shading(cell, NAVY)
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
                        run.font.color.rgb = WHITE
            elif row_index % 2 == 0:
                set_cell_shading(cell, LIGHT)

    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Inches(width)

    if header and table.rows:
        repeat_header(table.rows[0])


def add_heading(doc, text, level=1):
    paragraph = doc.add_heading(text, level=level)
    for run in paragraph.runs:
        run.font.name = FONT
        run.font.color.rgb = RGBColor(31, 56, 100)
    return paragraph


def add_body(doc, text, bold=False):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(text)
    run.font.name = FONT
    run.font.size = Pt(10.5)
    run.bold = bold
    paragraph.paragraph_format.space_after = Pt(8)
    return paragraph


def set_run_font(run, size=10.5, bold=False, color=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = color


def build_cover(doc):
    top = doc.add_paragraph()
    top.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run_font(top.add_run("KASIR SENTRA  |  QUALITY ASSURANCE"), size=9, bold=True, color=RGBColor(31, 56, 100))

    doc.add_paragraph()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(title.add_run("USER ACCEPTANCE TESTING (UAT) DOCUMENT"),
                 size=22, bold=True, color=RGBColor(31, 56, 100))

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(subtitle.add_run("Aplikasi Web Kasir (Point of Sale / POS) — Versi 1.0"),
                 size=13, bold=False, color=RGBColor(70, 80, 95))

    doc.add_paragraph()
    doc.add_paragraph()

    add_heading(doc, "Kontrol Dokumen", level=2)

    table = doc.add_table(rows=6, cols=2)
    rows = [
        ("Field", "Informasi"),
        ("Nama Proyek", "Sistem Kasir & Manajemen Stok Berbasis Web"),
        ("Disusun Oleh (QA Engineer)", "Muhammad Akbar Fahrezi"),
        ("Target Penguji (UAT Tester)", "Perwakilan Kasir & Kepala Toko / Pemilik Usaha"),
        ("Tanggal Pelaksanaan", today_id()),
        ("Status Dokumen", "Final / Siap Eksekusi UAT"),
    ]
    for row, values in zip(table.rows, rows):
        row.cells[0].text = values[0]
        row.cells[1].text = values[1]
    format_table(table, widths=[2.3, 4.5], font_size=10)
    for row in table.rows[1:]:
        for paragraph in row.cells[0].paragraphs:
            for run in paragraph.runs:
                run.bold = True

    doc.add_paragraph()
    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(note.add_run("Dokumen ini digunakan sebagai panduan eksekusi UAT oleh pengguna akhir sebelum rilis produksi."),
                 size=9, color=RGBColor(110, 110, 110))


def build_introduction(doc):
    add_heading(doc, "2. Pendahuluan & Tujuan UAT", level=1)

    add_body(doc, (
        "Tujuan UAT adalah memvalidasi bahwa seluruh alur kerja operasional toko, mulai dari buka shift kasir, "
        "pencarian barang, penerapan promo, pembayaran tunai atau QRIS, hingga tutup shift dan pembaruan stok, "
        "berjalan sesuai kebutuhan bisnis pengguna akhir sebelum aplikasi dirilis ke lingkungan produksi."
    ))

    add_heading(doc, "2.1 Kriteria Penerimaan", level=2)
    criteria = [
        "100% skenario alur transaksi utama (Critical Business Flows) berstatus Accepted.",
        "Tidak ada temuan cacat (defect) dengan tingkat keparahan Critical atau High yang menghambat proses pembayaran pelanggan.",
    ]
    for item in criteria:
        paragraph = doc.add_paragraph(style="List Bullet")
        set_run_font(paragraph.add_run(item), size=10.5)

    add_heading(doc, "2.2 Lingkup Pengujian", level=2)
    add_body(doc, (
        "Pengujian mencakup login dan pembatasan hak akses, transaksi tunai dan QRIS, promo belanja, "
        "pencegahan penjualan barang habis, batas stok menipis, pemotongan stok otomatis, "
        "pengelolaan stok oleh admin, dan pengecekan riwayat transaksi harian."
    ))


def build_scenarios(doc):
    add_heading(doc, "3. Skenario Pengujian Bisnis Pengguna", level=1)
    add_body(doc, (
        "Skenario berikut ditulis dalam bahasa operasional toko agar mudah dipahami oleh kasir dan pemilik usaha. "
        "Kolom Status merupakan contoh hasil simulasi dan dapat diperbarui oleh penguji aktual."
    ))

    headers = ["UAT ID", "Alur Bisnis (Business Flow)", "Langkah Pengujian (User Steps)",
               "Hasil yang Diharapkan (Expected Business Outcome)", "Status", "Catatan Pengguna"]

    scenarios = [
        ("UAT-01", "Login & Pembatasan Hak Akses Kasir",
         "Kasir masuk dengan akun kasir, lalu membuka menu Ubah Harga dan Hapus Barang.",
         "Kasir berhasil masuk. Menu Ubah Harga dan Hapus Barang tidak tersedia bagi kasir.",
         "Accepted", "Akses sesuai hak kasir."),
        ("UAT-02", "Transaksi Tunai Pelanggan",
         "Kasir memilih beberapa minuman dan makanan, menerima uang tunai Rp 50.000, lalu klik Bayar.",
         "Total dan kembalian tampil benar, stok berkurang, struk digital muncul.",
         "Accepted", "Kembalian Rp 32.000 sesuai."),
        ("UAT-03", "Transaksi QRIS",
         "Kasir memilih QRIS, memastikan tidak ada input kembalian, lalu menyelesaikan pembayaran.",
         "Pembayaran berhasil tanpa input uang tunai dan struk tetap tercetak.",
         "Accepted", "Metode QRIS terbaca di struk."),
        ("UAT-04", "Voucher HEMAT10",
         "Pelanggan berbelanja di atas Rp 50.000, kasir memasukkan kode HEMAT10.",
         "Potongan 10% langsung mengurangi total tagihan.",
         "Accepted", "Diskon sesuai promo."),
        ("UAT-05", "Penolakan Promo Tidak Sah",
         "Kasir memasukkan EXPIRED2025, lalu mencoba HEMAT10 untuk belanja Rp 49.500.",
         "Sistem menolak keduanya dengan pesan yang jelas dan tidak memberikan diskon.",
         "Accepted", "Pesan error mudah dipahami."),
        ("UAT-06", "Pencegahan Barang Habis",
         "Kasir mencari Air Mineral 600ml yang berstatus Habis, lalu mencoba menambahkannya.",
         "Barang ditandai Habis dan tombol tambah tidak dapat digunakan.",
         "Accepted", "Stok 0 tidak bisa dijual."),
        ("UAT-07", "Batas Stok Menipis",
         "Pelanggan membeli Teh Tarik Dingin yang stoknya 1, kasir mencoba menambah menjadi 2.",
         "Sistem mencegah penambahan melebihi stok fisik dan menampilkan peringatan.",
         "Accepted", "Stok tersisa 1 terjaga."),
        ("UAT-08", "Pemotongan Stok Otomatis",
         "Setelah transaksi selesai, kasir melihat kembali katalog produk.",
         "Stok produk berkurang otomatis sesuai jumlah yang dibeli tanpa hitung manual.",
         "Accepted", "Stok katalog langsung berubah."),
        ("UAT-09", "Penambahan Stok oleh Admin",
         "Admin masuk, menambah produk baru dan stoknya, lalu kembali ke layar kasir.",
         "Produk baru dan perubahan stok langsung terlihat di katalog kasir.",
         "Accepted", "Perubahan langsung tampil."),
        ("UAT-10", "Riwayat Transaksi Harian",
         "Kasir atau admin mencari nomor struk TRX-20261202-0001 di riwayat transaksi.",
         "Transaksi ditemukan beserta waktu, kasir, total, dan status untuk pencocokan uang laci.",
         "Accepted", "Riwayat membantu rekonsiliasi."),
    ]

    table = doc.add_table(rows=1, cols=len(headers))
    for index, value in enumerate(headers):
        table.rows[0].cells[index].text = value
    for scenario in scenarios:
        cells = table.add_row().cells
        for index, value in enumerate(scenario):
            cells[index].text = value

    format_table(table, widths=[0.62, 1.18, 1.85, 1.78, 0.78, 0.79], font_size=8.5)


def build_issue_log(doc):
    add_heading(doc, "4. Log Temuan & Revisi UAT", level=1)
    add_body(doc, "Catat seluruh masukan, kendala, atau perubahan yang diminta pengguna selama eksekusi UAT.")

    headers = ["No", "UAT ID", "Deskripsi Masukan / Kendala Pengguna",
               "Kategori", "Tindak Lanjut QA/Dev", "Status"]

    table = doc.add_table(rows=1, cols=len(headers))
    for index, value in enumerate(headers):
        table.rows[0].cells[index].text = value

    sample = ("1", "UAT-02",
              "Kembalian Rp 32.000 dari uang diterima Rp 50.000 sudah sesuai ekspektasi kasir.",
              "Alur Bisnis", "Tidak diperlukan, hasil sudah sesuai.", "Closed")
    cells = table.add_row().cells
    for index, value in enumerate(sample):
        cells[index].text = value

    for _ in range(3):
        cells = table.add_row().cells
        for cell in cells:
            cell.text = ""

    format_table(table, widths=[0.4, 0.8, 2.5, 1.0, 1.7, 0.6], font_size=9)


def build_signoff(doc):
    add_heading(doc, "5. Lembar Pengesahan UAT", level=1)

    statement = (
        "Dengan ini kami menyatakan bahwa aplikasi Web Kasir (POS) Versi 1.0 telah diuji menggunakan "
        f"10 skenario UAT pada tanggal {today_id()} oleh perwakilan pengguna. Berdasarkan hasil pengujian "
        "dan kriteria penerimaan yang ditetapkan, aplikasi dinyatakan DITERIMA (ACCEPTED) untuk digunakan "
        "dalam operasional toko. Apabila terdapat catatan tertentu pada log temuan, status dapat ditetapkan "
        "sebagai DITERIMA DENGAN CATATAN (CONDITIONALLY ACCEPTED) dengan tindak lanjut yang jelas."
    )
    add_body(doc, statement)

    doc.add_paragraph()

    table = doc.add_table(rows=2, cols=3)
    roles = [
        ("Disiapkan Oleh", "QA Engineer\nMuhammad Akbar Fahrezi"),
        ("Diuji Oleh", "Perwakilan Kasir (End-User)\nNama: ______________________"),
        ("Disetujui Oleh", "Pemilik Toko / Project Manager (Product Owner)\nNama: ______________________"),
    ]
    for index, (label, detail) in enumerate(roles):
        table.rows[0].cells[index].text = label
        table.rows[1].cells[index].text = detail + "\n\nTanda Tangan: ______________________\n\nTanggal: ______________________"

    format_table(table, widths=[2.3, 2.3, 2.3], font_size=10)
    for cell in table.rows[0].cells:
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for cell in table.rows[1].cells:
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT


def main():
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.6)
    section.right_margin = Inches(0.6)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(10.5)

    build_cover(doc)
    doc.add_page_break()

    build_introduction(doc)
    doc.add_page_break()

    build_scenarios(doc)
    doc.add_page_break()

    build_issue_log(doc)
    doc.add_page_break()

    build_signoff(doc)

    doc.save(OUTPUT)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
