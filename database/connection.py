
import os
import mysql.connector
import streamlit as st
from dotenv import load_dotenv
from pathlib import Path

# Load local environment variables for development
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path, override=True)


def get_connection():
    try:
        # Read TiDB credentials from Streamlit Cloud Secrets
        try:
            tidb = st.secrets["TIDB"]

            config = {
                "host": tidb["HOST"],
                "port": int(tidb["PORT"]),
                "user": tidb["USER"],
                "password": tidb["PASSWORD"],
                "database": tidb["DATABASE"],
                "connection_timeout": 20,
                "ssl_verify_cert": True,
                "ssl_verify_identity": True,
            }

        except Exception:
            # Use local MySQL settings when running on your computer
            config = {
                "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
                "port": int(os.getenv("MYSQL_PORT", "3307")),
                "user": os.getenv("MYSQL_USER"),
                "password": os.getenv("MYSQL_PASSWORD"),
                "database": os.getenv("MYSQL_DATABASE"),
                "connection_timeout": 10,
            }

        connection = mysql.connector.connect(**config)

        print("Database connected successfully!")
        return connection

    except Exception as error:
        print("Database connection failed:", error)
        return None
