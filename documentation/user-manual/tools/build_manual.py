# -*- coding: utf-8 -*-
"""Penyusun USER MANUAL ALMEGA IT Ticketing System (DOCX). TOC diisi kemudian via LibreOffice."""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

ROOT = '/home/user/tiket_it_aj/documentation/user-manual'
SP = ROOT + '/SCREENSHOTS/production/'
SL = ROOT + '/SCREENSHOTS/lingkungan-uji/'
AS = ROOT + '/DOCUMENTATION_ASSETS/'
OUT = os.environ.get('OUT_DOCX', 'manual_raw.docx')

GREEN = RGBColor(0x1b, 0x54, 0x34)
GRAY = RGBColor(0x4b, 0x55, 0x63)
FONT = 'Calibri'
DATE = '18 Desember 2026'

doc = Document()

# ---------- gaya dasar ----------
st = doc.styles['Normal']
st.font.name = FONT
st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'), FONT)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15
for lvl, size, before in ((1, 18, 0), (2, 14, 14), (3, 12, 10)):
    h = doc.styles['Heading %d' % lvl]
    h.font.name = FONT
    h.element.rPr.rFonts.set(qn('w:ascii'), FONT)
    h.element.rPr.rFonts.set(qn('w:hAnsi'), FONT)
    h.font.size = Pt(size)
    h.font.bold = True
    h.font.color.rgb = GREEN
    h.paragraph_format.space_before = Pt(before)
    h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True
doc.styles['Heading 1'].paragraph_format.page_break_before = True
cap = doc.styles['Caption']
cap.font.name = FONT
cap.font.size = Pt(9.5)
cap.font.italic = False
cap.font.bold = False
cap.font.color.rgb = GRAY
cap.paragraph_format.space_after = Pt(10)
cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
for name in ('List Bullet', 'List Number'):
    s = doc.styles[name]
    s.font.name = FONT
    s.font.size = Pt(11)
    s.paragraph_format.space_after = Pt(3)

sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.top_margin = sec.bottom_margin = Cm(2.2)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.header_distance = sec.footer_distance = Cm(1.0)
USABLE_W = 16.6
USABLE_H = 22.0


# ---------- util XML ----------
def field(par, instr, placeholder=''):
    r = par.add_run()
    f1 = OxmlElement('w:fldChar'); f1.set(qn('w:fldCharType'), 'begin'); r._r.append(f1)
    r2 = par.add_run()
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' %s ' % instr; r2._r.append(it)
    r3 = par.add_run()
    f2 = OxmlElement('w:fldChar'); f2.set(qn('w:fldCharType'), 'separate'); r3._r.append(f2)
    r4 = par.add_run(placeholder)
    r5 = par.add_run()
    f3 = OxmlElement('w:fldChar'); f3.set(qn('w:fldCharType'), 'end'); r5._r.append(f3)
    return r4


def shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hex_)
    tcPr.append(sh)


def borders(table, color='B7C9BE'):
    tblPr = table._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + e); el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), '4'); el.set(qn('w:color'), color)
        b.append(el)
    tblPr.append(b)


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    h = OxmlElement('w:tblHeader'); h.set(qn('w:val'), 'true'); trPr.append(h)


def no_split(row):
    trPr = row._tr.get_or_add_trPr()
    c = OxmlElement('w:cantSplit'); c.set(qn('w:val'), 'true'); trPr.append(c)


def bottom_border(par, color='1B5434', sz='8'):
    pPr = par._p.get_or_add_pPr()
    pb = OxmlElement('w:pBdr'); b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single'); b.set(qn('w:sz'), sz); b.set(qn('w:space'), '4'); b.set(qn('w:color'), color)
    pb.append(b); pPr.append(pb)


# ---------- util konten ----------
def H(text, lvl):
    return doc.add_heading(text, lvl)


def P(text='', bold_prefix=None, italic=False, size=None, align=None, color=None, after=None):
    p = doc.add_paragraph()
    if bold_prefix:
        r = p.add_run(bold_prefix); r.bold = True
    add_rich(p, text, italic=italic, size=size, color=color)
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p


def add_rich(p, text, italic=False, size=None, color=None):
    """**tebal** didukung secara sederhana."""
    parts = text.split('**')
    for i, part in enumerate(parts):
        if not part: continue
        r = p.add_run(part)
        r.bold = (i % 2 == 1)
        r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = color


def BUL(items, style='List Bullet'):
    for it in items:
        p = doc.add_paragraph(style=style)
        add_rich(p, it)


def NUM(items):
    # penomoran manual agar setiap daftar mulai dari 1
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run('%d.  ' % i); r.bold = True; r.font.color.rgb = GREEN
        add_rich(p, it)


def TABLE(headers, rows, widths=None, font=9.5, header_fill='1B5434'):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    borders(t)
    hdr = t.rows[0]
    repeat_header(hdr)
    for i, h in enumerate(headers):
        c = hdr.cells[i]; c.text = ''
        shade(c, header_fill)
        p = c.paragraphs[0]; r = p.add_run(h); r.bold = True; r.font.size = Pt(font); r.font.color.rgb = RGBColor(255, 255, 255)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for ri, row in enumerate(rows):
        cells = t.add_row()
        no_split(cells)
        for i, v in enumerate(row):
            c = cells.cells[i]; c.text = ''
            if ri % 2 == 1: shade(c, 'F3F7F4')
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            add_rich(p, str(v), size=font)
    if widths:
        set_widths(t, widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def set_widths(t, widths):
    tblPr = t._tbl.tblPr
    for tag in ('w:tblW', 'w:tblLayout'):
        old = tblPr.find(qn(tag))
        if old is not None: tblPr.remove(old)
    tw = OxmlElement('w:tblW'); tw.set(qn('w:w'), str(int(sum(widths) * 567))); tw.set(qn('w:type'), 'dxa'); tblPr.append(tw)
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn('w:gridCol')), widths):
        gc.set(qn('w:w'), str(int(w * 567)))
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)


FIG = [0]
FIGLIST = []


def label_of(path):
    return '[Produksi]' if '/production/' in path else ('[Lingkungan uji]' if '/lingkungan-uji/' in path else '')


def size_for(path, max_w, max_h):
    w, h = Image.open(path).size
    ratio = h / w
    width = max_w
    if width * ratio > max_h:
        width = max_h / ratio
    return width


def FIGURE(path, caption, max_w=USABLE_W, max_h=19.0):
    FIG[0] += 1
    n = FIG[0]
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(); r.add_picture(path, width=Cm(size_for(path, max_w, max_h)))
    lab = label_of(path)
    c = doc.add_paragraph(style='Caption')
    rr = c.add_run('Gambar %d. ' % n); rr.bold = True; rr.font.color.rgb = GREEN
    c.add_run(caption + ((' ' + lab) if lab else ''))
    FIGLIST.append((n, caption, lab, os.path.basename(path)))
    return n


def FIGURE_PAIR(p1, c1, p2, c2, h=12.5):
    """Dua tampilan ponsel berdampingan dalam satu tabel tanpa garis."""
    t = doc.add_table(rows=2, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    nums = []
    for i, (pth, capt) in enumerate(((p1, c1), (p2, c2))):
        FIG[0] += 1; n = FIG[0]; nums.append(n)
        cell = t.rows[0].cells[i]; cell.width = Cm(8.3)
        pp = cell.paragraphs[0]; pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pp.add_run().add_picture(pth, width=Cm(size_for(pth, 7.6, h)))
        cc = t.rows[1].cells[i]; cc.width = Cm(8.3)
        q = cc.paragraphs[0]; q.style = doc.styles['Caption']
        rr = q.add_run('Gambar %d. ' % n); rr.bold = True; rr.font.color.rgb = GREEN
        q.add_run(capt + ' ' + label_of(pth))
        FIGLIST.append((n, capt, label_of(pth), os.path.basename(pth)))
    set_widths(t, [8.3, 8.3])
    for row in t.rows:
        no_split(row)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return nums


def NOTE(text, kind='Catatan'):
    t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]; set_widths(t, [USABLE_W]); no_split(t.rows[0])
    fill = {'Catatan': 'EEF6F1', 'Penting': 'FEF3C7', 'Belum Terverifikasi': 'FDECEC'}.get(kind, 'EEF6F1')
    shade(c, fill)
    p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
    r = p.add_run(kind + ': '); r.bold = True; r.font.size = Pt(10); r.font.color.rgb = GREEN if kind == 'Catatan' else RGBColor(0x92, 0x40, 0x0E)
    add_rich(p, text, size=10)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def MODULE(num, title, roles, desc, figs, comps, steps, output, notes):
    H('%s %s' % (num, title), 2)
    P(roles, bold_prefix='Role: ', color=GRAY, after=4)
    H('A. Deskripsi', 3)
    for d in (desc if isinstance(desc, list) else [desc]):
        P(d)
    H('B. Tampilan', 3)
    refs = []
    for f in figs:
        if f[0] == 'pair':
            refs += FIGURE_PAIR(f[1], f[2], f[3], f[4])
        else:
            refs.append(FIGURE(f[0], f[1], max_h=f[2] if len(f) > 2 else 19.0))
    H('C. Fungsi Komponen', 3)
    TABLE(['Komponen', 'Fungsi'], comps, widths=[5.0, 11.6])
    H('D. Langkah Penggunaan', 3)
    for s in steps:
        if isinstance(s, tuple):
            P(s[0], bold_prefix=None).runs[0].bold = True
            NUM(s[1])
        else:
            NUM(steps); break
    H('E. Output', 3)
    for o in (output if isinstance(output, list) else [output]):
        P(o)
    H('F. Catatan', 3)
    BUL(notes)


# ---------- header & footer ----------
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.shared import Inches


def fix_tabs(par, section):
    ts = par.paragraph_format.tab_stops
    ts.add_tab_stop(Inches(3.25), WD_TAB_ALIGNMENT.CLEAR)
    ts.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.CLEAR)
    right = Cm(16.6) if section.page_width < section.page_height else Cm(25.7)
    ts.add_tab_stop(right, WD_TAB_ALIGNMENT.RIGHT)

def setup_header_footer(section, first_page_cover=False):
    section.different_first_page_header_footer = first_page_cover
    hp = section.header.paragraphs[0]
    hp.text = ''
    r = hp.add_run('ALMEGA IT Ticketing System'); r.bold = True; r.font.size = Pt(9); r.font.color.rgb = GREEN
    r = hp.add_run('\tPanduan Pengguna Sistem · v1.0'); r.font.size = Pt(9); r.font.color.rgb = GRAY
    fix_tabs(hp, section)
    bottom_border(hp, 'B7C9BE', '6')
    fp = section.footer.paragraphs[0]
    fp.text = ''
    r = fp.add_run('Divisi IT PT Almega Jaya Group · Dokumen internal'); r.font.size = Pt(8.5); r.font.color.rgb = GRAY
    fp.add_run('\t')
    for part in ('Halaman ', ('PAGE', '1'), ' dari ', ('NUMPAGES', '1')):
        if isinstance(part, tuple):
            x = field(fp, part[0], part[1]); x.font.size = Pt(8.5)
        else:
            x = fp.add_run(part); x.font.size = Pt(8.5); x.font.color.rgb = GRAY
    fix_tabs(fp, section)


setup_header_footer(sec, first_page_cover=True)

# =====================================================================
# COVER
# =====================================================================
for _ in range(3):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(AS + 'logo-almega-it.png', width=Cm(3.2))
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('PANDUAN PENGGUNA SISTEM'); r.bold = True; r.font.size = Pt(15); r.font.color.rgb = GRAY
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('ALMEGA IT Ticketing System'); r.bold = True; r.font.size = Pt(30); r.font.color.rgb = GREEN
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('User Manual · Sistem Pelaporan & Penanganan Kendala IT'); r.font.size = Pt(13); r.font.color.rgb = GRAY
bottom_border(p)
doc.add_paragraph()
info = [('Organisasi', 'PT Almega Jaya Group — Divisi IT'), ('Alamat aplikasi', 'http://it.almegajaya.com/'),
        ('Versi dokumen', '1.0'), ('Versi aplikasi yang didokumentasikan', '1.1.1 (versi di Production: Belum Terverifikasi)'),
        ('Tanggal', DATE), ('Klasifikasi', 'Internal')]
t = doc.add_table(rows=0, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
for k, v in info:
    row = t.add_row(); row.cells[0].width = Cm(6); row.cells[1].width = Cm(8)
    a = row.cells[0].paragraphs[0]; a.alignment = WD_ALIGN_PARAGRAPH.RIGHT; rr = a.add_run(k); rr.font.color.rgb = GRAY; rr.font.size = Pt(10.5)
    b = row.cells[1].paragraphs[0]; rr = b.add_run(v); rr.bold = True; rr.font.size = Pt(10.5)
for _ in range(6):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run('Dokumen ini disusun dari pemeriksaan langsung aplikasi Production dan salinan uji versi yang sama.\nScreenshot diberi label [Produksi] atau [Lingkungan uji]. Data pribadi telah disamarkan.')
r.font.size = Pt(9); r.font.color.rgb = GRAY

# =====================================================================
# DOCUMENT CONTROL
# =====================================================================
p = doc.add_paragraph(); p.add_run().add_break(WD_BREAK.PAGE)
p = doc.add_paragraph(); r = p.add_run('Pengendalian Dokumen'); r.bold = True; r.font.size = Pt(18); r.font.color.rgb = GREEN
TABLE(['Atribut', 'Keterangan'], [
    ['Judul', 'Panduan Pengguna Sistem — ALMEGA IT Ticketing System'],
    ['Nomor dokumen', 'UM-ALMEGA-IT-001'],
    ['Versi', '1.0'],
    ['Status', 'Draf untuk ditinjau Divisi IT'],
    ['Pemilik dokumen', 'Divisi IT PT Almega Jaya Group'],
    ['Disusun oleh', 'Claude Code (asisten AI) atas permintaan Divisi IT'],
    ['Ditinjau oleh', '…………………… (diisi Divisi IT)'],
    ['Disetujui oleh', '…………………… (diisi Divisi IT)'],
    ['Sumber verifikasi', 'Production http://it.almegajaya.com/ (read-only, 18 Des 2026) dan salinan uji versi 1.1.1 dengan data demo'],
], widths=[4.5, 12.1])
P('Riwayat Revisi', bold_prefix=None).runs[0].bold = True
TABLE(['Versi', 'Tanggal', 'Perubahan', 'Oleh'], [
    ['1.0', DATE, 'Penyusunan awal panduan pengguna untuk role User, IT, dan IT Admin', 'Claude Code'],
], widths=[1.6, 3.2, 8.8, 3.0])
P('Distribusi', bold_prefix=None).runs[0].bold = True
TABLE(['Penerima', 'Kebutuhan'], [
    ['Staf unit (User)', 'BAB 3, BAB 4.1–4.7, BAB 7–9'],
    ['Tim IT', 'BAB 3, BAB 4.8–4.16, BAB 6–9'],
    ['IT Admin', 'Seluruh dokumen, terutama BAB 4.17–4.23, BAB 5, BAB 6, BAB 8'],
], widths=[5, 11.6])

# =====================================================================
# DAFTAR ISI
# =====================================================================
p = doc.add_paragraph(); p.add_run().add_break(WD_BREAK.PAGE)
p = doc.add_paragraph(); r = p.add_run('Daftar Isi'); r.bold = True; r.font.size = Pt(18); r.font.color.rgb = GREEN
p = doc.add_paragraph()
field(p, 'TOC \\o "1-2" \\h \\z \\u', 'Daftar isi akan diperbarui otomatis.')

# =====================================================================
# BAB 1
# =====================================================================
H('BAB 1  Pendahuluan', 1)
H('1.1 Tujuan Dokumen', 2)
P('Panduan ini menjelaskan cara menggunakan **ALMEGA IT Ticketing System**, aplikasi web untuk melaporkan, memantau, dan menangani kendala IT di seluruh unit PT Almega Jaya Group. Dokumen ditujukan agar setiap pengguna dapat bekerja dengan sistem secara mandiri sesuai perannya.')
H('1.2 Ruang Lingkup', 2)
BUL(['Akses dan antarmuka aplikasi (login, tata letak, notifikasi, tampilan ponsel).',
     'Pelaporan kendala oleh staf unit: Buat Laporan, Tiket Saya, Riwayat, Pusat Bantuan.',
     'Lapor Cepat tanpa akun melalui QR unit, serta Cek Status Tiket.',
     'Penanganan tiket oleh Tim IT: antrean, detail tiket, status, PIC, klasifikasi, Knowledge Base, Analytics, Reports.',
     'Administrasi oleh IT Admin: pengguna, unit, kategori, SLA, QR, pengaturan sistem, dan audit log.',
     'Hak akses per role, pengelolaan laporan dan data, troubleshooting, keamanan, dan FAQ.'])
P('Instalasi server, deployment, dan konfigurasi hosting **tidak** termasuk dalam panduan ini.')
H('1.3 Sasaran Pembaca', 2)
TABLE(['Pembaca', 'Peran di sistem', 'Bab utama'], [
    ['Staf unit / karyawan', 'User — melaporkan kendala dan memantau tiket', 'BAB 3, 4.1–4.7'],
    ['Tamu internal tanpa akun', 'Pelapor Lapor Cepat melalui QR unit', 'BAB 4.6–4.7'],
    ['Teknisi / staf IT', 'IT — menangani tiket, menulis Knowledge Base', 'BAB 4.8–4.16'],
    ['Administrator IT', 'IT Admin — semua fungsi IT dan administrasi', 'Seluruh dokumen'],
], widths=[4.6, 7.4, 4.6])
H('1.4 Istilah dan Singkatan', 2)
TABLE(['Istilah', 'Arti'], [
    ['Tiket', 'Catatan satu laporan kendala, bernomor unik IT-{UNIT}-{YYYYMMDD}-{urut}, mis. IT-HO-20261218-001.'],
    ['Unit', 'Lokasi/entitas usaha (mis. HO — Head Office / Almega Jaya, MK — Main Kitchen).'],
    ['PIC', 'Person in Charge — staf IT yang bertanggung jawab atas tiket.'],
    ['SLA', 'Service Level Agreement — target waktu respons dan penyelesaian per prioritas.'],
    ['Shared queue', 'Antrean bersama: semua staf IT melihat tiket dari semua unit.'],
    ['Balasan Publik', 'Pesan pada tiket yang terlihat oleh pelapor.'],
    ['Catatan Internal', 'Catatan khusus Tim IT, tidak terlihat oleh pelapor.'],
    ['Knowledge Base (KB)', 'Kumpulan artikel solusi. Artikel Publik dapat dibaca User melalui menu Bantuan.'],
    ['Lapor Cepat', 'Pelaporan tanpa login melalui QR unit; pelapor mendapat nomor tiket dan kode pelacakan.'],
    ['Kode pelacakan', 'Kode 8 karakter untuk Cek Status tiket Lapor Cepat dari perangkat lain.'],
    ['Audit Log', 'Catatan aktivitas penting yang hanya dapat dibaca, tidak dapat diubah atau dihapus.'],
], widths=[4.0, 12.6])
H('1.5 Konvensi Penulisan', 2)
BUL(['Nama menu, tombol, dan kolom ditulis **tebal**, sesuai teks di layar, mis. **Buat Laporan**, **Simpan Status**.',
     'Label **[Produksi]** pada keterangan gambar: diambil dari aplikasi Production http://it.almegajaya.com/ dalam mode baca saja.',
     'Label **[Lingkungan uji]**: diambil dari salinan aplikasi versi 1.1.1 dengan data demo. Dipakai untuk kondisi yang hanya dapat ditampilkan dengan mengubah data, atau ketika halaman Production tidak dapat diakses saat dokumentasi (lihat 2.6).',
     'Semua nama orang, email, nomor telepon, IP, dan token pada gambar telah disamarkan (mis. "Pengguna A", "xxx.xxx.xxx.xxx").',
     'Penanda **Belum Terverifikasi** dipakai untuk informasi yang tidak dapat dipastikan langsung di Production.'])

# =====================================================================
# BAB 2
# =====================================================================
H('BAB 2  Gambaran Umum Sistem', 1)
H('2.1 Deskripsi Sistem', 2)
P('ALMEGA IT Ticketing System adalah pusat layanan IT berbasis web. Staf unit melaporkan kendala (hardware, jaringan, aplikasi, akun, CCTV, dan lainnya). Tim IT menerima laporan dalam satu antrean bersama, menanganinya sampai selesai, lalu meminta konfirmasi pelapor. Setiap perubahan tercatat sehingga kinerja dan pemenuhan SLA dapat diukur.')
P('Fitur utama:')
BUL(['Pelaporan kendala oleh User dengan lampiran foto/dokumen, dan **Lapor Cepat** tanpa akun melalui QR unit.',
     'Antrean tiket bersama dengan filter lengkap, pengambilan tiket (**Ambil**), penugasan PIC, dan perubahan status.',
     'Percakapan dua arah (Balasan Publik) dan Catatan Internal Tim IT, dengan template balasan cepat.',
     'Target SLA otomatis berdasarkan prioritas, penanda **Melewati SLA**, dan tutup otomatis tiket Resolved.',
     'Knowledge Base internal dan publik, Analytics, Laporan PDF/Excel, notifikasi dalam aplikasi, dan Audit Log.',
     'Asisten AI opsional (saran klasifikasi, troubleshooting, ringkasan, draf balasan, dan Tanya Knowledge Base) yang dapat diaktifkan IT Admin.'])
H('2.2 Arsitektur Sistem', 2)
P('Pengguna mengakses aplikasi melalui browser di komputer atau ponsel. Aplikasi berjalan di hosting web, menyimpan data di database MariaDB, dan menyimpan lampiran di penyimpanan file server. Penjadwal (cron) hosting menjalankan antrean dan tutup otomatis tiket.')
FIGURE(AS + 'D01_arsitektur-sistem.png', 'Arsitektur sederhana ALMEGA IT Ticketing System', max_h=10)
H('2.3 Teknologi yang Digunakan', 2)
TABLE(['Komponen', 'Teknologi', 'Keterangan'], [
    ['Aplikasi web', 'Laravel 13, PHP 8.3', 'Diverifikasi pada kode sumber dan lingkungan uji (PHP 8.3.6, Laravel 13.42.0). Versi di Production: Belum Terverifikasi.'],
    ['Antarmuka', 'Blade, Livewire, Tailwind CSS, Alpine.js', 'Tampilan responsif untuk desktop dan ponsel; notifikasi diperbarui tiap 60 detik.'],
    ['Database', 'MariaDB', 'Menyimpan tiket, pengguna, master data, notifikasi, audit log.'],
    ['Dokumen', 'PDF dan Excel (.xlsx)', 'Untuk laporan, ekspor tiket, dan cetak QR.'],
    ['Aplikasi web progresif', 'PWA (manifest)', 'Aplikasi dapat ditambahkan ke layar utama ponsel melalui menu browser.'],
], widths=[3.6, 4.4, 8.6])
H('2.4 Perangkat dan Browser', 2)
TABLE(['Perangkat', 'Rekomendasi'], [
    ['Komputer / laptop', 'Google Chrome, Microsoft Edge, atau Mozilla Firefox versi terbaru. Lebar layar minimal 1280 px untuk tampilan terbaik.'],
    ['Ponsel / tablet', 'Chrome (Android) atau Safari (iOS) versi terbaru. Menu tampil sebagai tombol ☰ dan bilah navigasi bawah (role User).'],
    ['Koneksi', 'Akses internet ke http://it.almegajaya.com/ (dialihkan ke https bila hosting mengaktifkannya).'],
    ['Kamera ponsel', 'Diperlukan untuk memindai QR unit (Lapor Cepat).'],
], widths=[4, 12.6])
H('2.5 Ringkasan Hak Akses', 2)
TABLE(['Role', 'Nama di aplikasi', 'Ringkasan'], [
    ['USER', 'User', 'Membuat laporan untuk unitnya, melihat tiket miliknya, membalas, mengonfirmasi penyelesaian, membaca Pusat Bantuan.'],
    ['IT', 'IT', 'Melihat semua tiket semua unit, menangani tiket, menulis Knowledge Base, membuka Analytics dan Reports.'],
    ['IT_ADMIN', 'IT Admin', 'Semua hak IT ditambah menu Administrasi: User, Unit, Kategori, SLA, QR, System Settings, Audit Log.'],
    ['—', 'Pelapor tanpa akun', 'Lapor Cepat melalui QR unit dan Cek Status memakai nomor tiket + kode pelacakan.'],
], widths=[2.6, 3.4, 10.6])
P('Rincian lengkap ada di BAB 5 dan Lampiran A.')
H('2.6 Kondisi Production saat Dokumentasi', 2)
P('Pemeriksaan Production dilakukan pada %s dalam mode **baca saja**: tidak ada formulir yang disimpan, tidak ada data yang diubah, dan unduhan/ekspor diblokir. Hasilnya:' % DATE)
TABLE(['Aspek', 'Temuan di Production', 'Status'], [
    ['Halaman login', 'Tampil normal dengan branding ALMEGA IT, warna hijau #1b5434', 'Terverifikasi'],
    ['Login IT Admin', 'Berhasil, diarahkan ke Dashboard IT', 'Terverifikasi'],
    ['Menu IT Admin', '10 menu IT + 7 menu Administrasi, sama dengan kode versi 1.1.1', 'Terverifikasi'],
    ['Data tiket', '3 tiket, seluruhnya berstatus Closed; 0 tiket Melewati SLA', 'Terverifikasi'],
    ['Master data', '16 unit aktif dan 3 user aktif (data awal bawaan kode: 15 unit)', 'Terverifikasi'],
    ['Halaman lain (Semua Tiket berfilter, KB, Analytics, Administrasi, role IT dan User, Lapor Cepat)', 'Hosting menampilkan halaman verifikasi bot "One moment, please…" sehingga pemeriksaan dihentikan sesuai aturan keamanan dokumentasi', 'Belum Terverifikasi — didokumentasikan dari lingkungan uji'],
    ['Versi aplikasi, pengaturan sistem, kontak IT, status AI', 'Halaman System Settings tidak sempat diperiksa', 'Belum Terverifikasi'],
], widths=[4.6, 8.0, 4.0])
NOTE('Lingkungan uji memakai kode versi 1.1.1 yang sama dengan paket terakhir yang dikirim ke Divisi IT. Bila versi di Production berbeda, beberapa tampilan dapat sedikit berbeda.', 'Catatan')
H('2.7 Alur Kerja Tiket', 2)
P('Setiap laporan menjadi tiket berstatus **Baru**. Tim IT mengambil atau menugaskan PIC, menangani tiket, lalu menandainya **Resolved**. Pelapor mengonfirmasi penyelesaian (tiket menjadi **Closed**) atau membuka kembali dengan alasan. Tiket Resolved yang tidak dikonfirmasi ditutup otomatis setelah jumlah hari tertentu (nilai bawaan 3 hari, diatur di System Settings).')
FIGURE(AS + 'D02_alur-kerja-tiket.png', 'Alur kerja tiket dari laporan sampai Closed', max_h=10.5)
P('Status tiket dan perpindahan yang diizinkan untuk Tim IT:')
TABLE(['Status', 'Arti', 'Dapat diubah IT menjadi'], [
    ['Baru', 'Laporan masuk, belum ditangani', 'Dalam Proses, Pending, Resolved, Closed'],
    ['Dalam Proses', 'Sedang ditangani Tim IT', 'Pending, Resolved, Closed'],
    ['Pending', 'Menunggu pihak lain, suku cadang, atau jadwal', 'Dalam Proses, Resolved, Closed'],
    ['Resolved', 'IT menyatakan selesai; menunggu konfirmasi pelapor', 'Dalam Proses, Closed'],
    ['Closed', 'Tiket ditutup; tidak dapat dibalas lagi', '— (status akhir)'],
], widths=[3.0, 7.4, 6.2])
P('Prioritas dan target SLA bawaan (dapat diubah IT Admin di SLA Settings):')
TABLE(['Prioritas', 'Makna', 'Target respons', 'Target penyelesaian'], [
    ['Mendesak', 'Operasional berhenti', '30 menit', '4 jam'],
    ['Tinggi', 'Pekerjaan terhambat', '1 jam', '8 jam'],
    ['Sedang', 'Mengganggu sebagian pekerjaan', '4 jam', '1 hari (24 jam)'],
    ['Rendah', 'Tidak mengganggu pekerjaan', '8 jam', '3 hari (72 jam)'],
], widths=[3.0, 6.0, 3.6, 4.0])
NOTE('Nilai SLA di atas adalah nilai bawaan pada lingkungan uji. Nilai yang berlaku di Production: Belum Terverifikasi.', 'Belum Terverifikasi')

# =====================================================================
# BAB 3
# =====================================================================
H('BAB 3  Pengenalan Antarmuka', 1)
H('3.1 Halaman Login', 2)
P('Buka http://it.almegajaya.com/ di browser. Halaman login meminta **Username / Email** dan **Password** yang diberikan Divisi IT. Tidak ada pendaftaran mandiri: akun dibuat oleh IT Admin.')
FIGURE(SP + 'P01_login_desktop.png', 'Halaman login', max_h=11)
TABLE(['Komponen', 'Fungsi'], [
    ['Username / Email', 'Isi username atau email akun Anda.'],
    ['Password', 'Isi password. Karakter disembunyikan.'],
    ['Ingat saya di perangkat ini', 'Sesi tetap aktif di perangkat pribadi. Jangan dicentang di komputer bersama.'],
    ['Masuk', 'Memproses login dan membuka Dashboard sesuai role.'],
    ['Lupa password?', 'Tidak ada reset mandiri. Hubungi IT Admin untuk reset password.'],
], widths=[5, 11.6])
P('Bila username atau password salah, muncul pesan merah di bawah kolom username.')
FIGURE(SL + 'L01_login-gagal.png', 'Pesan galat saat login gagal', max_h=11)
H('3.2 Wajib Ganti Password', 2)
P('Akun baru dan akun yang password-nya direset IT Admin memakai **password sementara**. Pada login pertama, sistem langsung membuka halaman **Ganti Password** dan menu lain belum dapat dipakai sampai password diganti.')
FIGURE(SL + 'L02_wajib-ganti-password.png', 'Halaman wajib ganti password setelah login pertama', max_h=11)
NUM(['Isi **Password Saat Ini** dengan password sementara dari IT Admin.',
     'Isi **Password Baru**: minimal 8 karakter, mengandung huruf dan angka, berbeda dari password lama.',
     'Ulangi pada **Konfirmasi Password Baru**, lalu klik **Simpan Password**.'])
H('3.3 Tata Letak Halaman', 2)
P('Setelah login, setiap halaman memiliki tata letak yang sama:')
FIGURE(SP + 'P02_dashboard_it-admin.png', 'Tata letak halaman (contoh: Dashboard IT Admin)', max_h=11)
TABLE(['Area', 'Fungsi'], [
    ['Sidebar kiri', 'Logo dan nama aplikasi, daftar menu sesuai role. Menu aktif diberi latar hijau muda. IT Admin memiliki bagian ADMINISTRASI.'],
    ['Judul halaman (atas)', 'Nama halaman yang sedang dibuka.'],
    ['Ikon lonceng', 'Notifikasi. Angka merah menunjukkan notifikasi belum dibaca (99+ bila lebih dari 99).'],
    ['Kartu profil (kiri bawah)', 'Nama dan role pengguna yang sedang login; klik untuk membuka Profil.'],
    ['Keluar', 'Mengakhiri sesi (logout). Selalu gunakan setelah memakai komputer bersama.'],
    ['Area konten', 'Isi halaman: kartu ringkasan, tabel, formulir, atau detail tiket.'],
], widths=[4.4, 12.2])
H('3.4 Tampilan Ponsel', 2)
P('Di ponsel, sidebar disembunyikan dan dibuka dengan tombol **☰**. Untuk role User tersedia bilah navigasi bawah: Dashboard, Buat Laporan, Tiket Saya, Profil. Tabel antrean IT berubah menjadi kartu agar mudah dibaca.')
FIGURE_PAIR(SL + 'L44_ponsel_dashboard-user.png', 'Dashboard User di ponsel', SL + 'L33_ponsel_antrean-it.png', 'Antrean tiket IT di ponsel')
H('3.5 Elemen Umum', 2)
TABLE(['Elemen', 'Arti'], [
    ['Badge status', 'Baru (biru), Dalam Proses (oranye), Pending (ungu), Resolved (hijau), Closed (abu-abu).'],
    ['Badge prioritas', 'Rendah (abu-abu), Sedang (biru muda), Tinggi (oranye), Mendesak (merah).'],
    ['Melewati SLA', 'Teks/badge merah: target waktu sudah terlewati.'],
    ['Kotak pesan hijau', 'Aksi berhasil, mis. "Laporan berhasil dikirim". Klik × untuk menutup.'],
    ['Teks merah di bawah kolom', 'Isian belum valid; perbaiki sesuai pesan lalu kirim ulang.'],
    ['Kolom bertanda *', 'Wajib diisi.'],
    ['Tombol hijau tua', 'Aksi utama (Simpan, Kirim, Terapkan). Tombol putih: aksi sekunder (Batal, Filter).'],
], widths=[4.4, 12.2])

# =====================================================================
# BAB 4
# =====================================================================
H('BAB 4  Panduan Penggunaan per Modul', 1)
P('Setiap modul dijelaskan dengan struktur: A. Deskripsi, B. Tampilan, C. Fungsi Komponen, D. Langkah Penggunaan, E. Output, F. Catatan. Modul 4.1–4.7 untuk pelapor, 4.8–4.16 untuk Tim IT, 4.17–4.23 khusus IT Admin.')

MODULE('4.1', 'Dashboard Pengguna', 'User',
       'Halaman pertama setelah User login. Menampilkan ringkasan tiket milik Anda dan pintasan untuk membuat laporan.',
       [(SL + 'L36_dashboard_user.png', 'Dashboard User', 11)],
       [['Kartu Selamat datang', 'Nama Anda dan unit tempat Anda terdaftar.'],
        ['Tombol Buat Laporan', 'Membuka formulir laporan baru.'],
        ['Total Tiket', 'Jumlah seluruh tiket yang pernah Anda buat.'],
        ['Tiket Baru', 'Tiket yang belum ditangani.'],
        ['Dalam Proses', 'Tiket yang sedang ditangani, termasuk Pending.'],
        ['Selesai', 'Tiket Resolved dan Closed.'],
        ['Tiket Terbaru', 'Lima tiket terakhir beserta status; klik judul untuk membuka detail. Lihat semua → Tiket Saya.']],
       ['Login dengan akun User.', 'Perhatikan kartu ringkasan untuk mengetahui tiket yang masih berjalan.',
        'Klik judul tiket di **Tiket Terbaru** untuk melihat perkembangan, atau **Buat Laporan** untuk melapor.'],
       'Informasi ringkas status tiket Anda. Halaman ini hanya menampilkan data; tidak ada data yang berubah.',
       ['Angka hanya menghitung tiket milik Anda sendiri.',
        'Bila akun Anda belum terhubung ke unit mana pun, tombol Buat Laporan tidak dapat dipakai; hubungi IT Admin.'])

MODULE('4.2', 'Buat Laporan', 'User',
       'Formulir untuk melaporkan kendala IT. Nomor tiket dibuat otomatis setelah laporan dikirim, dan Tim IT langsung menerima notifikasi.',
       [(SL + 'L37_user_buat-laporan.png', 'Formulir Buat Laporan', 13),
        (SL + 'L03_user_laporan-terkirim.png', 'Halaman detail tiket setelah laporan berhasil dikirim', 11)],
       [['Unit', 'Unit pelapor. Terisi otomatis; bila Anda terdaftar di beberapa unit, pilih unit yang sesuai.'],
        ['Judul Laporan *', 'Ringkasan singkat kendala, mis. "Printer kasir tidak bisa mencetak".'],
        ['Kategori *', 'Jenis kendala (Hardware, Software & Application, Network & Internet, dll.).'],
        ['Subkategori (opsional)', 'Rincian jenis kendala sesuai kategori yang dipilih.'],
        ['Deskripsi Kendala *', 'Penjelasan: apa yang terjadi, sejak kapan, perangkat/lokasi, pesan error.'],
        ['Prioritas (opsional)', 'Rendah, Sedang (bawaan), Tinggi, Mendesak. Menentukan target SLA.'],
        ['Foto / Dokumen (opsional)', 'Maks. 5 file, masing-masing 5 MB. Format JPG, PNG, WEBP, PDF, Word, Excel, TXT.'],
        ['Batal / Kirim Laporan', 'Membatalkan atau mengirim laporan.']],
       ['Klik **Buat Laporan** di sidebar atau di Dashboard.',
        'Isi **Judul Laporan** dengan ringkas dan jelas.',
        'Pilih **Kategori**, lalu **Subkategori** bila sesuai.',
        'Tulis **Deskripsi Kendala** selengkap mungkin.',
        'Pilih **Prioritas** sesuai dampak terhadap pekerjaan (lihat keterangan di bawah setiap pilihan).',
        'Lampirkan foto layar/kondisi perangkat bila ada, lalu klik **Kirim Laporan**.'],
       ['Muncul pesan hijau "Laporan berhasil dikirim. Nomor tiket Anda: IT-…". Halaman detail tiket terbuka dengan status **Baru**.',
        'Tiket tercatat di Tiket Saya dan muncul di antrean Tim IT.'],
       ['Pilih prioritas secara jujur; prioritas tinggi tanpa dasar akan diklasifikasi ulang oleh Tim IT.',
        'Jangan menulis password atau data rahasia di deskripsi maupun lampiran.',
        'Pengiriman dibatasi 10 laporan per menit per akun untuk mencegah spam.'])

MODULE('4.3', 'Tiket Saya dan Detail Tiket', 'User',
       ['**Tiket Saya** menampilkan tiket yang masih berjalan atau menunggu konfirmasi Anda. Halaman detail memperlihatkan percakapan dengan Tim IT, informasi tiket, dan riwayat aktivitas.',
        'Saat Tim IT menandai tiket **Resolved**, muncul kotak konfirmasi untuk menyatakan kendala sudah selesai atau membuka kembali tiket.'],
       [(SL + 'L38_user_tiket-saya.png', 'Daftar Tiket Saya', 15),
        (SL + 'L40_user_detail-tiket.png', 'Detail tiket milik User', 11),
        (SL + 'L04_user_konfirmasi-penyelesaian.png', 'Konfirmasi penyelesaian pada tiket Resolved', 11)],
       [['Kolom cari', 'Mencari berdasarkan nomor tiket atau judul.'],
        ['Filter Semua status', 'Menyaring berdasarkan status tiket.'],
        ['Kartu tiket', 'Nomor, status, prioritas, judul, unit, kategori, tanggal. Klik untuk membuka detail.'],
        ['Navigasi halaman', '15 tiket per halaman; gunakan tombol nomor halaman di bawah.'],
        ['Percakapan', 'Balasan publik dari Tim IT dan pesan Anda.'],
        ['Tulis pesan + lampiran', 'Menambah informasi atau foto (maks. 5 file × 5 MB) lalu klik Kirim Balasan.'],
        ['Panel informasi', 'Unit, kategori, tanggal lapor, PIC IT.'],
        ['Riwayat Aktivitas', 'Urutan kejadian: dibuat, balasan, perubahan status, dsb.'],
        ['Ya, sudah selesai', 'Mengonfirmasi penyelesaian; tiket menjadi Closed.'],
        ['Belum, buka kembali', 'Membuka kembali tiket dengan menuliskan alasan; status kembali Dalam Proses.']],
       [('Melihat dan membalas tiket', ['Klik **Tiket Saya**.', 'Cari atau saring tiket, lalu klik kartu tiket.',
                                        'Baca percakapan. Untuk menambah informasi, tulis pesan, lampirkan file bila perlu, klik **Kirim Balasan**.']),
        ('Mengonfirmasi penyelesaian', ['Buka tiket berstatus **Resolved** (Anda juga menerima notifikasi).',
                                        'Periksa apakah kendala benar-benar sudah teratasi.',
                                        'Klik **Ya, sudah selesai**, atau klik **Belum, buka kembali** lalu tulis alasannya.'])],
       ['Balasan tampil di percakapan dan Tim IT menerima notifikasi.',
        'Konfirmasi mengubah status menjadi Closed; pembukaan kembali mengubah status menjadi Dalam Proses dan tercatat sebagai tiket dibuka kembali.'],
       ['Tiket Resolved yang tidak dikonfirmasi ditutup otomatis setelah beberapa hari (bawaan 3 hari).',
        'Tiket Closed tidak dapat dibalas. Bila kendala muncul lagi, buat laporan baru.',
        'User hanya dapat melihat tiket miliknya sendiri.'])

MODULE('4.4', 'Riwayat Tiket', 'User',
       'Menampilkan tiket Anda yang sudah ditutup (Closed) sebagai arsip.',
       [(SL + 'L39_user_riwayat.png', 'Riwayat Tiket', 13)],
       [['Kolom cari + Cari', 'Mencari tiket lama berdasarkan nomor atau judul.'],
        ['Kartu tiket', 'Informasi tiket yang sudah ditutup; klik untuk melihat detail dan percakapan.'],
        ['Buat Laporan', 'Pintasan membuat laporan baru.']],
       ['Klik **Riwayat** di sidebar.', 'Gunakan kolom cari bila perlu.', 'Klik kartu tiket untuk melihat detail.'],
       'Daftar tiket Closed milik Anda (hanya baca).',
       ['Riwayat tidak dapat dihapus. Data disimpan untuk keperluan audit dan laporan.'])

MODULE('4.5', 'Pusat Bantuan', 'User',
       'Kumpulan artikel solusi (Knowledge Base berstatus Published dengan visibilitas Publik) untuk mengatasi kendala ringan secara mandiri sebelum melapor.',
       [(SL + 'L41_user_bantuan.png', 'Pusat Bantuan', 11),
        (SL + 'L06_bantuan_detail-artikel.png', 'Detail artikel bantuan', 11)],
       [['Kolom cari', 'Mencari artikel berdasarkan masalah, gejala, atau solusi.'],
        ['Filter kategori', 'Menyaring artikel per kategori.'],
        ['Daftar artikel', 'Judul dan ringkasan masalah; klik untuk membaca.'],
        ['Isi artikel', 'Masalah, langkah troubleshooting, dan resolusi.'],
        ['Buat laporan', 'Tautan ke formulir laporan bila masalah belum teratasi.']],
       ['Klik **Bantuan** di sidebar.', 'Ketik kata kunci, mis. "printer", lalu klik **Cari**.',
        'Buka artikel dan ikuti langkahnya.', 'Bila masih bermasalah, klik **Buat laporan**.'],
       'Petunjuk penyelesaian mandiri. Membuka artikel menambah hitungan "Dilihat" pada artikel.',
       ['Menu Bantuan hanya muncul bila IT Admin mengaktifkan "Pusat Bantuan untuk User" di System Settings.',
        'Status fitur ini di Production: Belum Terverifikasi.'])

MODULE('4.6', 'Lapor Cepat (tanpa akun) melalui QR Unit', 'Siapa saja yang memindai QR unit (tanpa login)',
       ['Setiap unit memiliki QR yang ditempel di lokasi. Memindai QR membuka halaman unit dengan dua pilihan: **Lapor Cepat** (tanpa login) dan **Cek Status Tiket**. Pengguna yang punya akun juga dapat memilih **Masuk** agar laporan tercatat di akunnya.',
        'Lapor Cepat cukup mengisi nama, divisi, jenis kendala, dan penjelasan. Setelah terkirim, pelapor mendapat **nomor tiket** dan **kode pelacakan**.'],
       [('pair', SL + 'L49_ponsel_qr-landing.png', 'Halaman setelah memindai QR unit', SL + 'L50_ponsel_lapor-cepat-form.png', 'Formulir Lapor Cepat'),
        (SL + 'L11_ponsel_lapor-cepat-terkirim.png', 'Lapor Cepat berhasil: nomor tiket dan kode pelacakan', 12)],
       [['Unit', 'Terisi otomatis sesuai QR yang dipindai.'],
        ['Nama Pelapor *', 'Nama lengkap pelapor.'],
        ['Divisi *', 'Pilih divisi (daftar dikelola IT Admin).'],
        ['No. HP / WhatsApp', 'Opsional secara bawaan; dapat dijadikan wajib oleh IT Admin.'],
        ['Jenis Kendala *', 'Pilih kategori; setiap pilihan disertai contoh kendala sehari-hari.'],
        ['Judul Singkat (opsional)', 'Bila dikosongkan, judul diambil dari penjelasan.'],
        ['Jelaskan Kendala *', 'Uraian kendala.'],
        ['Foto (opsional)', 'Maks. 2 foto JPG/PNG/WEBP, 5 MB per foto.'],
        ['Ingat nama & divisi', 'Menyimpan nama dan divisi di perangkat ini (jangan dicentang di perangkat bersama).'],
        ['Salin Nomor & Kode', 'Menyalin nomor tiket dan kode pelacakan.'],
        ['Lihat Status Tiket', 'Membuka halaman status tiket.']],
       ['Pindai QR unit dengan kamera ponsel dan buka tautannya.',
        'Ketuk **Lapor Cepat**.',
        'Isi **Nama Pelapor**, pilih **Divisi**, isi No. HP bila diminta.',
        'Pilih **Jenis Kendala**, isi **Jelaskan Kendala**, lampirkan maks. 2 foto bila perlu.',
        'Ketuk **Kirim Laporan**.',
        'Simpan **nomor tiket** dan **kode pelacakan** (foto layar atau **Salin Nomor & Kode**).'],
       ['Tiket baru berstatus Baru dengan sumber "Lapor Cepat (tanpa akun)" muncul di antrean Tim IT.',
        'Kode pelacakan hanya ditampilkan sekali dan diperlukan untuk Cek Status dari perangkat lain.'],
       ['Lapor Cepat dapat dimatikan IT Admin; bila mati, pemindaian QR mengarah ke login.',
        'Untuk mencegah spam, jumlah laporan dibatasi (3 per menit dan 20 per jam per jaringan, 40 per jam per unit).',
        'Halaman Lapor Cepat di Production tidak sempat diperiksa (Belum Terverifikasi); tampilan diambil dari lingkungan uji.'])

MODULE('4.7', 'Cek Status Tiket (Lapor Cepat)', 'Pelapor tanpa akun',
       'Halaman publik untuk memantau tiket Lapor Cepat memakai nomor tiket dan kode pelacakan. Pelapor dapat membaca balasan Tim IT dan menambah informasi atau foto.',
       [('pair', SL + 'L48_publik_cek-status.png', 'Formulir Cek Status Tiket', SL + 'L12_ponsel_cek-status-baru.png', 'Halaman status tiket')],
       [['Nomor Tiket *', 'Format IT-XXX-YYYYMMDD-NNN.'],
        ['Kode Pelacakan *', '8 karakter dari halaman Lapor Cepat berhasil.'],
        ['Cek Status', 'Menampilkan status tiket.'],
        ['Percakapan', 'Balasan publik dari Tim IT.'],
        ['Tambah Informasi + foto', 'Mengirim informasi tambahan (foto opsional, maks. 2).'],
        ['Riwayat', 'Urutan aktivitas tiket.'],
        ['Hapus dari perangkat ini', 'Menghapus akses tersimpan di perangkat ini.']],
       ['Buka halaman QR unit lalu ketuk **Cek Status Tiket**, atau buka langsung http://it.almegajaya.com/cek-tiket.',
        'Isi **Nomor Tiket** dan **Kode Pelacakan**, lalu ketuk **Cek Status**.',
        'Baca status dan balasan. Untuk menambah informasi, isi **Tambah Informasi** lalu ketuk **Kirim Informasi**.'],
       'Status terkini tiket dan percakapan. Informasi tambahan tercatat di tiket dan diberitahukan ke Tim IT.',
       ['Perangkat yang dipakai saat melapor dapat membuka status tanpa mengetik ulang kode.',
        'Pencarian dibatasi (10 per menit per jaringan) untuk mencegah tebak-tebakan kode.',
        'Tiket Closed tidak dapat ditambah informasi.'])

MODULE('4.8', 'Dashboard IT', 'IT, IT Admin',
       'Ringkasan kondisi seluruh tiket dari semua unit (shared queue) dan daftar tiket baru yang belum memiliki PIC.',
       [(SP + 'P02_dashboard_it-admin.png', 'Dashboard IT (kondisi data Production saat dokumentasi)', 11),
        (SL + 'L34_dashboard_it.png', 'Dashboard IT dengan data demo', 12)],
       [['Kartu status', 'Total Tiket, Baru, Dalam Proses, Pending, Resolved, Closed.'],
        ['Tiket saya (terbuka)', 'Jumlah tiket terbuka yang PIC-nya Anda.'],
        ['Melewati SLA', 'Jumlah tiket terbuka yang melewati target SLA.'],
        ['Unit aktif · user aktif', 'Jumlah master data aktif.'],
        ['Tiket Baru Tanpa PIC', 'Daftar tiket Baru yang belum diambil; Lihat semua → antrean Tiket Baru.'],
        ['Ambil', 'Menjadikan Anda PIC tiket tersebut.']],
       ['Login sebagai IT atau IT Admin; Dashboard IT terbuka otomatis.',
        'Perhatikan **Melewati SLA** dan **Tiket Baru Tanpa PIC**.',
        'Klik **Ambil** pada tiket yang akan Anda tangani, atau klik judul untuk membuka detail.'],
       'Gambaran beban kerja. Tombol Ambil mencatat Anda sebagai PIC dan tercatat di riwayat tiket.',
       ['Di Production saat dokumentasi terdapat 3 tiket (semua Closed), 16 unit aktif, dan 3 user aktif.'])

MODULE('4.9', 'Antrean Tiket', 'IT, IT Admin',
       ['Menu **Semua Tiket**, **Tiket Baru**, **Dalam Proses**, **Pending**, **Resolved**, dan **Closed** membuka antrean yang sama dengan filter status berbeda.',
        'Antrean menyediakan pencarian, pengurutan, filter lengkap, dan **Export Excel**.'],
       [(SP + 'P03_tiket_antrean-semua.png', 'Antrean Semua Tiket', 11),
        (SL + 'L13_tiket_antrean-baru.png', 'Antrean Tiket Baru dengan panel filter terbuka', 12)],
       [['Kolom cari', 'Mencari nomor tiket atau judul.'],
        ['Urutan', 'Terbaru, Terlama, Prioritas tertinggi, Aktivitas terakhir, Batas SLA terdekat.'],
        ['Filter', 'Membuka panel filter: status, prioritas, unit, PIC, kategori, subkategori, nama pelapor, sumber, Melewati SLA, rentang tanggal.'],
        ['Terapkan / Reset filter', 'Menerapkan atau mengosongkan filter.'],
        ['Tabel tiket', 'No. tiket, tanggal, unit, pelapor, judul, kategori, prioritas, status, PIC.'],
        ['Ambil', 'Menjadikan Anda PIC (untuk tiket tanpa PIC).'],
        ['Buka', 'Membuka detail tiket.'],
        ['Export Excel', 'Mengunduh daftar tiket sesuai filter aktif dalam format .xlsx (maks. 10.000 baris).']],
       ['Pilih menu antrean di sidebar, mis. **Tiket Baru**.',
        'Ketik kata kunci atau klik **Filter** untuk menyaring, lalu **Terapkan**.',
        'Klik **Ambil** untuk mengambil tiket, atau **Buka** untuk melihat detail.',
        'Untuk rekap, klik **Export Excel**; file terunduh sesuai filter.'],
       ['Daftar tiket tersaring (20 per halaman).', 'File Excel tiket-it-YYYYMMDD-HHMMSS.xlsx; aktivitas ekspor tercatat di Audit Log.'],
       ['Ekspor tidak diuji di Production karena membuat catatan audit; fungsinya diverifikasi pada kode dan lingkungan uji.',
        'Catatan internal tidak ikut diekspor.'])

MODULE('4.10', 'Detail dan Penanganan Tiket', 'IT, IT Admin',
       'Halaman kerja utama Tim IT: membaca laporan, berkomunikasi dengan pelapor, mencatat catatan internal, mengubah status, menetapkan PIC, dan mengklasifikasi ulang tiket.',
       [(SL + 'L14_tiket_detail-it.png', 'Detail tiket untuk Tim IT', 14),
        (SL + 'L07_it_detail-dengan-catatan-internal.png', 'Percakapan dengan Catatan Internal (latar kuning)', 19)],
       [['Kepala tiket', 'Nomor, status, prioritas, penanda Melewati SLA, judul, unit, pelapor, waktu, sumber.'],
        ['Percakapan & Catatan', 'Balasan publik dan catatan internal (berlabel "tidak terlihat pelapor").'],
        ['Balasan Publik / Catatan Internal', 'Memilih jenis pesan yang akan dikirim.'],
        ['Template balasan cepat', 'Menyisipkan teks balasan standar (dikelola IT Admin).'],
        ['Tulis pesan + lampiran', 'Isi pesan, lampiran maks. 5 file × 5 MB, lalu Kirim Balasan / Simpan Catatan Internal.'],
        ['Asisten AI', 'Bila diaktifkan IT Admin: saran klasifikasi, langkah troubleshooting, ringkasan tiket, dan draf balasan.'],
        ['Ubah Status', 'Memilih status baru + pesan opsional untuk pelapor, lalu Simpan Status.'],
        ['PIC', 'Memilih staf IT penanggung jawab, lalu Simpan PIC.'],
        ['Klasifikasi', 'Mengubah prioritas, kategori, subkategori; Simpan Klasifikasi (target SLA dihitung ulang).'],
        ['Artikel KB Terkait / Jadikan artikel', 'Artikel KB relevan; membuat artikel baru dari tiket ini.'],
        ['Informasi', 'Pelapor, unit, kategori, target respons/selesai, respons pertama, waktu Resolved/Closed.'],
        ['Riwayat Aktivitas', 'Jejak semua perubahan tiket.']],
       [('Menangani tiket', ['Buka tiket dari antrean.', 'Bila belum ada PIC, klik **Ambil** di antrean atau pilih diri Anda di **PIC** lalu **Simpan PIC**.',
                            'Ubah status menjadi **Dalam Proses** dan kirim pesan ke pelapor bila perlu.',
                            'Sesuaikan **Klasifikasi** bila prioritas/kategori kurang tepat.',
                            'Setelah selesai, ubah status menjadi **Resolved** beserta penjelasan solusi.']),
        ('Menulis catatan internal', ['Pilih tab **Catatan Internal**.', 'Tulis catatan teknis, lalu klik **Simpan Catatan Internal**.'])],
       ['Pelapor menerima notifikasi untuk balasan publik, perubahan status, dan penugasan PIC.',
        'Catatan internal hanya terlihat Tim IT. Semua perubahan masuk Riwayat Aktivitas dan Audit Log.'],
       ['Tiket Closed tidak dapat diubah lagi.',
        'Jangan menulis password pengguna di percakapan; gunakan kanal aman.',
        'Status Asisten AI di Production: Belum Terverifikasi (pada lingkungan uji: dinonaktifkan).'])

MODULE('4.11', 'Knowledge Base', 'IT, IT Admin (User membaca melalui Pusat Bantuan)',
       'Dokumentasi solusi kendala IT. Artikel berstatus Draft, Published, atau Archived, dengan visibilitas **Internal IT** atau **Publik (User)**.',
       [(SL + 'L15_kb_daftar.png', 'Daftar Knowledge Base', 11),
        (SL + 'L16_kb_form-artikel.png', 'Formulir Artikel Knowledge Base Baru', 15),
        (SL + 'L08_kb_detail-artikel-it.png', 'Detail artikel dengan tombol aksi', 11)],
       [['Cari + filter', 'Mencari masalah/gejala/solusi; filter kategori, status, visibilitas.'],
        ['Tanya AI', 'Membuka halaman Tanya Knowledge Base (AI).'],
        ['Artikel Baru', 'Membuka formulir artikel.'],
        ['Judul *, Kategori, Subkategori, Visibilitas *', 'Identitas artikel.'],
        ['Deskripsi Masalah *, Gejala, Akar Masalah, Langkah Troubleshooting *, Resolusi, Tag', 'Isi artikel.'],
        ['Langsung publikasikan', 'Menyimpan artikel langsung sebagai Published.'],
        ['Ubah Artikel', 'Mengedit artikel.'],
        ['Publikasikan / Kembalikan ke Draft / Arsipkan', 'Mengubah status artikel.']],
       ['Klik **Knowledge Base** lalu **Artikel Baru** (atau **Jadikan artikel** dari detail tiket).',
        'Isi judul, kategori, visibilitas, deskripsi masalah, dan langkah troubleshooting.',
        'Centang **Langsung publikasikan** bila sudah siap, lalu klik **Simpan**.',
        'Kelola status melalui tombol di halaman detail artikel.'],
       'Artikel tersimpan. Artikel Published + Publik tampil di Pusat Bantuan User (bila fitur diaktifkan).',
       ['Jangan menulis password atau data rahasia di artikel; gunakan catatan internal tiket.',
        'Jumlah artikel di Production: Belum Terverifikasi.'])

MODULE('4.12', 'Tanya Knowledge Base (AI)', 'IT, IT Admin',
       'Menjawab pertanyaan berdasarkan artikel Knowledge Base yang Published memakai Asisten AI. Jawaban bersifat saran dan harus diverifikasi.',
       [(SL + 'L17_kb_tanya-ai.png', 'Tanya Knowledge Base saat AI dinonaktifkan', 11)],
       [['Kolom pertanyaan', 'Menulis pertanyaan (tersedia bila AI aktif).'],
        ['Pesan status AI', 'Memberi tahu bila AI dinonaktifkan.'],
        ['Cari manual di Knowledge Base', 'Kembali ke pencarian artikel biasa.']],
       ['Klik **Tanya AI** di halaman Knowledge Base.', 'Bila AI aktif, tulis pertanyaan dan kirim.', 'Periksa sumber artikel yang dirujuk sebelum menerapkan saran.'],
       'Jawaban AI beserta rujukan artikel (bila AI aktif).',
       ['AI dinonaktifkan secara bawaan dan memerlukan API key di server. Dibatasi 20 pertanyaan per menit.',
        'Status AI di Production: Belum Terverifikasi.'])

MODULE('4.13', 'Analytics', 'IT, IT Admin',
       'Dasbor analisis tiket per periode dan unit: volume, waktu respons dan penyelesaian, kepatuhan SLA, sebaran per unit/kategori/prioritas, sumber laporan, aktivitas Tim IT, isu berulang, dan rekomendasi tindak lanjut.',
       [(SL + 'L09_analytics-berisi-data.png', 'Analytics dengan data demo', 19)],
       [['Periode / Unit / Terapkan', 'Hari Ini, Minggu Ini, Bulan Ini, Bulan Lalu, Tahun Ini, Bulan Tertentu, Rentang Kustom; semua unit atau satu unit.'],
        ['Kartu ringkasan', 'Total tiket per status dalam periode.'],
        ['Rata-rata respons / penyelesaian', 'Waktu rata-rata dan persentase SLA terpenuhi.'],
        ['Terbuka / Lewat SLA', 'Kondisi saat ini.'],
        ['Grafik', 'Tren harian, status, per unit, per kategori, per prioritas.'],
        ['Sumber Laporan / Lapor Cepat per Divisi', 'Web, QR Code, Lapor Cepat; divisi pelapor Lapor Cepat.'],
        ['Top 5 Unit / Aktivitas Tim IT', 'Unit terbanyak; balasan, catatan internal, penyelesaian, PIC terbuka per staf.'],
        ['Isu Berulang / Rekomendasi', 'Kendala sama ≥ 3 kali; saran berbasis aturan (bukan AI).']],
       ['Klik **Analytics**.', 'Pilih **Periode** dan **Unit**, klik **Terapkan**.', 'Baca grafik dan rekomendasi untuk tindak lanjut.'],
       'Tampilan analitik di layar (tidak mengubah data). Untuk dokumen resmi gunakan Reports (4.14).',
       ['Analytics di Production tidak sempat diperiksa; data Production saat itu hanya 3 tiket.'])

MODULE('4.14', 'Reports (Laporan)', 'IT, IT Admin',
       'Mengunduh laporan resmi dalam format PDF atau Excel: **Operasional** (daftar tiket, status, durasi) atau **Manajemen** (ringkasan, statistik, tren, isu berulang, rekomendasi).',
       [(SL + 'L19_laporan.png', 'Halaman Reports', 11)],
       [['Jenis Laporan', 'Operasional atau Manajemen.'],
        ['Periode / Bulan / Unit', 'Pilihan periode sama dengan Analytics; bawaan: bulan lalu.'],
        ['Unduh PDF', 'Mengunduh laporan .pdf.'],
        ['Unduh Excel', 'Mengunduh laporan .xlsx.']],
       ['Klik **Reports**.', 'Pilih **Jenis Laporan**.', 'Atur **Periode** dan **Unit**.', 'Klik **Unduh PDF** atau **Unduh Excel**.'],
       'File laporan-operasional-/laporan-manajemen-YYYYMMDD-YYYYMMDD.pdf/.xlsx. Pembuatan laporan tercatat di Audit Log.',
       ['PDF operasional dibatasi 500 tiket; gunakan Excel untuk data lengkap.',
        'Catatan internal tidak pernah dimasukkan ke laporan.',
        'Unduhan dibatasi 10 kali per menit. Tidak diuji di Production (membuat catatan audit).'])

MODULE('4.15', 'Notifikasi', 'Semua role yang login',
       'Pemberitahuan dalam aplikasi untuk tiket baru, balasan, perubahan status, penugasan PIC, konfirmasi, dan pembukaan kembali tiket.',
       [(SL + 'L05_notifikasi-dropdown.png', 'Daftar notifikasi dari ikon lonceng', 11),
        (SL + 'L20_notifikasi.png', 'Halaman Notifikasi', 11)],
       [['Ikon lonceng + angka', 'Jumlah notifikasi belum dibaca; diperbarui otomatis tiap 60 detik.'],
        ['Daftar notifikasi', 'Klik untuk membuka tiket terkait dan menandainya sudah dibaca.'],
        ['Lihat semua', 'Membuka halaman Notifikasi.'],
        ['Tandai semua dibaca', 'Menandai seluruh notifikasi sebagai sudah dibaca.']],
       ['Klik ikon **lonceng** di kanan atas.', 'Klik notifikasi untuk membuka tiket.', 'Klik **Lihat semua** untuk daftar lengkap; klik **Tandai semua dibaca** bila perlu.'],
       'Notifikasi berubah status menjadi sudah dibaca; angka pada lonceng berkurang.',
       ['Notifikasi hanya di dalam aplikasi. Pengiriman email/WhatsApp belum tersedia.'])

MODULE('4.16', 'Profil dan Ganti Password', 'Semua role yang login',
       'Mengubah data kontak sendiri dan mengganti password.',
       [(SL + 'L21_profil.png', 'Halaman Profil Saya', 11),
        (SL + 'L22_ganti-password.png', 'Halaman Ganti Password', 11)],
       [['Nama *', 'Nama tampilan.'],
        ['Email', 'Opsional; dapat dipakai untuk login.'],
        ['Nomor HP', 'Opsional; untuk dihubungi Tim IT.'],
        ['Simpan Perubahan', 'Menyimpan data kontak.'],
        ['Informasi Akun', 'Username, role, unit, login terakhir (hanya baca).'],
        ['Ganti Password', 'Membuka halaman ganti password.']],
       [('Mengubah profil', ['Klik kartu profil di kiri bawah atau menu **Profil**.', 'Ubah data, klik **Simpan Perubahan**.']),
        ('Mengganti password', ['Klik **Ganti Password**.', 'Isi password saat ini, password baru (min. 8 karakter, huruf dan angka), dan konfirmasi.', 'Klik **Simpan Password**.'])],
       'Data profil atau password diperbarui; muncul pesan berhasil.',
       ['Username, role, dan unit hanya dapat diubah IT Admin.', 'Ganti password secara berkala dan jangan memakai password yang sama dengan akun lain.'])

MODULE('4.17', 'User Management', 'IT Admin',
       'Mengelola akun pengguna: membuat akun, mengubah data, role, unit, status aktif, dan mereset password. Tidak ada registrasi publik.',
       [(SL + 'L23_admin_user-daftar.png', 'Daftar User Management', 11),
        (SL + 'L24_admin_user-form-tambah.png', 'Formulir Tambah User', 15)],
       [['Cari + filter role/unit/status', 'Menemukan akun.'],
        ['Tabel user', 'Nama, username, role, unit, status, login terakhir.'],
        ['Tambah User / Ubah', 'Membuka formulir tambah atau ubah.'],
        ['Nama Lengkap *, Username *', 'Identitas akun (username: huruf kecil, angka, titik, minus).'],
        ['Email, Nomor HP', 'Opsional.'],
        ['Role * / Akun aktif', 'User, IT, atau IT Admin; nonaktifkan untuk menutup akses.'],
        ['Password Sementara *', 'Min. 8 karakter huruf + angka; user wajib menggantinya saat login pertama.'],
        ['Unit * + Utama', 'Unit tempat user dapat melapor dan unit utamanya.'],
        ['Reset Password', 'Di halaman Ubah: menetapkan password sementara baru.']],
       [('Menambah user', ['Klik **User Management** → **Tambah User**.', 'Isi identitas, role, password sementara, dan centang unit; pilih **Utama**.', 'Klik **Buat User** dan sampaikan password sementara secara aman.']),
        ('Menonaktifkan / reset password', ['Klik **Ubah** pada user.', 'Hapus centang **Akun aktif** lalu **Simpan Perubahan** untuk menonaktifkan; atau isi bagian **Reset Password** lalu konfirmasi.'])],
       'Akun tersimpan. Perubahan tercatat di Audit Log.',
       ['Akun tidak dapat dihapus; gunakan nonaktif agar riwayat tiket tetap utuh.',
        'Nonaktifkan akun karyawan yang keluar dan akun sementara (mis. akun pemeriksaan dokumentasi) segera setelah tidak dipakai.'])

MODULE('4.18', 'Unit Management', 'IT Admin',
       'Mengelola daftar unit (lokasi/entitas). Kode unit dipakai dalam nomor tiket.',
       [(SL + 'L25_admin_unit-daftar.png', 'Daftar Unit Management', 14),
        (SL + 'L26_admin_unit-form-ubah.png', 'Formulir Ubah Unit', 11)],
       [['Tabel unit', 'Urutan, kode, nama unit, jumlah user, status.'],
        ['Tambah Unit / Ubah', 'Membuka formulir.'],
        ['Kode Unit', 'Singkatan unik; terkunci setelah dipakai nomor tiket.'],
        ['Nama Unit *, Keterangan', 'Nama dan keterangan (mis. alamat lokasi).'],
        ['Urutan Tampil', 'Urutan pada daftar pilihan.'],
        ['Unit aktif', 'Unit nonaktif tidak dapat dipilih dan QR-nya ditolak.']],
       ['Klik **Unit Management** → **Tambah Unit** atau **Ubah**.', 'Isi data, klik **Simpan Perubahan**.'],
       'Unit tersimpan dan tersedia di formulir laporan, QR Management, dan filter.',
       ['Unit tidak dapat dihapus agar data historis tetap utuh; gunakan status nonaktif.',
        'Production memiliki 16 unit aktif (data awal 15 unit); daftar lengkapnya Belum Terverifikasi.'])

MODULE('4.19', 'Category Management', 'IT Admin',
       'Mengelola kategori dan subkategori kendala, termasuk keterangan contoh yang tampil pada pilihan Jenis Kendala di Lapor Cepat.',
       [(SL + 'L27_admin_kategori.png', 'Category Management', 13)],
       [['Kategori Baru *, Keterangan, Urutan, Tambah', 'Menambah kategori.'],
        ['Baris kategori (klik ▸)', 'Membuka subkategori; menampilkan jumlah subkategori dan tiket.'],
        ['Ubah', 'Mengubah nama, keterangan, urutan, status aktif.'],
        ['Subkategori', 'Menambah, mengubah, menonaktifkan, atau menghapus subkategori.']],
       ['Klik **Category Management**.', 'Isi **Kategori Baru** dan **Keterangan** (contoh kendala sehari-hari), klik **Tambah**.', 'Klik baris kategori untuk mengelola subkategori.'],
       'Kategori/subkategori tersedia pada formulir laporan, filter, dan laporan.',
       ['Kategori/subkategori yang sudah dipakai tiket tidak dapat dihapus; nonaktifkan saja.'])

MODULE('4.20', 'SLA Settings', 'IT Admin',
       'Mengatur target waktu respons dan penyelesaian (dalam menit) untuk setiap prioritas.',
       [(SL + 'L28_admin_sla.png', 'SLA Settings', 11)],
       [['Kartu prioritas', 'Mendesak, Tinggi, Sedang, Rendah.'],
        ['Respons (menit)', 'Target waktu respons pertama.'],
        ['Penyelesaian (menit)', 'Target waktu sampai Resolved.'],
        ['SLA aktif', 'Mengaktifkan/menonaktifkan SLA prioritas tersebut.'],
        ['Simpan', 'Menyimpan per prioritas.']],
       ['Klik **SLA Settings**.', 'Ubah angka menit pada prioritas yang diinginkan.', 'Klik **Simpan** pada kartu tersebut.'],
       'Target baru berlaku untuk tiket baru (atau saat tiket diklasifikasi ulang).',
       ['Perubahan tidak mengubah target tiket lama.', 'Nilai SLA di Production: Belum Terverifikasi.'])

MODULE('4.21', 'QR Management', 'IT Admin',
       'Membuat dan mencetak QR untuk setiap unit. QR ditempel di lokasi; pemindai diarahkan ke Lapor Cepat atau login dengan unit terisi otomatis.',
       [(SL + 'L29_admin_qr.png', 'QR Management', 11),
        (SL + 'L10_admin_cetak-qr.png', 'Halaman cetak QR unit', 11)],
       [['Kartu unit', 'QR, tanggal token dibuat, tautan QR.'],
        ['PNG / PDF', 'Mengunduh gambar atau PDF QR unit.'],
        ['Cetak', 'Membuka halaman cetak QR.'],
        ['Regenerate token', 'Membuat QR baru; QR lama tidak berlaku lagi.'],
        ['PDF Semua Unit Aktif', 'Mengunduh PDF berisi QR seluruh unit aktif.']],
       ['Klik **QR Management**.', 'Klik **Cetak**, **PNG**, atau **PDF** pada unit yang diinginkan.', 'Tempel QR di lokasi yang mudah dijangkau staf.',
        'Bila QR bocor/disalahgunakan, klik **Regenerate token** lalu ganti stiker QR.'],
       'File/cetakan QR unit.',
       ['QR tidak membuka data tiket tanpa login; hanya membuka formulir laporan untuk unit tersebut.',
        'Pastikan alamat pada QR adalah alamat Production (it.almegajaya.com) sebelum dicetak.'])

MODULE('4.22', 'System Settings', 'IT Admin',
       'Pengaturan identitas aplikasi, tiket dan lampiran, fitur, Lapor Cepat, daftar divisi, template balasan cepat, dan informasi sistem.',
       [(SL + 'L30_admin_system-settings.png', 'System Settings (bagian atas)', 19)],
       [['Identitas & Branding', 'Nama aplikasi, nama singkat, organisasi, nama Tim IT, email/telepon/alamat kontak IT, warna utama, logo.'],
        ['Tiket & Lampiran', 'Prefix nomor tiket, auto-close Resolved (hari; 0 = nonaktif), ukuran maks. lampiran (KB), jumlah maks. lampiran.'],
        ['Fitur', 'Pusat Bantuan untuk User; Asisten AI (status, provider, pemakaian).'],
        ['Lapor Cepat', 'Mengaktifkan Lapor Cepat; mewajibkan No. HP/WA.'],
        ['Simpan Pengaturan', 'Menyimpan bagian-bagian di atas.'],
        ['Daftar Divisi', 'Menambah, mengubah urutan, menonaktifkan, menghapus divisi Lapor Cepat.'],
        ['Template Balasan Cepat', 'Menambah, mengubah, menghapus template balasan Tim IT.'],
        ['Sistem', 'Versi, edisi, timezone, PHP, Laravel; tombol Jalankan Tugas Terjadwal Sekarang.']],
       ['Klik **System Settings**.', 'Ubah nilai yang diperlukan, klik **Simpan Pengaturan**.', 'Kelola divisi dan template pada bagiannya masing-masing.'],
       'Pengaturan berlaku segera untuk seluruh pengguna. Perubahan tercatat di Audit Log.',
       ['Rahasia (password database, API key) tidak dapat diatur dari halaman ini; tetap di file konfigurasi server.',
        'Nilai pengaturan Production (kontak IT, AI, Lapor Cepat, auto-close): Belum Terverifikasi. Pada lingkungan uji kolom kontak IT masih kosong.'])

MODULE('4.23', 'Audit Log', 'IT Admin',
       'Catatan aktivitas penting (login, pembuatan tiket, perubahan status, ekspor, perubahan pengaturan, dsb.). Hanya dapat dibaca.',
       [(SL + 'L31_admin_audit-log.png', 'Audit Log', 11)],
       [['Filter aksi / user / entitas / tanggal', 'Menyaring catatan.'],
        ['Kolom Waktu, User, Aksi, Entitas, Keterangan', 'Rincian kejadian; tautan "detail" untuk perubahan nilai.'],
        ['IP / Perangkat', 'Alamat IP dan browser pelaku (disamarkan pada gambar).']],
       ['Klik **Audit Log**.', 'Atur filter, klik ikon cari.', 'Klik **detail** untuk melihat nilai sebelum/sesudah.'],
       'Daftar aktivitas (50 per halaman), tidak dapat diubah atau dihapus.',
       ['Gunakan Audit Log untuk investigasi akses mencurigakan.', 'Ekspor Audit Log belum tersedia.'])

# =====================================================================
# BAB 5
# =====================================================================
H('BAB 5  Role dan Hak Akses', 1)
H('5.1 Deskripsi Role', 2)
TABLE(['Role', 'Halaman awal', 'Tanggung jawab'], [
    ['User', 'Dashboard User', 'Melaporkan kendala untuk unit yang terdaftar, memantau dan mengonfirmasi tiket sendiri.'],
    ['IT', 'Dashboard IT', 'Menangani semua tiket semua unit, menulis Knowledge Base, memantau Analytics dan Reports.'],
    ['IT Admin', 'Dashboard IT', 'Semua tugas IT ditambah administrasi pengguna, master data, SLA, QR, pengaturan, dan audit.'],
    ['Pelapor tanpa akun', 'Halaman QR unit', 'Lapor Cepat dan Cek Status tiket miliknya dengan kode pelacakan.'],
], widths=[3, 3.6, 10])
H('5.2 Menu per Role', 2)
Y, N = '✓', '—'
TABLE(['Menu', 'User', 'IT', 'IT Admin'], [
    ['Dashboard', Y, Y, Y], ['Buat Laporan', Y, N, N], ['Tiket Saya', Y, N, N], ['Riwayat', Y, N, N],
    ['Bantuan (bila Pusat Bantuan aktif)', Y, N, N], ['Profil', Y, 'via kartu profil', 'via kartu profil'],
    ['Semua Tiket, Tiket Baru, Dalam Proses, Pending, Resolved, Closed', N, Y, Y],
    ['Knowledge Base (termasuk Tanya AI)', N, Y, Y], ['Analytics', N, Y, Y], ['Reports', N, Y, Y],
    ['User Management, Unit Management, Category Management', N, N, Y],
    ['SLA Settings, QR Management, System Settings, Audit Log', N, N, Y],
], widths=[8.6, 2.6, 2.7, 2.7])
P('Menu di atas sesuai kode navigasi versi 1.1.1. Menu IT Admin terverifikasi di Production (Gambar 6); menu IT dan User terverifikasi di lingkungan uji.')
H('5.3 Ringkasan Matriks Hak Akses', 2)
P('Matriks lengkap per fungsi ada di **Lampiran A** (halaman lanskap). Prinsip utamanya:')
BUL(['User hanya dapat melihat dan membalas tiket miliknya; tidak dapat melihat catatan internal.',
     'IT dan IT Admin dapat melihat dan menangani semua tiket semua unit (shared queue).',
     'Hanya IT Admin yang dapat membuka halaman /admin (pengguna, unit, kategori, SLA, QR, pengaturan, audit log).',
     'Halaman yang tidak sesuai role menampilkan **403 Akses Ditolak**.'])
FIGURE_PAIR(SL + 'L35_akses-ditolak_it-ke-admin.png', 'Role IT membuka halaman Administrasi', SL + 'L43_akses-ditolak_user-ke-it.png', 'Role User membuka halaman IT', h=6)

# =====================================================================
# BAB 6
# =====================================================================
H('BAB 6  Laporan dan Pengelolaan Data', 1)
H('6.1 Jenis Keluaran Data', 2)
TABLE(['Keluaran', 'Menu', 'Format', 'Isi', 'Role'], [
    ['Ekspor daftar tiket', 'Antrean tiket → Export Excel', '.xlsx', 'Tiket sesuai filter aktif, maks. 10.000 baris', 'IT, IT Admin'],
    ['Laporan Operasional', 'Reports', '.pdf / .xlsx', 'Daftar tiket, status, durasi (PDF maks. 500 tiket)', 'IT, IT Admin'],
    ['Laporan Manajemen', 'Reports', '.pdf / .xlsx', 'Ringkasan, statistik per unit/kategori, tren, isu berulang, rekomendasi', 'IT, IT Admin'],
    ['Analytics', 'Analytics', 'Layar', 'Grafik dan indikator kinerja', 'IT, IT Admin'],
    ['QR unit', 'QR Management', '.png / .pdf / cetak', 'QR per unit atau semua unit aktif', 'IT Admin'],
    ['Audit Log', 'Audit Log', 'Layar', 'Aktivitas penting (ekspor belum tersedia)', 'IT Admin'],
], widths=[3.2, 3.6, 2.4, 5.0, 2.4], font=9)
H('6.2 Langkah Membuat Laporan Bulanan', 2)
NUM(['Buka **Reports**.', 'Pilih **Manajemen** untuk pimpinan atau **Operasional** untuk rincian kerja.',
     'Pilih **Periode** = **Bulan Tertentu**, pilih bulannya, dan unit (atau Semua unit).',
     'Klik **Unduh PDF** untuk dibagikan, atau **Unduh Excel** untuk diolah lebih lanjut.',
     'Simpan file di folder bersama Divisi IT sesuai kebijakan arsip.'])
H('6.3 Prinsip Pengelolaan Data', 2)
BUL(['**Tidak ada penghapusan data operasional.** Tiket, user, dan unit tidak dapat dihapus; gunakan status Closed/nonaktif agar riwayat dan statistik tetap utuh.',
     'Kategori, subkategori, dan divisi yang belum pernah dipakai dapat dihapus; yang sudah dipakai cukup dinonaktifkan.',
     'Lampiran disimpan di server dan hanya dapat dibuka oleh pengguna yang berhak; setiap akses lampiran tercatat.',
     'Catatan internal tidak pernah dimasukkan ke ekspor atau laporan.',
     'Pencadangan (backup) database dan file **belum tersedia di aplikasi**; dilakukan melalui fasilitas hosting. Jadwal backup Production: **Belum Terverifikasi**.'])
H('6.4 Tugas Terjadwal', 2)
P('Tutup otomatis tiket Resolved dan pemrosesan antrean berjalan melalui cron hosting tiap menit. Bila cron belum dipasang, IT Admin dapat menekan **Jalankan Tugas Terjadwal Sekarang** di System Settings secara berkala. Status cron di Production: **Belum Terverifikasi**.')

# =====================================================================
# BAB 7
# =====================================================================
H('BAB 7  Troubleshooting', 1)
TABLE(['Permasalahan', 'Penyebab', 'Solusi', 'Tindakan Lanjutan'], [
    ['"Username/email atau password salah."', 'Salah ketik, Caps Lock aktif, atau akun belum dibuat', 'Periksa ejaan dan Caps Lock; coba username alih-alih email', 'Minta IT Admin memeriksa akun / reset password'],
    ['Login ditolak setelah banyak percobaan', 'Batas 20 percobaan per menit per jaringan', 'Tunggu 1 menit lalu coba lagi', 'Laporkan ke IT Admin bila berulang'],
    ['Langsung dibawa ke Ganti Password', 'Password sementara (akun baru/reset)', 'Ganti password sesuai 3.2', '—'],
    ['Akun tidak bisa login padahal password benar', 'Akun dinonaktifkan', 'Hubungi IT Admin', 'IT Admin mengaktifkan akun di User Management'],
    ['Tombol Buat Laporan tidak bisa dipakai', 'Akun User belum memiliki unit aktif', 'Hubungi IT Admin', 'IT Admin menambahkan unit di User Management'],
    ['Lampiran gagal diunggah', 'File > 5 MB, lebih dari 5 file, atau format tidak didukung', 'Perkecil/kompres foto, kirim maks. 5 file berformat yang didukung', 'Bagi lampiran ke beberapa balasan'],
    ['Halaman 403 Akses Ditolak', 'Halaman tidak sesuai role', 'Kembali ke Beranda; gunakan menu yang tersedia', 'Minta perubahan role ke IT Admin bila memang diperlukan'],
    ['Halaman 419 / sesi kedaluwarsa', 'Halaman dibiarkan terlalu lama', 'Muat ulang halaman, isi ulang formulir', 'Login kembali bila diminta'],
    ['QR tidak membuka formulir / token tidak valid', 'Token QR sudah diregenerasi atau unit nonaktif', 'Gunakan QR terbaru', 'IT Admin mencetak ulang QR dari QR Management'],
    ['Scan QR langsung ke login', 'Lapor Cepat dimatikan', 'Login dengan akun; atau minta akun ke IT Admin', 'IT Admin memeriksa pengaturan Lapor Cepat'],
    ['Cek Status: data tidak ditemukan', 'Nomor tiket atau kode pelacakan salah', 'Periksa huruf/angka (kode 8 karakter)', 'Hubungi Tim IT dengan nama dan waktu lapor'],
    ['"Terlalu banyak permintaan" saat Lapor Cepat', 'Batas anti-spam tercapai', 'Tunggu beberapa menit', 'Laporkan ke Tim IT melalui kanal lain bila mendesak'],
    ['Notifikasi tidak bertambah', 'Pembaruan berkala tiap 60 detik / koneksi terputus', 'Tunggu atau muat ulang halaman', '—'],
    ['Halaman "One moment, please…"', 'Proteksi bot hosting memeriksa browser', 'Tunggu beberapa detik; muat ulang', 'Bila terus muncul, IT Admin memeriksa pengaturan proteksi bot di hosting'],
    ['Tampilan berantakan/tanpa warna', 'File tampilan gagal dimuat atau cache browser', 'Muat ulang (Ctrl+F5) atau bersihkan cache', 'Laporkan ke IT Admin dengan foto layar'],
    ['Tiket Resolved tertutup sendiri', 'Tutup otomatis setelah N hari tanpa konfirmasi', 'Buat laporan baru bila kendala muncul lagi', 'IT Admin dapat mengubah jumlah hari di System Settings'],
], widths=[3.9, 4.0, 4.6, 4.1], font=8.5)

# =====================================================================
# BAB 8
# =====================================================================
H('BAB 8  Keamanan dan Praktik Terbaik', 1)
H('8.1 Untuk Semua Pengguna', 2)
BUL(['Jangan memberikan password kepada siapa pun, termasuk Tim IT. IT Admin dapat mereset password tanpa mengetahui password Anda.',
     'Gunakan password minimal 8 karakter dengan huruf dan angka; lebih baik 12 karakter atau lebih. Jangan memakai password yang sama dengan akun lain.',
     'Klik **Keluar** setelah memakai komputer bersama; jangan centang **Ingat saya** di perangkat bersama.',
     'Jangan menulis password, PIN, atau data pribadi sensitif di laporan, balasan, lampiran, maupun Knowledge Base.',
     'Simpan kode pelacakan Lapor Cepat untuk diri sendiri; siapa pun yang memegang nomor + kode dapat melihat tiket tersebut.',
     'Laporkan segera bila menemukan aktivitas mencurigakan pada akun Anda.'])
H('8.2 Untuk Tim IT', 2)
BUL(['Gunakan **Catatan Internal** untuk informasi teknis; Balasan Publik untuk komunikasi dengan pelapor.',
     'Verifikasi identitas sebelum menindaklanjuti permintaan reset akun dari Lapor Cepat.',
     'Periksa kembali saran Asisten AI sebelum diterapkan.',
     'Simpan file ekspor/laporan di lokasi yang aman karena berisi data pelapor.'])
H('8.3 Untuk IT Admin', 2)
BUL(['Terapkan prinsip hak akses minimum: berikan role IT Admin hanya kepada yang memerlukan.',
     'Nonaktifkan akun yang tidak dipakai lagi, termasuk **akun pemeriksaan dokumentasi** (lihat catatan di bawah).',
     'Hindari username yang mudah ditebak (mis. "admin") untuk akun berhak tinggi, dan jangan memakai password yang sama untuk beberapa akun.',
     'Periksa Audit Log secara berkala, terutama login dari IP tidak dikenal.',
     'Regenerate token QR bila QR disalahgunakan, dan nonaktifkan Lapor Cepat sementara bila terjadi spam.',
     'Pastikan backup database dan file berjalan di hosting, serta cron tugas terjadwal aktif.'])
NOTE('Untuk penyusunan dokumen ini dipakai tiga akun pemeriksaan (role IT Admin, IT, dan User) dengan password yang sama. Akun tersebut perlu **dinonaktifkan atau diganti password-nya** setelah dokumentasi selesai.', 'Penting')

# =====================================================================
# BAB 9
# =====================================================================
H('BAB 9  Pertanyaan yang Sering Diajukan (FAQ)', 1)
faq = [
    ('Bagaimana cara mendapatkan akun?', 'Akun dibuat oleh IT Admin. Hubungi Divisi IT dengan menyebutkan nama, unit, dan jabatan.'),
    ('Saya lupa password. Apa yang harus dilakukan?', 'Hubungi IT Admin untuk reset. Anda akan menerima password sementara dan wajib menggantinya saat login.'),
    ('Apa beda Buat Laporan dan Lapor Cepat?', 'Buat Laporan memakai akun sehingga semua tiket tercatat di Tiket Saya dan Anda menerima notifikasi. Lapor Cepat tanpa akun; pemantauan memakai nomor tiket + kode pelacakan.'),
    ('Bagaimana menentukan prioritas?', 'Mendesak: operasional berhenti. Tinggi: pekerjaan terhambat. Sedang: mengganggu sebagian pekerjaan. Rendah: tidak mengganggu.'),
    ('Kenapa prioritas tiket saya berubah?', 'Tim IT dapat mengklasifikasi ulang tiket sesuai dampak sebenarnya; target SLA ikut dihitung ulang.'),
    ('Bisakah saya membatalkan laporan?', 'Fitur pembatalan oleh pelapor belum tersedia. Kirim balasan ke Tim IT bahwa kendala sudah teratasi; Tim IT akan menutup tiket.'),
    ('Kenapa tiket saya tertutup sendiri?', 'Tiket Resolved yang tidak dikonfirmasi ditutup otomatis setelah beberapa hari (bawaan 3 hari).'),
    ('Kode pelacakan Lapor Cepat hilang. Bagaimana?', 'Kode hanya ditampilkan sekali. Perangkat yang dipakai melapor masih dapat membuka status. Bila tidak bisa, hubungi Tim IT dengan nomor tiket.'),
    ('Apakah aplikasi bisa dipasang di ponsel?', 'Ya, sebagai aplikasi web (PWA): buka situs di browser ponsel, lalu pilih "Tambahkan ke layar utama".'),
    ('Apakah ada notifikasi email atau WhatsApp?', 'Belum tersedia. Notifikasi hanya di dalam aplikasi (ikon lonceng).'),
    ('Siapa yang dapat melihat Catatan Internal?', 'Hanya role IT dan IT Admin.'),
    ('Apakah data tiket bisa dihapus?', 'Tidak. Data disimpan untuk riwayat, laporan, dan audit.'),
]
for q, a in faq:
    p = doc.add_paragraph(); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2)
    r = p.add_run('T: ' + q); r.bold = True; r.font.color.rgb = GREEN
    P('J: ' + a, after=8)

# =====================================================================
# BAB 10
# =====================================================================
H('BAB 10  Penutup dan Kontak', 1)
P('Panduan ini menjadi acuan penggunaan ALMEGA IT Ticketing System bagi seluruh pengguna. Dokumen akan diperbarui bila terdapat perubahan fitur atau prosedur. Saran perbaikan dapat disampaikan kepada Divisi IT.')
H('10.1 Kontak Dukungan', 2)
TABLE(['Saluran', 'Keterangan'], [
    ['Aplikasi', 'http://it.almegajaya.com/ — Buat Laporan (User) atau Lapor Cepat melalui QR unit'],
    ['Tim pengelola', 'Divisi IT PT Almega Jaya Group'],
    ['Email Tim IT', 'Belum Terverifikasi (kolom kontak di System Settings perlu diisi IT Admin)'],
    ['Telepon / WhatsApp IT', 'Belum Terverifikasi'],
    ['Alamat / lokasi Tim IT', 'Belum Terverifikasi'],
], widths=[4.4, 12.2])
H('10.2 Persetujuan Dokumen', 2)
TABLE(['Peran', 'Nama', 'Tanda tangan', 'Tanggal'], [
    ['Disusun', '', '', ''], ['Ditinjau', '', '', ''], ['Disetujui', '', '', '']], widths=[3, 5.6, 4.6, 3.4])

# =====================================================================
# LAMPIRAN A (lanskap)
# =====================================================================
new = doc.add_section(WD_SECTION.NEW_PAGE)
new.orientation = WD_ORIENT.LANDSCAPE
new.page_width, new.page_height = Cm(29.7), Cm(21.0)
new.left_margin = new.right_margin = Cm(2.0)
new.top_margin = new.bottom_margin = Cm(2.0)
new.header.is_linked_to_previous = False
new.footer.is_linked_to_previous = False
setup_header_footer(new)
h = doc.add_heading('Lampiran A  Matriks Hak Akses', 1)
h.paragraph_format.page_break_before = False
P('✓ = diizinkan · — = tidak diizinkan · (s) = hanya tiket milik sendiri. Diverifikasi terhadap kode route, middleware, dan policy versi 1.1.1; uji akses ditolak dilakukan di lingkungan uji.', size=9.5)
A = [
    ['Login, Profil, Ganti Password, Notifikasi', Y, Y, Y, N],
    ['Dashboard User', Y, N, N, N],
    ['Buat Laporan (untuk unit sendiri)', Y, N, N, N],
    ['Melihat tiket', '✓ (s)', '✓ semua unit', '✓ semua unit', '✓ (s) via kode'],
    ['Membalas tiket (selain Closed)', '✓ (s)', Y, Y, '✓ (s) tambah informasi'],
    ['Melihat / menulis Catatan Internal', N, Y, Y, N],
    ['Konfirmasi selesai / buka kembali', '✓ (s)', N, N, N],
    ['Ambil tiket, ubah status, PIC, klasifikasi', N, Y, Y, N],
    ['Export Excel tiket', N, Y, Y, N],
    ['Membaca Pusat Bantuan (KB Publik)', '✓ bila aktif', Y, Y, N],
    ['Menulis / mengubah / publikasi artikel KB', N, Y, Y, N],
    ['Tanya KB (AI), Asisten AI tiket', N, '✓ bila aktif', '✓ bila aktif', N],
    ['Analytics, Reports (PDF/Excel)', N, Y, Y, N],
    ['User Management', N, N, Y, N],
    ['Unit, Category, SLA Management', N, N, Y, N],
    ['QR Management (unduh, cetak, regenerate)', N, N, Y, N],
    ['System Settings, Divisi, Template, Jalankan tugas', N, N, Y, N],
    ['Audit Log', N, N, Y, N],
    ['Lapor Cepat & Cek Status (tanpa login)', Y, Y, Y, '✓ bila aktif'],
]
TABLE(['Fungsi', 'User', 'IT', 'IT Admin', 'Pelapor tanpa akun'], A, widths=[10.5, 3.6, 3.6, 3.6, 4.4], font=9.5)

# =====================================================================
# LAMPIRAN B (potret) — sumber gambar
# =====================================================================
new2 = doc.add_section(WD_SECTION.NEW_PAGE)
new2.orientation = WD_ORIENT.PORTRAIT
new2.page_width, new2.page_height = Cm(21.0), Cm(29.7)
for s_attr in ('left_margin', 'right_margin'):
    setattr(new2, s_attr, Cm(2.2))
new2.top_margin = new2.bottom_margin = Cm(1.9)
new2.header.is_linked_to_previous = False
new2.footer.is_linked_to_previous = False
setup_header_footer(new2)
h = doc.add_heading('Lampiran B  Daftar Gambar dan Sumbernya', 1)
h.paragraph_format.page_break_before = False
TABLE(['No.', 'Gambar', 'Sumber', 'Berkas'], [[str(n), c, l or 'Diagram', f] for n, c, l, f in FIGLIST],
      widths=[1.0, 8.2, 2.8, 4.6], font=7.5)

doc.save(OUT)
print('saved', OUT, 'figures', FIG[0])
