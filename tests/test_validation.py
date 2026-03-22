"""Тестирование валидации файлов и отчётов.

Модуль содержит юнит-тесты для проверки корректности работы функций
validate_files и validate_report из main.py.

Tests:
    test_validate_files_existing: Проверяет успешную валидацию существующего файла.
    test_validate_files_missing: Проверяет исключение при отсутствии файла.
    test_validate_report_valid: Проверяет успешную валидацию известного отчёта.
    test_validate_report_invalid: Проверяет исключение при неизвестном отчёте.
"""

import pytest

from main import validate_files, validate_report
from models import FileValidationError, ReportValidationError


def test_validate_files_existing(tmp_csv):
    """
    Проверить успешную валидацию существующего файла.

    Given: Существующий CSV-файл.
    When: Вызывается validate_files с этим файлом.
    Then: Исключение не выбрасывается.
    """
    validate_files([tmp_csv])


def test_validate_files_missing(tmp_path):
    """
    Проверить исключение FileValidationError при отсутствии файла.

    Given: Несуществующий файл.
    When: Вызывается validate_files с этим файлом.
    Then: Выбрасывается FileValidationError с сообщением "File not found:".
    """
    nonexistent = tmp_path / "nonexistent.csv"
    with pytest.raises(FileValidationError) as exc_info:
        validate_files([nonexistent])
    assert "File not found:" in str(exc_info.value)


def test_validate_report_valid():
    """
    Проверить успешную валидацию известного отчёта.

    Given: Имя отчёта "median-coffee" в реестре.
    When: Вызывается validate_report с этим именем.
    Then: Исключение не выбрасывается.
    """
    from reports import REGISTRY

    validate_report("median-coffee", REGISTRY)


def test_validate_report_invalid():
    """
    Проверить исключение ReportValidationError при неизвестном отчёте.

    Given: Неизвестное имя отчёта "unknown".
    When: Вызывается validate_report с этим именем.
    Then: Выбрасывается ReportValidationError с сообщением "Unknown report".
    """
    from reports import REGISTRY

    with pytest.raises(ReportValidationError) as exc_info:
        validate_report("unknown", REGISTRY)
    assert "Unknown report" in str(exc_info.value)
