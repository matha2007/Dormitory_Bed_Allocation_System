
from functools import wraps

from flask import redirect, session, url_for

ROLE_WARDEN = 'hostel_warden'
ROLE_RESIDENT = 'resident'


def _role_required(required_role, other_dashboard):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('auth.login'))

            if session.get('role') != required_role:
                if session.get('role') in (ROLE_WARDEN, ROLE_RESIDENT):
                    return redirect(url_for(other_dashboard))

                session.clear()
                return redirect(url_for('auth.login'))

            return view(*args, **kwargs)

        return wrapped

    return decorator


# Only a signed-in Hostel Warden may open the page.
warden_required = _role_required(
    ROLE_WARDEN,
    'dashboard.resident_dashboard'
)

# Only a signed-in Resident may open the page.
resident_required = _role_required(
    ROLE_RESIDENT,
    'dashboard.warden_dashboard'
)
