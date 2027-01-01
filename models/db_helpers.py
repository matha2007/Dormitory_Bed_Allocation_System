from sqlalchemy import text

from models import db


def execute_query(query, params=None):
    """Run any SQL statement and commit. Returns the result object."""
    try:
        result = db.session.execute(text(query), params or {})
        db.session.commit()
        return result
    except Exception:
        db.session.rollback()
        raise


def insert_record(query, params=None):
    """Insert a row and return the new auto-increment id."""
    try:
        result = db.session.execute(text(query), params or {})
        new_id = result.lastrowid
        db.session.commit()
        return new_id
    except Exception:
        db.session.rollback()
        raise



def update_record(query, params=None):
    """Update rows and return the number of affected rows."""
    try:
        result = db.session.execute(text(query), params or {})
        row_count = result.rowcount
        db.session.commit()

        if row_count is not None and row_count < 0:
            return 1

        return row_count

    except Exception:
        db.session.rollback()
        raise



def delete_record(query, params=None):
    """Delete rows and return the number of rows deleted."""
    try:
        result = db.session.execute(text(query), params or {})
        row_count = result.rowcount
        db.session.commit()
        return row_count
    except Exception:
        db.session.rollback()
        raise


def fetch_records(query, params=None):
    """Run a read query and return a list of row tuples."""
    try:
        result = db.session.execute(text(query), params or {})
        return result.all()
    except Exception:
        db.session.rollback()
        raise
