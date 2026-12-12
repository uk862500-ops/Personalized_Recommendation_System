
import pandas as pd
from pathlib import Path
from connection import get_connection

BASE_DIR = Path(__file__).resolve().parent.parent

# Load training interactions
file_path = BASE_DIR / "dataset" / "processed" / "train_interactions.csv"
df = pd.read_csv(file_path)

conn = get_connection()

if conn:
    cursor = conn.cursor()

    try:
        # Insert unique customers
        customers = [(int(uid),) for uid in df["visitorid"].unique()]

        cursor.executemany(
            """
            INSERT IGNORE INTO users (source_visitor_id)
            VALUES (%s)
            """,
            customers
        )
        conn.commit()
        print("Customers processed:", len(customers))

        # Insert interactions using original visitor and item IDs
        query = """
        INSERT INTO user_interactions
        (user_id, product_id, event_type)
        SELECT u.user_id, p.product_id, 'view'
        FROM users u
        JOIN products p ON p.source_item_id = %s
        WHERE u.source_visitor_id = %s
        """

        data = [
            (int(row.itemid), int(row.visitorid))
            for row in df.itertuples(index=False)
        ]

        cursor.executemany(query, data)
        conn.commit()

        print("Interactions processed:", cursor.rowcount)

    except Exception as error:
        conn.rollback()
        print("Import failed:", error)

    finally:
        cursor.close()
        conn.close()
