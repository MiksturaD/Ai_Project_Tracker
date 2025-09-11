# AI Project Tracker

Проект (backend FastAPI + frontend Next.js + Telegram Bot) для управления проектами с помощью AI.

## Требования
- Docker Desktop (включая Docker Compose)
- Порт 8000 (backend), 3000 (frontend), 5432 (Postgres) свободны
- Windows PowerShell (команды адаптированы под Windows)

## Быстрый старт (Production режим)
1) Создайте `.env` в корне (рядом с `docker-compose.yml`):
```
TELEGRAM_BOT_TOKEN=<ваш_бот_токен_или_test>
OPENAI_API_KEY=<ваш_ключ_или_test>
JWT_SECRET_KEY=<случайная_строка_64b>
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=admin123
```
- Сгенерировать `JWT_SECRET_KEY` (PowerShell):
```
[Convert]::ToBase64String([System.Security.Cryptography.RandomNumberGenerator]::GetBytes(64))
```

2) Запустите базу и бэкенд:
```
docker compose up -d postgres backend
```
Проверка:
```
Invoke-WebRequest http://localhost:8000/api/health | Select-Object -ExpandProperty Content
```
Ожидается: `{"status":"ok"}`

3) Зарегистрируйте администратора (однократно):
```
Invoke-WebRequest -Method POST http://localhost:8000/api/auth/register_admin
```

4) Получите токен администратора:
```
Invoke-RestMethod -Method POST http://localhost:8000/api/auth/token -ContentType "application/x-www-form-urlencoded" -Body @{ username=$env:ADMIN_EMAIL; password=$env:ADMIN_PASSWORD }
```
Сохраните `access_token`.

5) Соберите и запустите фронтенд (без монтирования кода):
В `docker-compose.yml` у сервиса `frontend` не должно быть `volumes:`. Затем:
```
docker compose build --no-cache frontend
docker compose up -d frontend
```
Откройте фронт: `http://localhost:3000`

6) Авторизация на фронте через cookie (вариант для быстрого входа):
- Откройте `http://localhost:3000`, нажмите F12 → Console и выполните:
```
document.cookie = "auth_token=ВАШ_ТОКЕН; path=/";
```
- Обновите страницу.

7) (Опционально) Запуск Telegram-бота:
```
docker compose up -d telegram_bot
docker compose logs telegram_bot --tail=100
```

## Режим разработки (Dev)
Если хотите разрабатывать фронтенд с live‑reload:
- В `docker-compose.yml` можно добавить монтирование кода к `frontend` и запускать `npm run dev`:
```
# пример (идея):
# frontend:
#   build: ./frontend
#   command: npm run dev
#   ports:
#     - "3000:3000"
#   environment:
#     - NEXT_PUBLIC_API_URL=http://localhost:8000
#   volumes:
#     - ./frontend:/app
#     - /app/node_modules
```
Важно: при монтировании кода не используйте `next start` без предварительного `npm run build` — папка `.next` будет перезатираться.

## Полезные команды
- Статус контейнеров: `docker compose ps`
- Логи сервиса: `docker compose logs <service> --tail=200`
- Перезапуск сервиса: `docker compose restart <service>`
- Полная пересборка сервиса: `docker compose build --no-cache <service>`
- Остановка и удаление сервиса: `docker compose stop <service> && docker compose rm -f <service>`

## Точки API (основные)
- Health: `GET http://localhost:8000/api/health`
- Auth (админ):
  - `POST /api/auth/register_admin` (однократно)
  - `POST /api/auth/token` (form-encoded: `username`, `password`)
- Users: `GET /api/users` (требует `Authorization: Bearer <token>`)
- Projects: `GET /api/projects`
- Tasks update: `PUT /api/projects/{projectId}/tasks/{taskId}` (body: `{ status: "..." }`)
- AI Review: `POST /api/ai/review/{projectId}`

## Переменные окружения
- `DATABASE_URL` — задаётся в compose (бэкенд и бот смотрят на `postgres`)
- `TELEGRAM_BOT_TOKEN` — токен телеграм‑бота
- `OPENAI_API_KEY` — ключ OpenAI (для AI‑функций). Для отладки можно указать `test`
- `JWT_SECRET_KEY` — секрет для подписи JWT (обязательно длинный случайный)
- `ADMIN_EMAIL`, `ADMIN_PASSWORD` — учётка администратора (используется для `/api/auth/token`)
- `NEXT_PUBLIC_API_URL` (frontend) — URL бэкенда, по умолчанию `http://localhost:8000`

## Частые проблемы и решения
- "version is obsolete" при `docker compose`: предупреждение, можно удалить строку `version:` из compose для чистоты.
- Frontend ошибка `ENOENT: ... /.next/BUILD_ID`:
  - Уберите `volumes:` у `frontend` и пересоберите образ с `--no-cache`.
- Ошибки импортов в backend (`attempted relative import beyond top-level package`):
  - Проверьте относительные импорты внутри `app/` и экспорты в `app/models/__init__.py` и `app/schemas/__init__.py`.
- Pydantic `EmailStr` требует пакет `email-validator`:
  - Добавьте в `backend/requirements.txt`: `email-validator==2.1.0.post1`
- Модуль `schedule` для AI‑трекера:
  - Добавьте в `backend/requirements.txt`: `schedule==1.2.1` или временно отключите запуск трекера через флаг окружения.

## Структура репозитория
- `backend/` — FastAPI, SQLAlchemy, Alembic (модели/схемы/роуты в `app/`)
- `frontend/` — Next.js 14, React 18, Tailwind
- `telegram_bot/` — python-telegram-bot 20
- `docker-compose.yml` — сборка и запуск сервисов
- `.env` — секреты и конфигурация (не коммитить)

## Лицензия
MIT (или укажите свою, если требуется).
