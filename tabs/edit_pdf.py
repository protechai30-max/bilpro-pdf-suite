"""تبويب: تعديل PDF.

يدعم 4 عمليات تعديل عملية:
1. إضافة نص فوق الصفحة
2. إضافة علامة مائية
3. حذف نص (تغطيته بمستطيل أبيض)
4. إضافة صفحة فارغة
"""
import os
import tkinter as tk
from tkinter import ttk

from tabs.base_tab import BaseTab
from utils.arabic_normalize import has_arabic, normalize_arabic_text
from utils.ui_helpers import Colors, FileSelector


class EditPDFTab(BaseTab):
    TITLE = "تعديل PDF"
    SUBTITLE = "أضف نصاً، علامة مائية، أو احذف محتوى من ملف PDF"
    ICON = "✏️"
    EXECUTE_BUTTON_TEXT = "✏️ نفّذ التعديل"

    def build_content(self):
        # ملف المصدر
        self.pdf_selector = FileSelector(
            self.content_frame,
            label_text="📥 ملف PDF:",
            button_text="اختر ملفاً",
            file_types=[("PDF Files", "*.pdf")],
        )
        self.pdf_selector.pack(fill="x", pady=(0, 14))

        # نوع التعديل
        op_frame = tk.LabelFrame(
            self.content_frame, text=" 🛠️ نوع التعديل ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            padx=14, pady=10,
        )
        op_frame.pack(fill="x", pady=(0, 14))

        self.op_var = tk.StringVar(value="add_text")

        operations = [
            ("add_text", "📝 إضافة نص"),
            ("watermark", "💧 إضافة علامة مائية"),
            ("redact", "⬜ حذف/تغطية منطقة"),
            ("blank_page", "📄 إضافة صفحة فارغة"),
        ]
        for value, label in operations:
            tk.Radiobutton(
                op_frame, text=label, variable=self.op_var, value=value,
                bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
                selectcolor=Colors.BG_PRIMARY,
                activebackground=Colors.BG_SECONDARY,
                activeforeground=Colors.TEXT_PRIMARY,
                font=("Segoe UI", 10),
                command=self._update_fields,
            ).pack(anchor="w", pady=2)

        # حقل النص
        self.text_frame = tk.Frame(self.content_frame, bg=Colors.BG_SECONDARY)
        self.text_frame.pack(fill="x", pady=(0, 10))

        tk.Label(
            self.text_frame, text="✍️ النص المراد إضافته:",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        self.text_entry = tk.Entry(
            self.text_frame, font=("Segoe UI", 11),
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY, borderwidth=0,
            justify="right",
        )
        self.text_entry.pack(fill="x", ipady=6)

        # موقع
        pos_frame = tk.Frame(self.content_frame, bg=Colors.BG_SECONDARY)
        pos_frame.pack(fill="x", pady=(0, 14))

        tk.Label(
            pos_frame, text="📍 الموقع:",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10), width=12, anchor="e",
        ).pack(side="left")

        self.position_var = tk.StringVar(value="center")
        positions = [
            ("top_left", "أعلى يسار"), ("top_center", "أعلى وسط"), ("top_right", "أعلى يمين"),
            ("center", "الوسط"), ("bottom_left", "أسفل يسار"),
            ("bottom_center", "أسفل وسط"), ("bottom_right", "أسفل يمين"),
        ]
        pos_combo = ttk.Combobox(
            pos_frame, textvariable=self.position_var,
            values=[label for _, label in positions],
            state="readonly", font=("Segoe UI", 10),
        )
        pos_combo.pack(side="left", fill="x", expand=True, padx=(8, 0))
        self.position_map = {label: value for value, label in positions}
        pos_combo.set("الوسط")

        # خيارات أخرى في صف واحد
        opts_row = tk.Frame(self.content_frame, bg=Colors.BG_SECONDARY)
        opts_row.pack(fill="x", pady=(0, 14))

        tk.Label(
            opts_row, text="📐 حجم الخط:",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
        ).pack(side="left", padx=(0, 4))

        self.font_size_var = tk.IntVar(value=24)
        tk.Spinbox(
            opts_row, from_=8, to=120, textvariable=self.font_size_var,
            font=("Segoe UI", 10), width=5,
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_PRIMARY,
            buttonbackground=Colors.BG_TERTIARY,
            borderwidth=0, highlightthickness=0,
        ).pack(side="left", padx=(0, 16), ipady=3)

        tk.Label(
            opts_row, text="📑 الصفحات (فارغ = الكل):",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
        ).pack(side="left", padx=(0, 4))

        self.pages_entry = tk.Entry(
            opts_row, font=("Segoe UI", 10), width=14,
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY, borderwidth=0,
        )
        self.pages_entry.pack(side="left", ipady=4)
        self.pages_entry.insert(0, "")

        # مكان الحفظ
        self.output_selector = FileSelector(
            self.content_frame,
            label_text="📤 احفظ الملف المعدّل:",
            button_text="اختر مكان الحفظ",
            file_types=[("PDF Files", "*.pdf")],
            mode="save",
        )
        self.output_selector.pack(fill="x")

    def _update_fields(self):
        op = self.op_var.get()
        if op == "blank_page":
            self.text_entry.config(state="disabled")
        else:
            self.text_entry.config(state="normal")

    def validate(self):
        if not self.pdf_selector.get_file():
            return "اختر ملف PDF"
        if not self.output_selector.get_file():
            return "اختر مكان الحفظ"
        if self.op_var.get() != "blank_page" and not self.text_entry.get().strip():
            return "أدخل النص"
        return None

    def execute(self):
        try:
            import fitz  # PyMuPDF
        except ImportError:
            self.show_error_dialog(
                "هذه الميزة تحتاج إلى مكتبة PyMuPDF.\n"
                "ثبّتها بالأمر: pip install PyMuPDF"
            )
            return

        pdf_path = self.pdf_selector.get_file()
        output_path = self.output_selector.get_file()
        if not output_path.lower().endswith(".pdf"):
            output_path += ".pdf"

        op = self.op_var.get()
        text = self.text_entry.get().strip()
        if text and has_arabic(text):
            text = normalize_arabic_text(text)

        doc = fitz.open(pdf_path)
        total_pages = len(doc)

        target_pages = self._parse_target_pages(total_pages)
        self.set_progress(0, len(target_pages) if op != "blank_page" else 1)

        if op == "add_text":
            self._add_text(doc, target_pages, text)
        elif op == "watermark":
            self._add_watermark(doc, target_pages, text)
        elif op == "redact":
            self._redact(doc, target_pages)
        elif op == "blank_page":
            self._add_blank_page(doc)

        self.working("جاري الحفظ...")
        doc.save(output_path)
        doc.close()

        self.success("✅ تم التعديل وحفظ الملف")
        self.show_success_dialog(f"تم حفظ الملف المعدّل:\n{output_path}")

    def _parse_target_pages(self, total):
        s = self.pages_entry.get().strip()
        if not s:
            return list(range(total))
        result = set()
        for part in s.split(","):
            part = part.strip()
            if "-" in part:
                a, b = part.split("-")
                result.update(range(int(a) - 1, int(b)))
            elif part:
                result.add(int(part) - 1)
        return sorted(p for p in result if 0 <= p < total)

    def _get_position_coords(self, page, text_width, text_height, padding=30):
        """تحديد إحداثيات الموضع المختار."""
        import fitz
        w, h = page.rect.width, page.rect.height
        pos = self.position_map.get(self.position_var.get(), "center")
        positions = {
            "top_left": (padding, padding + text_height),
            "top_center": ((w - text_width) / 2, padding + text_height),
            "top_right": (w - text_width - padding, padding + text_height),
            "center": ((w - text_width) / 2, (h - text_height) / 2),
            "bottom_left": (padding, h - padding),
            "bottom_center": ((w - text_width) / 2, h - padding),
            "bottom_right": (w - text_width - padding, h - padding),
        }
        return positions[pos]

    def _add_text(self, doc, target_pages, text):
        import fitz
        font_size = self.font_size_var.get()

        for i, page_num in enumerate(target_pages, 1):
            self.working(f"إضافة نص للصفحة {page_num + 1}")
            page = doc[page_num]
            text_w = font_size * len(text) * 0.55
            text_h = font_size
            x, y = self._get_position_coords(page, text_w, text_h)
            page.insert_text(
                (x, y), text, fontsize=font_size,
                color=(0, 0, 0),
            )
            self.set_progress(i, len(target_pages))

    def _add_watermark(self, doc, target_pages, text):
        import fitz
        font_size = max(self.font_size_var.get(), 48)

        for i, page_num in enumerate(target_pages, 1):
            self.working(f"إضافة علامة مائية للصفحة {page_num + 1}")
            page = doc[page_num]
            w, h = page.rect.width, page.rect.height
            # نص مائل في المنتصف بشفافية
            page.insert_text(
                (w / 2 - font_size * len(text) * 0.25, h / 2),
                text, fontsize=font_size,
                color=(0.7, 0.7, 0.7),
                rotate=45,
            )
            self.set_progress(i, len(target_pages))

    def _redact(self, doc, target_pages):
        """تغطية كامل المنطقة المختارة بمستطيل أبيض."""
        import fitz
        for i, page_num in enumerate(target_pages, 1):
            self.working(f"تغطية الصفحة {page_num + 1}")
            page = doc[page_num]
            w, h = page.rect.width, page.rect.height
            pos = self.position_map.get(self.position_var.get(), "center")
            # حجم المستطيل: 1/4 الصفحة
            rect_w, rect_h = w / 3, h / 8
            x, y = self._get_position_coords(page, rect_w, rect_h)
            rect = fitz.Rect(x, y - rect_h, x + rect_w, y)
            page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))
            self.set_progress(i, len(target_pages))

    def _add_blank_page(self, doc):
        self.working("إضافة صفحة فارغة...")
        # نسخ حجم آخر صفحة
        if len(doc) > 0:
            last = doc[-1]
            doc.new_page(width=last.rect.width, height=last.rect.height)
        else:
            doc.new_page()
        self.set_progress(1, 1)
