"""تبويب: تحويل الصور إلى PDF.

يدعم JPG, PNG, BMP, TIFF, GIF.
يستخدم img2pdf للحصول على أفضل جودة (lossless).
"""
import os
import tkinter as tk

from tabs.base_tab import BaseTab
from utils.ui_helpers import BilproButton, Colors, FileSelector


class ImagesToPDFTab(BaseTab):
    TITLE = "تحويل الصور إلى PDF"
    SUBTITLE = "حوّل عدة صور إلى ملف PDF واحد بترتيب تختاره"
    ICON = "🖼️"
    EXECUTE_BUTTON_TEXT = "🖼️ ابدأ التحويل"

    SUPPORTED_FORMATS = [
        ("All Images", "*.jpg *.jpeg *.png *.bmp *.tif *.tiff *.gif"),
        ("JPEG", "*.jpg *.jpeg"),
        ("PNG", "*.png"),
        ("BMP", "*.bmp"),
        ("TIFF", "*.tif *.tiff"),
    ]

    def build_content(self):
        # اختيار الصور
        self.images_selector = FileSelector(
            self.content_frame,
            label_text="📥 الصور (بالترتيب):",
            button_text="اختر صوراً",
            file_types=self.SUPPORTED_FORMATS,
            multiple=True,
            on_select=self._on_files_selected,
        )
        self.images_selector.pack(fill="x", pady=(0, 14))

        # قائمة الصور
        tk.Label(
            self.content_frame,
            text="🔢 ترتيب الصور (كل صورة ستكون صفحة):",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), anchor="w",
        ).pack(fill="x", pady=(0, 6))

        list_frame = tk.Frame(self.content_frame, bg=Colors.BG_SECONDARY)
        list_frame.pack(fill="both", expand=True, pady=(0, 10))

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.image_listbox = tk.Listbox(
            list_frame,
            bg=Colors.BG_TERTIARY, fg=Colors.TEXT_PRIMARY,
            selectbackground=Colors.BRAND, selectforeground="white",
            font=("Segoe UI", 10),
            yscrollcommand=scrollbar.set,
            height=7, borderwidth=0, highlightthickness=0,
        )
        self.image_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.image_listbox.yview)

        # أزرار التحكم
        buttons_frame = tk.Frame(self.content_frame, bg=Colors.BG_SECONDARY)
        buttons_frame.pack(fill="x", pady=(0, 14))

        BilproButton(buttons_frame, text="⬆️ أعلى", command=self._move_up,
                     style="secondary", font_size=10).pack(side="left", padx=(0, 5))
        BilproButton(buttons_frame, text="⬇️ أسفل", command=self._move_down,
                     style="secondary", font_size=10).pack(side="left", padx=5)
        BilproButton(buttons_frame, text="🗑️ حذف", command=self._remove,
                     style="danger", font_size=10).pack(side="left", padx=5)
        BilproButton(buttons_frame, text="🧹 مسح الكل", command=self._clear,
                     style="danger", font_size=10).pack(side="left", padx=5)

        # خيار جودة
        quality_frame = tk.LabelFrame(
            self.content_frame, text=" ⚙️ الخيارات ",
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), bd=1, relief="solid",
            padx=14, pady=10,
        )
        quality_frame.pack(fill="x", pady=(0, 14))

        self.lossless_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            quality_frame,
            text="🎯 جودة أصلية بدون ضغط (مستحسن)",
            variable=self.lossless_var,
            bg=Colors.BG_SECONDARY, fg=Colors.TEXT_PRIMARY,
            selectcolor=Colors.BG_PRIMARY,
            activebackground=Colors.BG_SECONDARY,
            activeforeground=Colors.TEXT_PRIMARY,
            font=("Segoe UI", 10),
        ).pack(anchor="w")

        # مكان الحفظ
        self.output_selector = FileSelector(
            self.content_frame,
            label_text="📤 احفظ PDF باسم:",
            button_text="اختر مكان الحفظ",
            file_types=[("PDF Files", "*.pdf")],
            mode="save",
        )
        self.output_selector.pack(fill="x")

    def _on_files_selected(self, files):
        for f in files:
            if f not in self._get_items():
                self.image_listbox.insert("end", f)

    def _get_items(self):
        return [self.image_listbox.get(i) for i in range(self.image_listbox.size())]

    def _move_up(self):
        idx = self.image_listbox.curselection()
        if not idx or idx[0] == 0:
            return
        i = idx[0]
        item = self.image_listbox.get(i)
        self.image_listbox.delete(i)
        self.image_listbox.insert(i - 1, item)
        self.image_listbox.selection_set(i - 1)

    def _move_down(self):
        idx = self.image_listbox.curselection()
        if not idx or idx[0] == self.image_listbox.size() - 1:
            return
        i = idx[0]
        item = self.image_listbox.get(i)
        self.image_listbox.delete(i)
        self.image_listbox.insert(i + 1, item)
        self.image_listbox.selection_set(i + 1)

    def _remove(self):
        idx = self.image_listbox.curselection()
        if idx:
            self.image_listbox.delete(idx[0])

    def _clear(self):
        self.image_listbox.delete(0, "end")
        self.images_selector.clear()

    def validate(self):
        if self.image_listbox.size() == 0:
            return "اختر صورة واحدة على الأقل"
        if not self.output_selector.get_file():
            return "اختر مكان حفظ ملف PDF"
        return None

    def execute(self):
        images = self._get_items()
        output_path = self.output_selector.get_file()
        if not output_path.lower().endswith(".pdf"):
            output_path += ".pdf"

        total = len(images)
        self.set_progress(0, total)

        if self.lossless_var.get():
            self._convert_with_img2pdf(images, output_path)
        else:
            self._convert_with_pil(images, output_path)

        size_kb = os.path.getsize(output_path) / 1024
        self.success(f"✅ تم إنشاء PDF ({total} صفحة، {size_kb:.1f} KB)")
        self.show_success_dialog(
            f"تم تحويل {total} صورة إلى PDF بنجاح!\n\n"
            f"الملف:\n{output_path}\n"
            f"الحجم: {size_kb:.1f} KB"
        )

    def _convert_with_img2pdf(self, images, output_path):
        """طريقة img2pdf - lossless وأفضل جودة."""
        import img2pdf
        from PIL import Image

        # img2pdf لا يدعم بعض الصيغ، نحوّلها أولاً لـ JPEG
        prepared = []
        temp_files = []
        for i, img_path in enumerate(images, 1):
            self.working(f"تحضير الصورة {i}/{len(images)}")
            try:
                with Image.open(img_path) as img:
                    # إذا كانت PNG مع شفافية أو RGBA، نحولها لـ JPEG
                    if img.mode in ("RGBA", "LA", "P"):
                        rgb_img = Image.new("RGB", img.size, (255, 255, 255))
                        if img.mode == "P":
                            img = img.convert("RGBA")
                        rgb_img.paste(img, mask=img.split()[-1] if img.mode == "RGBA" else None)
                        temp_path = img_path + ".tmp.jpg"
                        rgb_img.save(temp_path, "JPEG", quality=95)
                        prepared.append(temp_path)
                        temp_files.append(temp_path)
                    else:
                        prepared.append(img_path)
            except Exception:
                prepared.append(img_path)
            self.set_progress(i, len(images))

        self.working("جاري إنشاء PDF...")
        try:
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(prepared))
        finally:
            for tmp in temp_files:
                try:
                    os.remove(tmp)
                except OSError:
                    pass

    def _convert_with_pil(self, images, output_path):
        """طريقة PIL - مع ضغط (حجم أصغر، جودة أقل)."""
        from PIL import Image

        first = Image.open(images[0]).convert("RGB")
        rest = []
        for i, p in enumerate(images[1:], 2):
            self.working(f"تحويل الصورة {i}/{len(images)}")
            rest.append(Image.open(p).convert("RGB"))
            self.set_progress(i, len(images))

        first.save(output_path, save_all=True, append_images=rest, resolution=200.0)
