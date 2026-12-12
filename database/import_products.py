
import pandas as pd
from pathlib import Path
from connection import get_connection

# Get the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load product CSV
csv_path = BASE_DIR / "dataset" / "processed" / "product_info.csv"
df = pd.read_csv(csv_path)

conn = get_connection()

if conn:
    cursor = conn.cursor()

    query = """
    INSERT INTO products (source_item_id, category_id, is_available)
    VALUES (%s, %s, %s)
    ON DUPLICATE KEY UPDATE
        category_id = VALUES(category_id),
        is_available = VALUES(is_available)
    """

    data = [
        (
            int(row.itemid),
            int(row.categoryid) if pd.notna(row.categoryid) else None,
            bool(row.available) if pd.notna(row.available) else True
        )
        for row in df.itertuples(index=False)
    ]

    cursor.executemany(query, data)
    conn.commit()

    print("Products imported:", cursor.rowcount)

    cursor.close()
    conn.close()
