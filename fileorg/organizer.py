# -*- coding: utf-8 -*-
"""تنظيم الملفات: خطة أولًا، تنفيذ بعدين، وتراجع في أي وقت.

القاعدة الأساسية في المشروع ده: مفيش ملف بيتحرك قبل ما تشوف الخطة.
ده اللي بيفرق بين أداة تنفع وأداة بتخرب فولدرات الناس.
"""

import json
import shutil
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

from .config import IGNORED_NAMES, category_for, load_categories
from .utils import is_hidden, unique_path

LOG_NAME = "undo_log.json"


@dataclass
class Move:
    """نقلة واحدة: من فين، لفين، وليه (التصنيف أو التاريخ)."""

    source: str
    destination: str
    category: str

    def to_dict(self):
        return asdict(self)


def _date_folder(path):
    """بترجّع فولدر السنة/الشهر حسب تاريخ تعديل الملف."""
    timestamp = datetime.fromtimestamp(Path(path).stat().st_mtime)
    return f"{timestamp.year:04d}/{timestamp.month:02d}"


def plan_moves(directory, mode="type", categories=None):
    """بتبني خطة النقل من غير ما تحرّك أي ملف.

    mode = "type"  -> فولدر لكل نوع (صور، مستندات، ...)
    mode = "date"  -> فولدر لكل سنة/شهر حسب تاريخ تعديل الملف
    """
    directory = Path(directory).expanduser().resolve()
    if not directory.exists():
        raise FileNotFoundError(f"الفولدر مش موجود: {directory}")
    if not directory.is_dir():
        raise NotADirectoryError(f"ده مش فولدر: {directory}")

    categories = categories or load_categories()

    moves = []
    for path in sorted(directory.iterdir()):
        if path.is_dir() or is_hidden(path, IGNORED_NAMES):
            continue

        if mode == "type":
            folder_name = category_for(path, categories)
        elif mode == "date":
            folder_name = _date_folder(path)
        else:
            raise ValueError("الوضع لازم يكون type أو date")

        destination = unique_path(directory / folder_name / path.name)
        moves.append(Move(str(path), str(destination), folder_name))

    return moves


def apply_moves(moves, log_path=None):
    """بتنفّذ الخطة، وبترجّع سجل باللي اتحرك عشان تقدر ترجع.

    بنكتب السجل قبل النقل. لو النقل قطع في النص، عندك سجل بكل محاولة.
    """
    log_path = Path(log_path) if log_path else None
    done = []

    for move in moves:
        source = Path(move.source)
        destination = Path(move.destination)

        if not source.exists():
            continue

        destination.parent.mkdir(parents=True, exist_ok=True)
        # لو الاسم اتاخد في نفس اللحظة، بنجيب اسم تاني.
        destination = unique_path(destination)

        shutil.move(str(source), str(destination))
        done.append(Move(str(source), str(destination), move.category))

    if log_path:
        _write_log(log_path, done)

    return done


def _write_log(log_path, moves):
    """بيكتب سجل التراجع بصيغة JSON."""
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    data = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "moves": [move.to_dict() for move in moves],
    }
    with open(log_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def load_log(log_path):
    """بتقرا سجل التراجع."""
    with open(log_path, "r", encoding="utf-8") as file:
        return json.load(file)


def undo(log_path):
    """بترجّع الملفات لمكانها الأصلي من سجل التراجع.

    بترجّع (اللي رجع، اللي فشل). الفشل بيحصل لو الملف الأصلي
    اتمسح أو الاسم الأصلي بقى مشغول.
    """
    data = load_log(log_path)
    restored = []
    failed = []

    # بنمشي بالعكس، عشان آخر نقلة هي أول حاجة ترجع.
    for move in reversed(data.get("moves", [])):
        source = Path(move["destination"])
        destination = Path(move["source"])

        if not source.exists():
            failed.append((str(source), "الملف مش موجود في مكانه الجديد"))
            continue

        if destination.exists():
            failed.append((str(destination), "الاسم الأصلي بقى مشغول"))
            continue

        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source), str(destination))
        restored.append((str(source), str(destination)))

    return restored, failed
