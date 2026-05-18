"""تبويب: تقسيم PDF.

يدعم 3 أوضاع:
1. كل صفحة في ملف منفصل
2. تقسيم حسب نطاقات محددة (مثل 1-3,5-7)
3. تقسيم كل N صفحة في ملف
"""
import os
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from tabs.base_tab import BaseTab
from utils.ui_helpers import Colors, FileSelector


class SplitPDFTab(BaseTab):
    TITLE = "تقسيم PDF"
    SUBTITLE = "قسّم ملف PDF إلى عدة ملفات بطرق مختلفة"
    ICON = "✂️"
    EXECUTE_BUTTON_TEXT = "✂️ ابدأ التقسيم"

    def build_content(self):
        # ملف المصدر
        self.pdf_selector = FileSelector(
            self.content_frame,
            label_text="📥 ملف PDF المصدر:",
            button_text="اختر ملفاً",
            file_types=[("PDF Files", "*.pdf")],
            on_select=self._show_page_count,
        )
        self.pdf_selector.pack(fill="x", pady=(0, 14))

        # عدد الصفحات
        self.page_info_label = tk.Label(
            self.content_frame, text="",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY,
            font=("Segoe UI", 9), anchor="w",
        )
        self.page_info_label.pack(fill="x", pady=(0, 14))

        # وضع التقسيم
        mode_frame = tk.LabelFrame(
            self.content_frame, text=" 🔧 طريقة التقسيم ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            padx=14, pady=10,
        )
        mode_frame.pack(fill="x", pady=(0, 14))

        self.mode_var = tk.StringVar(value="per_page")

        modes = [
            ("per_page", "📄 كل صفحة في ملف منفصل"),
            ("ranges", "📑 نطاقات محددة (مثل: 1-3,5,7-9)"),
            ("chunks", "📚 كل N صفحة في ملف"),
        ]
        for value, label in modes:
            tk.Radiobutton(
                mode_frame, text=label, variable=self.mode_var, value=value,
                bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
                selectcolor=Colors.BG_PRIMARY,
                activebackground=Colors.BG_SECONDARY,
                activeforeground=Colors.TEXT_PRIMARY,
                font=("Segoe UI", 10),
                command=self._update_input_visibility,
            ).pack(anchor="w", pady=2)

        # حقول الإدخال الإضافية
        self.extra_frame = tk.Frame(mode_frame, bg=Colors.BG_SECONDARY)
        self.extra_frame.pack(fill="x", pady=(8, 0))

        # نطاقات
        self.ranges_frame = tk.Frame(self.extra_frame, bg=Colors.BG_SECONDARY)
        tk.Label(
            self.ranges_frame, text="النطاقات (افصل بفاصلة):",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 8))
        self.ranges_entry = tk.Entry(
            self.ranges_frame, font=("Segoe UI", 10),
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY, borderwidth=0,
        )
        self.ranges_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.ranges_entry.insert(0, "1-5,8,10-12")

        # حجم القطع
        self.chunks_frame = tk.Frame(self.extra_frame, bg=Colors.BG_SECONDARY)
        tk.Label(
            self.chunks_frame, text="عدد الصفحات لكل ملف:",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 8))
        self.chunk_size_var = tk.IntVar(value=10)
        tk.Spinbox(
            self.chunks_frame, from_=1, to=999,
            textvariable=self.chunk_size_var,
            font=("Segoe UI", 10), width=8,
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_PRIMARY,
            buttonbackground=Colors.BG_TERTIARY,
            borderwidth=0, highlightthickness=0,
        ).pack(side="left", ipady=3)

        # مجلد الحفظ
        self.output_selector = FileSelector(
            self.content_frame,
            label_text="📤 مجلد حفظ الملفات الناتجة:",
            button_text="اختر المجلد",
            mode="folder",
        )
        self.output_selector.pack(fill="x")

    def _update_input_visibility(self):
        mode = self.mode_var.get()
        self.ranges_frame.pack_forget()
        self.chunks_frame.pack_forget()
        if mode == "ranges":
            self.ranges_frame.pack(fill="x")
        elif mode == "chunks":
            self.chunks_frame.pack(fill="x")

    def _show_page_count(self, files):
        """عرض عدد الصفحات عند اختيار ملف."""
        if not files:
            return
        try:
            from pypdf import PdfReader
            reader = PdfReader(files[0])
            count = len(reader.pages)
            self.page_info_label.config(
                text=f"📄 الملف يحتوي على {count} صفحة",
                fg=Colors.TEXT_PRIMARY,
            )
        except Exception as e:
            self.page_info_label.config(
                text=f"⚠️ لا يمكن قراءة الملف: {e}",
                fg=Colors.WARNING,
            )

    def validate(self):
        if not self.pdf_selector.get_file():
            return "اختر ملف PDF أولاً"
        if not self.output_selector.get_file():
            return "اختر مجلد الحفظ"
        if self.mode_var.get() == "ranges":
            if not self.ranges_entry.get().strip():
                return "أدخل النطاقات المراد استخراجها"
        return None

    def execute(self):
        from pypdf import PdfReader, PdfWriter

        pdf_path = self.pdf_selector.get_file()
        output_dir = self.output_selector.get_file()
        mode = self.mode_var.get()
        base_name = Path(pdf_path).stem

        reader = PdfReader(pdf_path)
        total_pages = len(reader.pages)

        if mode == "per_page":
            outputs = self._split_per_page(reader, output_dir, base_name)
        elif mode == "ranges":
            outputs = self._split_by_ranges(
                reader, output_dir, base_name,
                self.ranges_entry.get(), total_pages,
            )
        else:  # chunks
            outputs = self._split_by_chunks(
                reader, output_dir, base_name, self.chunk_size_var.get(),
            )

        self.success(f"✅ تم إنشاء {len(outputs)} ملف")
        self.show_success_dialog(
            f"تم تقسيم الملف إلى {len(outputs)} ملف بنجاح!\n\n"
            f"الموقع: {output_dir}"
        )

    def _split_per_page(self, reader, output_dir, base_name):
        outputs = []
        total = len(reader.pages)
        self.set_progress(0, total)

        for i, page in enumerate(reader.pages, 1):
            self.working(f"حفظ الصفحة {i}/{total}")
            writer = __import__("pypdf").PdfWriter()
            writer.add_page(page)
            output_path = os.path.join(output_dir, f"{base_name}_page_{i:03d}.pdf")
            with open(output_path, "wb") as f:
                writer.write(f)
            outputs.append(output_path)
            self.set_progress(i, total)
        return outputs

    def _split_by_ranges(self, reader, output_dir, base_name, ranges_str, total_pages):
        from pypdf import PdfWriter

        ranges = self._parse_ranges(ranges_str, total_pages)
        outputs = []
        self.set_progress(0, len(ranges))

        for i, (start, end) in enumerate(ranges, 1):
            self.working(f"استخراج النطاق {start}-{end}")
            writer = PdfWriter()
            for page_num in range(start - 1, end):
                writer.add_page(reader.pages[page_num])
            output_path = os.path.join(
                output_dir, f"{base_name}_pages_{start}-{end}.pdf"
            )
            with open(output_path, "wb") as f:
                writer.write(f)
            outputs.append(output_path)
            self.set_progress(i, len(ranges))
        return outputs

    def _split_by_chunks(self, reader, output_dir, base_name, chunk_size):
        from pypdf import PdfWriter

        total_pages = len(reader.pages)
        chunks = [(i, min(i + chunk_size, total_pages))
                  for i in range(0, total_pages, chunk_size)]
        outputs = []
        self.set_progress(0, len(chunks))

        for i, (start, end) in enumerate(chunks, 1):
            self.working(f"إنشاء الجزء {i}/{len(chunks)}")
            writer = PdfWriter()
            for page_num in range(start, end):
                writer.add_page(reader.pages[page_num])
            output_path = os.path.join(
                output_dir, f"{base_name}_part_{i:02d}.pdf"
            )
            with open(output_path, "wb") as f:
                writer.write(f)
            outputs.append(output_path)
            self.set_progress(i, len(chunks))
        return outputs

    def _parse_ranges(self, ranges_str, total_pages):
        """تحليل نص النطاقات مثل '1-3,5,7-9'."""
        result = []
        for part in ranges_str.split(","):
            part = part.strip()
            if not part:
                continue
            if "-" in part:
                start, end = part.split("-")
                start, end = int(start.strip()), int(end.strip())
            else:
                start = end = int(part)

            if start < 1 or end > total_pages or start > end:
                raise ValueError(f"نطاق غير صحيح: {part} (الملف به {total_pages} صفحة)")
            result.append((start, end))
        return result
