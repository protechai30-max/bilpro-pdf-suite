"""تبويب: المسح الضوئي.

يدعم طريقتين:
1. TWAIN (الماسحات الاحترافية) - عبر مكتبة twain
2. WIA (Windows Image Acquisition) - عبر pywin32 - يأتي مع Windows

يحفظ نتيجة المسح كصور أو يدمجها مباشرة في PDF.
"""
import os
import platform
import tempfile
import tkinter as tk
from tkinter import ttk

from tabs.base_tab import BaseTab
from utils.ui_helpers import BilproButton, Colors, FileSelector


class ScanTab(BaseTab):
    TITLE = "المسح الضوئي"
    SUBTITLE = "استورد صوراً مباشرةً من الماسح الضوئي وأحفظها كـ PDF أو صور"
    ICON = "📷"
    EXECUTE_BUTTON_TEXT = "📷 ابدأ المسح"

    def build_content(self):
        # تحقق من النظام
        if platform.system() != "Windows":
            warning = tk.Label(
                self.content_frame,
                text="⚠️ هذه الميزة تعمل فقط على Windows",
                bg=Colors.WARNING, fg="white",
                font=("Segoe UI", 11, "bold"),
                padx=14, pady=8,
            )
            warning.pack(fill="x", pady=(0, 14))

        # API المستخدم
        api_frame = tk.LabelFrame(
            self.content_frame, text=" 🔌 واجهة الماسح ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            padx=14, pady=10,
        )
        api_frame.pack(fill="x", pady=(0, 14))

        self.api_var = tk.StringVar(value="twain")
        tk.Radiobutton(
            api_frame,
            text="🎯 TWAIN (للماسحات الاحترافية - يفتح حوار الإعدادات)",
            variable=self.api_var, value="twain",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            selectcolor=Colors.BG_PRIMARY,
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=2)

        tk.Radiobutton(
            api_frame,
            text="⚡ WIA (الافتراضي في Windows - أبسط وأسرع)",
            variable=self.api_var, value="wia",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            selectcolor=Colors.BG_PRIMARY,
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=2)

        # إعدادات المسح
        settings_frame = tk.LabelFrame(
            self.content_frame, text=" ⚙️ إعدادات المسح ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            padx=14, pady=10,
        )
        settings_frame.pack(fill="x", pady=(0, 14))

        # DPI
        dpi_row = tk.Frame(settings_frame, bg=Colors.BG_SECONDARY)
        dpi_row.pack(fill="x", pady=2)
        tk.Label(
            dpi_row, text="🔍 الدقة (DPI):",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10), width=18, anchor="e",
        ).pack(side="left")
        self.dpi_var = tk.IntVar(value=300)
        ttk.Combobox(
            dpi_row, textvariable=self.dpi_var,
            values=[75, 150, 200, 300, 600],
            state="readonly", font=("Segoe UI", 10),
        ).pack(side="left", padx=(8, 0))

        # الألوان
        color_row = tk.Frame(settings_frame, bg=Colors.BG_SECONDARY)
        color_row.pack(fill="x", pady=2)
        tk.Label(
            color_row, text="🎨 نمط الألوان:",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10), width=18, anchor="e",
        ).pack(side="left")
        self.color_var = tk.StringVar(value="color")
        ttk.Combobox(
            color_row, textvariable=self.color_var,
            values=["color", "gray", "blackwhite"],
            state="readonly", font=("Segoe UI", 10),
        ).pack(side="left", padx=(8, 0))

        # عدد الصفحات
        pages_row = tk.Frame(settings_frame, bg=Colors.BG_SECONDARY)
        pages_row.pack(fill="x", pady=2)
        tk.Label(
            pages_row, text="📄 عدد الصفحات:",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10), width=18, anchor="e",
        ).pack(side="left")
        self.pages_var = tk.IntVar(value=1)
        tk.Spinbox(
            pages_row, from_=1, to=999, textvariable=self.pages_var,
            font=("Segoe UI", 10), width=8,
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_PRIMARY,
            buttonbackground=Colors.BG_TERTIARY,
            borderwidth=0, highlightthickness=0,
        ).pack(side="left", padx=(8, 0), ipady=3)

        # نوع الإخراج
        output_frame = tk.LabelFrame(
            self.content_frame, text=" 📤 نوع الإخراج ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            padx=14, pady=10,
        )
        output_frame.pack(fill="x", pady=(0, 14))

        self.output_type_var = tk.StringVar(value="pdf")
        tk.Radiobutton(
            output_frame, text="📑 ملف PDF واحد",
            variable=self.output_type_var, value="pdf",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            selectcolor=Colors.BG_PRIMARY,
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=2)

        tk.Radiobutton(
            output_frame, text="🖼️ صور JPG منفصلة",
            variable=self.output_type_var, value="images",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            selectcolor=Colors.BG_PRIMARY,
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=2)

        # مكان الحفظ
        self.output_selector = FileSelector(
            self.content_frame,
            label_text="📁 مجلد/ملف الحفظ:",
            button_text="اختر",
            mode="folder",
        )
        self.output_selector.pack(fill="x")

    def validate(self):
        if platform.system() != "Windows":
            return "هذه الميزة تعمل فقط على Windows"
        if not self.output_selector.get_file():
            return "اختر مجلد/مكان الحفظ"
        return None

    def execute(self):
        api = self.api_var.get()
        try:
            if api == "twain":
                images = self._scan_twain()
            else:
                images = self._scan_wia()
        except ImportError as e:
            self.show_error_dialog(
                f"المكتبة المطلوبة غير مثبتة: {e}\n\n"
                "للتثبيت:\n"
                "- TWAIN: pip install python-twain\n"
                "- WIA: pip install pywin32"
            )
            return
        except Exception as e:
            self.show_error_dialog(
                f"فشل المسح:\n{e}\n\n"
                "تأكد من:\n"
                "1. الماسح موصول ومُشغّل\n"
                "2. تعريفات الماسح مثبتة"
            )
            return

        if not images:
            self.set_status("لم يتم مسح أي صور", Colors.WARNING)
            return

        # حفظ النتائج
        self._save_results(images)

    def _scan_twain(self):
        """مسح عبر TWAIN."""
        import twain

        sm = twain.SourceManager(0)
        try:
            src = sm.OpenSource()
            if not src:
                raise RuntimeError("لم يتم اختيار ماسح")

            try:
                # ضبط الإعدادات
                dpi = self.dpi_var.get()
                src.SetCapability(twain.ICAP_XRESOLUTION, twain.TWTY_FIX32, float(dpi))
                src.SetCapability(twain.ICAP_YRESOLUTION, twain.TWTY_FIX32, float(dpi))

                color_map = {
                    "color": twain.TWPT_RGB,
                    "gray": twain.TWPT_GRAY,
                    "blackwhite": twain.TWPT_BW,
                }
                src.SetCapability(
                    twain.ICAP_PIXELTYPE, twain.TWTY_UINT16,
                    color_map.get(self.color_var.get(), twain.TWPT_RGB),
                )

                src.RequestAcquire(0, 0)
                images = []
                pages = self.pages_var.get()

                for i in range(pages):
                    self.working(f"مسح الصفحة {i + 1}/{pages}")
                    info = src.GetImageInfo()
                    handle = src.XferImageNatively()[0]
                    image_path = os.path.join(
                        tempfile.gettempdir(),
                        f"bilpro_scan_{i + 1}.bmp",
                    )
                    twain.DIBToBMFile(handle, image_path)
                    images.append(image_path)
                    self.set_progress(i + 1, pages)

                return images
            finally:
                src.destroy()
        finally:
            sm.destroy()

    def _scan_wia(self):
        """مسح عبر WIA (الافتراضي في Windows)."""
        import win32com.client
        from PIL import Image

        device_manager = win32com.client.Dispatch("WIA.DeviceManager")
        if device_manager.DeviceInfos.Count < 1:
            raise RuntimeError("لم يتم العثور على أي ماسح متصل")

        # عرض حوار اختيار الماسح
        cdialog = win32com.client.Dispatch("WIA.CommonDialog")
        device = cdialog.ShowSelectDevice()
        if not device:
            raise RuntimeError("لم يتم اختيار ماسح")

        images = []
        pages = self.pages_var.get()

        for i in range(pages):
            self.working(f"مسح الصفحة {i + 1}/{pages}")

            item = device.Items[1]
            # ضبط الدقة
            dpi = self.dpi_var.get()
            for prop in item.Properties:
                if prop.Name == "Horizontal Resolution":
                    prop.Value = dpi
                elif prop.Name == "Vertical Resolution":
                    prop.Value = dpi
                elif prop.Name == "Current Intent":
                    intent_map = {"color": 1, "gray": 2, "blackwhite": 4}
                    prop.Value = intent_map.get(self.color_var.get(), 1)

            image = item.Transfer()
            image_path = os.path.join(
                tempfile.gettempdir(),
                f"bilpro_scan_{i + 1}.jpg",
            )
            image.SaveFile(image_path)
            images.append(image_path)
            self.set_progress(i + 1, pages)

        return images

    def _save_results(self, image_paths):
        """حفظ النتائج كـ PDF أو صور."""
        output_dir = self.output_selector.get_file()

        if self.output_type_var.get() == "pdf":
            # دمج في PDF
            self.working("جاري إنشاء PDF...")
            import img2pdf

            output_path = os.path.join(output_dir, "scanned_document.pdf")
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(image_paths))

            # حذف الصور المؤقتة
            for img in image_paths:
                try:
                    os.remove(img)
                except OSError:
                    pass

            self.success(f"✅ تم إنشاء PDF بـ {len(image_paths)} صفحة")
            self.show_success_dialog(f"تم الحفظ:\n{output_path}")
        else:
            # نسخ الصور
            import shutil
            for i, src in enumerate(image_paths, 1):
                ext = os.path.splitext(src)[1] or ".jpg"
                dst = os.path.join(output_dir, f"scan_{i:03d}{ext}")
                shutil.move(src, dst)

            self.success(f"✅ تم حفظ {len(image_paths)} صورة")
            self.show_success_dialog(
                f"تم حفظ {len(image_paths)} صورة في:\n{output_dir}"
            )
