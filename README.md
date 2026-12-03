# Weather App

Веб-приложение прогноза погоды на данных [Open-Meteo](https://open-meteo.com/).
Бэкенд на Python проксирует внешние API и держит ключ в секрете, фронтенд на
React отображает текущую погоду, почасовой график и прогноз на неделю.
При первом открытии приложение определяет город по геолокации браузера
(обратный геокодинг через [Nominatim/OSM](https://nominatim.openstreetmap.org/)).
Оформление — тёмный bento: плоские плитки разного размера, мягкие тональные
акценты и золотая подсветка ключевых значений.

## Стек

| Слой      | Технологии                                                        |
| --------- | ----------------------------------------------------------------- |
| Backend   | Python 3.12+, FastAPI, Pydantic v2, httpx, uvicorn                 |
| Frontend  | React 19, TypeScript, Vite                                        |
| Инфра     | Docker, docker-compose, nginx                                     |
| Качество  | ruff + pytest (backend), ESLint + tsc + vitest (frontend)         |

## Структура

```
weather/
├─ .env.example          # шаблон переменных окружения
├─ .env                  # локальные значения (не коммитится)
├─ docker-compose.yml
├─ backend/
│  ├─ app/
│  │  ├─ api/routes/     # health, geocoding, weather
│  │  ├─ core/           # config, logging, exceptions
│  │  ├─ schemas/        # Pydantic-модели
│  │  ├─ services/       # клиент Open-Meteo
│  │  └─ main.py
│  └─ tests/
└─ frontend/
   └─ src/
      ├─ api/            # HTTP-клиент
      ├─ components/     # UI-компоненты
      ├─ hooks/          # useDebounce, useGeolocation
      ├─ lib/            # форматирование, WMO-коды
      └─ types/
```

## Переменные окружения

Скопируйте шаблон и при необходимости отредактируйте:

```powershell
Copy-Item .env.example .env
```

| Переменная            | Назначение                                                        |
| --------------------- | ----------------------------------------------------------------- |
| `APP_ENV`             | Имя окружения (`development`, `production`)                       |
| `LOG_LEVEL`           | Уровень логирования                                               |
| `OPEN_METEO_API_KEY`  | Необязательный ключ платного тарифа. Пусто = бесплатный тариф     |
| `OPEN_METEO_BASE_URL` | Базовый URL forecast API                                          |
| `GEOCODING_BASE_URL`  | Базовый URL geocoding API                                         |
| `NOMINATIM_BASE_URL`  | Базовый URL обратного геокодинга (OSM)                            |
| `NOMINATIM_USER_AGENT`| User-Agent для Nominatim (обязателен, укажите свой контакт/URL)   |
| `HTTP_TIMEOUT`        | Таймаут запросов к внешним API, секунды                           |
| `CORS_ORIGINS`        | Разрешённые origin'ы через запятую                                 |

> Бесплатный тариф Open-Meteo не требует API-ключа. Если ключ задан, бэкенд
> добавляет его к запросам, а фронтенд ключ никогда не видит.

## Локальный запуск

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

Документация API: <http://localhost:8000/docs>

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Приложение: <http://localhost:5173>. Vite проксирует `/api` на `localhost:8000`,
поэтому CORS в разработке не мешает.

## Docker

```powershell
Copy-Item .env.example .env
docker compose up --build
```

- Frontend: <http://localhost:5173>
- Backend: <http://localhost:8000/api/v1/health>

## API

| Метод | Путь                       | Описание                                      |
| ----- | -------------------------- | --------------------------------------------- |
| GET   | `/api/v1/health`           | Статус сервиса                                |
| GET   | `/api/v1/geocode`          | Поиск локации: `?name=Москва&count=5`         |
| GET   | `/api/v1/reverse-geocode`  | Координаты → город: `?latitude=..&longitude=..` |
| GET   | `/api/v1/weather`          | Прогноз: `?latitude=55.75&longitude=37.61`    |

Дополнительно у `/weather` есть `units=metric|imperial` и
`forecast_days=1..16`. Ошибки внешнего API возвращаются как `502` с телом
`{"error": "upstream_error", ...}`.

## Геолокация

При загрузке фронтенд запрашивает координаты у браузера и отправляет их на
`/api/v1/reverse-geocode`, чтобы получить город и страну. Если доступ запрещён
или сервис недоступен, показывается подсказка и остаётся ручной поиск. Кнопка
«Моё местоположение» в шапке запускает определение повторно.

> Браузерная геолокация работает только в безопасном контексте: `localhost`
> или `https://`. При открытии по `http://<LAN-IP>` браузер заблокирует запрос.

Nominatim требует осмысленный `User-Agent` и ограничивает частоту запросов
(1 запрос/сек). Для продакшена укажите в `NOMINATIM_USER_AGENT` реальный контакт.

## Тесты и проверки

```powershell
# Backend
cd backend
ruff check .
ruff format --check .
pytest

# Frontend
cd frontend
npm run typecheck
npm run lint
npm test
npm run build
```
