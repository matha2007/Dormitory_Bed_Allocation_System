
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from models.resident_model import (
    get_resident_dashboard_stats,
    get_resident_allocation_status_rows,
    get_browse_bed_records,
    get_beds_for_request_select,
    validate_bed_request_form,
    insert_bed_request,
    get_resident_bed_requests
)

from models.bed_model import get_distinct_floors

from models.history_model import get_resident_history_records


resident_bp = Blueprint(
    'resident',
    __name__,
    url_prefix='/resident'
)


# ==================================================
# RESIDENT ACCESS CHECK
# ==================================================

def resident_access_required():

    if not session.get('user_id'):
        flash('Please log in to continue.', 'error')
        return redirect(url_for('auth.login'))

    role = str(session.get('role', '')).strip().lower()

    if role == 'hostel_warden':
        flash('Access denied. Redirected to Warden Dashboard.', 'error')
        return redirect(url_for('dashboard.warden_dashboard'))

    if role != 'resident':
        flash('Access denied.', 'error')
        return redirect(url_for('auth.login'))

    return None


# ==================================================
# RESIDENT DASHBOARD
# ==================================================

@resident_bp.route('/dashboard')
def resident_dashboard():

    access_response = resident_access_required()

    if access_response:
        return access_response

    resident_id = session.get('user_id')

    stats = get_resident_dashboard_stats(resident_id)

    status_rows = get_resident_allocation_status_rows(
        resident_id
    )

    return render_template(
        'resident_dashboard.html',
        user_name=session.get('user_name', 'Resident'),
        stats=stats,
        status_rows=status_rows
    )


# ==================================================
# BROWSE BEDS
# ==================================================

@resident_bp.route('/browse-beds')
def browse_beds():

    access_response = resident_access_required()

    if access_response:
        return access_response

    resident_id = session.get('user_id')

    search = request.args.get('search', '').strip()
    floor_filter = request.args.get('floor', 'all')
    status_filter = request.args.get('status', 'active')

    beds = get_browse_bed_records(
        resident_id,
        search,
        floor_filter,
        status_filter
    )

    floors = get_distinct_floors()

    return render_template(
        'resident_browse_beds.html',
        beds=beds,
        floors=floors,
        search=search,
        selected_floor=floor_filter,
        selected_status=status_filter
    )


# ==================================================
# BED REQUEST
# ==================================================

@resident_bp.route('/bed-request', methods=['GET', 'POST'])
def bed_request():

    access_response = resident_access_required()

    if access_response:
        return access_response

    resident_id = session.get('user_id')

    if request.method == 'POST':

        bed_id = request.form.get('bed_id', '')
        request_reason = request.form.get(
            'request_reason',
            ''
        )

        errors = validate_bed_request_form(
            resident_id,
            bed_id,
            request_reason
        )

        if errors:

            for error in errors:
                flash(error, 'error')

            beds = get_beds_for_request_select(resident_id)

            return render_template(
                'resident_bed_request.html',
                beds=beds,
                selected_bed_id=bed_id,
                request_reason=request_reason
            ), 200

        insert_bed_request(
            resident_id,
            bed_id,
            request_reason
        )

        flash(
            'Bed request submitted successfully.',
            'success'
        )

        return redirect(
            url_for('resident.my_requests')
        )

    beds = get_beds_for_request_select(resident_id)

    selected_bed_id = request.args.get(
        'bed_id',
        ''
    )

    return render_template(
        'resident_bed_request.html',
        beds=beds,
        selected_bed_id=selected_bed_id,
        request_reason=''
    )


# ==================================================
# MY REQUESTS
# ==================================================

@resident_bp.route('/my-requests')
def my_requests():

    access_response = resident_access_required()

    if access_response:
        return access_response

    resident_id = session.get('user_id')

    requests_list = get_resident_bed_requests(
        resident_id
    )

    return render_template(
        'resident_my_requests.html',
        requests_list=requests_list
    )


# ==================================================
# TASK 14 - RESIDENT HISTORY
# ==================================================

@resident_bp.route('/history')
def resident_history():

    access_response = resident_access_required()

    if access_response:
        return access_response

    resident_id = session.get('user_id')

    date_filter = request.args.get(
        'date',
        ''
    ).strip()

    status_filter = request.args.get(
        'status',
        'all'
    ).strip().lower()

    allowed_statuses = [
        'all',
        'pending',
        'under review',
        'approved',
        'rejected',
        'allocated',
        'completed'
    ]

    if status_filter not in allowed_statuses:
        status_filter = 'all'

    history_rows = get_resident_history_records(
        resident_id=resident_id,
        date_filter=date_filter,
        status_filter=status_filter
    )

    return render_template(
        'resident_history.html',
        history_rows=history_rows,
        selected_date=date_filter,
        selected_status=status_filter
    )
