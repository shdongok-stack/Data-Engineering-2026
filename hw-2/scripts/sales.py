# Основная структура взята из материалов семинара 4

import argparse
import os
from pathlib import Path
import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

data = Path(__file__).resolve().parents[1] / "data"
# Указываем номера строк и формируем батчи
batches = {
    "batch_1": ("Sales_2026.xlsx", 2, 29),
    "batch_2": ("Sales_2026.xlsx", 30, 40),
    "batch_3": ("error.xlsx", 2, 2),
}
cols = [
    "date", "day", "month", "year", "customer_age", "age_group",
    "customer_gender", "country", "state", "product_category", "sub_category",
    "product", "order_quantity", "unit_cost", "unit_price", "profit", "cost", "revenue",
]

def connect():
    return psycopg2.connect(
        host=os.environ["POSTGRES_HOST"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def stage(cur, batch):
    file_name, first_row, last_row = batches[batch]

    cur.execute(
        """
        INSERT INTO stg.batches (batch_id)
        VALUES (%s)
        ON CONFLICT (batch_id) DO NOTHING
        """,
        (batch,),
    )

    # Если батч уже есть в истории, то повторно файл не читаем
    if cur.rowcount == 0:
        print(batch, "уже обработан")
        return

    expected_rows = last_row - first_row + 1
    df = pd.read_excel(
        data / file_name,
        skiprows=range(1, first_row - 1),
        nrows=expected_rows,
    )
    if len(df) != expected_rows:
        raise ValueError(f"{batch} - ожидали {expected_rows} строк, получили {len(df)}")

    df.columns = df.columns.str.strip().str.lower()
    df["date"] = pd.to_datetime(df["date"]).dt.date
    df["original_row"] = range(first_row, last_row + 1)
    df["original_file"] = file_name
    df["batch_id"] = batch

    fields = [*cols, "original_row", "original_file", "batch_id"]
    df_load = df[fields].astype(object)
    df_load = df_load.where(df_load.notna(), None)
    rows = list(df_load.itertuples(index=False, name=None))

    execute_values(
        cur,
        f"INSERT INTO stg.sales ({', '.join(fields)}) VALUES %s",
        rows,
    )
    print(batch, "строк обработано:", len(rows))

# Валидируем батчи
def validate(cur, batch):
    cur.execute("""
                SELECT count(*), 
                count(*) FILTER (WHERE order_quantity IS NULL OR order_quantity<=0),
                count(*) FILTER (WHERE revenue IS NULL OR cost IS NULL OR profit IS NULL OR profit <> revenue-cost)
                FROM stg.sales WHERE batch_id=%s
                """,
                (batch,))
    total, qty, profit = cur.fetchone()
    print(f"{batch} - rows={total} error_quantity={qty} error_profit={profit}")
    if total == 0 or qty > 0 or profit > 0:
        raise ValueError("Батч не прошел валидацию")

# Меняем статус батча и переносим продажи
def merge(cur, batch):
    cur.execute(
        """
        UPDATE stg.batches
        SET applied = TRUE
        WHERE batch_id = %s AND applied = FALSE
        """,
        (batch,),
    )
    if cur.rowcount == 0:
        return

    fields = ", ".join(cols)
    select_fields = ", ".join(
        "trim(product)" if column == "product" else column
        for column in cols
    )

    cur.execute(
        f"""
        INSERT INTO ods.sales (original_file, original_row, batch_id, sale_id, {fields})
        SELECT original_file, original_row, batch_id, sale_id, {select_fields}
        FROM stg.sales
        WHERE batch_id = %s
        """,
        (batch,),
    )
    print(batch, "Кол-во строук добавлено в ODS:", cur.rowcount)

# Сравниваем количество строк в ODS и уникальных строк по батчу
def report(cur, batch):
    cur.execute(
        """
        SELECT count(*), 
        count(DISTINCT (original_file, original_row))
        FROM ods.sales
        """
        )
    total, unique_rows = cur.fetchone()
    print(f"{batch} - в ODS всего строк:{total}, уникальных:{unique_rows}")


if __name__ == "__main__":
    actions = {
        "stage": stage,
        "validate": validate,
        "merge": merge,
        "report": report,
    }
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=actions)
    parser.add_argument("batch", choices=batches)
    args = parser.parse_args()
    action = actions[args.action]
    with connect() as conn, conn.cursor() as cur:
        action(cur, args.batch)