# -*- coding: utf-8 -*-
"""اختبارات التنظيم: الخطة، النقل، التراجع، والأسماء المتكررة."""

from pathlib import Path

from fileorg.organizer import apply_moves, plan_moves, undo


def make_file(folder, name, content="نص"):
    path = Path(folder) / name
    path.write_text(content, encoding="utf-8")
    return path


def test_plan_does_not_move_anything(tmp_path):
    make_file(tmp_path, "صورة.jpg")
    make_file(tmp_path, "تقرير.pdf")

    moves = plan_moves(tmp_path)

    assert len(moves) == 2
    assert (tmp_path / "صورة.jpg").exists()
    assert (tmp_path / "تقرير.pdf").exists()


def test_plan_puts_each_file_in_its_category(tmp_path):
    make_file(tmp_path, "صورة.jpg")
    make_file(tmp_path, "تقرير.pdf")
    make_file(tmp_path, "ملف.xyz")

    moves = {Path(move.source).name: move.category for move in plan_moves(tmp_path)}

    assert moves["صورة.jpg"] == "صور"
    assert moves["تقرير.pdf"] == "مستندات"
    assert moves["ملف.xyz"] == "أخرى"


def test_apply_moves_files_and_writes_log(tmp_path):
    make_file(tmp_path, "صورة.jpg")
    log_path = tmp_path / "undo_log.json"

    done = apply_moves(plan_moves(tmp_path), log_path=log_path)

    assert len(done) == 1
    assert (tmp_path / "صور" / "صورة.jpg").exists()
    assert not (tmp_path / "صورة.jpg").exists()
    assert log_path.exists()


def test_undo_restores_original_place(tmp_path):
    make_file(tmp_path, "صورة.jpg")
    log_path = tmp_path / "undo_log.json"
    apply_moves(plan_moves(tmp_path), log_path=log_path)

    restored, failed = undo(log_path)

    assert len(restored) == 1
    assert failed == []
    assert (tmp_path / "صورة.jpg").exists()


def test_name_collision_gets_number(tmp_path):
    (tmp_path / "صور").mkdir()
    make_file(tmp_path, "صورة.jpg", "الجديدة")
    make_file(tmp_path / "صور", "صورة.jpg", "القديمة")

    moves = plan_moves(tmp_path)

    assert moves[0].destination.endswith("صورة (1).jpg")


def test_hidden_files_are_skipped(tmp_path):
    make_file(tmp_path, ".secret")
    make_file(tmp_path, "عادي.txt")

    moves = plan_moves(tmp_path)

    assert len(moves) == 1
    assert Path(moves[0].source).name == "عادي.txt"


def test_date_mode_uses_year_and_month(tmp_path):
    make_file(tmp_path, "تقرير.pdf")

    moves = plan_moves(tmp_path, mode="date")

    # الفولدر لازم يكون بالشكل 2026/12
    parts = Path(moves[0].destination).parts
    assert parts[-3].isdigit() and len(parts[-3]) == 4
    assert parts[-2].isdigit() and len(parts[-2]) == 2
