# -*- coding: utf-8 -*-
"""اختبارات الملفات المكرّرة: الكشف والحذف الآمن."""

from pathlib import Path

from fileorg.duplicates import delete_duplicates, find_duplicates, file_hash


def test_same_content_same_hash(tmp_path):
    first = tmp_path / "a.txt"
    second = tmp_path / "b.txt"
    first.write_text("نفس المحتوى", encoding="utf-8")
    second.write_text("نفس المحتوى", encoding="utf-8")

    assert file_hash(first) == file_hash(second)


def test_find_duplicates_groups_copies(tmp_path):
    for name in ("a.txt", "b.txt", "c.txt"):
        (tmp_path / name).write_text("مكرر", encoding="utf-8")
    (tmp_path / "d.txt").write_text("مختلف", encoding="utf-8")

    groups = find_duplicates(tmp_path)

    assert len(groups) == 1
    assert len(groups[0]) == 3


def test_different_content_not_duplicate(tmp_path):
    (tmp_path / "a.txt").write_text("واحد", encoding="utf-8")
    (tmp_path / "b.txt").write_text("اتنين", encoding="utf-8")

    assert find_duplicates(tmp_path) == []


def test_delete_keeps_one_copy(tmp_path):
    for name in ("a.txt", "b.txt"):
        (tmp_path / name).write_text("نفس الحاجة", encoding="utf-8")

    groups = find_duplicates(tmp_path)
    removed = delete_duplicates(groups)

    assert len(removed) == 1
    assert len(list(tmp_path.glob("*.txt"))) == 1


def test_delete_moves_to_trash_when_given(tmp_path):
    for name in ("a.txt", "b.txt"):
        (tmp_path / name).write_text("نفس الحاجة", encoding="utf-8")

    trash = tmp_path / "_trash"
    groups = find_duplicates(tmp_path)
    delete_duplicates(groups, trash_dir=trash)

    assert len(list(trash.glob("*.txt"))) == 1
