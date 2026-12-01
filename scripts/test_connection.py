
import psycopg
from getpass import getpass

password = getpass("Enter PostgreSQL password: ")

try:
    with psycopg.connect(
        host="localhost",
        port=5432,
        dbname="finflow_warehouse",
        user="postgres",
        password=password,
        connect_timeout=10
    ) as conn:

        with conn.cursor() as cur:

            cur.execute("SELECT current_database(), current_user;")
            database, username = cur.fetchone()

            print("\nConnection successful!")
            print(f"Database: {database}")
            print(f"User: {username}")

            cur.execute("""
                SELECT COUNT(*)
                FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_type = 'BASE TABLE';
            """)

            total_tables = cur.fetchone()[0]

            print(f"Total tables: {total_tables}")
            print("FinFlow warehouse is ready!")

except psycopg.Error as error:
    print(f"Connection failed: {error}")
