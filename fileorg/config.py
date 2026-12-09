# -*- coding: utf-8 -*-
"""تصنيفات الملفات وإعدادات المشروع.

التصنيفات هنا بيانات، مش كود. عشان كده تقدر تغيّرها من ملف JSON
من غير ما تلمس بايثون خالص.
"""

import json
from pathlib import Path

# كل تصنيف وامتداداته. أي امتداد مش موجود بيروح لـ "أخرى".
DEFAULT_CATEGORIES = {
    "صور": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".svg", ".bmp"],
    "مستندات": [".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt",
                ".xls", ".xlsx", ".csv", ".ppt", ".pptx"],
    "فيديو": [".mp4", ".mov", ".mkv", ".avi", ".webm", ".flv"],
    "صوت": [".mp3", ".wav", ".m4a", ".ogg", ".flac"],
    "أرشيف": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
    "كود": [".py", ".js", ".ts", ".html", ".css", ".json", ".yml", ".yaml",
            ".sh", ".sql", ".java", ".c", ".cpp"],
    "برامج": [".exe", ".msi", ".dmg", ".deb", ".apk", ".iso"],
    "أخرى": [],
}

# ملفات بنتجاهلها دايمًا: ملفات النظام المخفية وملف سجل التراجع بتاعنا.
IGNORED_NAMES = {"undo_log.json", ".DS_Store", "Thumbs.db", "desktop.ini"}


def load_categories(path=None):
    """بترجع التصنيفات الافتراضية، أو من ملف JSON لو المستخدم عنده واحد.

    شكل الملف:
        {"صور": [".jpg", ".png"], "مستندات": [".pdf"]}
    """
    if not path:
        return DEFAULT_CATEGORIES

    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"ملف الإعدادات مش موجود: {path}")

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("ملف الإعدادات لازم يكون قاموس: اسم التصنيف -> قائمة امتدادات")

    categories = {}
    for name, extensions in data.items():
        categories[name] = [ext.lower() for ext in extensions]

    # لازم يكون فيه تصنيف "أخرى" كملجأ أخير.
    categories.setdefault("أخرى", [])
    return categories


def category_for(path, categories=None):
    """بترجّع اسم التصنيف اللي الملف بينتمي له حسب امتداده."""
    categories = categories or DEFAULT_CATEGORIES
    extension = Path(path).suffix.lower()

    for name, extensions in categories.items():
        if extension in extensions:
            return name

    return "أخرى"
