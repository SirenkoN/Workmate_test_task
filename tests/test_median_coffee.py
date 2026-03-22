"""Тестирование отчёта медианной суммы трат на кофе по студентам.

Модуль содержит юнит-тесты для проверки корректности вычисления медианы,
сортировки и форматирования вывода отчёта median_coffee_report.

Tests:
    test_empty_rows: Проверяет вывод "No data." для пустого списка.
    test_odd_count_median: Проверяет медиану для нечётного количества значений.
    test_even_count_median: Проверяет медиану для чётного количества значений.
    test_sort_descending: Проверяет сортировку по убыванию медианы.
"""

import re

from models import Row
from reports.median_coffee import median_coffee_report


def test_empty_rows(capsys):
    """
    Проверить вывод "No data." для пустого списка.

    Given: Пустой список записей.
    When: Вызывается median_coffee_report.
    Then: Выводится "No data.".
    """
    median_coffee_report([])
    out = capsys.readouterr().out
    assert out.strip() == "No data."


def test_odd_count_median(capsys):
    """
    Проверить медиану для нечётного количества значений.

    Given: Три записи одного студента с кофе [1.0, 3.0, 5.0].
    When: Вызывается median_coffee_report.
    Then: Медиана равна 3.0 и выводится корректно.
    """
    rows = [
        Row(
            student="Алиса Селезнёва",
            date="2024-01-01",
            coffee_spent=1.0,
            sleep_hours=7.0,
            study_hours=5.0,
            mood="норм",
            exam="Математика",
        ),
        Row(
            student="Алиса Селезнёва",
            date="2024-01-02",
            coffee_spent=3.0,
            sleep_hours=7.0,
            study_hours=5.0,
            mood="устал",
            exam="Физика",
        ),
        Row(
            student="Алиса Селезнёва",
            date="2024-01-03",
            coffee_spent=5.0,
            sleep_hours=7.0,
            study_hours=5.0,
            mood="зомби",
            exam="Программирование",
        ),
    ]
    median_coffee_report(rows)
    out = capsys.readouterr().out
    assert "Алиса Селезнёва" in out

    match = re.search(r"Алиса Селезнёва\s*\|\s*([\d.]+)", out)
    assert match and float(match.group(1)) == 3.0


def test_even_count_median(capsys):
    """
    Проверить медиану для чётного количества значений.

    Given: Две записи одного студента с кофе [3.0, 5.0].
    When: Вызывается median_coffee_report.
    Then: Медиана равна 4.0 и выводится корректно.
    """
    rows = [
        Row(
            student="Алиса Селезнёва",
            date="2024-01-01",
            coffee_spent=3.0,
            sleep_hours=7.0,
            study_hours=5.0,
            mood="норм",
            exam="Математика",
        ),
        Row(
            student="Алиса Селезнёва",
            date="2024-01-02",
            coffee_spent=5.0,
            sleep_hours=7.0,
            study_hours=5.0,
            mood="зомби",
            exam="Физика",
        ),
    ]
    median_coffee_report(rows)
    out = capsys.readouterr().out
    assert "Алиса Селезнёва" in out

    match = re.search(r"Алиса Селезнёва\s*\|\s*([\d.]+)", out)
    assert match and float(match.group(1)) == 4.0


def test_sort_descending(capsys, sample_rows):
    """
    Проверить сортировку по убыванию медианы.

    Given: Три записи: Алиса (кофе [3.0, 5.0] → медиана 4.0),
           Николай (кофе [2.0] → медиана 2.0).
    When: Вызывается median_coffee_report.
    Then: Алиса идёт первой, Николай — второй.
    """
    median_coffee_report(sample_rows)
    out = capsys.readouterr().out
    lines = out.strip().splitlines()
    alice_line_idx = next(
        (i for i, l in enumerate(lines) if "Алиса Селезнёва" in l), -1
    )
    bob_line_idx = next(
        (i for i, l in enumerate(lines) if "Николай Герасимов" in l), -1
    )
    assert alice_line_idx != -1
    assert bob_line_idx != -1
    assert alice_line_idx < bob_line_idx
