"""Лістинг 44а. Завантаженість паркінгових зон (горизонтальна діаграма)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import ENGINE

SQL = """
SELECT pz.name             AS zone_name,
       COUNT(t.trip_id)    AS starts_count
FROM parking_zones pz
JOIN trips t ON t.start_zone_id = pz.zone_id
WHERE t.start_time >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
  AND t.status = 'completed'
GROUP BY pz.zone_id, pz.name
ORDER BY starts_count DESC
LIMIT 8;
"""


def main(output_dir: str) -> str:
    df = pd.read_sql(SQL, ENGINE).iloc[::-1]

    plt.figure(figsize=(8, 5))
    plt.barh(df["zone_name"], df["starts_count"],
             color="#2B6CB0", edgecolor="white")
    plt.title("Завантаженість паркінгових зон (старти поїздок, 30 днів)")
    plt.xlabel("Кількість стартів")
    plt.grid(axis="x", linestyle="--", alpha=0.4)
    plt.tight_layout()
    out = os.path.join(output_dir, "chart_04.png")
    plt.savefig(out, dpi=100)
    plt.close()
    return out


if __name__ == "__main__":
    out = main(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output"))
    print(out)
