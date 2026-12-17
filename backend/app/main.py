from sqlalchemy import text
from backend.app.db.database import engine

try:
    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_database(), current_user")
        )

        database, user = result.fetchone()

        print("\n================================")
        print("     STERLING DATABASE TEST")
        print("================================")

        print("Connection: SUCCESS")
        print("Database:", database)
        print("User:", user)

        print("================================\n")

except Exception as e:

    print("\nDATABASE CONNECTION FAILED!")
    print("Error:", e)