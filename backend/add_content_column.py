from sqlalchemy import text

from app.database import engine


with engine.connect() as connection:
    connection.execute(
        text(
            "ALTER TABLE research_sources "
            "ADD COLUMN content TEXT"
        )
    )

    connection.commit()

print("content column added successfully")