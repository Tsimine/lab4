# ExamPrep — подготовка к экзамену

**ExamPrep** — учебное веб-приложение для подготовки к экзаменам. Пользователь выбирает
предмет, проходит тест с вариантами ответов и сразу видит результат в процентах.
Вопросы и варианты ответов добавляются через Django Admin.

Проект выполнен в рамках лабораторной работы «Качество программного обеспечения
в серверной разработке». Код приложения писал AI-агент OpenCode, а результат был
проверен код-ревью (см. раздел «Код-ревью»). Интерфейс на русском языке, без
JavaScript-фреймворков. Основной сценарий запуска — Docker Compose.

## Основные возможности

- Список предметов с количеством вопросов.
- Прохождение теста по предмету: один вопрос — один выбранный вариант (радиокнопки).
- Подсчёт результата: число верных ответов, всего вопросов, процент.
- История попыток сохраняется в БД (модель `Attempt`).
- Django Admin: управление предметами, вопросами и вариантами ответов (варианты правятся
  прямо на странице вопроса).
- Эндпоинт `/health/` для проверки работоспособности сервиса.
- Команда `seed_demo` добавляет демонстрационные данные и безопасна при повторном запуске.
- Серверная проверка ввода, CSRF-защита, экранирование текста шаблонами Django.

Вопрос без ответа считается неверным. Вариант, не принадлежащий вопросу, не засчитывается,
даже если он помечен верным в другом вопросе.

## Стек технологий

| Компонент | Технология |
| --- | --- |
| Язык | Python 3.12 |
| Веб-фреймворк | Django 5.x (`>=5.0,<5.3`) |
| База данных | PostgreSQL 16 (в Docker); SQLite только для локальных тестов без Docker |
| Доступ к данным | Django ORM, драйвер `psycopg[binary]` |
| Сервер приложения | gunicorn |
| Статика | whitenoise |
| Интерфейс | Django Templates, HTML и CSS |
| Контейнеризация | Docker и Docker Compose |
| AI-инструменты разработки | OpenCode, MCP-сервер `filesystem`, `AGENTS.md`, Skills `server-code-review` и `django-docker-review` |

Зависимости перечислены в [requirements.txt](requirements.txt). AI-инструменты не нужны
для работы запущенного приложения.

## Архитектура и структура каталогов

```text
Браузер → localhost:8000 → web: gunicorn + Django → db:5432: PostgreSQL
                                                          ↓
                                                  volume pgdata
```

Запрос проходит через `config/urls.py` в маршруты приложения `quiz`. Представления
обрабатывают запросы, модели работают с PostgreSQL через ORM, шаблоны формируют HTML.

```text
lab4/
├── .opencode/
│   └── skill/
│       ├── server-code-review/SKILL.md    # Ревью серверного кода
│       └── django-docker-review/SKILL.md  # Ревью Django и Docker
├── config/
│   ├── settings.py                        # Настройки из переменных окружения
│   ├── urls.py                            # Главная маршрутизация и /admin/
│   └── wsgi.py                            # Точка входа WSGI
├── quiz/
│   ├── management/commands/seed_demo.py   # Демонстрационные данные
│   ├── migrations/0001_initial.py         # Начальная схема данных
│   ├── templates/quiz/                    # base, список предметов, тест, результат
│   ├── admin.py                           # Admin: вопросы с inline-вариантами
│   ├── models.py                          # Subject, Question, Choice, Attempt
│   ├── urls.py                            # Маршруты приложения
│   ├── views.py                           # Обработка запросов
│   └── tests.py                           # Автоматические тесты
├── .dockerignore
├── .env.example                           # Пример настроек без секретов
├── .gitignore
├── AGENTS.md                              # Правила работы AI-агента
├── PROMPT_FOR_AGENT.md                    # Промпт, отправленный агенту
├── REVIEW_CHECKLIST.md                    # Чек-лист и результаты ревью
├── Dockerfile
├── docker-compose.yml                     # Сервисы web, db и volume
├── manage.py
├── opencode.json                          # Конфигурация OpenCode и MCP
├── requirements.txt
└── README.md
```

## Установка и запуск через Docker Compose

### 1. Подготовка

Установите Git и Docker Desktop (на Windows — с WSL2). Запустите Docker Desktop и проверьте:

```powershell
docker --version
docker compose version
```

Python и PostgreSQL на компьютер ставить не нужно. Все команды выполняйте из корня
проекта — каталога, где лежат `docker-compose.yml` и `manage.py`.

### 2. Создание локальной конфигурации

Windows PowerShell (создаёт `.env`, только если его ещё нет):

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Linux/macOS:

```bash
cp -n .env.example .env
```

Откройте `.env` и замените заглушки `DJANGO_SECRET_KEY` и `POSTGRES_PASSWORD` своими
случайными значениями. Для генерации ключа:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Не публикуйте `.env` и не вставляйте его содержимое в отчёты.

### 3. Сборка и запуск

```powershell
docker compose up --build
```

При старте контейнер `web` дожидается готовности PostgreSQL (healthcheck), применяет
миграции, добавляет демо-данные командой `seed_demo` и запускает gunicorn. Откройте
<http://localhost:8000/>.

Запуск в фоне и проверка статуса:

```powershell
docker compose up -d --build
docker compose ps
```

### 4. Остановка

```powershell
docker compose stop        # остановить, данные сохраняются
docker compose down        # удалить контейнеры, данные в volume сохраняются
docker compose down -v     # удалить контейнеры и данные БД
```

Данные PostgreSQL хранятся в именованном томе `pgdata`. Порт приложения привязан
к `127.0.0.1`, порт PostgreSQL наружу не публикуется.

## Переменные окружения

Шаблон — [.env.example](.env.example). Реальные значения хранятся только в локальном `.env`.

| Переменная | Назначение | Значение в шаблоне |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Секретный ключ Django (обязателен, если `DJANGO_DEBUG` не `1`) | `change-me-to-a-long-random-string` |
| `DJANGO_DEBUG` | `1` включает режим разработки | `0` |
| `DJANGO_ALLOWED_HOSTS` | Разрешённые хосты через запятую | `localhost,127.0.0.1` |
| `POSTGRES_DB` | Имя базы данных | `examprep` |
| `POSTGRES_USER` | Пользователь PostgreSQL | `examprep` |
| `POSTGRES_PASSWORD` | Пароль PostgreSQL | `change-me-too` |
| `POSTGRES_HOST` | Хост БД (имя сервиса в Compose) | `db` |
| `POSTGRES_PORT` | Порт БД | `5432` |

Если `POSTGRES_DB` не задана, приложение использует SQLite (файл `db.sqlite3`). Это нужно
только для запуска тестов без Docker. Если `DJANGO_DEBUG` не равна `1` и ключ не задан,
приложение намеренно не запускается и сообщает об ошибке.

## Миграции, администратор и демо-данные

Миграции и `seed_demo` выполняются автоматически при старте контейнера `web`. Вручную:

```powershell
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_demo
```

Создание администратора (пароль вводится интерактивно, в репозиторий не сохраняется):

```powershell
docker compose exec web python manage.py createsuperuser
```

Затем войдите в <http://localhost:8000/admin/> и добавьте свои предметы и вопросы.

## Адреса приложения

| Адрес | Страница или действие |
| --- | --- |
| `/` | Список предметов |
| `/subject/<subject_id>/` | Тест по предмету (GET — вопросы, POST — отправка ответов) |
| `/attempt/<attempt_id>/` | Результат попытки |
| `/health/` | Проверка работоспособности, ответ `ok` |
| `/admin/` | Django Admin |

## Модели данных

### Subject

| Поле | Тип | Особенности |
| --- | --- | --- |
| `name` | `CharField(max_length=200)` | Название предмета, уникальное |

### Question

| Поле | Тип | Особенности |
| --- | --- | --- |
| `subject` | `ForeignKey(Subject)` | `on_delete=CASCADE`, `related_name="questions"` |
| `text` | `TextField` | Текст вопроса |
| `explanation` | `TextField` | Необязательное пояснение, `blank=True` |

### Choice

| Поле | Тип | Особенности |
| --- | --- | --- |
| `question` | `ForeignKey(Question)` | `on_delete=CASCADE`, `related_name="choices"` |
| `text` | `CharField(max_length=300)` | Текст варианта ответа |
| `is_correct` | `BooleanField` | По умолчанию `False` |

### Attempt

| Поле | Тип | Особенности |
| --- | --- | --- |
| `subject` | `ForeignKey(Subject)` | `on_delete=CASCADE`, `related_name="attempts"` |
| `score` | `PositiveIntegerField` | Число верных ответов |
| `total` | `PositiveIntegerField` | Число вопросов в момент попытки |
| `created_at` | `DateTimeField` | `auto_now_add=True` |

Свойство `percent` возвращает процент верных ответов, округлённый до целого.
Если вопросов нет, процент равен `0`, деления на ноль не происходит.

## AI-инструменты: OpenCode, MCP, AGENTS.md и Skills

### OpenCode

OpenCode — AI-агент, работающий в терминале с файлами проекта. Установка и запуск:

```powershell
npm i -g opencode-ai
opencode
```

Провайдер моделей подключается командой `/connect` внутри OpenCode. Использовалась
модель Big Pickle (OpenCode Zen). API-ключи хранятся локально в настройках OpenCode
и в Git не попадают.

### MCP-сервер filesystem

В [opencode.json](opencode.json) настроен локальный MCP-сервер `filesystem`
(`@modelcontextprotocol/server-filesystem`). Он даёт агенту инструменты чтения и записи
файлов в каталоге проекта. Проверка подключения: `/status` в интерфейсе OpenCode
или команда:

```powershell
opencode mcp list
```

Пример запроса агенту:

```text
Используй инструмент filesystem и покажи список файлов проекта
```

### AGENTS.md

[AGENTS.md](AGENTS.md) задаёт постоянные правила для агента: стек, структуру проекта,
ответы на русском языке, запуск тестов после изменений, запрет секретов в коде, только
Django ORM без сырого SQL, валидацию входных данных, запуск контейнера не от root.

### Skills

Skills лежат в `.opencode/skill/` (в некоторых версиях OpenCode каталог называется
`.opencode/skills/` — при необходимости переименуйте).

- [server-code-review](.opencode/skill/server-code-review/SKILL.md) — ревью серверного
  кода: ошибки, валидация, безопасность, логирование, тесты, читаемость.
- [django-docker-review](.opencode/skill/django-docker-review/SKILL.md) — ревью Django-настроек,
  моделей, представлений, Dockerfile и docker-compose.

Пример запроса:

```text
Сделай ревью проекта с помощью skills server-code-review и django-docker-review.
Код не изменяй, только составь отчёт.
```

### Промпт для агента

Промпт, по которому агент создавал приложение, сохранён в
[PROMPT_FOR_AGENT.md](PROMPT_FOR_AGENT.md).

## Код-ревью

Результаты ревью кода агента заносятся в [REVIEW_CHECKLIST.md](REVIEW_CHECKLIST.md):
что проверялось, какие дефекты найдены и что исправлено. Сводка для отчёта:

| № | Найденная проблема | Где | Исправление |
| --- | --- | --- | --- |
| 1 | _заполните после ревью_ | | |
| 2 | _заполните после ревью_ | | |
| 3 | _заполните после ревью_ | | |

## Тестирование

Тесты находятся в [quiz/tests.py](quiz/tests.py). Они проверяют: список предметов,
страницу теста, подсчёт всех верных ответов, неверные и пропущенные ответы, защиту от
варианта из чужого вопроса, мусорный ввод (строка с SQL-фрагментом), ответ 404 для
несуществующего предмета и эндпоинт `/health/`.

Запуск в Docker (на PostgreSQL):

```powershell
docker compose exec web python manage.py test
```

Запуск без Docker (на SQLite):

```powershell
pip install -r requirements.txt
$env:DJANGO_DEBUG="1"
python manage.py test
```

Linux/macOS: `DJANGO_DEBUG=1 python manage.py test`.

### Подтверждённые результаты

- 8 автоматических тестов проходят без ошибок при запуске на SQLite.
- `python manage.py check` не находит проблем.
- Миграция `0001_initial` создана и применяется.
- Команда `seed_demo` при повторном запуске не создаёт дубликатов.

### Нужно проверить на своём компьютере

Следующие шаги не проверялись автоматически, отметьте результат после запуска:

- [ ] `docker compose up --build` завершается без ошибок
- [ ] страница <http://localhost:8000/> открывается, виден список предметов
- [ ] прохождение теста и страница результата работают
- [ ] `docker compose exec web python manage.py test` проходит на PostgreSQL
- [ ] после `docker compose down` и повторного запуска данные сохранились

## Известные ограничения

1. **Нет пользовательской авторизации.** Все посетители видят одни и те же предметы и общую
   историю попыток. Приложение рассчитано на локальный запуск.
2. **Результат не хранит ответы.** В `Attempt` сохраняются только `score` и `total`, поэтому
   разбор ошибок по вопросам не показывается. Поле `explanation` в интерфейсе пока не выводится.
3. **Нет пагинации и ограничения числа вопросов.** Все вопросы предмета загружаются на одну страницу.
4. **Нет HTTPS и production-настроек безопасности.** Не включены HSTS, HTTPS-перенаправление
   и secure-флаги cookie; для публичного развёртывания нужен обратный прокси с TLS.
5. **Одна роль PostgreSQL.** Django использует ту же роль, что создаёт образ PostgreSQL;
   для production нужны отдельные роли с минимальными правами.
6. **Нет резервных копий.** Volume не заменяет бэкап.
7. **Нет lock-файла зависимостей.** Версии заданы диапазонами; аудит известных уязвимостей
   зависимостей не проводился.
8. **Вопрос без верного варианта** возможен (нет валидации в Admin): такой вопрос всегда будет неверным.

## Безопасность публикации

В Git сохраняются исходники, миграции, тесты, документация, `.env.example`, `AGENTS.md`,
`opencode.json` и файлы Skills. `.gitignore` исключает `.env`, `db.sqlite3`, `staticfiles/`
и кэши Python, `.dockerignore` исключает `.env` из Docker-сборки.

Не прикладывайте к сдаче `.env` и API-ключи. Перед первым коммитом выполните `git status`
и убедитесь, что `.env` в списке отсутствует.
