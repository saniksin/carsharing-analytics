"""Одноразовий генератор фіксованого SQL-сіду для аналітики.

Запускається ОДИН РАЗ при оновленні логіки сіду:
    uv run python seed_gen.py

Результат — db-init/05_analytics_seed.sql, який монтується в
/docker-entrypoint-initdb.d/ контейнера analytics-mysql і виконується
автоматично після початкових скриптів mobile_app/db/init/.

random.seed(42) гарантує детермінований вихід — повторний прогін дає
байт-в-байт той самий SQL.
"""
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

NOW = datetime(2026, 5, 6, 12, 0, 0)
OUT = Path(__file__).parent / "db-init" / "05_analytics_seed.sql"

# ---- Дзеркало існуючих даних з mobile_app/db/init/02_insert_data.sql ----
EXISTING_CLIENTS = [1, 2, 3, 4, 5]  # active клієнти; 6, 7 — under_review

EXISTING_CARS = [
    # (car_id, tariff_id) — з 02_insert_data.sql
    (1, 1), (2, 2), (3, 1), (4, 1), (5, 1), (6, 2), (7, 1), (8, 3),
    (9, 1), (10, 2), (11, 3), (12, 4),
]

ZONE_IDS = [1, 2, 3, 4, 5]
TARIFFS = {1: 4.20, 2: 6.50, 3: 9.00, 4: 3.00, 5: 5.50}

NEW_CLIENTS = [
    ("Шевченко Олена Володимирівна", "shevchenko.o"),
    ("Бойко Андрій Михайлович", "boyko.a"),
    ("Лисенко Тетяна Олегівна", "lysenko.t"),
    ("Кравчук Володимир Петрович", "kravchuk.v"),
    ("Пилипенко Марина Ігорівна", "pylypenko.m"),
    ("Гончарук Олексій Сергійович", "honcharuk.o"),
    ("Ткач Анастасія Володимирівна", "tkach.a"),
    ("Романюк Дмитро Юрійович", "romanyuk.d"),
    ("Білоус Юлія Андріївна", "bilous.y"),
    ("Захарчук Євген Степанович", "zaharchuk.y"),
    ("Литвин Ірина Миколаївна", "lytvyn.i"),
    ("Мороз Богдан Васильович", "moroz.b"),
    ("Кушнір Світлана Анатоліївна", "kushnir.s"),
]

FINE_TYPES = [
    ("speeding", 510, "Перевищення швидкості на 25 км/год"),
    ("parking", 340, "Паркування у забороненому місці"),
    ("smoking", 1700, "Куріння в салоні авто"),
    ("dirt", 850, "Забруднення салону"),
    ("late_return", 425, "Затримка повернення авто понад 30 хв"),
]

MAINT_TYPES = [
    ("inspection", (800, 1500), "Планове ТО"),
    ("repair", (2000, 6500), "Ремонт після поломки"),
    ("wash", (250, 400), "Мийка"),
    ("cleaning", (500, 900), "Хімчистка салону"),
]


def fmt_dt(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def fmt_d(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d")


def gen_phone(used: set) -> str:
    while True:
        prefix = random.choice(["+38063", "+38066", "+38068", "+38095", "+38096", "+38099"])
        num = f"{prefix}{random.randint(1000000, 9999999)}"
        if num not in used:
            used.add(num)
            return num


def main():
    lines = [
        "-- ============================================================",
        "-- 05_analytics_seed.sql — широкий тестовий датасет для Розділу 6.",
        "-- Згенеровано analytics/seed_gen.py (random.seed=42, детерміновано).",
        "-- Виконується автоматично docker-entrypoint-initdb.d при першому",
        "-- запуску контейнера analytics-mysql.",
        "-- ============================================================",
        "USE carsharing;",
        "",
    ]

    used_phones: set[str] = set()
    new_client_ids = list(range(8, 8 + len(NEW_CLIENTS)))  # 8..20
    lines.append("-- 13 нових клієнтів (status='active'). 3 останніх — 'сплячі' для q11.")
    lines.append("INSERT INTO clients (full_name, phone, email, birth_date, status, registered_at) VALUES")
    rows = []
    for (name, prefix) in NEW_CLIENTS:
        phone = gen_phone(used_phones)
        email = f"{prefix}.{random.randint(1000, 9999)}@example.com"
        birth = datetime(random.randint(1975, 2002), random.randint(1, 12), random.randint(1, 28))
        reg = NOW - timedelta(days=random.randint(120, 400))
        rows.append(
            f"  ('{name}', '{phone}', '{email}', '{fmt_d(birth)}', 'active', '{fmt_dt(reg)}')"
        )
    lines.append(",\n".join(rows) + ";")
    lines.append("")

    all_clients = EXISTING_CLIENTS + new_client_ids
    churn_clients = set(new_client_ids[-3:])

    next_trip_id = 7  # після 6 поїздок з 02_insert_data.sql
    trip_rows = []
    payment_rows = []

    for _ in range(280):
        client_id = random.choice(all_clients)
        if client_id in churn_clients:
            days_ago = random.randint(65, 89)
        else:
            days_ago = random.randint(0, 89)
        date = NOW - timedelta(days=days_ago)
        weekend_boost = 1.4 if date.weekday() >= 5 else 1.0
        if random.random() > weekend_boost / 1.5:
            continue

        car_id, tariff_id = random.choice(EXISTING_CARS)
        ppm = TARIFFS[tariff_id]
        start_zone = random.choice(ZONE_IDS)
        end_zone = random.choice(ZONE_IDS)

        duration_min = max(15, int(random.gauss(35, 18)))
        if random.random() < 0.05:
            duration_min = random.randint(80, 130)

        start_time = date.replace(
            hour=random.randint(7, 22),
            minute=random.randint(0, 59),
            second=0, microsecond=0,
        )
        end_time = start_time + timedelta(minutes=duration_min)
        distance_km = round(duration_min * random.uniform(0.4, 0.7), 2)
        total_cost = round(duration_min * ppm, 2)

        trip_rows.append(
            f"  ({client_id}, {car_id}, {start_zone}, {end_zone}, "
            f"'{fmt_dt(start_time)}', '{fmt_dt(end_time)}', "
            f"{duration_min}, {distance_km}, {total_cost}, 'completed')"
        )

        pay_method = random.choice(["card", "google_pay", "apple_pay"])
        paid_at = end_time + timedelta(seconds=random.randint(5, 30))
        payment_rows.append(
            f"  ({client_id}, {next_trip_id}, NULL, 'trip', "
            f"{total_cost}, '{pay_method}', '{fmt_dt(paid_at)}', 'success')"
        )
        next_trip_id += 1

    lines.append(f"-- {len(trip_rows)} completed-поїздок за 90 днів")
    lines.append("INSERT INTO trips (client_id, car_id, start_zone_id, end_zone_id, start_time, end_time, duration_min, distance_km, total_cost, status) VALUES")
    lines.append(",\n".join(trip_rows) + ";")
    lines.append("")

    lines.append(f"-- {len(payment_rows)} платежів типу 'trip' (status='success')")
    lines.append("INSERT INTO payments (client_id, trip_id, fine_id, payment_type, amount, payment_method, paid_at, status) VALUES")
    lines.append(",\n".join(payment_rows) + ";")
    lines.append("")

    fine_rows = []
    trip_ids_for_fines = random.sample(range(7, next_trip_id), k=min(40, next_trip_id - 7))
    for trip_id in trip_ids_for_fines:
        ftype, amount, desc = random.choice(FINE_TYPES)
        status = "paid" if random.random() < 0.7 else "unpaid"
        issued = NOW - timedelta(days=random.randint(0, 89))
        fine_rows.append(
            f"  ({trip_id}, '{ftype}', {amount}, '{desc}', "
            f"'{fmt_dt(issued)}', '{status}')"
        )
    lines.append(f"-- {len(fine_rows)} штрафів (70% paid, 30% unpaid)")
    lines.append("INSERT INTO fines (trip_id, fine_type, amount, description, issued_at, status) VALUES")
    lines.append(",\n".join(fine_rows) + ";")
    lines.append("")

    maint_rows = []
    for _ in range(20):
        car_id = random.choice([c[0] for c in EXISTING_CARS])
        st_type, (lo, hi), desc = random.choice(MAINT_TYPES)
        start = NOW - timedelta(days=random.randint(0, 179))
        duration_h = random.choice([2, 4, 8, 24])
        cost = round(random.uniform(lo, hi), 2)
        maint_rows.append(
            f"  ({car_id}, '{st_type}', '{fmt_dt(start)}', "
            f"'{fmt_dt(start + timedelta(hours=duration_h))}', {cost}, '{desc}')"
        )
    lines.append(f"-- {len(maint_rows)} ТО-записів за 180 днів")
    lines.append("INSERT INTO maintenance (car_id, service_type, start_date, end_date, cost, description) VALUES")
    lines.append(",\n".join(maint_rows) + ";")
    lines.append("")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"[gen] Записано {OUT.relative_to(Path.cwd())}")
    print(f"[gen] Поїздок: {len(trip_rows)}, платежів: {len(payment_rows)}, "
          f"штрафів: {len(fine_rows)}, ТО: {len(maint_rows)}")


if __name__ == "__main__":
    main()
