"""Фикстуры для тестов.

Модуль содержит общие фикстуры, используемые в тестах:
sample_rows — подготовленные данные в виде объектов Row,
tmp_csv — временный CSV-файл с тестовыми данными.

Fixtures:
    sample_rows: Список из трёх записей о поведении студентов.
    tmp_csv: Временный CSV-файл с тестовыми данными в UTF-8.
"""

from pathlib import Path

import pytest

from models import Row


@pytest.fixture
def sample_rows() -> list[Row]:
    """
    Возвращает список из трёх записей о поведении студентов.

    Returns:
        list[Row]: Три объекта Row для тестов отчётов и загрузки.
    """
    return [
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
            sleep_hours=6.0,
            study_hours=4.0,
            mood="зомби",
            exam="Физика",
        ),
        Row(
            student="Николай Герасимов",
            date="2024-01-01",
            coffee_spent=2.0,
            sleep_hours=8.0,
            study_hours=6.0,
            mood="устал",
            exam="Программирование",
        ),
    ]


@pytest.fixture
def tmp_csv(tmp_path) -> Path:
    """
    Создаёт временный CSV-файл с тестовыми данными в UTF-8.

    Returns:
        Path: Путь к созданному файлу.
    """
    csv_content = (
        "student,date,coffee_spent,sleep_hours,study_hours,mood,exam\n"
        "Алиса Селезнёва,2024-01-01,3.0,7.0,5.0,норм,Математика\n"
        "Алиса Селезнёва,2024-01-02,5.0,6.0,4.0,зомби,Физика\n"
        "Николай Герасимов,2024-01-01,2.0,8.0,6.0,устал,Программирование\n"
    )
    p = tmp_path / "test_data.csv"
    # Используем write_bytes для гарантированной UTF-8 кодировки
    p.write_bytes(csv_content.encode("utf-8"))
    return p
