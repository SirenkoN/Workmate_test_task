"""Модель данных и кастомные исключения.

Модуль определяет структуру записи о поведении студента (Row) и иерархию исключений
ValidationError для обработки ошибок валидации файлов и отчётов.

Classes:
    Row: Данные о дне студента: расходы на кофе, сон, учёба, настроение, экзамен.
    ValidationError: Базовое исключение для ошибок валидации.
    FileValidationError: Ошибка при недоступности или некорректности файла.
    ReportValidationError: Ошибка при неверном имени отчёта.
"""

from dataclasses import dataclass


@dataclass
class Row:
    """
    Запись о поведении студента за один день.

    Attributes:
        student (str): ФИО студента.
        date (str): Дата в формате YYYY-MM-DD.
        coffee_spent (float): Расходы на кофе.
        sleep_hours (float): Количество часов сна.
        study_hours (float): Количество часов учёбы.
        mood (str): Настроение студента.
        exam (str): Название экзамена или предмета.
    """

    student: str
    date: str
    coffee_spent: float
    sleep_hours: float
    study_hours: float
    mood: str
    exam: str


class ValidationError(Exception):
    """
    Базовое исключение для ошибок валидации.

    Выбрасывается при некорректных входных данных или конфигурации.
    """


class FileValidationError(ValidationError):
    """
    Исключение для ошибок валидации файлов.

    Выбрасывается, когда указанный файл не существует или не может быть
    прочитан.
    """


class ReportValidationError(ValidationError):
    """
    Исключение для ошибок валидации отчётов.

    Выбрасывается, когда запрошенный отчёт не зарегистрирован в системе.
    """
