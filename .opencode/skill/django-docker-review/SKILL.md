---
name: django-docker-review
description: Ревью Django-проекта и его Docker-конфигурации (settings, модели, представления, Dockerfile, docker-compose, секреты, тесты). Использовать, когда просят проверить Django/Docker-проект.
---

# Ревью Django + Docker

## Порядок действий
1. Прочитать `config/settings.py`, `quiz/models.py`, `quiz/views.py`, `Dockerfile`, `docker-compose.yml`, `.env.example`, `.gitignore`.
2. Пройти чек-лист ниже.
3. Выдать отчёт таблицей: критерий, статус (OK / исправить), файл:строка, исправление. В конце 3 приоритета.

## Чек-лист
**Django**
- `SECRET_KEY` берётся из окружения, нет значения по умолчанию для production; `DEBUG` выключен по умолчанию.
- `ALLOWED_HOSTS` заполнен, а не `["*"]`.
- Нет сырого SQL с конкатенацией; используется ORM.
- Данные из `request.POST` и `request.GET` проверяются; в формах есть `{% csrf_token %}`.
- Нет N+1 запросов (`select_related`, `prefetch_related`).
- Есть миграции, они закоммичены.

**Docker**
- Образ с зафиксированной версией (не `latest`), `--no-cache-dir`, есть `.dockerignore`.
- Приложение не запускается от root; нет `runserver` в production.
- В compose у БД есть healthcheck, `web` ждёт `service_healthy`.
- Пароли и ключи не прописаны в compose и в Dockerfile; `.env` в `.gitignore`.
- Данные PostgreSQL лежат в именованном volume.

**Тесты**
- Покрыты успешный путь, ошибки, граничные и «вредоносные» входные данные.
