import sqlite3 as sql
from datetime import datetime as dt
from typing import Self

from attr import dataclass

from .database_helpers import DATABASE_NAME, get_part_id


@dataclass
class Item:
    """
    if purchase_date is "NULL" then the item has not been purchased
    """

    part_num: str = "NULL"
    url: str = "NULL"
    quant: int = 0
    price_per_unit: float = 0
    datasheet: str = "NULL"
    purchase_date: str = "NULL"
    category: str = "NULL"
    desc: str = "NULL"

    @classmethod
    def from_row(cls, row: dict[str, str]) -> Self:
        return cls(
            str(row["part_num"]),
            str(row["url"]),
            int(row["quant"]),
            float(row["price_per_unit"]),
            str(row["datasheet"]),
            str(row["purchase_date"]),
            str(row["category"]),
            str(row["desc"]),
        )


def insert_part(project_name: str, item: Item) -> bool:
    conn = sql.connect(DATABASE_NAME)
    conn.row_factory = sql.Row
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    try:
        # create or find proj id
        cursor.execute(
            "INSERT OR IGNORE INTO projects (name) VALUES (?);", (project_name,)
        )
        cursor.execute("SELECT id FROM projects WHERE name = ?;", (project_name,))
        project_id = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT * 
            FROM parts 
            WHERE project_id = ? AND part_name = ? AND purchase_date = 'NULL';
        """,
            (project_id, item.part_num),
        )

        existing_part = cursor.fetchone()

        if existing_part:
            print(existing_part["id"])
            # grab updates
            quant = existing_part["quantity"] + item.quant

            ppu = existing_part["price_per_unit"]
            if item.price_per_unit != 0.0:
                ppu = item.price_per_unit

            url = existing_part["url"]
            if item.url != "NULL":
                url = item.url

            ds = existing_part["datasheet"]
            if item.datasheet != "NULL":
                ds = item.datasheet

            desc = existing_part["desc"]
            if item.desc != "NULL":
                desc = item.desc
            print(url)
            # update table item
            cursor.execute(
                """
                UPDATE parts 
                SET quantity = ?, 
                    price_per_unit = ?, 
                    url = ?, 
                    datasheet = ?, 
                    desc = ?
                WHERE id = ?;
            """,
                (quant, ppu, url, ds, desc, existing_part["id"]),
            )
        else:
            # create new part
            cursor.execute(
                """
                INSERT INTO parts (project_id, part_name, quantity, price_per_unit, url, datasheet, category, desc, purchase_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
                (
                    project_id,
                    item.part_num,
                    item.quant,
                    item.price_per_unit,
                    item.url,
                    item.datasheet,
                    item.category,
                    item.desc,
                    item.purchase_date,
                ),
            )
        conn.commit()
        return True
    except sql.Error as e:
        print(f"database error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


def purchase_part(project_name: str, part_num: str) -> bool:
    """
    Updates the purchase_date of a specific part to the current MM-DD-YYYY.
    """

    conn = sql.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    part_id = get_part_id(cursor, project_name, part_num)
    current_date = dt.now().strftime("%m-%d-%Y")

    try:
        cursor.execute(
            "UPDATE parts SET purchase_date = ? WHERE id = ?;", (current_date, part_id)
        )

        if cursor.rowcount == 0:
            print(f"No part found with ID {part_id}")
            return False

        conn.commit()
        return True

    except sql.Error as e:
        print(f"Database error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


def delete_part(project_name: str, part_num: str) -> bool:
    """
    Deletes a part from the database based on its unique ID.
    """
    conn = sql.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    part_id = get_part_id(cursor, project_name, part_num)
    try:
        # Execute the delete command
        cursor.execute("DELETE FROM parts WHERE id = ?;", (part_id,))

        # Check if a row was actually deleted
        if cursor.rowcount == 0:
            print(f"No part found with ID {part_id} to delete.")
            return False

        conn.commit()
        return True

    except sql.Error as e:
        print(f"Database error: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()


def get_all_parts():
    conn = sql.connect(DATABASE_NAME)
    conn.row_factory = sql.Row
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    res = []
    try:
        # Execute the delete command
        cursor.execute("SELECT * FROM parts;")

        res = cursor.fetchall()

    except sql.Error as e:
        print(f"Database error: {e}")
    finally:
        conn.close()

    return [dict(row) for row in res]


def get_all_projects():
    conn = sql.connect(DATABASE_NAME)
    conn.row_factory = sql.Row
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    res = []
    try:
        # Execute the delete command
        cursor.execute("SELECT * FROM projects;")

        res = cursor.fetchall()

    except sql.Error as e:
        print(f"Database error: {e}")
    finally:
        conn.close()

    return [dict(row) for row in res]


if __name__ == "__main__":
    print("gng why are you running this as main")
