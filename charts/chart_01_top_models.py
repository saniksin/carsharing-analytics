"""Лістинг 47а. Топ-5 моделей за кількістю поїздок (стовпчаста діаграма)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import ENGINE

SQL = """
SELECT CONCAT(b.name, ' ', cm.name) AS model_full,
       COUNT(t.trip_id)             AS trips_count
FROM trips t
JOIN cars       c  ON c.car_id   = t.car_id
JOIN car_models cm ON cm.model_id = c.model_id
JOIN brands     b  ON b.brand_id  = cm.brand_id
WHERE t.status = 'completed'
GROUP BY cm.model_id, b.name, cm.name
ORDER BY trips_count DESC
LIMIT 5;
"""


def main(output_dir: str) -> str:
    df = pd.read_sql(SQL, ENGINE)

    colors = ["#2B6CB0", "#3182CE", "#4299E1", "#63B3ED", "#90CDF4"]

    plt.figure(figsize=(8, 5))
    bars = plt.bar(df["model_full"], df["trips_count"],
                   color=colors[:len(df)], edgecolor="white")
    for bar, val in zip(bars, df["trips_count"]):
        plt.text(bar.get_x() + bar.get_width() / 2,
                 bar.get_height() + 0.5, str(val),
                 ha="center", fontweight="bold")
    plt.title("Топ-5 моделей за кількістю поїздок")
    plt.xlabel("Модель автомобіля")
    plt.ylabel("Кількість поїздок")
    plt.xticks(rotation=15, ha="right")
    plt.tight_layout()
    out = os.path.join(output_dir, "chart_01.png")
    plt.savefig(out, dpi=100)
    plt.close()
    return out


if __name__ == "__main__":
    out = main(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output"))
    print(out)
