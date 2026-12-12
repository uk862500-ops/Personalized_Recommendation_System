
from database.connection import get_connection

db = get_connection()

if db:
    cursor = db.cursor()
    cursor.execute("SELECT DATABASE()")
    print("Connected database:", cursor.fetchone()[0])

    cursor.close()
    db.close()
