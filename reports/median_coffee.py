"""Отчёт медианной суммы трат на кофе по студентам.

Модуль реализует отчёт, который группирует данные по студентам,
вычисляет медиану по количеству кофе и выводит результат в виде
таблицы, отсортированной по убыванию медианы.

Functions:
    median_coffee_report: Генерирует и выводит отчёт.
"""

from collections import defaultdict
from statistics import median
from tabulate import tabulate


def median_coffee_report(rows):
    """
    Генерирует и выводит отчёт по медиане кофе на студента.

    Группирует данные по студентам, вычисляет медиану по количеству
    кофе, сортирует по убыванию и выводит в виде таблицы через tabulate.

    Args:
        rows (list[Row]): Список записей о поведении студентов.

    Note:
        Если входной список пуст, выводит сообщение "No data.".
    """
    if not rows:
        print("No data.")
        return

    grouped = defaultdict(list)
    for row in rows:
        grouped[row.student].append(row.coffee_spent)

    medians = [(student, median(values)) for student, values in grouped.items()]

    medians.sort(key=lambda x: x[1], reverse=True)

    table = [[name, round(med, 2)] for name, med in medians]
    print(tabulate(table, headers=["Student", "Median coffee spent"], tablefmt="grid"))
