"""تبويب: طباعة الملفات.

يعمل على Windows فقط ويستخدم:
- win32print لاكتشاف الطابعات
- shell32 ShellExecute للطباعة الافتراضية
- win32api لطباعة بإعدادات متقدمة
"""
import os
import platform
import tkinter as tk
from tkinter import ttk

from tabs.base_tab import BaseTab
from utils.ui_helpers import Colors, FileSelector


class PrintTab(BaseTab):
    TITLE = "طباعة الملفات"
    SUBTITLE = "اطبع ملفات PDF، Word، وصور مباشرة من البرنامج"
    ICON = "🖨️"
    EXECUTE_BUTTON_TEXT = "🖨️ ابدأ الطباعة"

    SUPPORTED_FORMATS = [
        ("جميع الملفات المدعومة", "*.pdf *.docx *.doc *.jpg *.jpeg *.png *.txt"),
        ("PDF", "*.pdf"),
        ("Word", "*.docx *.doc"),
        ("صور", "*.jpg *.jpeg *.png *.bmp"),
        ("نص", "*.txt"),
    ]

    def __init__(self, parent):
        self.printers = []
        super().__init__(parent)

    def build_content(self):
        if platform.system() != "Windows":
            warning = tk.Label(
                self.content_frame,
                text="⚠️ هذه الميزة تعمل فقط على Windows",
                bg=Colors.WARNING, fg="white",
                font=("Segoe UI", 11, "bold"),
                padx=14, pady=8,
            )
            warning.pack(fill="x", pady=(0, 14))

        # اختيار الملفات
        self.files_selector = FileSelector(
            self.content_frame,
            label_text="📥 الملفات للطباعة:",
            button_text="اختر ملفات",
            file_types=self.SUPPORTED_FORMATS,
            multiple=True,
        )
        self.files_selector.pack(fill="x", pady=(0, 14))

        # اختيار الطابعة
        printer_frame = tk.LabelFrame(
            self.content_frame, text=" 🖨️ الطابعة ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            padx=14, pady=10,
        )
        printer_frame.pack(fill="x", pady=(0, 14))

        printer_row = tk.Frame(printer_frame, bg=Colors.BG_SECONDARY)
        printer_row.pack(fill="x")

        tk.Label(
            printer_row, text="اختر الطابعة:",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10), width=14, anchor="e",
        ).pack(side="left")

        self.printer_var = tk.StringVar(value="(الافتراضية)")
        self.printer_combo = ttk.Combobox(
            printer_row, textvariable=self.printer_var,
            state="readonly", font=("Segoe UI", 10),
        )
        self.printer_combo.pack(side="left", fill="x", expand=True, padx=(8, 0))

        # محاولة اكتشاف الطابعات
        self._discover_printers()

        # خيارات الطباعة
        opts_frame = tk.LabelFrame(
            self.content_frame, text=" ⚙️ خيارات الطباعة ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            padx=14, pady=10,
        )
        opts_frame.pack(fill="x", pady=(0, 14))

        # عدد النسخ
        copies_row = tk.Frame(opts_frame, bg=Colors.BG_SECONDARY)
        copies_row.pack(fill="x", pady=2)
        tk.Label(
            copies_row, text="📑 عدد النسخ:",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10), width=14, anchor="e",
        ).pack(side="left")
        self.copies_var = tk.IntVar(value=1)
        tk.Spinbox(
            copies_row, from_=1, to=99, textvariable=self.copies_var,
            font=("Segoe UI", 10), width=8,
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_PRIMARY,
            buttonbackground=Colors.BG_TERTIARY,
            borderwidth=0, highlightthickness=0,
        ).pack(side="left", padx=(8, 0), ipady=3)

        # إظهار حوار قبل الطباعة
        self.show_dialog_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            opts_frame,
            text="📋 إظهار حوار الطباعة قبل البدء (لتخصيص الإعدادات)",
            variable=self.show_dialog_var,
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            selectcolor=Colors.BG_PRIMARY,
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(8, 0))

        # تنبيه
        note = tk.Label(
            self.content_frame,
            text="ℹ️ يستخدم البرنامج التطبيق الافتراضي لكل نوع ملف (Adobe لـ PDF، Word لـ docx، إلخ)",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY,
            font=("Segoe UI", 9), wraplength=600, justify="right",
        )
        note.pack(fill="x", pady=(8, 0))

    def _discover_printers(self):
        """اكتشاف الطابعات المثبتة."""
        if platform.system() != "Windows":
            return

        try:
            import win32print

            printers = win32print.EnumPrinters(
                win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
            )
            self.printers = [p[2] for p in printers]
            default = win32print.GetDefaultPrinter()

            values = ["(الافتراضية)"] + self.printers
            self.printer_combo["values"] = values
            self.printer_combo.set(f"(الافتراضية) - {default}")
        except Exception as e:
            self.printer_combo["values"] = ["(الافتراضية)"]
            self.printer_combo.set("(الافتراضية)")

    def validate(self):
        if platform.system() != "Windows":
            return "هذه الميزة تعمل فقط على Windows"
        if not self.files_selector.get_files():
            return "اختر ملفات للطباعة"
        return None

    def execute(self):
        files = self.files_selector.get_files()
        total = len(files)
        self.set_progress(0, total)

        success_count = 0
        errors = []

        for i, file_path in enumerate(files, 1):
            filename = os.path.basename(file_path)
            self.working(f"طباعة ({i}/{total}): {filename}")
            try:
                self._print_file(file_path)
                success_count += 1
            except Exception as e:
                errors.append(f"{filename}: {str(e)[:80]}")
            self.set_progress(i, total)

        if errors:
            self.set_status(f"تمت طباعة {success_count}/{total}", Colors.WARNING)
            self.show_error_dialog(
                f"نجحت طباعة {success_count} من {total}\n\n" + "\n".join(errors[:5])
            )
        else:
            self.success(f"✅ تم إرسال {success_count} ملف للطابعة")
            self.show_success_dialog(
                f"تم إرسال {success_count} ملف للطابعة بنجاح.\n\n"
                "⚠️ التحقق من الطباعة الفعلية يتم من خلال الطابعة نفسها."
            )

    def _print_file(self, file_path):
        """طباعة ملف باستخدام التطبيق الافتراضي."""
        import win32api
        import win32print

        copies = self.copies_var.get()

        # تحديد الطابعة
        selected = self.printer_var.get()
        if selected.startswith("(الافتراضية)"):
            printer = win32print.GetDefaultPrinter()
        else:
            printer = selected

        # استخدام ShellExecute مع verb='print' أو 'printto'
        verb = "print"
        params = None
        if not selected.startswith("(الافتراضية)"):
            verb = "printto"
            params = f'"{printer}"'

        for _ in range(copies):
            win32api.ShellExecute(
                0, verb, file_path, params, ".", 0,
            )
