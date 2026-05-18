"""تبويب: تحويل Word إلى PDF.

يستخدم طريقتين:
1. docx2pdf (يستخدم Microsoft Word) - الأفضل جودةً، Windows فقط
2. fallback إلى libreoffice إن كان متوفراً
"""
import os
import platform
import shutil
import subprocess
import tkinter as tk
from pathlib import Path

from tabs.base_tab import BaseTab
from utils.ui_helpers import Colors, FileSelector


class WordToPDFTab(BaseTab):
    TITLE = "تحويل Word إلى PDF"
    SUBTITLE = "تحويل ملفات Word (.docx) إلى PDF مع الحفاظ على التنسيق الكامل"
    ICON = "📑"
    EXECUTE_BUTTON_TEXT = "🔄 ابدأ التحويل"

    def build_content(self):
        # اختيار ملفات Word
        self.word_selector = FileSelector(
            self.content_frame,
            label_text="📥 ملفات Word المصدر:",
            button_text="اختر ملفات",
            file_types=[("Word Documents", "*.docx"), ("Word 97-2003", "*.doc")],
            multiple=True,
        )
        self.word_selector.pack(fill="x", pady=(0, 14))

        # مجلد الحفظ
        self.output_selector = FileSelector(
            self.content_frame,
            label_text="📤 مجلد حفظ ملفات PDF:",
            button_text="اختر المجلد",
            mode="folder",
        )
        self.output_selector.pack(fill="x", pady=(0, 14))

        # ملاحظة
        note = tk.Label(
            self.content_frame,
            text="ℹ️ يتطلب وجود Microsoft Word مثبتاً على الجهاز للحصول على أفضل النتائج.",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY,
            font=("Segoe UI", 9), wraplength=600, justify="right",
        )
        note.pack(fill="x", pady=(8, 0))

    def validate(self):
        if not self.word_selector.get_files():
            return "الرجاء اختيار ملفات Word أولاً"
        return None

    def execute(self):
        word_files = self.word_selector.get_files()
        output_dir = self.output_selector.get_file()
        total = len(word_files)

        self.set_progress(0, total)
        success_count = 0
        errors = []

        # تحديد طريقة التحويل
        method = self._detect_method()
        if not method:
            self.show_error_dialog(
                "لم يتم العثور على Microsoft Word أو LibreOffice.\n"
                "ثبّت أحدهما لاستخدام هذه الميزة."
            )
            self.set_status("❌ لا يوجد محرّر Word مثبت", Colors.DANGER)
            return

        self.working(f"التحويل باستخدام: {method}")

        for i, word_path in enumerate(word_files, 1):
            filename = os.path.basename(word_path)
            self.working(f"تحويل ({i}/{total}): {filename}")

            try:
                folder = output_dir or os.path.dirname(word_path)
                output_path = os.path.join(folder, f"{Path(word_path).stem}.pdf")

                if method == "msword":
                    self._convert_with_msword(word_path, output_path)
                elif method == "libreoffice":
                    self._convert_with_libreoffice(word_path, folder)

                success_count += 1
            except Exception as e:
                errors.append(f"{filename}: {str(e)[:100]}")

            self.set_progress(i, total)

        if errors:
            self.set_status(f"اكتمل: {success_count}/{total}", Colors.WARNING)
            self.show_error_dialog(
                f"تم تحويل {success_count} من {total}\n\n" + "\n".join(errors[:5])
            )
        else:
            self.success(f"✅ تم تحويل {success_count} ملف بنجاح")
            self.show_success_dialog(f"تم تحويل جميع الملفات ({success_count}) بنجاح!")

    def _detect_method(self):
        """اكتشاف الطريقة المتاحة."""
        if platform.system() == "Windows":
            try:
                import docx2pdf  # noqa
                return "msword"
            except ImportError:
                pass

        # LibreOffice
        for cmd in ["soffice", "libreoffice"]:
            if shutil.which(cmd):
                return "libreoffice"

        return None

    def _convert_with_msword(self, input_path, output_path):
        """التحويل باستخدام Microsoft Word عبر docx2pdf."""
        from docx2pdf import convert
        convert(input_path, output_path)

    def _convert_with_libreoffice(self, input_path, output_dir):
        """التحويل باستخدام LibreOffice."""
        cmd = [
            shutil.which("soffice") or shutil.which("libreoffice"),
            "--headless", "--convert-to", "pdf",
            "--outdir", output_dir, input_path,
        ]
        result = subprocess.run(cmd, capture_output=True, timeout=120)
        if result.returncode != 0:
            raise RuntimeError(f"LibreOffice failed: {result.stderr.decode()[:200]}")
