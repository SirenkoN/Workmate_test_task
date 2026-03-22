"""Реестр отчётов.

Модуль определяет тип отчётной функции и регистрирует доступные отчёты.
Все отчёты принимают список Row и ничего не возвращают (выводят в stdout).

Types:
    ReportFn: Тип функции отчёта.

Exports:
    REGISTRY: Словарь зарегистрированных по имени отчётов.
"""

from collections.abc import Callable

from models import Row

ReportFn = Callable[[list[Row]], None]

REGISTRY: dict[str, ReportFn] = {}

from reports.median_coffee import median_coffee_report

REGISTRY["median-coffee"] = median_coffee_report
