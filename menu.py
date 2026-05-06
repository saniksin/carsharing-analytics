"""Інтерактивне CLI-меню для запитів і візуалізацій з Розділу 6 курсової.

Запуск:
    docker compose up -d   # підніме analytics-mysql і одразу заповнить дані
    uv sync
    uv run python menu.py
"""
import importlib
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text
from tabulate import tabulate

from config import ENGINE

ROOT = Path(__file__).parent
QUERIES_DIR = ROOT / "queries"
CHARTS_DIR = ROOT / "charts"
OUTPUT_DIR = ROOT / "output"

QUERIES = [
    ("01", "Лістинг 41", "Динаміка виручки за 90 днів (WITH ROLLUP)", "q01_revenue_dynamics.sql"),
    ("02", "Лістинг 42", "Активні поїздки/авто/клієнти зараз", "q02_active_trips.sql"),
    ("03", "Лістинг 43", "Розподіл по тарифних категоріях", "q03_tariff_distribution.sql"),
    ("04", "Лістинг 44", "ТОП-10 парковальних зон (30 днів)", "q04_top_zones.sql"),
    ("05", "Лістинг 45", "Середній чек/тривалість будні vs вихідні", "q05_weekday_weekend.sql"),
    ("06", "Лістинг 46", "Утилізація автопарку (30 днів)", "q06_utilization.sql"),
    ("07", "Лістинг 47", "ТО-частотність по моделях (180 днів)", "q07_maintenance_freq.sql"),
    ("08", "Лістинг 48", "ROI кожного автомобіля", "q08_roi.sql"),
    ("09", "Лістинг 49", "LTV клієнтів (ТОП-100)", "q09_ltv.sql"),
    ("10", "Лістинг 50", "Регулярні клієнти (5+ поїздок за 60 днів)", "q10_regular_clients.sql"),
    ("11", "Лістинг 51", "Сплячі клієнти (>60 днів без поїздок)", "q11_churn.sql"),
]

CHARTS = [
    ("g1", "Лістинг 41а", "Рис. 6.1 Кількість поїздок за днями (line)", "chart_03_trips_by_day"),
    ("g2", "Лістинг 43а", "Рис. 6.2 Розподіл доходу по тарифах (pie)", "chart_02_tariff_pie"),
    ("g3", "Лістинг 44а", "Рис. 6.3 Завантаженість зон (hbar)", "chart_04_zones_bar"),
    ("g4", "Лістинг 45а", "Рис. 6.4 Розподіл тривалості поїздок (hist)", "chart_05_duration_hist"),
    ("g5", "Лістинг 47а", "Рис. 6.5 Топ-5 моделей за поїздками (bar)", "chart_01_top_models"),
    ("g6", "Лістинг 51а", "Рис. 6.6 Структура штрафів (donut)", "chart_06_fines_donut"),
]


def check_connection(max_wait_sec: int = 120) -> bool:
    """Підключається до БД з ретраями.

    При першому `docker compose up -d` MySQL відкриває порт ще до того,
    як завершуються init-скрипти (~60-90с). До завершення init він
    рветиме з'єднання — тому тут терплячий ретрай із прогрес-точками.
    """
    import time

    deadline = time.monotonic() + max_wait_sec
    attempt = 0
    last_err = None
    while time.monotonic() < deadline:
        attempt += 1
        try:
            with ENGINE.connect() as conn:
                conn.execute(text("SELECT 1 FROM trips LIMIT 1"))
            if attempt > 1:
                print(" готово.")
            return True
        except Exception as e:
            last_err = e
            if attempt == 1:
                print("Чекаю поки analytics-mysql завершить init-скрипти", end="", flush=True)
            else:
                print(".", end="", flush=True)
            time.sleep(3)

    print(f"\n[ПОМИЛКА] Не вдалось підключитись до MySQL: {last_err}")
    print("Перевірте, що контейнер analytics-mysql запущений:")
    print("    docker compose ps   # має бути 'healthy'")
    print("    docker compose logs mysql   # перевірити прогрес init-скриптів")
    return False


def print_menu():
    print()
    print("=" * 64)
    print("  АНАЛІТИКА КАРШЕРИНГУ — Розділ 6 курсової")
    print("=" * 64)
    print("  SQL-запити (виводять таблицю):")
    for code, listing, title, _ in QUERIES:
        print(f"    [{code}] {listing:11} {title}")
    print()
    print("  Візуалізації (генерують PNG в output/):")
    for code, listing, title, _ in CHARTS:
        print(f"    [{code}] {listing:11} {title}")
    print()
    print("  Дії:")
    print("    [a]   Запустити ВСІ графіки підряд")
    print("    [q]   Вийти")
    print("=" * 64)


def run_query(sql_file: str):
    path = QUERIES_DIR / sql_file
    sql = path.read_text(encoding="utf-8")
    print(f"\n--- {sql_file} ---")
    print(sql.strip())
    print("-" * 64)
    try:
        df = pd.read_sql(sql, ENGINE)
    except Exception as e:
        print(f"[ПОМИЛКА виконання]: {e}")
        return
    if df.empty:
        print("(порожній результат)")
        return
    print(tabulate(df.head(50), headers="keys", tablefmt="github",
                   showindex=False, floatfmt=".2f"))
    if len(df) > 50:
        print(f"... ще {len(df) - 50} рядків")
    print(f"\nРядків: {len(df)}")


def run_chart(module_name: str):
    sys.path.insert(0, str(CHARTS_DIR))
    try:
        mod = importlib.import_module(module_name)
        importlib.reload(mod)
    except Exception as e:
        print(f"[ПОМИЛКА імпорту]: {e}")
        return
    finally:
        if str(CHARTS_DIR) in sys.path:
            sys.path.remove(str(CHARTS_DIR))

    OUTPUT_DIR.mkdir(exist_ok=True)
    try:
        out_path = mod.main(str(OUTPUT_DIR))
    except Exception as e:
        print(f"[ПОМИЛКА генерації]: {e}")
        return
    print(f"\n[OK] Збережено: {out_path}")
    if os.environ.get("DISPLAY") or sys.platform == "darwin" or sys.platform.startswith("win"):
        try:
            opener = "xdg-open" if sys.platform.startswith("linux") else \
                     ("open" if sys.platform == "darwin" else "start")
            subprocess.Popen([opener, out_path],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        except Exception:
            pass


def run_all_charts():
    OUTPUT_DIR.mkdir(exist_ok=True)
    for _, _, title, mod_name in CHARTS:
        print(f"\n>>> {title}")
        run_chart(mod_name)


def normalize_choice(s: str) -> str:
    """Прив'язує введення до канонічних кодів меню.

    Приймає '1' як '01', 'g 3' як 'g3', 'G2' як 'g2'. Це звільняє від
    leading zero (зручніше з клавіатури).
    """
    s = s.strip().lower().replace(" ", "")
    if not s:
        return s
    if s.isdigit() and len(s) == 1:
        return f"0{s}"  # "1" -> "01"
    return s


def main():
    if not check_connection():
        return
    while True:
        print_menu()
        choice = normalize_choice(input("Ваш вибір: "))
        if not choice:
            continue
        if choice in ("q", "quit", "exit"):
            print("Вихід.")
            return
        if choice == "a":
            run_all_charts()
            continue

        # Запит
        for code, _, _, sql_file in QUERIES:
            if choice == code:
                run_query(sql_file)
                break
        else:
            # Графік
            for code, _, _, mod_name in CHARTS:
                if choice == code:
                    run_chart(mod_name)
                    break
            else:
                print(f"\n[?] Невідомий пункт: {choice!r}")


if __name__ == "__main__":
    main()
