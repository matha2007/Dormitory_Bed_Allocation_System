
from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for
)

from controllers.auth_helpers import warden_required

from models.bed_model import (
    BED_STATUS_OPTIONS,
    STATUS_FILTER_OPTIONS,
    get_bed_by_number,
    insert_bed_record,
    validate_bed_form,
    get_bed_records,
    get_distinct_floors,
    get_bed_by_id,
    update_bed_record,
    delete_bed
)

from models.warden_workflow_model import (
    get_warden_bed_requests,
    get_bed_allocation_requests,
    approve_bed_request,
    reject_bed_request,
    allocate_bed_request,
    complete_bed_allocation
)

from models.history_model import get_warden_history_records


warden_bp = Blueprint('warden', __name__)


# ==================================================
# BED MANAGEMENT
# ==================================================

# View Beds
@warden_bp.route('/warden/beds')
@warden_required
def warden_beds():
    search = request.args.get('search', '').strip()
    floor_filter = request.args.get('floor', 'all').strip()
    status_filter = request.args.get('status', 'all').strip().lower()

    beds = get_bed_records(
        search=search,
        floor_filter=floor_filter,
        status_filter=status_filter
    )

    floors = get_distinct_floors()

    return render_template(
        'warden_beds.html',
        beds=beds,
        floors=floors,
        search=search,
        selected_floor=floor_filter,
        selected_status=status_filter,
        status_filter_options=STATUS_FILTER_OPTIONS
    )


# Add Bed
@warden_bp.route('/warden/beds/add', methods=['GET', 'POST'])
@warden_required
def add_bed():
    if request.method == 'POST':
        bed_number = request.form.get('bed_number', '').strip()
        room_number = request.form.get('room_number', '').strip()
        floor = request.form.get('floor', '').strip()
        status = request.form.get('status', '').strip()

        errors = validate_bed_form(
            bed_number, room_number, floor, status
        )

        existing_bed = (
            get_bed_by_number(bed_number) if bed_number else None
        )

        if existing_bed:
            errors.append('Bed number already exists.')

        if errors:
            for error in errors:
                flash(error, 'error')

            return render_template(
                'warden_add_bed.html',
                bed_status_options=BED_STATUS_OPTIONS
            )

        insert_bed_record(
            bed_number, room_number, floor, status
        )

        flash('Bed added successfully.', 'success')
        return redirect(url_for('warden.warden_beds'))

    return render_template(
        'warden_add_bed.html',
        bed_status_options=BED_STATUS_OPTIONS
    )


# Edit Bed
@warden_bp.route(
    '/warden/beds/<int:bed_id>/edit',
    methods=['GET', 'POST']
)
@warden_required
def edit_bed(bed_id):
    bed = get_bed_by_id(bed_id)

    if not bed:
        flash('Bed not found.', 'error')
        return redirect(url_for('warden.warden_beds'))

    if request.method == 'POST':
        bed_number = request.form.get('bed_number', '').strip()
        room_number = request.form.get('room_number', '').strip()
        floor = request.form.get('floor', '').strip()
        status = request.form.get('status', '').strip()

        errors = validate_bed_form(
            bed_number, room_number, floor, status
        )

        existing_bed = (
            get_bed_by_number(bed_number) if bed_number else None
        )

        if existing_bed and int(existing_bed['id']) != int(bed_id):
            errors.append('Bed number already exists.')

        if errors:
            for error in errors:
                flash(error, 'error')

            bed.update({
                'bed_number': bed_number,
                'room_number': room_number,
                'floor': floor,
                'form_status': status
            })

            return render_template(
                'warden_edit_bed.html',
                bed=bed,
                bed_status_options=BED_STATUS_OPTIONS
            )

        try:
            update_bed_record(
                bed_id, bed_number, room_number, floor, status
            )

            flash('Bed updated successfully.', 'success')
            return redirect(url_for('warden.warden_beds'))

        except Exception:
            flash('Bed could not be updated.', 'error')

    return render_template(
        'warden_edit_bed.html',
        bed=bed,
        bed_status_options=BED_STATUS_OPTIONS
    )


# Delete Bed
@warden_bp.route(
    '/warden/beds/<int:bed_id>/delete',
    methods=['POST']
)
@warden_required
def delete_bed_route(bed_id):
    try:
        row_count, result = delete_bed(bed_id)

        if result == 'blocked':
            flash(
                'Cannot delete bed allocated to a resident. '
                'Set status to Inactive instead.',
                'error'
            )

        elif row_count:
            flash('Bed deleted successfully.', 'success')

        else:
            flash('Bed could not be deleted.', 'error')

    except Exception:
        flash('Bed could not be deleted.', 'error')

    return redirect(url_for('warden.warden_beds'))


# ==================================================
# TASK 13 - WARDEN REQUEST WORKFLOW
# ==================================================

# View Bed Requests
@warden_bp.route('/warden/requests')
@warden_required
def warden_requests():
    requests_list = get_warden_bed_requests()

    return render_template(
        'warden_requests.html',
        requests=requests_list
    )


# Approve Request
@warden_bp.route(
    '/warden/requests/<int:request_id>/approve',
    methods=['POST']
)
@warden_required
def approve_request(request_id):
    success, message = approve_bed_request(request_id)

    if success:
        flash('Bed request approved successfully.', 'success')
    else:
        flash('Unable to approve this request.', 'error')

    return redirect(url_for('warden.warden_requests'))


# Reject Request
@warden_bp.route(
    '/warden/requests/<int:request_id>/reject',
    methods=['POST']
)
@warden_required
def reject_request(request_id):
    success, message = reject_bed_request(request_id)

    if success:
        flash('Bed request rejected successfully.', 'success')
    else:
        flash('Unable to reject this request.', 'error')

    return redirect(url_for('warden.warden_requests'))


# View Bed Allocation Requests
@warden_bp.route('/warden/bed-allocation')
@warden_required
def warden_bed_allocation():
    allocation_requests = get_bed_allocation_requests()

    return render_template(
        'warden_bed_allocation.html',
        requests=allocation_requests
    )


# Allocate Bed
@warden_bp.route(
    '/warden/bed-allocation/<int:request_id>/allocate',
    methods=['POST']
)
@warden_required
def allocate_request(request_id):
    success, message = allocate_bed_request(request_id)

    if success:
        flash('Bed allocated successfully.', 'success')
    else:
        flash('Unable to allocate this bed.', 'error')

    return redirect(url_for('warden.warden_bed_allocation'))


# Complete Bed Allocation
@warden_bp.route(
    '/warden/bed-allocation/<int:request_id>/complete',
    methods=['POST']
)
@warden_required
def complete_allocation(request_id):
    success, message = complete_bed_allocation(request_id)

    if success:
        flash('Bed allocation completed successfully.', 'success')
    else:
        flash('Unable to complete this allocation.', 'error')

    return redirect(url_for('warden.warden_bed_allocation'))


# ==================================================
# TASK 14 - WARDEN HISTORY
# ==================================================

@warden_bp.route('/warden/history')
@warden_required
def warden_history():
    date_filter = request.args.get('date', '').strip()
    status_filter = request.args.get('status', 'all').strip().lower()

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

    history_rows = get_warden_history_records(
        date_filter=date_filter,
        status_filter=status_filter
    )

    return render_template(
        'warden_history.html',
        history_rows=history_rows,
        selected_date=date_filter,
        selected_status=status_filter
    )
