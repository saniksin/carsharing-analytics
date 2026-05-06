"""Лістинг 41а. Кількість поїздок за днями місяця (лінійний графік)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import ENGINE

SQL = """
SELECT DAY(start_time)  AS day_of_month,
       COUNT(trip_id)   AS trips_count
FROM trips
WHERE status     = 'completed'
  AND start_time >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
GROUP BY DAY(start_time)
ORDER BY day_of_month;
"""


def main(output_dir: str) -> str:
    df = pd.read_sql(SQL, ENGINE)

    plt.figure(figsize=(8, 5))
    plt.plot(df["day_of_month"], df["trips_count"], color="#2B6CB0",
             linewidth=2, marker="o", markersize=4)
    plt.fill_between(df["day_of_month"], df["trips_count"],
                     alpha=0.12, color="#2B6CB0")
    plt.title("Кількість поїздок за днями місяця")
    plt.xlabel("День місяця")
    plt.ylabel("Кількість поїздок")
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    out = os.path.join(output_dir, "chart_03.png")
    plt.savefig(out, dpi=100)
    plt.close()
    return out


if __name__ == "__main__":
    out = main(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output"))
    print(out)
