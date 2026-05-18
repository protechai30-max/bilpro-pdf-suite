"""قاعدة مشتركة لجميع التبويبات.

كل تبويب يرث من BaseTab ويحصل على:
- تشغيل المهام في خيط منفصل (لا تجميد الواجهة)
- شريط حالة موحّد
- معالجة شاملة للأخطاء مع log
- زر تنفيذ موحّد
"""
import logging
import threading
import traceback
import tkinter as tk
from tkinter import messagebox
from typing import Callable, Optional

from utils.ui_helpers import BilproButton, Colors, SectionTitle, StatusBar


logger = logging.getLogger(__name__)


class BaseTab(tk.Frame):
    """قاعدة مشتركة لكل تبويب.

    استخدام:
        class MyTab(BaseTab):
            TITLE = "تبويبي"
            SUBTITLE = "وصف"
            ICON = "🎯"

            def build_content(self):
                # ضع عناصر الواجهة هنا
                ...

            def execute(self):
                # نفّذ العملية الأساسية هنا
                ...
    """

    TITLE = "تبويب"
    SUBTITLE = ""
    ICON = "📄"
    EXECUTE_BUTTON_TEXT = "🚀 ابدأ"

    def __init__(self, parent):
        super().__init__(parent, bg=Colors.BG_SECONDARY)

        self._build_layout()

    def _build_layout(self):
        """بناء الهيكل العام للتبويب."""
        # حشوة خارجية
        container = tk.Frame(self, bg=Colors.BG_SECONDARY)
        container.pack(fill="both", expand=True, padx=24, pady=20)

        # العنوان
        SectionTitle(
            container, title=self.TITLE,
            subtitle=self.SUBTITLE, icon=self.ICON,
        ).pack(fill="x", pady=(0, 18))

        # خط فاصل
        separator = tk.Frame(container, bg=Colors.BG_TERTIARY, height=1)
        separator.pack(fill="x", pady=(0, 18))

        # منطقة المحتوى الخاصة بالتبويب
        self.content_frame = tk.Frame(container, bg=Colors.BG_SECONDARY)
        self.content_frame.pack(fill="both", expand=True)

        # شريط الحالة (في الأسفل)
        bottom_frame = tk.Frame(container, bg=Colors.BG_SECONDARY)
        bottom_frame.pack(fill="x", pady=(20, 0))

        self.status_bar = StatusBar(bottom_frame)
        self.status_bar.pack(fill="x", pady=(0, 12))

        # زر التنفيذ
        self.execute_button = BilproButton(
            bottom_frame, text=self.EXECUTE_BUTTON_TEXT,
            command=self._on_execute, style="success", font_size=12,
        )
        self.execute_button.pack(pady=(0, 0))

        # بناء محتوى التبويب الفرعي
        self.build_content()

    # ------------------------------------------------------------
    #  للتجاوز من قبل التبويبات الفرعية
    # ------------------------------------------------------------

    def build_content(self):
        """يجب على كل تبويب أن يتجاوز هذه الدالة."""
        raise NotImplementedError(
            f"تبويب {self.__class__.__name__} يجب أن يطبّق build_content()"
        )

    def execute(self):
        """يجب على كل تبويب أن يتجاوز هذه الدالة بالعملية الأساسية."""
        raise NotImplementedError(
            f"تبويب {self.__class__.__name__} يجب أن يطبّق execute()"
        )

    def validate(self) -> Optional[str]:
        """التحقق من صحة المدخلات قبل التنفيذ.

        يعيد None إذا كان كل شيء صحيحاً،
        أو رسالة خطأ (str) للمستخدم.
        """
        return None

    # ------------------------------------------------------------
    #  منطق التنفيذ المشترك
    # ------------------------------------------------------------

    def _on_execute(self):
        """يُستدعى عند الضغط على زر التنفيذ."""
        # التحقق من المدخلات
        error = self.validate()
        if error:
            messagebox.showwarning("تنبيه", error)
            return

        # تعطيل الزر وتشغيل العملية في خيط
        self.execute_button.disable()
        self.status_bar.set_progress(0)

        thread = threading.Thread(target=self._run_safely, daemon=True)
        thread.start()

    def _run_safely(self):
        """تشغيل execute مع معالجة الأخطاء."""
        try:
            self.execute()
        except ImportError as e:
            self.status_bar.error(f"مكتبة ناقصة: {e}")
            self.after(0, lambda: messagebox.showerror(
                "مكتبة ناقصة",
                f"المكتبة التالية ليست مثبتة:\n{e}\n\n"
                "للتثبيت: pip install -r requirements.txt"
            ))
            logger.exception("Import error in %s", self.__class__.__name__)
        except FileNotFoundError as e:
            self.status_bar.error(f"ملف غير موجود: {e}")
            self.after(0, lambda: messagebox.showerror("خطأ", f"الملف غير موجود:\n{e}"))
            logger.exception("File not found in %s", self.__class__.__name__)
        except PermissionError as e:
            self.status_bar.error("لا توجد صلاحيات كافية")
            self.after(0, lambda: messagebox.showerror(
                "خطأ في الصلاحيات",
                f"تأكد من إغلاق الملف وعدم استخدامه من برنامج آخر:\n{e}"
            ))
            logger.exception("Permission error in %s", self.__class__.__name__)
        except Exception as e:
            tb = traceback.format_exc()
            logger.error("Unhandled error in %s:\n%s", self.__class__.__name__, tb)
            self.status_bar.error(f"خطأ: {type(e).__name__}")
            self.after(0, lambda: messagebox.showerror(
                "خطأ غير متوقع",
                f"حدث خطأ:\n\n{type(e).__name__}: {str(e)[:200]}"
            ))
        finally:
            self.after(0, self.execute_button.enable)

    # ------------------------------------------------------------
    #  أدوات مساعدة للتبويبات
    # ------------------------------------------------------------

    def set_status(self, text, color=None):
        """تحديث رسالة الحالة من خيط فرعي (آمن)."""
        self.after(0, lambda: self.status_bar.set_status(text, color))

    def set_progress(self, value, maximum=100):
        """تحديث شريط التقدّم من خيط فرعي."""
        self.after(0, lambda: self.status_bar.set_progress(value, maximum))

    def working(self, text):
        self.after(0, lambda: self.status_bar.working(text))

    def success(self, text="✅ اكتمل بنجاح"):
        self.after(0, lambda: self.status_bar.success(text))

    def show_success_dialog(self, message):
        """عرض رسالة نجاح في الخيط الرئيسي."""
        self.after(0, lambda: messagebox.showinfo("نجح", message))

    def show_error_dialog(self, message):
        """عرض رسالة خطأ في الخيط الرئيسي."""
        self.after(0, lambda: messagebox.showerror("خطأ", message))
