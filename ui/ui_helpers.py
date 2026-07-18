from nicegui import ui
from database.database import (
    Item,
    insert_part,
    delete_part,
    purchase_part,
    get_all_parts,
    get_all_projects,
)


def make_part_table():
    columns = [
        {
            "name": "project",
            "label": "Project",
            "field": "project",
            "required": True,
            "sortable": True,
        },
        {
            "name": "part_name",
            "label": "Part Num",
            "field": "part_name",
            "required": True,
            "sortable": True,
        },
        {
            "name": "quantity",
            "label": "Quantity",
            "field": "quantity",
            "required": True,
            "sortable": True,
        },
        {
            "name": "price_per_unit",
            "label": "PPU",
            "field": "price_per_unit",
            "required": True,
            "sortable": True,
        },
        {
            "name": "category",
            "label": "Category",
            "field": "category",
            "required": True,
            "sortable": True,
        },
        {
            "name": "url",
            "label": "Url",
            "field": "url",
            "required": True,
        },
        {
            "name": "datasheet",
            "label": "Datasheet",
            "field": "datasheet",
            "required": True,
        },
        {
            "name": "purchase_date",
            "label": "Purchase Date",
            "field": "url",
            "required": True,
            "sortable": True,
        },
        {
            "name": "desc",
            "label": "Desc",
            "field": "desc",
            "required": True,
        },
    ]

    rows = get_all_parts()
    projects = get_all_projects()
    # add project field
    for row in rows:
        row["project"] = projects[row["project_id"] - 1]["name"]
    ui.table(columns=columns, rows=rows, row_key="part_name")
