# Production Resources API

FastAPI 0.104 · SQLAlchemy 2.0 async · Pydantic v2 · Alembic · PostgreSQL · Python 3.11+

## Быстрый старт (Docker)

```bash
cp .env.example .env
make docker-up
# API:  http://localhost:8000
# Docs: http://localhost:8000/docs
```

## Локальный запуск

```bash
# 1. Зависимости
make install

# 2. PostgreSQL (или запустить только БД через docker)
docker compose up db -d

# 3. Переменные окружения
cp .env.example .env

# 4. Миграции
make upgrade

# 5. Dev-сервер
make dev
```

## Тесты

```bash
make test        # pytest + покрытие
make typecheck   # mypy strict
make lint        # ruff
```

## Структура проекта

```
app/
├── main.py                  — FastAPI app, lifespan, глобальные обработчики
├── core/
│   ├── config.py            — Pydantic Settings
│   ├── database.py          — async engine + session
│   ├── dependencies.py      — SessionDep, auth-ready заглушки
│   ├── exceptions.py        — AppException, NotFoundException, ConflictException
│   └── logging.py           — Loguru JSON formatter + trace_id
├── common/
│   ├── models.py            — Line, Product, BatchSize, Packaging (ORM)
│   └── schemas.py           — PaginatedResponse[T], MessageResponse
└── modules/
    ├── lines/               — router · service · repository · schemas
    ├── products/            — router · service · repository · schemas
    ├── batch_sizes/         — router · service · repository · schemas
    └── packaging/           — router · service · repository · schemas

alembic/
├── env.py                   — async-compatible Alembic env
├── script.py.mako
└── versions/
    └── 0001_initial.py      — создание всех таблиц

tests/
├── conftest.py              — SQLite in-memory, AsyncClient, dependency override
├── test_health.py
├── test_lines.py            — happy-path + 404 + 409 + 422
├── test_products.py
├── test_batch_sizes.py
└── test_packaging.py
```

## API Endpoints

| Метод  | Путь                                    | Описание                    |
|--------|-----------------------------------------|-----------------------------|
| GET    | /api/v1/lines                           | Список линий                |
| POST   | /api/v1/lines                           | Создание линии              |
| GET    | /api/v1/lines/{id}                      | Детали линии                |
| PUT    | /api/v1/lines/{id}                      | Обновление линии            |
| DELETE | /api/v1/lines/{id}                      | Удаление линии              |
| GET    | /api/v1/products                        | Список продуктов            |
| POST   | /api/v1/products                        | Создание продукта           |
| GET    | /api/v1/products/{id}                   | Детали + batch_sizes + packaging |
| PUT    | /api/v1/products/{id}                   | Обновление продукта         |
| DELETE | /api/v1/products/{id}                   | Удаление продукта           |
| GET    | /api/v1/products/{id}/batch-sizes       | Список размеров партий      |
| POST   | /api/v1/products/{id}/batch-sizes       | Создание размера партии     |
| PUT    | /api/v1/batch-sizes/{id}                | Обновление                  |
| DELETE | /api/v1/batch-sizes/{id}                | Удаление                    |
| GET    | /api/v1/products/{id}/packaging         | Список материалов           |
| POST   | /api/v1/products/{id}/packaging         | Создание материала          |
| PUT    | /api/v1/packaging/{id}                  | Обновление                  |
| DELETE | /api/v1/packaging/{id}                  | Удаление                    |
| GET    | /health                                 | Health check                |

## Генерация новой миграции

```bash
make migrate msg="add_field_to_products"
make upgrade
```

## Логирование

Все логи в JSON-формате с полями `timestamp`, `level`, `module`, `message`, `trace_id`:
- stdout всегда
- файл `logs/app.log` (ротация 10 MB, хранение 7 дней)

## Auth-Ready

В `app/core/dependencies.py` находятся закомментированные заглушки `get_current_user` и `CurrentUserDep`.
Для включения авторизации: реализовать функцию, раскомментировать `CurrentUserDep` в нужных роутерах.
