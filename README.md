# Threat Analyzer

Веб-приложение для анализа угроз информационной безопасности в соответствии с требованиями ФСТЭК России (Приказ №17 от 11.02.2013 г.) и базой MITRE ATT&CK.

База данных приложения содержит 223 угрозы БДУ ФСТЭК, 114 мер защиты по Приказу №17 и 14 тактик MITRE ATT&CK.

## Возможности

- Главная страница со сводной статистикой и топ-объектами/нарушителями.
- База угроз ФСТЭК с поиском, фильтрами (CIA, тактика, нарушитель, объект) и пагинацией.
- Детальная карточка каждой угрозы со списком связанных мер защиты.
- Каталог мер защиты по Приказу ФСТЭК №17 с фильтром по нормативному документу.
- Раздел тактик MITRE ATT&CK с привязанными угрозами.
- Страница аналитики с четырьмя графиками: CIA-триада, топ-10 нарушителей, топ-15 объектов воздействия, распределение угроз по тактикам.
- Регистрация и авторизация пользователей.
- Загрузка аватара в профиле (изображение приводится к 256×256).
- Админ-панель загрузки CSV для пополнения базы угроз, мер и тактик.
- Экспорт отфильтрованного списка угроз в CSV и JSON.
- REST API (`/api/v1/...`) с токенной аутентификацией.

## Стек

- Python 3.10+
- Flask 3, Flask-SQLAlchemy, Flask-Migrate, Flask-Login, Flask-WTF, Flask-RESTful
- SQLite
- Jinja2, Bootstrap 5, Bootstrap Icons, Chart.js
- Pillow (обработка аватаров)
- pytest

## Структура

```
threat-analyzer-flask/
├── app/
│   ├── __init__.py          # фабрика create_app()
│   ├── config.py            # Dev / Prod / Testing
│   ├── extensions.py        # db, migrate, login_manager, csrf
│   ├── cli.py               # CLI-команды (init-db, seed, create-admin)
│   ├── models/              # ORM-модели: User, Threat, Tactic, Measure
│   ├── forms/               # формы WTForms
│   ├── blueprints/
│   │   ├── main/            # /
│   │   ├── auth/            # /auth/...
│   │   ├── threats/         # /threats/...
│   │   ├── measures/        # /measures
│   │   ├── tactics/         # /tactics/...
│   │   ├── analytics/       # /analytics
│   │   ├── admin/           # /admin/upload-csv
│   │   ├── profile/         # /profile
│   │   └── api/             # /api/v1/... (Flask-RESTful)
│   ├── services/
│   │   ├── csv_import.py    # импорт CSV в БД
│   │   └── exporter.py      # экспорт в CSV / JSON
│   ├── templates/           # Jinja2-шаблоны
│   └── static/              # CSS, JS, загрузки
├── data/                    # исходные CSV для первичной загрузки
├── tests/                   # тесты pytest
├── wsgi.py
├── requirements.txt
├── .env.example
└── README.md
```

## Запуск

1. Создать виртуальное окружение и установить зависимости:

```
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
```

2. Скопировать `.env.example` в `.env` и при необходимости поменять `SECRET_KEY`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`.

3. Создать БД и загрузить данные:

```
flask --app wsgi.py seed
```

4. Запустить сервер:

```
flask --app wsgi.py run
```

Приложение доступно по адресу `http://127.0.0.1:5000`.

## CLI

| Команда                  | Описание                                              |
|--------------------------|-------------------------------------------------------|
| `flask init-db`          | создать таблицы (без данных)                          |
| `flask seed`             | создать таблицы, импортировать CSV, добавить админа   |
| `flask seed --no-admin`  | то же без создания админа                             |
| `flask create-admin`     | создать администратора интерактивно                   |

## Тесты

```
pytest -q
```

## REST API

| Метод | URL                          | Описание                                      |
|-------|------------------------------|-----------------------------------------------|
| GET   | `/api/v1/threats`            | список угроз с фильтрами и пагинацией         |
| GET   | `/api/v1/threats/<id>`       | угроза с мерами и тактиками                   |
| GET   | `/api/v1/measures`           | каталог мер защиты                            |
| GET   | `/api/v1/tactics`            | список тактик                                 |
| GET   | `/api/v1/tactics/<id>`       | тактика и привязанные угрозы                  |
| GET   | `/api/v1/stats`              | агрегированные данные для аналитики           |
| POST  | `/api/v1/auth/token`         | получение токена                              |
| GET   | `/api/v1/me`                 | текущий пользователь                          |

Фильтры списка угроз:

```
?q=строка                  поиск по названию, описанию и идентификатору
?confidentiality=1         угрозы конфиденциальности
?integrity=1               угрозы целостности
?availability=1            угрозы доступности
?tactic=<id>               фильтр по тактике MITRE
?attacker=<строка>         фильтр по нарушителю
?object=<строка>           фильтр по объекту
?page=1&per_page=50        пагинация
```

## Источники данных

1. Банк данных угроз безопасности информации ФСТЭК России — [bdu.fstec.ru](https://bdu.fstec.ru/).
2. Приказ ФСТЭК России №17 от 11 февраля 2013 г.
3. MITRE ATT&CK — [attack.mitre.org](https://attack.mitre.org/).
