# Crime Empire

Telegram MMORPG-бот о криминальном мире. Каждая группа в Telegram — отдельный игровой сервер со своей экономикой, игроками и территориями.

## Возможности

### Игровые системы
- **Преступления** — карманные кражи и ограбления с шансом успеха, зависящим от экипировки
- **PvP** — бои между игроками с наградами за победу
- **Бизнес** — лавка, казино, шахта с пассивным доходом и прокачкой
- **Гараж** — покупка и продажа машин (Lada, Toyota, BMW и др.)
- **Казино** — рулетка (x2, x14) и слоты (x10, x2)
- **Магазин** — оружие и броня, дающие бонусы к преступлениям
- **Банк** — вклады и снятие средств
- **Работа** — 5 профессий с разными требованиями и доходом
- **Ежедневный бонус** — 100–500$ каждые 24 часа
- **Патруль** — повышение уровня розыска

### Команды

| Команда | Описание |
|---------|----------|
| `/start` | Регистрация в игре |
| `/help` | Справка по игре |
| `/me` | Профиль игрока |
| `!меню` | Открыть главное меню |
| `!ограбить @username` | Ограбить игрока (работает через реплай) |
| `!напасть @username` | PvP-бой (работает через реплай) |
| `!ограбить история` | История ограблений |
| `!патруль` | Повысить уровень розыска |

### Технические особенности
- **Мультитенантность** — `group_id` изолирует данные между группами
- **Авто-регистрация** — аккаунт создаётся при любом взаимодействии
- **Защита кнопок** — только владелец может нажимать свои кнопки
- **Безопасная обработка callback** — утилита `safe_edit` для ошибок "message is not modified"

## Стек

- Python 3.12
- aiogram 3.12
- SQLAlchemy 2.0 + asyncpg (PostgreSQL)
- Redis
- Docker + Docker Compose

## Быстрый старт

### Docker (рекомендуется)

```bash
git clone https://github.com/username/crime-empire.git
cd crime-empire
cp .env.example .env
# Впиши BOT_TOKEN в .env
docker compose up -d --build
```

### Локально

```bash
git clone https://github.com/username/crime-empire.git
cd crime-empire
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
cp .env.example .env
# Впиши BOT_TOKEN и DATABASE_URL в .env
python -m app.scripts.migrate  # Создание таблиц
python -m app.bot               # Запуск бота
```

### .env

```env
BOT_TOKEN=ваш_токен_бота
DATABASE_URL=postgresql+asyncpg://crime:crime@localhost:5432/crime_empire
REDIS_URL=redis://localhost:6379/0
```

## Структура проекта

```
crime_new/
├── app/
│   ├── bot.py                 # Точка входа
│   ├── config.py              # Настройки (pydantic-settings)
│   ├── db/                    # Подключение к БД
│   ├── handlers/              # Обработчики команд и кнопок
│   │   ├── commands.py        # Текстовые команды (!ограбить, !напасть)
│   │   ├── crime.py           # Преступления
│   │   ├── pvp.py             # PvP-бои
│   │   ├── business.py        # Бизнес
│   │   ├── garage.py          # Гараж
│   │   ├── casino.py          # Казино
│   │   ├── daily.py           # Ежедневный бонус
│   │   ├── bank.py            # Банк
│   │   ├── job.py             # Работа
│   │   ├── shop.py            # Магазин
│   │   ├── patrol.py          # Патруль
│   │   ├── profile.py         # Профиль
│   │   └── help.py            # Справка и меню
│   ├── keyboards/             # Инлайн-клавиатуры
│   ├── middlewares/           # Middleware
│   │   ├── group_context.py   # Изоляция групп (group_id)
│   │   └── auto_register.py   # Авто-регистрация
│   ├── models/                # SQLAlchemy модели
│   ├── repositories/          # Репозитории (доступ к БД)
│   ├── services/              # Бизнес-логика
│   ├── scripts/               # Скрипты (миграция)
│   └── utils/                 # Утилиты (safe_edit, owner_check)
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Лицензия

MIT
