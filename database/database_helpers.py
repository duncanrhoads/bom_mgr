import sqlite3 as sql
import os

__all__ = ["DATABASE_NAME", "get_part_id"]

DATABASE_NAME = "data/bom.db"


def get_part_id(cursor, project_name: str, part_num: str) -> int:
    """
    Helper function to find the exact part ID.
    Raising ValueError if project does not exist
    """
    cursor.execute(
        """
        SELECT parts.id FROM parts
        JOIN projects ON parts.project_id = projects.id
        WHERE projects.name = ? 
          AND parts.part_name = ?;
        """,
        (project_name, part_num),
    )
    result = cursor.fetchone()

    if not result:
        raise ValueError(
            f"get_part_id failed on: Part '{part_num}' in Project '{project_name}' "
        )
    print(result)  # for testing
    return result[0]  # Return the part's primary key ID


def init_db() -> None:
    """Creates the database tables if they do not exist yet."""
    conn = sql.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # create projects table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );
    """)

    # create parts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS parts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            part_name TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            price_per_unit REAL NOT NULL DEFAULT 0.0,
            url TEXT,
            datasheet TEXT,
            purchase_date TEXT,
            category TEXT,
            desc TEXT,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        );
    """)

    conn.commit()
    conn.close()


def clear_db():
    # Specify the path to the file
    file_path = "data/bom.db"

    # Check if the file exists before trying to delete it to avoid errors
    if os.path.exists(file_path):
        os.remove(file_path)
        print("File deleted successfully.")
    else:
        print("The file does not exist.")
