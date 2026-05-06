"""Лістинг 51а. Структура штрафів за типом порушення (кільцева діаграма)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import ENGINE

SQL = """
SELECT fine_type        AS reason,
       COUNT(fine_id)   AS fines_count
FROM fines
WHERE status IN ('unpaid', 'paid')
  AND issued_at >= DATE_SUB(CURRENT_DATE, INTERVAL 90 DAY)
GROUP BY fine_type
ORDER BY fines_count DESC;
"""

LABEL_UA = {
    "speeding": "Перевищення швидкості",
    "parking": "Паркування",
    "smoking": "Куріння",
    "dirt": "Забруднення салону",
    "late_return": "Затримка повернення",
}


def main(output_dir: str) -> str:
    df = pd.read_sql(SQL, ENGINE)
    df["reason"] = df["reason"].map(lambda r: LABEL_UA.get(r, r))

    colors = ["#FC8181", "#F6AD55", "#F6E05E", "#68D391", "#76E4F7"]

    plt.figure(figsize=(8, 5))
    plt.pie(df["fines_count"], labels=df["reason"],
            autopct="%1.0f%%", colors=colors[:len(df)],
            startangle=90,
            wedgeprops=dict(width=0.55, edgecolor="white"),
            textprops={"fontsize": 10})
    plt.title("Структура штрафів за типом порушення")
    plt.tight_layout()
    out = os.path.join(output_dir, "chart_06.png")
    plt.savefig(out, dpi=100)
    plt.close()
    return out


if __name__ == "__main__":
    out = main(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output"))
    print(out)
