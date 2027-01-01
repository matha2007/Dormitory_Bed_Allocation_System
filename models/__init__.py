from flask_sqlalchemy import SQLAlchemy

# Shared database object used across the whole application
db = SQLAlchemy()

from models.db_helpers import (  # noqa: E402
    execute_query,
    insert_record,
    update_record,
    delete_record,
    fetch_records
)

__all__ = [
    'db',
    'execute_query',
    'insert_record',
    'update_record',
    'delete_record',
    'fetch_records'
]
