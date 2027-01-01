import re

from models import fetch_records


def validate_login_form(email, password):
    errors = []

    if not email or not email.strip():
        errors.append("Email address is required.")
    elif not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        errors.append("Please enter a valid email address.")

    if not password:
        errors.append("Password is required.")

    return errors


def get_user_by_email(email):

    query = """
        SELECT id, name, email, password, role
        FROM users
        WHERE email = :email
    """

    users = fetch_records(
        query,
        {"email": email}
    )

    if users:
        return dict(users[0]._mapping)

    return None


def authenticate_user(email, password):
    user = get_user_by_email(email)

    if user and user["password"] == password:
        return user

    return None


def validate_password_strength(password):
    """Returns a list of error messages. Empty list = password is valid."""
    errors = []

    if len(password) < 8:
        errors.append("Password must be at least 8 characters long.")

    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one capital letter.")

    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one small letter.")

    if not re.search(r'[0-9]', password):
        errors.append("Password must contain at least one number.")

    # Special characters are allowed but not required

    return errors


def validate_name(name):
    """Returns an error message if the name is invalid, otherwise None.
    Only alphabetic letters are allowed, with up to three spaces between words."""
    if not re.fullmatch(r'[A-Za-z]+( [A-Za-z]+){0,3}', name):
        return "Name can contain only alphabetic letters (no numbers or special characters)."

    return None


def validate_email(email):
    """Returns an error message if the email is invalid, otherwise None."""
    pattern = r'^[A-Za-z0-9._-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$'

    if not re.fullmatch(pattern, email):
        return "Please enter a valid email address (example: name@gmail.com)."

    return None