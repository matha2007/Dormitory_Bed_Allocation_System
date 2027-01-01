from flask import jsonify

from flask import Blueprint

from models import db, fetch_records

db_bp = Blueprint('db', __name__)


@db_bp.route('/test-db', methods=['GET'])
def test_db():
    try:
        fetch_records("SELECT 1")

        return jsonify({
            "status": "success",
            "message": "Database Connected"
        }), 200

    except Exception as error:
        db.session.rollback()

        return jsonify({
            "status": "error",
            "message": "Database Connection Failed",
            "detail": str(error)
        }), 500
