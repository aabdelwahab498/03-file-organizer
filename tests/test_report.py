# -*- coding: utf-8 -*-
"""اختبارات التقارير: العد، الأحجام، Markdown و CSV."""

from pathlib import Path

from fileorg.report import build_report, report_to_markdown, scan, write_csv, write_markdown


def make_file(folder, name, size):
    path = Path(folder) / name
    path.write_bytes(b"x" * size)
    return path


def test_scan_counts_files(tmp_path):
    make_file(tmp_path, "a.jpg", 10)
    make_file(tmp_path, "b.pdf", 20)

    files = scan(tmp_path)

    assert len(files) == 2


def test_report_totals(tmp_path):
    make_file(tmp_path, "a.jpg", 10)
    make_file(tmp_path, "b.pdf", 20)

    report = build_report(tmp_path)

    assert report["file_count"] == 2
    assert report["total_size"] == 30
    assert report["by_category"]["صور"]["count"] == 1
    assert report["by_category"]["مستندات"]["size"] == 20


def test_largest_files_sorted(tmp_path):
    make_file(tmp_path, "صغير.txt", 5)
    make_file(tmp_path, "كبير.txt", 5000)

    report = build_report(tmp_path)

    assert report["largest"][0]["name"] == "كبير.txt"


def test_markdown_contains_totals(tmp_path):
    make_file(tmp_path, "a.jpg", 10)
    report = build_report(tmp_path)

    text = report_to_markdown(report)

    assert "تقرير الفولدر" in text
    assert "عدد الملفات" in text


def test_write_markdown_and_csv(tmp_path):
    make_file(tmp_path, "a.jpg", 10)
    report = build_report(tmp_path)

    md = write_markdown(report, tmp_path / "report.md")
    csv_path = write_csv(report, tmp_path / "report.csv")

    assert md.exists()
    assert "صور" in md.read_text(encoding="utf-8")
    assert "a.jpg" in csv_path.read_text(encoding="utf-8-sig")
