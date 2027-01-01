from flask import Blueprint, render_template, session

from controllers.auth_helpers import resident_required, warden_required
from models.resident_model import (
    get_resident_allocation_status_rows,
    get_resident_dashboard_stats
)
from models.warden_model import (
    get_allocation_overview_rows,
    get_warden_dashboard_stats
)

dashboard_bp = Blueprint('dashboard', __name__)


# Hostel Warden dashboard
@dashboard_bp.route('/warden/dashboard')
@warden_required
def warden_dashboard():

    return render_template(
        'warden_dashboard.html',
        name=session.get('user_name', 'Hostel Warden'),
        stats=get_warden_dashboard_stats(),
        overview_rows=get_allocation_overview_rows(limit=5)
    )


# Resident dashboard
@dashboard_bp.route('/resident/dashboard')
@resident_required
def resident_dashboard():

    resident_id = session['user_id']

    return render_template(
        'resident_dashboard.html',
        user_name=session.get('user_name', 'Resident'),
        stats=get_resident_dashboard_stats(resident_id),
        status_rows=get_resident_allocation_status_rows(resident_id)
    )
