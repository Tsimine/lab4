# Ревью кода агента (часть «вы ревьюите»)

Вызовите: `Сделай ревью проекта с помощью skills server-code-review и django-docker-review`
и затем проверьте сами по списку. Для отчёта запишите, что нашли и что исправили.

| № | Проверка | Где смотреть | Нашёл / исправил |
|---|---|---|---|
| 1 | SECRET_KEY не в коде | config/settings.py | |
| 2 | DEBUG выключен по умолчанию | config/settings.py | |
| 3 | ALLOWED_HOSTS не `*` | config/settings.py | |
| 4 | Нет сырого SQL | quiz/views.py | |
| 5 | Ответы пользователя валидируются | quiz/views.py | |
| 6 | Нет N+1 запросов | quiz/views.py | |
| 7 | CSRF-токен в форме | quiz/templates/quiz/quiz.html | |
| 8 | Не root в контейнере, нет runserver | Dockerfile | |
| 9 | Healthcheck БД, depends_on service_healthy | docker-compose.yml | |
| 10 | Пароли не в compose, `.env` в .gitignore | docker-compose.yml, .gitignore | |
| 11 | Тесты проходят и покрывают ошибки | quiz/tests.py | |
| 12 | Миграции есть | quiz/migrations/ | |

Типичные дефекты, которые агент мог допустить: пароль БД в compose, `DEBUG=True`,
`ALLOWED_HOSTS=["*"]`, `runserver` в контейнере, нет healthcheck, нет миграций, нет тестов.
