import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv()

def get_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME", "datapulse"),
            port=int(os.getenv("DB_PORT", "3306"))
        )

        if connection.is_connected():
            return connection

    except Error as e:
        print("MySQL connection failed:", e)
        return None
if __name__ == "__main__":
    connection = get_connection()

    if connection:
        print("Successfully connected to DataPulse MySQL!")
        connection.close()
        print("Connection closed.")
    else:
        print("Could not connect to MySQL.")

