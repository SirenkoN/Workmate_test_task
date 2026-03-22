"""Тестирование загрузки данных из CSV-файлов.

Модуль содержит юнит-тесты для проверки функции load_rows из main.py:
корректность типов, обработка пустых файлов, пробелов, нескольких файлов.

Tests:
    test_load_rows_valid: Проверяет успешную загрузку данных.
    test_load_rows_missing_file: Проверяет исключение FileNotFoundError.
    test_load_rows_multiple_files: Проверяет загрузку из нескольких файлов.
    test_load_rows_header_only_returns_empty_list: Проверяет пустой список.
    test_load_rows_returns_correct_types: Проверяет типы полей.
    test_load_rows_strips_whitespace_from_strings: Проверяет обрезку пробелов.
"""

import pytest

from main import load_rows
from models import Row


def test_load_rows_valid(tmp_csv):
    """
    Проверить успешную загрузку данных из CSV.

    Given: Существующий CSV-файл с тремя записями.
    When: Вызывается load_rows.
    Then: Возвращается список из трёх объектов Row.
    """
    rows = load_rows([tmp_csv])
    assert len(rows) == 3
    assert all(isinstance(r, Row) for r in rows)
    assert rows[0].student == "Алиса Селезнёва"
    assert rows[0].coffee_spent == 3.0
    assert isinstance(rows[0].coffee_spent, float)


def test_load_rows_missing_file(tmp_path):
    """
    Проверить исключение FileNotFoundError при отсутствии файла.

    Given: Несуществующий файл.
    When: Вызывается load_rows.
    Then: Выбрасывается FileNotFoundError.
    """
    missing = tmp_path / "nonexistent.csv"
    with pytest.raises(FileNotFoundError):
        load_rows([missing])


def test_load_rows_multiple_files(tmp_path):
    """
    Проверить загрузку данных из нескольких файлов.

    Given: Два CSV-файла с одной записью.
    When: Вызывается load_rows с обоими файлами.
    Then: Возвращается список из двух объектов Row.
    """
    csv1 = tmp_path / "a.csv"
    csv2 = tmp_path / "b.csv"

    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"

    csv1.write_bytes(
        (header + "Алиса Селезнёва,2024-01-01,1.0,7.0,5.0,норм,Математика\n").encode(
            "utf-8"
        )
    )
    csv2.write_bytes(
        (
            header + "Николай Герасимов,2024-01-02,2.0,8.0,6.0,устал,Программирование\n"
        ).encode("utf-8")
    )

    rows = load_rows([csv1, csv2])
    assert len(rows) == 2
    assert rows[0].student == "Алиса Селезнёва"
    assert rows[1].student == "Николай Герасимов"


def test_load_rows_header_only_returns_empty_list(tmp_path):
    """
    Проверить пустой список при наличии только заголовка.

    Given: CSV-файл только с заголовком.
    When: Вызывается load_rows.
    Then: Возвращается пустой список.
    """
    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    csv_file = tmp_path / "empty.csv"
    csv_file.write_bytes(header.encode("utf-8"))

    rows = load_rows([csv_file])
    assert len(rows) == 0


def test_load_rows_returns_correct_types(tmp_csv):
    """
    Проверить корректность типов полей в Row.

    Given: Загруженные данные из CSV.
    When: Проверяются типы полей.
    Then: Все типы соответствуют ожидаемым.
    """
    rows = load_rows([tmp_csv])
    assert len(rows) > 0

    row = rows[0]
    assert isinstance(row.student, str)
    assert isinstance(row.date, str)
    assert isinstance(row.coffee_spent, float)
    assert isinstance(row.sleep_hours, float)
    assert isinstance(row.study_hours, float)
    assert isinstance(row.mood, str)
    assert isinstance(row.exam, str)


def test_load_rows_strips_whitespace_from_strings(tmp_path):
    """
    Проверить обрезку пробелов в строковых полях.

    Given: CSV-файл с пробелами вокруг значений.
    When: Вызывается load_rows.
    Then: Пробелы обрезаются.
    """
    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    csv_file = tmp_path / "whitespace.csv"
    csv_file.write_bytes(
        (header + "  Student Name  ,2024-01-01,3.0,7.0,5.0,норм,Математика\n").encode(
            "utf-8"
        )
    )

    rows = load_rows([csv_file])
    assert len(rows) == 1
    assert rows[0].student == "Student Name"
