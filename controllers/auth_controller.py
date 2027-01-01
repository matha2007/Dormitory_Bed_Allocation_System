from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for
)
from markupsafe import Markup

from models.user_model import (
    ROLE_RESIDENT,
    ROLE_WARDEN,
    authenticate_user,
    create_resident,
    get_user_by_email
)

auth_bp = Blueprint('auth', __name__)


# Resident registration
@auth_bp.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        resident_id = request.form.get('resident_id', '').strip()

        if not name or not email or not password or not resident_id:
            flash('All fields are required.', 'error')

        elif '@' not in email:
            flash('Please enter a valid email address.', 'error')

        elif get_user_by_email(email):
            flash('Email already registered.', 'error')

        else:
            create_resident(name, email, password, resident_id)

            flash(
                Markup(
                    'Registration successful. Please '
                    '<strong>login</strong> to continue.'
                ),
                'success'
            )

    return render_template('register.html')


# Login
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Email and password are required.', 'error')
            return render_template('login.html')

        user = authenticate_user(email, password)

        if user is None:
            flash('Invalid email or password.', 'error')
            return render_template('login.html')

        session['user_id'] = user['id']
        session['user_name'] = user['name']
        session['role'] = user['role']

        if user['role'] == ROLE_WARDEN:
            return redirect(url_for('dashboard.warden_dashboard'))

        if user['role'] == ROLE_RESIDENT:
            return redirect(url_for('dashboard.resident_dashboard'))

        session.clear()
        flash('Invalid email or password.', 'error')

    return render_template('login.html')


# Logout
@auth_bp.route('/logout')
def logout():

    session.clear()
    session.modified = True

    return redirect(url_for('auth.login'))
