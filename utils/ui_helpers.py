"""مكونات واجهة مستخدم مشتركة وثوابت التصميم.

يوفر:
- ألوان موحّدة (Dark Theme)
- أزرار مخصصة
- منتقي ملفات
- شريط حالة موحّد
"""
import tkinter as tk
from tkinter import ttk, filedialog
from typing import Callable, Optional


# ============================================================
#  لوحة الألوان - Dark Theme
# ============================================================
class Colors:
    # خلفيات
    BG_PRIMARY = "#0f172a"     # أغمق - الشريط الجانبي
    BG_SECONDARY = "#1e293b"   # ثانوي - المحتوى
    BG_TERTIARY = "#334155"    # حدود ومدخلات

    # نص
    TEXT_PRIMARY = "#f1f5f9"
    TEXT_SECONDARY = "#94a3b8"
    TEXT_MUTED = "#64748b"

    # ألوان مميزة
    BRAND = "#3b82f6"          # أزرق BILPRO
    BRAND_DARK = "#2563eb"
    SUCCESS = "#22c55e"
    SUCCESS_DARK = "#16a34a"
    WARNING = "#f97316"
    DANGER = "#ef4444"

    # حالات الأزرار
    BTN_HOVER = "#475569"


# ============================================================
#  زر مخصص بألوان BILPRO
# ============================================================
class BilproButton(tk.Button):
    """زر بتنسيق احترافي وحالات hover."""

    STYLES = {
        "primary": (Colors.BRAND, Colors.BRAND_DARK, "white"),
        "success": (Colors.SUCCESS, Colors.SUCCESS_DARK, "white"),
        "secondary": (Colors.BG_TERTIARY, Colors.BTN_HOVER, Colors.TEXT_PRIMARY),
        "danger": (Colors.DANGER, "#dc2626", "white"),
    }

    def __init__(self, parent, text="", command=None, style="primary",
                 width=None, font_size=11, **kwargs):
        bg, hover_bg, fg = self.STYLES.get(style, self.STYLES["primary"])

        super().__init__(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            font=("Segoe UI", font_size, "bold"),
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=8,
            borderwidth=0,
            activebackground=hover_bg,
            activeforeground=fg,
            **kwargs,
        )
        if width:
            self.config(width=width)

        self._bg = bg
        self._hover_bg = hover_bg
        self.bind("<Enter>", lambda e: self.config(bg=hover_bg))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))

    def disable(self):
        self.config(state="disabled", bg=Colors.BG_TERTIARY, fg=Colors.TEXT_MUTED)

    def enable(self):
        self.config(state="normal", bg=self._bg, fg="white")


# ============================================================
#  حقل اختيار ملفات
# ============================================================
class FileSelector(tk.Frame):
    """عنصر اختيار ملفات بزر + تسمية."""

    def __init__(self, parent, label_text, button_text="اختر",
                 file_types=None, multiple=False, mode="open",
                 on_select: Optional[Callable] = None, **kwargs):
        super().__init__(parent, bg=Colors.BG_SECONDARY, **kwargs)

        self.file_types = file_types or [("All Files", "*.*")]
        self.multiple = multiple
        self.mode = mode  # 'open' | 'save' | 'folder'
        self.on_select = on_select
        self.selected_files = []

        # الصف العلوي: تسمية + زر
        top_row = tk.Frame(self, bg=Colors.BG_SECONDARY)
        top_row.pack(fill="x", pady=(0, 6))

        tk.Label(
            top_row, text=label_text,
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        BilproButton(
            top_row, text=button_text, command=self._select,
            style="secondary", font_size=10,
        ).pack(side="right")

        # حقل عرض المسار
        self.path_label = tk.Label(
            self, text="(لم يتم الاختيار)",
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_SECONDARY,
            font=("Segoe UI", 9),
            anchor="w", padx=10, pady=6,
        )
        self.path_label.pack(fill="x")

    def _select(self):
        if self.mode == "folder":
            result = filedialog.askdirectory(title="اختر مجلداً")
            if result:
                self.selected_files = [result]
                self.path_label.config(text=result, fg=Colors.TEXT_PRIMARY)
        elif self.mode == "save":
            result = filedialog.asksaveasfilename(
                title="حفظ باسم",
                defaultextension=self.file_types[0][1].replace("*", ""),
                filetypes=self.file_types,
            )
            if result:
                self.selected_files = [result]
                self.path_label.config(text=result, fg=Colors.TEXT_PRIMARY)
        else:  # open
            if self.multiple:
                result = filedialog.askopenfilenames(
                    title="اختر الملفات", filetypes=self.file_types,
                )
                if result:
                    self.selected_files = list(result)
                    label_text = f"تم اختيار {len(result)} ملف"
                    if len(result) <= 2:
                        label_text = " | ".join([f.split("/")[-1] for f in result])
                    self.path_label.config(text=label_text, fg=Colors.TEXT_PRIMARY)
            else:
                result = filedialog.askopenfilename(
                    title="اختر ملفاً", filetypes=self.file_types,
                )
                if result:
                    self.selected_files = [result]
                    self.path_label.config(text=result, fg=Colors.TEXT_PRIMARY)

        if self.selected_files and self.on_select:
            self.on_select(self.selected_files)

    def get_files(self):
        return self.selected_files

    def get_file(self):
        return self.selected_files[0] if self.selected_files else None

    def clear(self):
        self.selected_files = []
        self.path_label.config(text="(لم يتم الاختيار)", fg=Colors.TEXT_SECONDARY)


# ============================================================
#  شريط تقدّم + حالة موحّد
# ============================================================
class StatusBar(tk.Frame):
    """شريط تقدّم مع رسالة حالة."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=Colors.BG_SECONDARY, **kwargs)

        # تنسيق شريط التقدّم
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Bilpro.Horizontal.TProgressbar",
            background=Colors.BRAND,
            troughcolor=Colors.BG_TERTIARY,
            bordercolor=Colors.BG_SECONDARY,
            lightcolor=Colors.BRAND,
            darkcolor=Colors.BRAND,
            thickness=10,
        )

        self.progress = ttk.Progressbar(
            self, mode="determinate",
            style="Bilpro.Horizontal.TProgressbar",
        )
        self.progress.pack(fill="x", pady=(0, 8))

        self.status_label = tk.Label(
            self, text="جاهز",
            bg=Colors.BG_SECONDARY, fg=Colors.SUCCESS,
            font=("Segoe UI", 10),
        )
        self.status_label.pack()

    def set_status(self, text, color=None):
        color = color or Colors.TEXT_SECONDARY
        self.status_label.config(text=text, fg=color)

    def set_progress(self, value, maximum=100):
        self.progress["maximum"] = maximum
        self.progress["value"] = value

    def reset(self):
        self.progress["value"] = 0
        self.set_status("جاهز", Colors.SUCCESS)

    def success(self, text="✅ اكتمل بنجاح"):
        self.set_status(text, Colors.SUCCESS)

    def error(self, text):
        self.set_status(f"❌ {text}", Colors.DANGER)

    def working(self, text):
        self.set_status(f"⏳ {text}", Colors.BRAND)


# ============================================================
#  عنوان قسم
# ============================================================
class SectionTitle(tk.Frame):
    """عنوان قسم مع وصف فرعي."""

    def __init__(self, parent, title, subtitle="", icon="", **kwargs):
        super().__init__(parent, bg=Colors.BG_SECONDARY, **kwargs)

        title_frame = tk.Frame(self, bg=Colors.BG_SECONDARY)
        title_frame.pack(fill="x")

        if icon:
            tk.Label(
                title_frame, text=icon,
                bg=Colors.BG_SECONDARY, fg=Colors.BRAND,
                font=("Segoe UI", 20),
            ).pack(side="left", padx=(0, 10))

        text_frame = tk.Frame(title_frame, bg=Colors.BG_SECONDARY)
        text_frame.pack(side="left", fill="x", expand=True)

        tk.Label(
            text_frame, text=title,
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 16, "bold"),
            anchor="w",
        ).pack(fill="x")

        if subtitle:
            tk.Label(
                text_frame, text=subtitle,
                bg=Colors.BG_SECONDARY, fg=Colors.TEXT_SECONDARY,
                font=("Segoe UI", 10),
                anchor="w",
            ).pack(fill="x")
