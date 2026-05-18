"""تبويب: تحويل PDF إلى Word مع معالجة النص العربي."""
import os
import tkinter as tk
from pathlib import Path

from tabs.base_tab import BaseTab
from utils.arabic_normalize import normalize_docx
from utils.ui_helpers import Colors, FileSelector


class PDFToWordTab(BaseTab):
    TITLE = "تحويل PDF إلى Word"
    SUBTITLE = "تحويل ملفات PDF إلى Word مع الحفاظ على التنسيق ومعالجة النص العربي تلقائياً"
    ICON = "📄"
    EXECUTE_BUTTON_TEXT = "🔄 ابدأ التحويل"

    def build_content(self):
        # اختيار ملفات PDF
        self.pdf_selector = FileSelector(
            self.content_frame,
            label_text="📥 ملفات PDF المصدر:",
            button_text="اختر ملفات",
            file_types=[("PDF Files", "*.pdf")],
            multiple=True,
        )
        self.pdf_selector.pack(fill="x", pady=(0, 14))

        # مجلد الحفظ
        self.output_selector = FileSelector(
            self.content_frame,
            label_text="📤 مجلد حفظ ملفات Word:",
            button_text="اختر المجلد",
            mode="folder",
        )
        self.output_selector.pack(fill="x", pady=(0, 14))

        # الخيارات
        options_frame = tk.LabelFrame(
            self.content_frame, text=" ⚙️ خيارات متقدمة ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"),
            bd=1, relief="solid",
            padx=14, pady=10,
        )
        options_frame.pack(fill="x", pady=(0, 8))

        self.normalize_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            options_frame,
            text="✅ معالجة النص العربي تلقائياً (موصى به)",
            variable=self.normalize_var,
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            selectcolor=Colors.BG_PRIMARY,
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
        ).pack(anchor="w")

        self.ocr_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            options_frame,
            text="📷 استخدم OCR للملفات الممسوحة ضوئياً (يتطلب Tesseract)",
            variable=self.ocr_var,
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            selectcolor=Colors.BG_PRIMARY,
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
        ).pack(anchor="w")

    def validate(self):
        if not self.pdf_selector.get_files():
            return "الرجاء اختيار ملفات PDF أولاً"
        return None

    def execute(self):
        pdf_files = self.pdf_selector.get_files()
        output_dir = self.output_selector.get_file()
        use_ocr = self.ocr_var.get()
        do_normalize = self.normalize_var.get()

        total = len(pdf_files)
        self.set_progress(0, total)

        success_count = 0
        errors = []

        for i, pdf_path in enumerate(pdf_files, 1):
            filename = os.path.basename(pdf_path)
            self.working(f"تحويل ({i}/{total}): {filename}")

            try:
                folder = output_dir or os.path.dirname(pdf_path)
                output_path = os.path.join(folder, f"{Path(pdf_path).stem}.docx")

                if use_ocr:
                    self._convert_with_ocr(pdf_path, output_path)
                else:
                    self._convert_normal(pdf_path, output_path, do_normalize)

                success_count += 1
            except Exception as e:
                errors.append(f"{filename}: {str(e)[:100]}")

            self.set_progress(i, total)

        if errors:
            self.set_status(f"اكتمل: {success_count}/{total} - بعض الملفات فشلت", Colors.WARNING)
            self.show_error_dialog(
                f"تم تحويل {success_count} من {total}\n\n"
                "الملفات الفاشلة:\n" + "\n".join(errors[:5])
            )
        else:
            self.success(f"✅ تم تحويل {success_count} ملف بنجاح")
            self.show_success_dialog(f"تم تحويل جميع الملفات ({success_count}) بنجاح!")

    def _convert_normal(self, pdf_path, output_path, do_normalize):
        """تحويل عادي + معالجة العربية اختيارياً."""
        from pdf2docx import Converter

        cv = Converter(pdf_path)
        cv.convert(output_path, start=0, end=None)
        cv.close()

        if do_normalize:
            normalize_docx(output_path)

    def _convert_with_ocr(self, pdf_path, output_path):
        """تحويل PDF ممسوح ضوئياً باستخدام OCR."""
        import pytesseract
        from pdf2image import convert_from_path
        from docx import Document
        from docx.enum.text import WD_ALIGN_PARAGRAPH

        from utils.arabic_normalize import (
            set_paragraph_rtl, set_run_rtl, has_arabic, normalize_arabic_text,
        )

        images = convert_from_path(pdf_path, dpi=300)
        doc = Document()
        section = doc.sections[0]
        from docx.oxml import OxmlElement
        bidi = OxmlElement("w:bidi")
        section._sectPr.append(bidi)

        for img in images:
            text = pytesseract.image_to_string(img, lang="ara+eng")
            for line in text.split("\n"):
                if line.strip():
                    p = doc.add_paragraph()
                    if has_arabic(line):
                        line = normalize_arabic_text(line)
                        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                        set_paragraph_rtl(p)
                        run = p.add_run(line)
                        set_run_rtl(run)
                    else:
                        p.add_run(line)
            doc.add_page_break()

        doc.save(output_path)
