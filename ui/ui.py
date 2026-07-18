from nicegui import ui
from database.database import (
    Item,
    insert_part,
    delete_part,
    purchase_part,
    get_all_parts,
    get_all_projects,
)

from ui_helpers import make_part_table

make_part_table()
ui.run()
