"""تبويب: دمج عدة ملفات PDF في ملف واحد.

يستخدم pypdf للحفاظ على الجودة الأصلية والمحافظة على الإشارات المرجعية والروابط.
"""
import os
import tkinter as tk

from tabs.base_tab import BaseTab
from utils.ui_helpers import BilproButton, Colors, FileSelector


class MergePDFTab(BaseTab):
    TITLE = "دمج ملفات PDF"
    SUBTITLE = "ادمج عدة ملفات PDF في ملف واحد بنفس الترتيب الذي تحدده"
    ICON = "🔗"
    EXECUTE_BUTTON_TEXT = "🔗 ابدأ الدمج"

    def build_content(self):
        # اختيار الملفات
        self.pdf_selector = FileSelector(
            self.content_frame,
            label_text="📥 ملفات PDF (بالترتيب):",
            button_text="اختر ملفات",
            file_types=[("PDF Files", "*.pdf")],
            multiple=True,
            on_select=self._on_files_selected,
        )
        self.pdf_selector.pack(fill="x", pady=(0, 14))

        # قائمة الملفات مع إمكانية إعادة الترتيب
        list_label = tk.Label(
            self.content_frame,
            text="🔢 الترتيب (استخدم الأزرار لتغييره):",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), anchor="w",
        )
        list_label.pack(fill="x", pady=(0, 6))

        list_frame = tk.Frame(self.content_frame, bg=Colors.BG_SECONDARY)
        list_frame.pack(fill="both", expand=True, pady=(0, 14))

        # Listbox مع scrollbar
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.file_listbox = tk.Listbox(
            list_frame,
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_PRIMARY,
            selectbackground=Colors.BRAND, selectforeground="white",
            font=("Segoe UI", 10),
            yscrollcommand=scrollbar.set,
            height=8, borderwidth=0, highlightthickness=0,
        )
        self.file_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.file_listbox.yview)

        # أزرار إعادة الترتيب
        buttons_frame = tk.Frame(self.content_frame, bg=Colors.BG_SECONDARY)
        buttons_frame.pack(fill="x", pady=(0, 14))

        BilproButton(buttons_frame, text="⬆️ أعلى", command=self._move_up,
                     style="secondary", font_size=10).pack(side="left", padx=(0, 5))
        BilproButton(buttons_frame, text="⬇️ أسفل", command=self._move_down,
                     style="secondary", font_size=10).pack(side="left", padx=5)
        BilproButton(buttons_frame, text="🗑️ حذف", command=self._remove_selected,
                     style="danger", font_size=10).pack(side="left", padx=5)
        BilproButton(buttons_frame, text="🧹 مسح الكل", command=self._clear_all,
                     style="danger", font_size=10).pack(side="left", padx=5)

        # مكان الحفظ
        self.output_selector = FileSelector(
            self.content_frame,
            label_text="📤 احفظ الملف المدمج باسم:",
            button_text="اختر مكان الحفظ",
            file_types=[("PDF Files", "*.pdf")],
            mode="save",
        )
        self.output_selector.pack(fill="x")

    def _on_files_selected(self, files):
        for f in files:
            if f not in self._get_listbox_items():
                self.file_listbox.insert("end", f)

    def _get_listbox_items(self):
        return [self.file_listbox.get(i) for i in range(self.file_listbox.size())]

    def _move_up(self):
        idx = self.file_listbox.curselection()
        if not idx or idx[0] == 0:
            return
        i = idx[0]
        item = self.file_listbox.get(i)
        self.file_listbox.delete(i)
        self.file_listbox.insert(i - 1, item)
        self.file_listbox.selection_set(i - 1)

    def _move_down(self):
        idx = self.file_listbox.curselection()
        if not idx or idx[0] == self.file_listbox.size() - 1:
            return
        i = idx[0]
        item = self.file_listbox.get(i)
        self.file_listbox.delete(i)
        self.file_listbox.insert(i + 1, item)
        self.file_listbox.selection_set(i + 1)

    def _remove_selected(self):
        idx = self.file_listbox.curselection()
        if idx:
            self.file_listbox.delete(idx[0])

    def _clear_all(self):
        self.file_listbox.delete(0, "end")
        self.pdf_selector.clear()

    def validate(self):
        if self.file_listbox.size() < 2:
            return "اختر ملفّين على الأقل للدمج"
        if not self.output_selector.get_file():
            return "اختر مكان حفظ الملف المدمج"
        return None

    def execute(self):
        from pypdf import PdfWriter

        files = self._get_listbox_items()
        output_path = self.output_selector.get_file()
        if not output_path.lower().endswith(".pdf"):
            output_path += ".pdf"

        total = len(files)
        self.set_progress(0, total)

        writer = PdfWriter()
        for i, pdf_path in enumerate(files, 1):
            filename = os.path.basename(pdf_path)
            self.working(f"إضافة ({i}/{total}): {filename}")
            try:
                writer.append(pdf_path)
            except Exception as e:
                self.show_error_dialog(f"فشل إضافة {filename}:\n{e}")
                return
            self.set_progress(i, total)

        self.working("جاري الحفظ...")
        with open(output_path, "wb") as f:
            writer.write(f)
        writer.close()

        size_kb = os.path.getsize(output_path) / 1024
        self.success(f"✅ تم الدمج: {total} ملف ({size_kb:.1f} KB)")
        self.show_success_dialog(
            f"تم دمج {total} ملف بنجاح!\n\n"
            f"الملف الناتج:\n{output_path}\n\n"
            f"الحجم: {size_kb:.1f} KB"
        )
