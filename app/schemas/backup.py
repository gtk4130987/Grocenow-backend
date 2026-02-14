from enum import Enum
from app.core.database import Base

def create_table_enum():
    """Dynamically create Enum from database tables."""
    table_names = {table.name: table.name for table in Base.metadata.sorted_tables}
    return Enum('TableEnum', table_names)

TableEnum = create_table_enum()
