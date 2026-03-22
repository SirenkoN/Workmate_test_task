# Тестовое задание Workmate

## Добавление нового отчёта

1. Создать файл `reports/<report_name>.py` с функцией, принимающей `list[Row]`
2. Импортировать и зарегистрировать в `reports/__init__.py`:

```python
from reports.<module> import report_function
REGISTRY["report-name"] = report_function
```

## Скриншот запуска с 3 файлами:
<img src="images/run_main.jpg" alt="python main.py --files math.csv physics.csv programming.csv --report median-coffee" width="1080">

## Скриншот запуска тестов:
<img src="images/tests.jpg" alt="pytest --cov=." width="1080">