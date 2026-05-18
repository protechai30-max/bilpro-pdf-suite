# 🎯 BILPRO PDF SUITE

> برنامج شامل لمعالجة ملفات PDF بواجهة عربية احترافية

![BILPRO](bilpro_logo.png)

---

## ✨ الميزات (9 أدوات في برنامج واحد)

| # | الأداة | الوصف |
|---|--------|--------|
| 📄 | **PDF → Word** | تحويل ذكي مع معالجة تلقائية للنص العربي |
| 📑 | **Word → PDF** | تحويل عالي الجودة عبر Microsoft Word |
| 🔗 | **دمج PDF** | دمج عدة ملفات في ملف واحد مع إعادة الترتيب |
| ✂️ | **تقسيم PDF** | 3 طرق: لكل صفحة / نطاقات / قطع N صفحة |
| 🔃 | **تدوير الصفحات** | 90°/180°/270° لصفحات محددة أو الكل |
| 🖼️ | **صور → PDF** | تحويل صور إلى PDF بجودة أصلية |
| ✏️ | **تعديل PDF** | إضافة نص، علامة مائية، تغطية، صفحات فارغة |
| 📷 | **مسح ضوئي** | TWAIN/WIA - حفظ كـ PDF أو صور |
| 🖨️ | **طباعة** | طباعة مباشرة من البرنامج |

---

## 🏗️ بنية المشروع

```
bilpro/
├── main.py                    # نقطة الدخول الرئيسية
├── bilpro.ico                 # أيقونة البرنامج
├── bilpro_logo.png            # الشعار
├── requirements.txt           # المكتبات المطلوبة
├── .gitignore
├── .github/
│   └── workflows/
│       └── build.yml          # GitHub Actions لبناء EXE
├── tabs/                      # تبويبات البرنامج
│   ├── __init__.py
│   ├── base_tab.py            # القاعدة المشتركة
│   ├── pdf_to_word.py
│   ├── word_to_pdf.py
│   ├── merge_pdf.py
│   ├── split_pdf.py
│   ├── rotate_pdf.py
│   ├── images_to_pdf.py
│   ├── edit_pdf.py
│   ├── scan.py
│   └── print_files.py
└── utils/                     # وحدات مساعدة
    ├── __init__.py
    ├── arabic_normalize.py    # معالجة النص العربي
    └── ui_helpers.py          # مكونات الواجهة
```

---

## 🚀 طريقة 1: بناء EXE تلقائياً عبر GitHub (موصى به)

### 1️⃣ أنشئ حساب GitHub
🔗 https://github.com/signup (مجاني)

### 2️⃣ أنشئ مستودع جديد
- اضغط **➕** → **New repository**
- الاسم: `bilpro-pdf-suite`
- اختر **Public** ✅
- اضغط **Create repository**

### 3️⃣ ارفع المشروع
- اضغط **"Add file"** → **"Upload files"**
- اسحب **كل محتويات** مجلد `bilpro/` (وليس المجلد نفسه)
- ⚠️ مهم: تأكد أن المسار `.github/workflows/build.yml` تم رفعه (قد يحتاج رفع المجلدات يدوياً)
- اضغط **Commit changes**

### 4️⃣ راقب البناء
- تبويب **Actions** في الأعلى
- انتظر ~5-8 دقائق حتى تظهر ✅

### 5️⃣ حمّل EXE
- من قسم **Releases** على اليمين
- أو من **Actions** → **Artifacts**

---

## 💻 طريقة 2: تشغيل مباشر بدون EXE

```bash
# 1. ثبّت Python 3.10+
# https://www.python.org/downloads/

# 2. ادخل لمجلد المشروع
cd bilpro

# 3. ثبّت المكتبات
pip install -r requirements.txt

# 4. شغّل البرنامج
python main.py
```

---

## 🔨 طريقة 3: بناء EXE محلياً (Windows)

```cmd
pip install -r requirements.txt
pyinstaller --onefile --windowed --icon=bilpro.ico ^
  --add-data "bilpro.ico;." ^
  --add-data "tabs;tabs" ^
  --add-data "utils;utils" ^
  --name "BILPRO_PDF_Suite" ^
  main.py
```

سيظهر EXE في `dist/BILPRO_PDF_Suite.exe`.

---

## ⚠️ ملاحظات مهمة

### المتطلبات الإضافية حسب الميزة

| الميزة | المتطلب الإضافي |
|--------|----------------|
| **Word → PDF** | Microsoft Word مثبتاً (أو LibreOffice) |
| **OCR** | [Tesseract](https://github.com/UB-Mannheim/tesseract/wiki) مع اللغة العربية |
| **OCR + pdf2image** | [Poppler](https://github.com/oschwartz10612/poppler-windows/releases) |
| **مسح ضوئي TWAIN** | تعريفات الماسح TWAIN |
| **مسح ضوئي WIA** | يأتي مع Windows افتراضياً |
| **الطباعة** | Windows فقط |

### تحذير Windows Defender
عند تشغيل EXE لأول مرة، قد يظهر تحذير. هذا طبيعي لأن الملف غير موقّع رقمياً.
**الحل**: اضغط `More info` ثم `Run anyway`.

---

## 🛠️ معمارية البرنامج

البرنامج مبني بنمط **التبويبات المعزولة**:

- 🎯 كل تبويب فئة `Tab` منفصلة ترث من `BaseTab`
- 🧵 كل عملية تعمل في **خيط فرعي** (لا تجميد الواجهة)
- 🛡️ **معالجة شاملة للأخطاء** مع رسائل واضحة بالعربية
- 📊 **شريط تقدّم** موحد + رسائل حالة لكل عملية
- 🔄 **استيراد تدريجي** - فشل تبويب لا يعطّل البقية

---

## 📞 الدعم وحل المشكلات

### مشاكل شائعة

| المشكلة | الحل |
|---------|------|
| `ModuleNotFoundError` | `pip install -r requirements.txt` |
| النص العربي مكسور | فعّل خيار "معالجة النص العربي" |
| Word→PDF لا يعمل | ثبّت Microsoft Word أو LibreOffice |
| OCR لا يعمل | ثبّت Tesseract + اللغة العربية |
| الماسح لا يظهر | جرّب التبديل بين TWAIN/WIA |
| Defender يحذّر | طبيعي، اضغط "Run anyway" |

---

## 📄 الرخصة

MIT License - يمكنك استخدام البرنامج بحرية

---

**BILPRO © 2026** — صُنع بـ ❤️
