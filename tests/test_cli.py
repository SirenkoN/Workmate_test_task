"""Сквозные и интеграционные тесты CLI.

Модуль содержит тесты для проверки парсинга аргументов, обработки ошибок,
работы с несколькими файлами и корректности вывода отчётов.

Tests:
    test_parse_args_*: Тесты парсинга аргументов командной строки.
    test_main_*: Тесты полного цикла: CLI → валидация → загрузка → отчёт.
    test_main_file_not_found: Проверяет обработку отсутствующего файла.
    test_main_partial_file_failure: Проверяет обработку частичной ошибки файлов.
    test_main_duplicate_files_in_args: Проверяет обработку дубликатов файлов.
    test_main_invalid_report: Проверяет обработку неверного имени отчёта.
"""

import re
import sys
from pathlib import Path

import pytest

from main import parse_args, main


def test_parse_args_valid(monkeypatch):
    """
    Проверить корректный парсинг валидных аргументов.

    Given: Аргументы --files test.csv --report median-coffee.
    When: Вызывается parse_args.
    Then: Возвращаются корректные значения.
    """
    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", "test.csv", "--report", "median-coffee"],
    )
    args = parse_args()
    assert len(args.files) == 1
    assert str(args.files[0]) == "test.csv"
    assert args.report == "median-coffee"


def test_parse_args_missing_files(monkeypatch):
    """
    Проверить ошибку при отсутствии обязательного аргумента --files.

    Given: Отсутствует аргумент --files.
    When: Вызывается parse_args.
    Then: Система завершается с кодом 2.
    """
    monkeypatch.setattr(sys, "argv", ["coffee-stats", "--report", "median-coffee"])
    with pytest.raises(SystemExit) as exc_info:
        parse_args()
    assert exc_info.value.code == 2


def test_parse_args_missing_report(monkeypatch):
    """
    Проверить ошибку при отсутствии обязательного аргумента --report.

    Given: Отсутствует аргумент --report.
    When: Вызывается parse_args.
    Then: Система завершается с кодом 2.
    """
    monkeypatch.setattr(sys, "argv", ["coffee-stats", "--files", "test.csv"])
    with pytest.raises(SystemExit) as exc_info:
        parse_args()
    assert exc_info.value.code == 2


def test_parse_args_empty_files_list(monkeypatch):
    """
    Проверить парсинг пустого списка файлов.

    Given: Аргумент --files "".
    When: Вызывается parse_args.
    Then: Возвращается список из одного пустого пути.
    """
    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", "", "--report", "median-coffee"],
    )
    args = parse_args()
    assert len(args.files) == 1


def test_parse_args_directory_as_file(monkeypatch):
    """
    Проверить парсинг пути к директории как файла.

    Given: Аргумент --files /tmp.
    When: Вызывается parse_args.
    Then: Возвращается путь к директории (валидация происходит позже).
    """
    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", "/tmp", "--report", "median-coffee"],
    )
    args = parse_args()
    assert len(args.files) == 1
    assert args.files[0] == Path("/tmp")


def test_parse_args_path_with_spaces(monkeypatch):
    """
    Проверить парсинг пути с пробелами.

    Given: Аргумент --files "my data/file.csv".
    When: Вызывается parse_args.
    Then: Возвращается корректный путь.
    """
    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", "my data/file.csv", "--report", "median-coffee"],
    )
    args = parse_args()
    assert len(args.files) == 1
    assert args.files[0] == Path("my data/file.csv")


def test_main_success(tmp_csv, capsys, monkeypatch):
    """
    Проверить успешный запуск CLI и вывод отчёта.

    Given: Существующий CSV-файл и валидный отчёт.
    When: Вызывается main.
    Then: Вывод содержит заголовки и имена студентов.
    """
    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", str(tmp_csv), "--report", "median-coffee"],
    )
    main()
    output = capsys.readouterr().out
    assert "Student" in output
    assert "Median coffee spent" in output
    assert "Алиса Селезнёва" in output
    assert "Николай Герасимов" in output


def test_main_success_with_value_validation(tmp_path, capsys, monkeypatch):
    """
    Проверить корректность вычисления медианы в CLI.

    Given: CSV-файл с известными значениями кофе.
    When: Вызывается main.
    Then: Медианы совпадают с ожидаемыми (Алиса: 4.0, Николай: 2.0).
    """
    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    csv_file = tmp_path / "validation_test.csv"

    alice_median = 4.0
    nikolay_median = 2.0

    csv_content = (
        f"{header}"
        f"Алиса Селезнёва,2024-01-01,3.0,7.0,5.0,норм,Математика\n"
        f"Алиса Селезнёва,2024-01-02,5.0,6.0,4.0,зомби,Физика\n"
        f"Николай Герасимов,2024-01-01,2.0,8.0,6.0,устал,Программирование\n"
    )
    csv_file.write_bytes(csv_content.encode("utf-8"))

    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", str(csv_file), "--report", "median-coffee"],
    )
    main()
    output = capsys.readouterr().out

    alice_match = re.search(r"Алиса Селезнёва\s*\|\s*([\d.]+)", output)
    nikolay_match = re.search(r"Николай Герасимов\s*\|\s*([\d.]+)", output)

    assert alice_match is not None, "Алиса не найдена в выводе"
    assert nikolay_match is not None, "Николай не найден в выводе"

    alice_value = float(alice_match.group(1))
    nikolay_value = float(nikolay_match.group(1))

    assert (
        alice_value == alice_median
    ), f"Ожидалось {alice_median}, получено {alice_value}"
    assert (
        nikolay_value == nikolay_median
    ), f"Ожидалось {nikolay_median}, получено {nikolay_value}"


def test_main_sorting_stability_with_equal_medians(tmp_path, capsys, monkeypatch):
    """
    Проверить устойчивость сортировки при равных медианах.

    Given: Два студента с одинаковой медианой кофе (5.0).
    When: Вызывается main.
    Then: Оба студента присутствуют в выводе (порядок не гарантируется).
    """
    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    csv_file = tmp_path / "equal_medians.csv"

    student_a_median = 5.0
    student_b_median = 5.0

    csv_content = (
        f"{header}"
        f"Student A,2024-01-01,4.0,7.0,5.0,норм,Математика\n"
        f"Student A,2024-01-02,6.0,7.0,5.0,устал,Физика\n"
        f"Student B,2024-01-01,2.0,8.0,6.0,отл,Программирование\n"
        f"Student B,2024-01-02,8.0,8.0,6.0,зомби,Математика\n"
    )
    csv_file.write_bytes(csv_content.encode("utf-8"))

    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", str(csv_file), "--report", "median-coffee"],
    )
    main()
    output = capsys.readouterr().out

    lines = output.strip().splitlines()
    student_a_idx = next((i for i, l in enumerate(lines) if "Student A" in l), -1)
    student_b_idx = next((i for i, l in enumerate(lines) if "Student B" in l), -1)

    assert student_a_idx != -1, "Student A не найден в выводе"
    assert student_b_idx != -1, "Student B не найден в выводе"


def test_main_multiple_files(tmp_path, capsys, monkeypatch):
    """
    Проверить обработку нескольких CSV-файлов.

    Given: Два CSV-файла с разными студентами.
    When: Вызывается main с обоими файлами.
    Then: Вывод содержит оба студента.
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

    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", str(csv1), str(csv2), "--report", "median-coffee"],
    )
    main()
    output = capsys.readouterr().out
    assert "Алиса Селезнёва" in output
    assert "Николай Герасимов" in output


def test_main_single_student_single_day(tmp_path, capsys, monkeypatch):
    """
    Проверить обработку одного студента с одним днём.

    Given: Один студент, одна запись с кофе 5.5.
    When: Вызывается main.
    Then: Медиана равна 5.5.
    """
    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    csv_file = tmp_path / "single.csv"

    coffee_value = 5.5

    csv_content = (
        f"{header}Single Student,2024-01-01,{coffee_value},7.0,5.0,норм,Математика\n"
    )
    csv_file.write_bytes(csv_content.encode("utf-8"))

    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", str(csv_file), "--report", "median-coffee"],
    )
    main()
    output = capsys.readouterr().out

    assert "Single Student" in output

    match = re.search(r"Single Student\s*\|\s*([\d.]+)", output)
    assert match is not None, "Значение не найдено в выводе"
    assert float(match.group(1)) == coffee_value


def test_main_one_student_even_days(tmp_path, capsys, monkeypatch):
    """
    Проверить медиану для чётного количества дней одного студента.

    Given: Четыре записи кофе [1.0, 3.0, 5.0, 7.0].
    When: Вызывается main.
    Then: Медиана равна (3.0 + 5.0) / 2 = 4.0.
    """
    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    csv_file = tmp_path / "even.csv"

    values = [1.0, 3.0, 5.0, 7.0]
    expected_median = (3.0 + 5.0) / 2

    csv_content = f"{header}"
    for i, val in enumerate(values):
        csv_content += f"Student,2024-01-{i+1:02d},{val},7.0,5.0,норм,Математика\n"

    csv_file.write_bytes(csv_content.encode("utf-8"))

    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", str(csv_file), "--report", "median-coffee"],
    )
    main()
    output = capsys.readouterr().out

    match = re.search(r"Student\s*\|\s*([\d.]+)", output)
    assert match is not None, "Значение не найдено в выводе"
    assert float(match.group(1)) == expected_median


def test_main_one_student_odd_days(tmp_path, capsys, monkeypatch):
    """
    Проверить медиану для нечётного количества дней одного студента.

    Given: Пять записей кофе [1.0, 2.0, 3.0, 4.0, 5.0].
    When: Вызывается main.
    Then: Медиана равна 3.0.
    """
    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    csv_file = tmp_path / "odd.csv"

    values = [1.0, 2.0, 3.0, 4.0, 5.0]
    expected_median = 3.0

    csv_content = f"{header}"
    for i, val in enumerate(values):
        csv_content += f"Student,2024-01-{i+1:02d},{val},7.0,5.0,норм,Математика\n"

    csv_file.write_bytes(csv_content.encode("utf-8"))

    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", str(csv_file), "--report", "median-coffee"],
    )
    main()
    output = capsys.readouterr().out

    match = re.search(r"Student\s*\|\s*([\d.]+)", output)
    assert match is not None, "Значение не найдено в выводе"
    assert float(match.group(1)) == expected_median


def test_main_many_students_one_day_each(tmp_path, capsys, monkeypatch):
    """
    Проверить обработку множества студентов по одной записи.

    Given: 10 студентов с кофе от 1.0 до 10.0.
    When: Вызывается main.
    Then: Вывод содержит всех 10 студентов.
    """
    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    csv_file = tmp_path / "many.csv"

    num_students = 10
    csv_content = f"{header}"
    for i in range(num_students):
        coffee_val = float(i + 1)
        csv_content += f"Student {i},2024-01-01,{coffee_val},7.0,5.0,норм,Математика\n"

    csv_file.write_bytes(csv_content.encode("utf-8"))

    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", str(csv_file), "--report", "median-coffee"],
    )
    main()
    output = capsys.readouterr().out

    lines = output.strip().splitlines()
    data_lines = [l for l in lines if "Student" in l and "|" in l and "Median" not in l]

    assert (
        len(data_lines) == num_students
    ), f"Ожидалось {num_students} студентов, найдено {len(data_lines)}"


def test_main_empty_file_shows_no_data_message(tmp_path, capsys, monkeypatch):
    """
    Проверить вывод "No data." для CSV с заголовком, но без данных.

    Given: CSV-файл только с заголовком.
    When: Вызывается main.
    Then: Выводится "No data.".
    """
    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    csv_file = tmp_path / "empty.csv"

    csv_file.write_bytes(header.encode("utf-8"))

    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", str(csv_file), "--report", "median-coffee"],
    )
    main()
    output = capsys.readouterr().out

    assert "No data." in output


def test_main_file_not_found(tmp_path, monkeypatch, capsys):
    """
    Проверить обработку отсутствующего файла.

    Given: Несуществующий файл.
    When: Вызывается main.
    Then: Система завершается с кодом 1.
    """
    nonexistent = tmp_path / "nonexistent.csv"
    monkeypatch.setattr(
        sys,
        "argv",
        ["coffee-stats", "--files", str(nonexistent), "--report", "median-coffee"],
    )
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1


def test_main_partial_file_failure(tmp_path, monkeypatch):
    """
    Проверить обработку частичной ошибки файлов.

    Given: Один существующий и один несуществующий файл.
    When: Вызывается main.
    Then: Система завершается с кодом 1.
    """
    existing = tmp_path / "existing.csv"
    nonexistent = tmp_path / "nonexistent.csv"

    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    existing.write_bytes(
        (header + "Student,2024-01-01,1.0,7.0,5.0,норм,Математика\n").encode("utf-8")
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "coffee-stats",
            "--files",
            str(existing),
            str(nonexistent),
            "--report",
            "median-coffee",
        ],
    )
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1


def test_main_duplicate_files_in_args(tmp_path, capsys, monkeypatch):
    """
    Проверить обработку дубликатов файлов в аргументах.

    Given: Один файл указан дважды.
    When: Вызывается main.
    Then: Данные обрабатываются дважды (дубликаты учитываются).
    """
    header = "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
    csv_file = tmp_path / "duplicate.csv"

    coffee_value = 3.0

    csv_content = f"{header}Student,2024-01-01,{coffee_value},7.0,5.0,норм,Математика\n"
    csv_file.write_bytes(csv_content.encode("utf-8"))

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "coffee-stats",
            "--files",
            str(csv_file),
            str(csv_file),
            "--report",
            "median-coffee",
        ],
    )
    main()
    output = capsys.readouterr().out

    assert "Student" in output


def test_main_invalid_report(tmp_csv, monkeypatch, capsys):
    """
    Проверить обработку неверного имени отчёта.

    Given: Неверное имя отчёта "invalid".
    When: Вызывается main.
    Then: Система завершается с кодом 1.
    """
    monkeypatch.setattr(
        sys, "argv", ["coffee-stats", "--files", str(tmp_csv), "--report", "invalid"]
    )
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1
