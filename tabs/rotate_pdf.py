"""تبويب: تدوير صفحات PDF."""
import os
import tkinter as tk
from pathlib import Path

from tabs.base_tab import BaseTab
from utils.ui_helpers import Colors, FileSelector


class RotatePDFTab(BaseTab):
    TITLE = "تدوير صفحات PDF"
    SUBTITLE = "دوّر صفحات الملف 90°، 180°، أو 270° (كل الصفحات أو محددة فقط)"
    ICON = "🔃"
    EXECUTE_BUTTON_TEXT = "🔃 ابدأ التدوير"

    def build_content(self):
        # ملف المصدر
        self.pdf_selector = FileSelector(
            self.content_frame,
            label_text="📥 ملف PDF:",
            button_text="اختر ملفاً",
            file_types=[("PDF Files", "*.pdf")],
            on_select=self._show_page_count,
        )
        self.pdf_selector.pack(fill="x", pady=(0, 14))

        self.page_info_label = tk.Label(
            self.content_frame, text="",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY,
            font=("Segoe UI", 9), anchor="w",
        )
        self.page_info_label.pack(fill="x", pady=(0, 14))

        # زاوية التدوير
        angle_frame = tk.LabelFrame(
            self.content_frame, text=" 🔄 زاوية التدوير ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            padx=14, pady=10,
        )
        angle_frame.pack(fill="x", pady=(0, 14))

        self.angle_var = tk.IntVar(value=90)
        angles = [(90, "90° يمين ↻"), (180, "180° رأساً على عقب"), (270, "270° يسار ↺")]
        for value, label in angles:
            tk.Radiobutton(
                angle_frame, text=label, variable=self.angle_var, value=value,
                bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
                selectcolor=Colors.BG_PRIMARY,
                activebackground=Colors.BG_SECONDARY,
                activeforeground=Colors.TEXT_PRIMARY,
                font=("Segoe UI", 10),
            ).pack(anchor="w", pady=2)

        # نطاق الصفحات
        pages_frame = tk.LabelFrame(
            self.content_frame, text=" 📑 الصفحات ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            padx=14, pady=10,
        )
        pages_frame.pack(fill="x", pady=(0, 14))

        self.pages_mode_var = tk.StringVar(value="all")
        tk.Radiobutton(
            pages_frame, text="🌐 كل الصفحات",
            variable=self.pages_mode_var, value="all",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            selectcolor=Colors.BG_PRIMARY,
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
            command=lambda: self.pages_entry.config(state="disabled"),
        ).pack(anchor="w", pady=2)

        specific_frame = tk.Frame(pages_frame, bg=Colors.BG_SECONDARY)
        specific_frame.pack(fill="x", anchor="w", pady=2)

        tk.Radiobutton(
            specific_frame, text="📌 صفحات محددة:",
            variable=self.pages_mode_var, value="specific",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            selectcolor=Colors.BG_PRIMARY,
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
            command=lambda: self.pages_entry.config(state="normal"),
        ).pack(side="left")

        self.pages_entry = tk.Entry(
            specific_frame, font=("Segoe UI", 10),
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY, borderwidth=0,
            state="disabled",
        )
        self.pages_entry.pack(side="left", fill="x", expand=True, padx=(8, 0), ipady=3)
        self.pages_entry.insert(0, "1,3,5-8")

        # ملف الإخراج
        self.output_selector = FileSelector(
            self.content_frame,
            label_text="📤 احفظ الملف المعدّل باسم:",
            button_text="اختر مكان الحفظ",
            file_types=[("PDF Files", "*.pdf")],
            mode="save",
        )
        self.output_selector.pack(fill="x")

    def _show_page_count(self, files):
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
            self.page_info_label.config(text=f"⚠️ خطأ: {e}", fg=Colors.WARNING)

    def validate(self):
        if not self.pdf_selector.get_file():
            return "اختر ملف PDF"
        if not self.output_selector.get_file():
            return "اختر مكان الحفظ"
        if self.pages_mode_var.get() == "specific" and not self.pages_entry.get().strip():
            return "أدخل أرقام الصفحات"
        return None

    def execute(self):
        from pypdf import PdfReader, PdfWriter

        pdf_path = self.pdf_selector.get_file()
        output_path = self.output_selector.get_file()
        if not output_path.lower().endswith(".pdf"):
            output_path += ".pdf"

        angle = self.angle_var.get()
        reader = PdfReader(pdf_path)
        total = len(reader.pages)

        # تحديد الصفحات المراد تدويرها
        if self.pages_mode_var.get() == "all":
            target_pages = set(range(total))
        else:
            target_pages = self._parse_pages(self.pages_entry.get(), total)

        self.set_progress(0, total)
        writer = PdfWriter()

        for i, page in enumerate(reader.pages):
            self.working(f"معالجة الصفحة {i + 1}/{total}")
            if i in target_pages:
                page.rotate(angle)
            writer.add_page(page)
            self.set_progress(i + 1, total)

        self.working("جاري الحفظ...")
        with open(output_path, "wb") as f:
            writer.write(f)

        self.success(f"✅ تم تدوير {len(target_pages)} صفحة")
        self.show_success_dialog(
            f"تم تدوير {len(target_pages)} صفحة بنجاح!\n\n"
            f"الملف الناتج:\n{output_path}"
        )

    def _parse_pages(self, pages_str, total):
        """تحويل '1,3,5-8' إلى مجموعة فهارس (0-indexed)."""
        result = set()
        for part in pages_str.split(","):
            part = part.strip()
            if not part:
                continue
            if "-" in part:
                start, end = part.split("-")
                start, end = int(start.strip()), int(end.strip())
                if start < 1 or end > total or start > end:
                    raise ValueError(f"نطاق غير صحيح: {part}")
                result.update(range(start - 1, end))
            else:
                page = int(part)
                if page < 1 or page > total:
                    raise ValueError(f"صفحة غير موجودة: {page}")
                result.add(page - 1)
        return result
