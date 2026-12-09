# -*- coding: utf-8 -*-
"""أدوات صغيرة بتتكرر في أكتر من ملف."""

import os
from pathlib import Path

UNITS = ["B", "KB", "MB", "GB", "TB"]


def human_size(num_bytes):
    """بتحوّل حجم بالبايت لنص مقروء، زي 1.5 MB."""
    size = float(num_bytes)
    for unit in UNITS:
        if size < 1024 or unit == UNITS[-1]:
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024


def unique_path(path):
    """بترجّع مسار مش مستخدم. لو الاسم موجود بتضيف رقم: file (1).txt."""
    path = Path(path)
    if not path.exists():
        return path

    folder = path.parent
    stem = path.stem
    suffix = path.suffix

    counter = 1
    while True:
        candidate = folder / f"{stem} ({counter}){suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def is_hidden(path, ignored_names):
    """بتقول هل الملف مخفي أو من الملفات اللي بنتجاهلها."""
    name = Path(path).name
    if name in ignored_names:
        return True
    if name.startswith("."):
        return True
    # على ويندوز، الملفات المخفية ليها خاصية خاصة.
    if os.name == "nt":
        try:
            attrs = os.stat(path).st_file_attributes
            return bool(attrs & 0x2)  # FILE_ATTRIBUTE_HIDDEN
        except (AttributeError, OSError):
            return False
    return False
