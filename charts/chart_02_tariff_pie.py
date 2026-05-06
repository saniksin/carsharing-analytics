"""Лістинг 43а. Розподіл доходу за тарифними категоріями (кругова діаграма)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import ENGINE

SQL = """
SELECT tc.name                       AS tariff_category,
       ROUND(SUM(t.total_cost), 2)   AS revenue
FROM trips t
JOIN cars              c  ON c.car_id       = t.car_id
JOIN tariffs           tr ON tr.tariff_id   = c.tariff_id
JOIN tariff_categories tc ON tc.category_id = tr.category_id
WHERE t.status = 'completed'
GROUP BY tc.category_id, tc.name
ORDER BY revenue DESC;
"""


def main(output_dir: str) -> str:
    df = pd.read_sql(SQL, ENGINE)

    colors = ["#4299E1", "#9F7AEA", "#68D391"]
    explode = [0.04 if i == 0 else 0 for i in range(len(df))]

    plt.figure(figsize=(8, 5))
    plt.pie(df["revenue"], labels=df["tariff_category"],
            autopct="%1.1f%%", colors=colors[:len(df)],
            explode=explode, startangle=140,
            textprops={"fontsize": 11})
    plt.title("Розподіл доходу за тарифними категоріями")
    plt.tight_layout()
    out = os.path.join(output_dir, "chart_02.png")
    plt.savefig(out, dpi=100)
    plt.close()
    return out


if __name__ == "__main__":
    out = main(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output"))
    print(out)
