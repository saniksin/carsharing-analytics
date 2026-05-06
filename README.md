# Аналітика каршерингу — Розділ 6 курсової

Інтерактивний CLI для запуску 11 SQL-запитів і 6 візуалізацій з Розділу 6
"Обробка та візуалізація даних" курсової роботи з БД.

Стек самодостатній: власний MySQL у Docker (порт 3309), Python-скрипти
запускаються локально через uv.

## Залежності

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) (`pip install uv` або `curl -LsSf https://astral.sh/uv/install.sh | sh`)
- Docker + Docker Compose

## Запуск

```bash
cd carsharing-analytics/

# 1. Підняти БД у власному контейнері (analytics-mysql:3309).
#    Init виконує всі скрипти з ./db-init/ по черзі:
#    01_create_tables → 02_insert_data → 03_extra_data →
#    04_procedures_triggers → 05_analytics_seed.
docker compose up -d
docker compose ps   # дочекатися "healthy"

# 2. Поставити Python-залежності
uv sync

# 3. Запустити інтерактивне меню
uv run python menu.py
```

Все. Жодних додаткових кроків — БД одразу з повним датасетом для графіків.

## Скидання БД

```bash
docker compose down -v   # знищить volume analytics-data
docker compose up -d     # знов виконає init-скрипти і застосує сід
```

## Регенерація сіду

`db-init/05_analytics_seed.sql` — статичний артефакт, згенерований
скриптом `seed_gen.py` із фіксованим `random.seed(42)`. Якщо хочете
змінити обсяг чи форму сіду — відредагуйте `seed_gen.py` і запустіть:

```bash
uv run python seed_gen.py     # перепише db-init/05_analytics_seed.sql
docker compose down -v && docker compose up -d   # застосуйте новий сід
```

## Структура

```
analytics/
├── docker-compose.yml             # MySQL 8.4 на порту 3309
├── pyproject.toml                 # uv-маніфест
├── config.py                      # SQLAlchemy ENGINE (Лістинг 40 курсової)
├── seed_gen.py                    # генератор статичного SQL-сіду (devtool)
├── db-init/                       # bind-mount в /docker-entrypoint-initdb.d/
│   ├── 01_create_tables.sql       # схема (Розділ 2)
│   ├── 02_insert_data.sql         # початкові дані
│   ├── 03_extra_data.sql          # клієнти на модерації
│   ├── 04_procedures_triggers.sql # процедури і тригери (Розділ 5.3-5.4)
│   ├── 05_analytics_seed.sql      # широкий сід для Розділу 6
│   └── client.cnf                 # utf8mb4 для CLI-сесій
├── menu.py                        # головний інтерактивний скрипт
├── queries/                       # 11 SQL-запитів (Лістинги 41-51)
├── charts/                        # 6 Python-візуалізацій (Лістинги 41а, 43а, 44а, 45а, 47а, 51а)
└── output/                        # сюди зберігаються згенеровані PNG
```

## Підключення

`config.py` підключається до `127.0.0.1:3309`. Якщо порт зайнятий —
поміняйте відповідне число у `docker-compose.yml` (`ports:`) та у
`DB_URI` (`config.py`). Стек повністю незалежний від інших проектів.
