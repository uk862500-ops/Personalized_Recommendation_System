
import os
import mysql.connector
from dotenv import load_dotenv
from pathlib import Path

# Load .env from the main project folder
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path, override=True)

def get_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("MYSQL_HOST"),
            port=int(os.getenv("MYSQL_PORT", "3307")),
            user=os.getenv("MYSQL_USER"),
            password=os.getenv("MYSQL_PASSWORD"),
            database=os.getenv("MYSQL_DATABASE"),
            connection_timeout=10
        )

        print("MySQL database connected successfully!")
        return connection

    except mysql.connector.Error as error:
        print("Database connection failed:", error)
        return None
