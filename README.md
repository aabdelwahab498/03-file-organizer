# منظّم الملفات والتقارير | File Organizer

أداة تيرمنال بتنظّم أي فولدر مليان ملفات: بتحط كل نوع في فولدره، أو ترتّب بالتاريخ، وبتطلعلك تقرير بكل اللي في الفولدر، وبتلاقي الملفات المكرّرة. والأهم: مفيش ملف بيتحرك قبل ما تشوف الخطة، وكل حركة ليها تراجع.

ده المشروع التالت من مشاريع كورس **Python من الصفر - كنز الفرعون**، وهدفه إنك تشتغل على حاجة حقيقية: حزمة بموديولات، بيئة افتراضية، مكتبة من pip، وأوامر بـ argparse.

## الأداة بتعمل إيه؟

1. **plan** — بتعرض خطة التنظيم من غير ما تحرّك أي ملف.
2. **organize** — بتنفّذ التنظيم، وبتكتب سجل تراجع.
3. **undo** — بترجّع كل الملفات لمكانها الأصلي.
4. **report** — تقرير بعدد الملفات والأحجام حسب النوع، وأكبر 10 ملفات، ويتحفظ Markdown و CSV.
5. **duplicates** — بتلاقي الملفات المتطابقة بالبصمة (SHA-256)، وتقدر تنقل الزيادة لمكان بدل الحذف.

التصنيفات: صور، مستندات، فيديو، صوت، أرشيف، كود، برامج، وأخرى. وتقدر تجيب تصنيفاتك من ملف JSON.

## المتطلبات

- Python 3.8 أو أحدث
- مكتبة `rich` (اختيارية، بس بتخلي الجداول أجمل). لو مش متثبتة الأداة بتشتغل عادي بنص بسيط.

## خطوات التشغيل

```bash
git clone https://github.com/aabdelwahab498/03-file-organizer.git
cd 03-file-organizer

# 1) بيئة افتراضية
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate           # Windows

# 2) المكتبات
pip install -r requirements.txt

# 3) ثبّت الأداة نفسها (اختياري بس مفيد)
pip install -e .
```

بعد `pip install -e .` تقدر تكتب `fileorg` بدل `python -m fileorg`.

## أمثلة

```bash
# اعرض الخطة بس
python -m fileorg plan ~/Downloads

# نظّم بالتاريخ بدل النوع
python -m fileorg plan ~/Downloads --mode date

# نفّذ التنظيم
python -m fileorg organize ~/Downloads --apply

# رجّع كل حاجة زي ما كانت
python -m fileorg undo --log ~/Downloads/undo_log.json

# تقرير + حفظه
python -m fileorg report ~/Downloads --md report.md --csv files.csv

# الملفات المكرّرة، ونقل الزيادة لمكان بدل الحذف
python -m fileorg duplicates ~/Downloads
python -m fileorg duplicates ~/Downloads --delete --trash ~/Downloads/_trash
```

## هيكل المشروع

```
├── fileorg/
│   ├── __init__.py     # تعريف الحزمة والإصدار
│   ├── __main__.py     # بيخلي python -m fileorg تشتغل
│   ├── cli.py          # الأوامر بـ argparse
│   ├── config.py       # التصنيفات وتحميلها من JSON
│   ├── organizer.py    # الخطة، النقل، التراجع
│   ├── report.py       # التقرير Markdown و CSV
│   ├── duplicates.py   # كشف المكرر بالبصمة
│   └── utils.py        # حجم مقروء، أسماء فريدة، ملفات مخفية
├── tests/
│   ├── test_organizer.py
│   ├── test_report.py
│   └── test_duplicates.py
├── pyproject.toml
├── requirements.txt
└── دليل-المشروع.pdf
```

## الاختبارات

```bash
pip install pytest
pytest
```

17 اختبار بيغطوا: إن الخطة مش بتحرك حاجة، التصنيف الصح لكل امتداد، النقل والتراجع، الأسماء المتكررة، تجاهل الملفات المخفية، وضع التاريخ، حساب الأحجام، والتقرير Markdown و CSV، وكشف المكرر والحذف الآمن.

## الأمان

- التنظيم مش بيتنفّذ غير بـ `--apply`.
- كل عملية بتنفّذها بتتكتب في `undo_log.json` قبل وأثناء النقل.
- الحذف بيروح لـ `_trash` لو استخدمت `--trash`، مش حذف نهائي.
- الملفات المخفية وملف السجل بيتجاهلوا.

## جرّب تعدّل

- ضيف تصنيف جديد في `DEFAULT_CATEGORIES`، أو حمّل تصنيفاتك من ملف JSON بـ `--config`.
- ضيف قاعدة "ملفات أكبر من 100 ميجا تروح فولدر كبير" في `plan_moves`.
- خلّي التراجع يدعم خطوات متعددة (كل تنفيذ ليه سجل بتاريخه).
- ضيف نسخة `watch` بتراقب الفولدر وتنظّم أول بأول بـ `watchdog`.

## الترخيص

MIT
