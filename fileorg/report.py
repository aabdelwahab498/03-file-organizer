# -*- coding: utf-8 -*-
"""التقارير: إحصائيات الفولدر، تقرير Markdown، وتقرير CSV.

التقرير بيقولك الفولدر فيه إيه: كام ملف، كام ميجا، أكبر الملفات،
والملفات اللي ليها نفس النوع. ده اللي بتحتاجه قبل ما تنظّم أي حاجة.
"""

import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from .config import IGNORED_NAMES, category_for
from .utils import human_size, is_hidden


def scan(directory):
    """بتمشي على الفولدر وترجّع بيانات كل ملف (من غير الفولدرات الفرعية)."""
    directory = Path(directory).expanduser().resolve()
    if not directory.is_dir():
        raise NotADirectoryError(f"ده مش فولدر: {directory}")

    files = []
    for path in sorted(directory.iterdir()):
        if path.is_dir() or is_hidden(path, IGNORED_NAMES):
            continue
        stat = path.stat()
        files.append({
            "name": path.name,
            "path": str(path),
            "size": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime),
            "category": category_for(path),
        })
    return files


def build_report(directory):
    """بتبني تقرير كامل: إجماليات، تصنيفات، وأكبر الملفات."""
    files = scan(directory)
    total_size = sum(file["size"] for file in files)

    by_category = defaultdict(lambda: {"count": 0, "size": 0})
    for file in files:
        entry = by_category[file["category"]]
        entry["count"] += 1
        entry["size"] += file["size"]

    largest = sorted(files, key=lambda file: file["size"], reverse=True)[:10]

    return {
        "directory": str(Path(directory).expanduser().resolve()),
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "file_count": len(files),
        "total_size": total_size,
        "total_size_human": human_size(total_size),
        "by_category": dict(by_category),
        "largest": largest,
        "files": files,
    }


def report_to_markdown(report):
    """بتحوّل التقرير لنص Markdown جاهز للعرض أو الحفظ."""
    lines = []
    lines.append("# تقرير الفولدر")
    lines.append("")
    lines.append(f"- **الفولدر:** `{report['directory']}`")
    lines.append(f"- **وقت التقرير:** {report['generated_at']}")
    lines.append(f"- **عدد الملفات:** {report['file_count']}")
    lines.append(f"- **الحجم الكلي:** {report['total_size_human']}")
    lines.append("")

    lines.append("## الملفات حسب النوع")
    lines.append("")
    lines.append("| النوع | عدد الملفات | الحجم |")
    lines.append("|---|---|---|")

    categories = sorted(report["by_category"].items(),
                        key=lambda item: item[1]["size"], reverse=True)
    for name, data in categories:
        lines.append(f"| {name} | {data['count']} | {human_size(data['size'])} |")

    lines.append("")
    lines.append("## أكبر 10 ملفات")
    lines.append("")
    lines.append("| الملف | الحجم | النوع |")
    lines.append("|---|---|---|")
    for file in report["largest"]:
        lines.append(f"| {file['name']} | {human_size(file['size'])} | {file['category']} |")

    lines.append("")
    return "\n".join(lines)


def write_markdown(report, path):
    """بتحفظ التقرير في ملف Markdown."""
    Path(path).write_text(report_to_markdown(report), encoding="utf-8")
    return Path(path)


def write_csv(report, path):
    """بتحفظ بيانات كل ملف في CSV، يتفتح في Excel."""
    path = Path(path)
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["الاسم", "المسار", "الحجم بالبايت", "الحجم", "النوع", "آخر تعديل"])
        for entry in report["files"]:
            writer.writerow([
                entry["name"],
                entry["path"],
                entry["size"],
                human_size(entry["size"]),
                entry["category"],
                entry["modified"].strftime("%Y-%m-%d %H:%M"),
            ])
    return path
