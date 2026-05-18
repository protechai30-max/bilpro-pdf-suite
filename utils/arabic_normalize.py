"""معالجة وتوحيد النصوص العربية.

يحوّل Arabic Presentation Forms إلى الحروف العربية الأصلية،
ويضبط اتجاه الفقرات RTL في ملفات Word.
"""
import unicodedata


# نطاقات Unicode للحروف العربية
ARABIC_RANGES = [
    ("\u0600", "\u06FF"),  # Arabic
    ("\u0750", "\u077F"),  # Arabic Supplement
    ("\u08A0", "\u08FF"),  # Arabic Extended-A
    ("\uFB50", "\uFDFF"),  # Arabic Presentation Forms-A
    ("\uFE70", "\uFEFF"),  # Arabic Presentation Forms-B
]


def has_arabic(text: str) -> bool:
    """التحقق من احتواء النص على حروف عربية."""
    if not text:
        return False
    for c in text:
        for low, high in ARABIC_RANGES:
            if low <= c <= high:
                return True
    return False


def normalize_arabic_text(text: str) -> str:
    """توحيد النص العربي - يحوّل الحروف المنفصلة إلى أصلها.

    مثال: 'ﻣﺤﻮﻝ' → 'محول'
    """
    if not text:
        return text
    return unicodedata.normalize("NFKC", text)


def set_paragraph_rtl(paragraph):
    """ضبط اتجاه فقرة Word إلى من اليمين لليسار."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    pPr = paragraph._p.get_or_add_pPr()
    if pPr.find(qn("w:bidi")) is None:
        bidi = OxmlElement("w:bidi")
        pPr.append(bidi)


def set_run_rtl(run):
    """ضبط اتجاه run داخل فقرة Word إلى RTL."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    rPr = run._element.get_or_add_rPr()
    if rPr.find(qn("w:rtl")) is None:
        rtl = OxmlElement("w:rtl")
        rPr.append(rtl)


def normalize_docx(docx_path: str) -> int:
    """معالجة جميع النصوص العربية في ملف Word.

    يعيد عدد الفقرات التي تم تعديلها.
    """
    from docx import Document

    doc = Document(docx_path)
    fixed_count = 0

    # الفقرات العادية
    for para in doc.paragraphs:
        if has_arabic(para.text):
            set_paragraph_rtl(para)
            for run in para.runs:
                if run.text and has_arabic(run.text):
                    run.text = normalize_arabic_text(run.text)
                    set_run_rtl(run)
            fixed_count += 1

    # داخل الجداول
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    if has_arabic(para.text):
                        set_paragraph_rtl(para)
                        for run in para.runs:
                            if run.text and has_arabic(run.text):
                                run.text = normalize_arabic_text(run.text)
                                set_run_rtl(run)
                        fixed_count += 1

    doc.save(docx_path)
    return fixed_count
