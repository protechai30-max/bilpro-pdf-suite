"""BILPRO PDF SUITE - النقطة الرئيسية.

برنامج شامل لمعالجة ملفات PDF بواجهة عربية احترافية.

تشغيل:
    python main.py

بناء EXE:
    pyinstaller --onefile --windowed --icon=bilpro.ico main.py
"""
import logging
import os
import sys
import tkinter as tk
from tkinter import messagebox


# إعداد المسار للاستيراد عند التشغيل من EXE
if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)


# إعداد السجل
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("BILPRO")


def resource_path(relative_path):
    """الحصول على المسار الصحيح للموارد عند التشغيل من EXE."""
    return os.path.join(BASE_DIR, relative_path)


# ============================================================
#  استيراد التبويبات (مع معالجة الأخطاء)
# ============================================================
TABS = []
TAB_ERRORS = []

try:
    from tabs.pdf_to_word import PDFToWordTab
    TABS.append(PDFToWordTab)
except Exception as e:
    TAB_ERRORS.append(("PDF→Word", e))

try:
    from tabs.word_to_pdf import WordToPDFTab
    TABS.append(WordToPDFTab)
except Exception as e:
    TAB_ERRORS.append(("Word→PDF", e))

try:
    from tabs.merge_pdf import MergePDFTab
    TABS.append(MergePDFTab)
except Exception as e:
    TAB_ERRORS.append(("دمج", e))

try:
    from tabs.split_pdf import SplitPDFTab
    TABS.append(SplitPDFTab)
except Exception as e:
    TAB_ERRORS.append(("تقسيم", e))

try:
    from tabs.rotate_pdf import RotatePDFTab
    TABS.append(RotatePDFTab)
except Exception as e:
    TAB_ERRORS.append(("تدوير", e))

try:
    from tabs.images_to_pdf import ImagesToPDFTab
    TABS.append(ImagesToPDFTab)
except Exception as e:
    TAB_ERRORS.append(("صور→PDF", e))

try:
    from tabs.edit_pdf import EditPDFTab
    TABS.append(EditPDFTab)
except Exception as e:
    TAB_ERRORS.append(("تعديل PDF", e))

try:
    from tabs.scan import ScanTab
    TABS.append(ScanTab)
except Exception as e:
    TAB_ERRORS.append(("مسح ضوئي", e))

try:
    from tabs.print_files import PrintTab
    TABS.append(PrintTab)
except Exception as e:
    TAB_ERRORS.append(("طباعة", e))


from utils.ui_helpers import Colors


# ============================================================
#  زر التبويب الجانبي
# ============================================================
class SidebarButton(tk.Frame):
    """زر تبويب في الشريط الجانبي."""

    def __init__(self, parent, text, icon, command, **kwargs):
        super().__init__(parent, bg=Colors.BG_PRIMARY, **kwargs)
        self.command = command
        self._active = False

        self.btn = tk.Button(
            self,
            text=f"  {icon}  {text}",
            command=self._on_click,
            bg=Colors.BG_PRIMARY,
            fg=Colors.TEXT_SECONDARY,
            font=("Segoe UI", 11),
            anchor="w",
            padx=18,
            pady=12,
            borderwidth=0,
            relief="flat",
            cursor="hand2",
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            width=28,
        )
        self.btn.pack(fill="x")

        self.btn.bind("<Enter>", self._on_hover)
        self.btn.bind("<Leave>", self._on_leave)

    def _on_click(self):
        self.command(self)

    def _on_hover(self, _e):
        if not self._active:
            self.btn.config(bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY)

    def _on_leave(self, _e):
        if not self._active:
            self.btn.config(bg=Colors.BG_PRIMARY, fg=Colors.TEXT_SECONDARY)

    def set_active(self, active):
        self._active = active
        if active:
            self.btn.config(bg=Colors.BRAND, fg="white", font=("Segoe UI", 11, "bold"))
        else:
            self.btn.config(bg=Colors.BG_PRIMARY, fg=Colors.TEXT_SECONDARY, font=("Segoe UI", 11))


# ============================================================
#  التطبيق الرئيسي
# ============================================================
class BilproApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BILPRO PDF SUITE")
        self.root.geometry("1080x720")
        self.root.minsize(960, 640)
        self.root.configure(bg=Colors.BG_PRIMARY)

        self._set_icon()
        self._build_ui()

        # عرض تنبيه إذا فشل استيراد تبويبات
        if TAB_ERRORS:
            self.root.after(500, self._show_load_errors)

    def _set_icon(self):
        """تحميل أيقونة البرنامج."""
        try:
            ico_path = resource_path("bilpro.ico")
            if os.path.exists(ico_path):
                self.root.iconbitmap(ico_path)
        except Exception as e:
            logger.warning("Failed to load icon: %s", e)

    def _build_ui(self):
        """بناء الواجهة الرئيسية."""
        # الشريط الجانبي
        sidebar = tk.Frame(self.root, bg=Colors.BG_PRIMARY, width=260)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)

        # الشعار في أعلى الشريط
        logo_frame = tk.Frame(sidebar, bg=Colors.BG_PRIMARY, height=110)
        logo_frame.pack(fill="x", pady=(20, 30))
        logo_frame.pack_propagate(False)

        tk.Label(
            logo_frame, text="BILPRO",
            bg=Colors.BG_PRIMARY, fg=Colors.BRAND,
            font=("Segoe UI Black", 26, "bold"),
        ).pack()

        tk.Label(
            logo_frame, text="PDF SUITE",
            bg=Colors.BG_PRIMARY, fg=Colors.TEXT_SECONDARY,
            font=("Segoe UI", 11),
        ).pack()

        # منطقة المحتوى الرئيسية
        self.content_area = tk.Frame(self.root, bg=Colors.BG_SECONDARY)
        self.content_area.pack(side="left", fill="both", expand=True)

        # إنشاء التبويبات
        self.tab_buttons = []
        self.tab_instances = {}
        self.current_tab = None

        for tab_class in TABS:
            btn = SidebarButton(
                sidebar,
                text=tab_class.TITLE,
                icon=tab_class.ICON,
                command=self._switch_tab,
            )
            btn.pack(fill="x", padx=10, pady=2)
            # ربط زر التبويب بالكلاس
            btn.tab_class = tab_class
            self.tab_buttons.append(btn)

        # حقوق في الأسفل
        copyright_frame = tk.Frame(sidebar, bg=Colors.BG_PRIMARY)
        copyright_frame.pack(side="bottom", fill="x", pady=10)

        tk.Label(
            copyright_frame, text="BILPRO © 2026",
            bg=Colors.BG_PRIMARY, fg=Colors.TEXT_MUTED,
            font=("Segoe UI", 9),
        ).pack()

        tk.Label(
            copyright_frame, text="v1.0",
            bg=Colors.BG_PRIMARY, fg=Colors.TEXT_MUTED,
            font=("Segoe UI", 8),
        ).pack()

        # افتح أول تبويب تلقائياً
        if self.tab_buttons:
            self._switch_tab(self.tab_buttons[0])

    def _switch_tab(self, button):
        """تبديل التبويب النشط."""
        # إخفاء التبويب الحالي
        if self.current_tab:
            self.current_tab.pack_forget()

        # تحديث أزرار التبويب
        for btn in self.tab_buttons:
            btn.set_active(btn is button)

        # إنشاء التبويب إن لم يكن موجوداً
        tab_class = button.tab_class
        if tab_class not in self.tab_instances:
            try:
                self.tab_instances[tab_class] = tab_class(self.content_area)
            except Exception as e:
                logger.exception("Failed to create tab %s", tab_class.__name__)
                messagebox.showerror(
                    "خطأ",
                    f"فشل تحميل تبويب {tab_class.TITLE}:\n{e}"
                )
                return

        # عرض التبويب
        self.current_tab = self.tab_instances[tab_class]
        self.current_tab.pack(fill="both", expand=True)

    def _show_load_errors(self):
        """عرض الأخطاء التي حدثت أثناء تحميل التبويبات."""
        msg = "بعض التبويبات لم تحمّل بسبب مكتبات ناقصة:\n\n"
        for name, err in TAB_ERRORS:
            msg += f"• {name}: {str(err)[:60]}\n"
        msg += "\nالحل: pip install -r requirements.txt"
        messagebox.showwarning("تحذير", msg)


def main():
    """نقطة الدخول الرئيسية."""
    if not TABS:
        # كل التبويبات فشلت - لا داعي للتشغيل
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "خطأ فادح",
            "لم يتم تحميل أي تبويب.\n\n"
            "تأكد من تثبيت المكتبات:\n"
            "pip install -r requirements.txt"
        )
        return

    root = tk.Tk()
    BilproApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
