# -*- coding: utf-8 -*-
"""أوامر التيرمنال.

ده الملف اللي بيشتغل لما تكتب:
    python -m fileorg plan ~/Downloads

كل أمر ليه دالة، و argparse بيوصّل الاختيارات للدالة الصح.
"""

import argparse
import sys
from pathlib import Path

from . import __version__
from .config import load_categories
from .duplicates import delete_duplicates, find_duplicates
from .organizer import LOG_NAME, apply_moves, load_log, plan_moves, undo
from .report import build_report, write_csv, write_markdown
from .utils import human_size

# مكتبة rich اختيارية: لو مش متثبتة بنطبع نص عادي.
try:
    from rich.console import Console
    from rich.table import Table

    console = Console()
    HAS_RICH = True
except ImportError:
    console = None
    HAS_RICH = False


def show_table(title, columns, rows):
    """بتعرض جدول بـ rich لو موجودة، وإلا نص عادي."""
    if HAS_RICH:
        table = Table(title=title)
        for column in columns:
            table.add_column(column, justify="right")
        for row in rows:
            table.add_row(*[str(cell) for cell in row])
        console.print(table)
        return

    print(f"\n== {title} ==")
    print(" | ".join(columns))
    print("-" * 50)
    for row in rows:
        print(" | ".join(str(cell) for cell in row))


def cmd_plan(args):
    """بتبني الخطة وتعرضها من غير ما تحرّك حاجة."""
    categories = load_categories(args.config)
    moves = plan_moves(args.directory, mode=args.mode, categories=categories)

    if not moves:
        print("مفيش ملفات محتاجة تنظيم في الفولدر ده.")
        return 0

    rows = [(Path(move.source).name, move.category) for move in moves]
    show_table(f"خطة التنظيم — عدد الملفات: {len(moves)}", ["الملف", "هيروح لـ"], rows)
    print("\nدي خطة بس، مفيش حاجة اتحركت. عشان تنفّذها:")
    print(f"  python -m fileorg organize {args.directory} --apply")
    return 0


def cmd_organize(args):
    """بتنفّذ التنظيم. من غير --apply بتبقى خطة بس."""
    categories = load_categories(args.config)
    moves = plan_moves(args.directory, mode=args.mode, categories=categories)

    if not moves:
        print("مفيش ملفات محتاجة تنظيم.")
        return 0

    if not args.apply:
        rows = [(Path(move.source).name, move.category) for move in moves]
        show_table(f"خطة التنظيم — عدد الملفات: {len(moves)}", ["الملف", "هيروح لـ"], rows)
        print("\nمفيش حاجة اتحركت. ضيف --apply عشان تنفّذ.")
        return 0

    log_path = Path(args.log) if args.log else Path(args.directory) / LOG_NAME
    done = apply_moves(moves, log_path=log_path)

    print(f"✅ عدد الملفات اللي اتنقلت: {len(done)}")
    print(f"💾 سجل التراجع: {log_path}")
    print("لو عايز ترجّع كل حاجة: python -m fileorg undo --log " + str(log_path))
    return 0


def cmd_undo(args):
    """بترجّع الملفات لمكانها من سجل التراجع."""
    log_path = Path(args.log)
    if not log_path.exists():
        print(f"مفيش سجل تراجع في: {log_path}")
        return 1

    restored, failed = undo(log_path)

    print(f"↩️  عدد الملفات اللي رجعت: {len(restored)}")
    for source, reason in failed:
        print(f"⚠️  {source}: {reason}")
    return 0


def cmd_report(args):
    """بتطلع تقرير الفولدر، وتقدر تحفظه Markdown و CSV."""
    report = build_report(args.directory)

    rows = [
        (name, data["count"], human_size(data["size"]))
        for name, data in sorted(report["by_category"].items(),
                                 key=lambda item: item[1]["size"], reverse=True)
    ]
    show_table(f"تقرير: {report['directory']}", ["النوع", "عدد", "الحجم"], rows)
    print(f"\nإجمالي: {report['file_count']} ملف — {report['total_size_human']}")

    if args.md:
        path = write_markdown(report, args.md)
        print(f"📄 تقرير Markdown: {path}")
    if args.csv:
        path = write_csv(report, args.csv)
        print(f"📊 تقرير CSV: {path}")

    return 0


def cmd_duplicates(args):
    """بتلاقي الملفات المكرّرة، ولو عايز بتحذف النسخ الزيادة."""
    groups = find_duplicates(args.directory)

    if not groups:
        print("مفيش ملفات مكرّرة.")
        return 0

    wasted = 0
    rows = []
    for index, group in enumerate(groups, start=1):
        size = group[0].stat().st_size
        wasted += size * (len(group) - 1)
        rows.append((index, group[0].name, len(group), human_size(size)))

    show_table(f"مجموعات مكرّرة ({len(groups)})",
               ["#", "الملف", "عدد النسخ", "الحجم"], rows)
    print(f"\nمساحة ممكن تتوفر: {human_size(wasted)}")

    if args.delete:
        removed = delete_duplicates(groups, trash_dir=args.trash)
        print(f"🗑️  عدد الملفات المكررة اللي اتشالت: {len(removed)}")
    else:
        print("\nمفيش حاجة اتشالت. عشان تشيل النسخ الزيادة ضيف --delete")

    return 0


def build_parser():
    """بتبني الأوامر والاختيارات."""
    parser = argparse.ArgumentParser(
        prog="fileorg",
        description="منظّم الملفات والتقارير — المشروع التالت من كورس Python من الصفر",
    )
    parser.add_argument("--version", action="version", version=f"fileorg {__version__}")

    subparsers = parser.add_subparsers(dest="command", required=True)

    # plan
    plan = subparsers.add_parser("plan", help="اعرض خطة التنظيم من غير تنفيذ")
    plan.add_argument("directory", help="الفولدر اللي عايز تنظّمه")
    plan.add_argument("--mode", choices=["type", "date"], default="type",
                      help="type: فولدر لكل نوع، date: فولدر لكل سنة/شهر")
    plan.add_argument("--config", help="ملف JSON بتصنيفاتك")
    plan.set_defaults(func=cmd_plan)

    # organize
    organize = subparsers.add_parser("organize", help="نظّم الملفات (خطة بس من غير --apply)")
    organize.add_argument("directory", help="الفولدر اللي عايز تنظّمه")
    organize.add_argument("--apply", action="store_true", help="نفّذ النقل فعلًا")
    organize.add_argument("--mode", choices=["type", "date"], default="type")
    organize.add_argument("--config", help="ملف JSON بتصنيفاتك")
    organize.add_argument("--log", help="مسار سجل التراجع")
    organize.set_defaults(func=cmd_organize)

    # undo
    undo_parser = subparsers.add_parser("undo", help="رجّع الملفات لمكانها")
    undo_parser.add_argument("--log", required=True, help="مسار سجل التراجع")
    undo_parser.set_defaults(func=cmd_undo)

    # report
    report = subparsers.add_parser("report", help="تقرير عن الفولدر")
    report.add_argument("directory", help="الفولدر اللي عايز تقرير عنه")
    report.add_argument("--md", help="احفظ التقرير Markdown في المسار ده")
    report.add_argument("--csv", help="احفظ بيانات الملفات CSV في المسار ده")
    report.set_defaults(func=cmd_report)

    # duplicates
    duplicates = subparsers.add_parser("duplicates", help="الملفات المكرّرة")
    duplicates.add_argument("directory", help="الفولدر اللي تدوّر فيه")
    duplicates.add_argument("--delete", action="store_true", help="اشيل النسخ الزيادة")
    duplicates.add_argument("--trash", help="انقل المكرر هنا بدل الحذف النهائي")
    duplicates.set_defaults(func=cmd_duplicates)

    return parser


def main(argv=None):
    """نقطة البداية: بنقرا الأمر وننفّذه."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        return args.func(args)
    except (FileNotFoundError, NotADirectoryError, ValueError) as error:
        print(f"⚠️  {error}", file=sys.stderr)
        return 1
