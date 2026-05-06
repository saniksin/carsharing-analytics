"""Лістинг 45а. Розподіл тривалості поїздок (гістограма)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import ENGINE

SQL = """
SELECT duration_min
FROM trips
WHERE status     = 'completed'
  AND start_time >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
  AND duration_min BETWEEN 1 AND 130;
"""


def main(output_dir: str) -> str:
    df = pd.read_sql(SQL, ENGINE)
    median_val = df["duration_min"].median()

    plt.figure(figsize=(8, 5))
    plt.hist(df["duration_min"], bins=20,
             color="#4299E1", edgecolor="white")
    plt.axvline(median_val, color="#E53E3E", linestyle="--",
                linewidth=1.8, label=f"Медіана: {median_val:.0f} хв")
    plt.title("Розподіл тривалості поїздок")
    plt.xlabel("Тривалість (хвилин)")
    plt.ylabel("Кількість поїздок")
    plt.legend()
    plt.tight_layout()
    out = os.path.join(output_dir, "chart_05.png")
    plt.savefig(out, dpi=100)
    plt.close()
    return out


if __name__ == "__main__":
    out = main(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output"))
    print(out)
