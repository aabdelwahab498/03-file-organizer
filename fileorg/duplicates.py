# -*- coding: utf-8 -*-
"""كشف الملفات المكرّرة بالبصمة (hash).

بنقارن الحجم الأول (رخيص)، وبعدين البصمة SHA-256 للملفات اللي
نفس الحجم بس. كده مش بنقرا كل الملفات من غير لزوم.
"""

import hashlib
from collections import defaultdict
from pathlib import Path

from .config import IGNORED_NAMES
from .utils import is_hidden

CHUNK_SIZE = 65536  # 64 كيلوبايت في كل قراءة


def file_hash(path, chunk_size=CHUNK_SIZE):
    """بترجّع بصمة SHA-256 للملف."""
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        while True:
            chunk = file.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(directory, min_size=1):
    """بترجّع قائمة مجموعات، كل مجموعة فيها ملفات متطابقة.

    بترجّع: list[list[Path]] — كل مجموعة فيها ملفين أو أكتر.
    """
    directory = Path(directory).expanduser().resolve()
    if not directory.is_dir():
        raise NotADirectoryError(f"ده مش فولدر: {directory}")

    by_size = defaultdict(list)
    for path in sorted(directory.iterdir()):
        if path.is_dir() or is_hidden(path, IGNORED_NAMES):
            continue
        size = path.stat().st_size
        if size >= min_size:
            by_size[size].append(path)

    groups = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue

        by_hash = defaultdict(list)
        for path in paths:
            by_hash[file_hash(path)].append(path)

        for same in by_hash.values():
            if len(same) > 1:
                groups.append(sorted(same))

    return groups


def delete_duplicates(groups, keep="first", trash_dir=None):
    """بتحذف النسخ المكرّرة وتسيب نسخة واحدة.

    keep="first" -> تسيب أول ملف في كل مجموعة.
    لو trash_dir متحدد، الملفات بتتنقل هناك بدل الحذف النهائي.
    بترجّع قائمة المسارات اللي اتشالت.
    """
    removed = []
    for group in groups:
        keep_index = 0 if keep == "first" else len(group) - 1
        for index, path in enumerate(group):
            if index == keep_index:
                continue

            if trash_dir:
                trash = Path(trash_dir)
                trash.mkdir(parents=True, exist_ok=True)
                target = trash / Path(path).name
                counter = 1
                while target.exists():
                    target = trash / f"{Path(path).stem} ({counter}){Path(path).suffix}"
                    counter += 1
                path.rename(target)
            else:
                path.unlink()

            removed.append(path)

    return removed
