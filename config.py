"""SQLAlchemy engine — точно як у Лістингу 40 розділу 6 курсової.

Підключається до контейнера analytics-mysql (analytics/docker-compose.yml).
Хост-порт — 3309, всередині контейнера 3306. Init-скрипти бінд-маунтяться
з ../mobile_app/db/init/, тож схема, процедури і тригери ідентичні застосунку.
"""
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

DB_URI = (
    "mysql+mysqlconnector://root:rootpass"
    "@127.0.0.1:3309/carsharing?charset=utf8mb4"
)

ENGINE: Engine = create_engine(
    DB_URI,
    pool_pre_ping=True,
    pool_recycle=3600,
    future=True,
)
