
from models import fetch_records, insert_record

ROLE_WARDEN = 'hostel_warden'
ROLE_RESIDENT = 'resident'


def get_user_by_email(email):
    """Return the first matching user or None."""
    query = """
        SELECT id, name, email, password, role
        FROM users
        WHERE email = :email
    """

    rows = fetch_records(query, {"email": email})

    if rows:
        return rows[0]

    return None


def authenticate_user(email, password):
    """Check login credentials."""
    user = get_user_by_email(email)

    if user is None:
        return None

    if user[3] != password:
        return None

    return {
        "id": user[0],
        "name": user[1],
        "email": user[2],
        "role": user[4]
    }


def create_resident(name, email, password, resident_id):
    """Register a new resident."""
    query = """
        INSERT INTO users (name, email, password, resident_id, role)
        VALUES (:name, :email, :password, :resident_id, :role)
    """

    return insert_record(query, {
        "name": name,
        "email": email,
        "password": password,
        "resident_id": resident_id,
        "role": ROLE_RESIDENT
    })
