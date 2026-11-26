
from sqlalchemy import inspect, text
from app import app
from models import db

# Open the existing ANVAYA database.
with app.app_context():

    # Check the columns currently present in the user table.
    inspector = inspect(db.engine)
    columns = [
        column["name"]
        for column in inspector.get_columns("user")
    ]

    # Add created_at only if it is missing.
    if "created_at" not in columns:

        with db.engine.begin() as connection:

            connection.execute(
                text(
                    "ALTER TABLE user "
                    "ADD COLUMN created_at DATETIME"
                )
            )

            connection.execute(
                text(
                    "UPDATE user "
                    "SET created_at = CURRENT_TIMESTAMP "
                    "WHERE created_at IS NULL"
                )
            )

        print("SUCCESS: Missing created_at column added.")

    else:

        print("SUCCESS: created_at column already exists.")

    print("ANVAYA database check completed.")
