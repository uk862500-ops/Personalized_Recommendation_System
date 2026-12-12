
from.connection import get_connection
import pandas as pd


def get_available_products():
    """Fetch available products from MySQL."""

    conn = get_connection()

    if conn is None:
        return pd.DataFrame()

    try:
        query = """
            SELECT source_item_id AS itemid,
                   category_id AS categoryid,
                   is_available AS available
            FROM products
            WHERE is_available = TRUE
        """

        return pd.read_sql(query, conn)

    finally:
        conn.close()


def get_customer_interactions(visitor_id):
    """Fetch products previously viewed by a customer."""

    conn = get_connection()

    if conn is None:
        return []

    try:
        cursor = conn.cursor()

        query = """
            SELECT p.source_item_id
            FROM user_interactions ui
            JOIN users u ON ui.user_id = u.user_id
            JOIN products p ON ui.product_id = p.product_id
            WHERE u.source_visitor_id = %s
        """

        cursor.execute(query, (int(visitor_id),))

        return [row[0] for row in cursor.fetchall()]

    finally:
        cursor.close()
        conn.close()
from .connection import get_connection
import pandas as pd


def get_available_products():
    conn = get_connection()

    if conn is None:
        return pd.DataFrame()

    try:
        query = """
            SELECT
                source_item_id AS itemid,
                category_id AS categoryid,
                is_available AS available
            FROM products
            WHERE is_available = TRUE
        """

        return pd.read_sql(query, conn)

    except Exception as error:
        print("Error loading products:", error)
        return pd.DataFrame()

    finally:
        conn.close()


def get_customer_interactions(visitor_id):
    conn = get_connection()

    if conn is None:
        return []

    cursor = None

    try:
        cursor = conn.cursor()

        query = """
            SELECT DISTINCT p.source_item_id
            FROM user_interactions ui
            JOIN users u ON ui.user_id = u.user_id
            JOIN products p ON ui.product_id = p.product_id
            WHERE u.source_visitor_id = %s
        """

        cursor.execute(query, (int(visitor_id),))

        return [row[0] for row in cursor.fetchall()]

    except Exception as error:
        print("Error loading customer interactions:", error)
        return []

    finally:
        if cursor:
            cursor.close()

        conn.close()


def save_recommendations(visitor_id, recommendations):
    """
    Save recommended products and their ANN scores in MySQL.

    recommendations: list of (item_id, predicted_score) tuples
    """
    conn = get_connection()

    if conn is None:
        return False

    cursor = None

    try:
        cursor = conn.cursor()

        query = """
            INSERT INTO recommendations
            (user_id, product_id, recommendation_score)
            SELECT u.user_id, p.product_id, %s
            FROM users u
            JOIN products p ON p.source_item_id = %s
            WHERE u.source_visitor_id = %s
        """

        data = [
            (float(score), int(item_id), int(visitor_id))
            for item_id, score in recommendations
        ]

        cursor.executemany(query, data)
        conn.commit()

        print("Recommendations saved:", cursor.rowcount)
        return True

    except Exception as error:
        conn.rollback()
        print("Error saving recommendations:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        conn.close()

def get_recommendation_history(visitor_id, limit=20):
    conn = get_connection()

    if conn is None:
        return pd.DataFrame()

    try:
        query = """
            SELECT
                p.source_item_id AS itemid,
                p.category_id AS categoryid,
                r.recommendation_score,
                r.created_at
            FROM recommendations r
            JOIN users u ON r.user_id = u.user_id
            JOIN products p ON r.product_id = p.product_id
            WHERE u.source_visitor_id = %s
            ORDER BY r.created_at DESC
            LIMIT %s
        """

        return pd.read_sql(
            query,
            conn,
            params=(int(visitor_id), int(limit))
        )

    except Exception as error:
        print("Error loading recommendation history:", error)
        return pd.DataFrame()

    finally:
        conn.close()
