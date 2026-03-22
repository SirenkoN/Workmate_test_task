"""Основной модуль.

Модуль реализует точку входа, парсинг аргументов командной строки,
валидацию входных данных и запуск отчётов. Поддерживает обработку
нескольких CSV-файлов и выбор отчёта по имени.

Functions:
    parse_args: Парсит аргументы командной строки.
    validate_files: Проверяет существование указанных файлов.
    validate_report: Проверяет наличие отчёта в реестре.
    load_rows: Загружает данные из CSV-файлов в список Row.
    main: Точка входа в приложение.
"""

import argparse
import csv
import sys
from pathlib import Path

from models import Row, FileValidationError, ReportValidationError
from reports import REGISTRY


def parse_args() -> argparse.Namespace:
    """
    Парсит аргументы командной строки.

    Returns:
        argparse.Namespace: Объект с атрибутами files (list[Path]) и report (str).
    """
    parser = argparse.ArgumentParser(prog="coffee-stats")
    parser.add_argument("--files", nargs="+", type=Path, required=True)
    parser.add_argument("--report", required=True)
    return parser.parse_args()


def validate_files(paths: list[Path]) -> None:
    """
    Проверяет существование указанных файлов.

    Args:
        paths (list[Path]): Список путей к файлам.

    Raises:
        FileValidationError: Если хотя бы один файл не существует.
    """
    for path in paths:
        if not path.exists():
            raise FileValidationError(f"File not found: {path}")


def validate_report(report_name: str, registry: dict) -> None:
    """
    Проверяет наличие отчёта в реестре.

    Args:
        report_name (str): Имя запрошенного отчёта.
        registry (dict): Словарь зарегистрированных отчётов.

    Raises:
        ReportValidationError: Если отчёт не найден в реестре. Сообщение содержит список доступных отчётов.
    """
    if report_name not in registry:
        available = ", ".join(sorted(registry))
        raise ReportValidationError(
            f"Unknown report '{report_name}'. Available: {available}"
        )


def load_rows(paths: list[Path]) -> list[Row]:
    """
    Загружает данные из CSV-файлов в список Row.

    Args:
        paths (list[Path]): Список путей к CSV-файлам.

    Returns:
        list[Row]: Список объектов Row, загруженных из файлов.

    Raises:
        FileNotFoundError: Если файл не может быть открыт.
        KeyError: Если в CSV-файле отсутствует ожидаемый заголовок (например, "student").
        ValueError: Если значение поля не может быть приведено к float (например, "abc").
    """
    rows = []

    for path in paths:
        with open(path, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row_data in reader:
                rows.append(
                    Row(
                        student=row_data["student"].strip(),
                        date=row_data["date"].strip(),
                        coffee_spent=float(row_data["coffee_spent"]),
                        sleep_hours=float(row_data["sleep_hours"]),
                        study_hours=float(row_data["study_hours"]),
                        mood=row_data["mood"].strip(),
                        exam=row_data["exam"].strip(),
                    )
                )

    return rows


def main():
    """
    Точка входа в приложение.

    Выполняет:
        - Парсинг аргументов командной строки.
        - Валидацию файлов и отчёта.
        - Загрузку данных.
        - Вызов соответствующего отчёта.

    При ошибках выводит сообщение в stderr и завершает работу с кодом 1.
    """
    args = parse_args()

    try:
        validate_files(args.files)
    except FileValidationError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        validate_report(args.report, REGISTRY)
    except ReportValidationError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    rows = load_rows(args.files)

    REGISTRY[args.report](rows)


if __name__ == "__main__":
    main()
