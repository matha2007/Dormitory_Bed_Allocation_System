
from datetime import date, datetime

from models import fetch_records, insert_record


# --------------------------------------------------
# COMMON STATUS HELPERS
# --------------------------------------------------

def get_status_label(status):
    value = str(status or '').strip()
    return value.title()


def get_status_class(status):
    return get_status_label(status).lower().replace(' ', '-')


def _format_date(value):
    if value is None:
        return ''

    if isinstance(value, (date, datetime)):
        return value.strftime('%Y-%m-%d')

    return str(value)[:10]


# --------------------------------------------------
# TASK 11: RESIDENT DASHBOARD
# --------------------------------------------------

def get_resident_dashboard_stats(resident_id):

    stats = {
        'total_requests': 0,
        'approved_requests': 0,
        'allocated_beds': 0,
        'active_requests': 0
    }

    try:
        rows = fetch_records("""
            SELECT
                COUNT(*) AS total_requests,

                SUM(
                    CASE
                        WHEN LOWER(TRIM(status)) = 'approved'
                        THEN 1 ELSE 0
                    END
                ) AS approved_requests,

                SUM(
                    CASE
                        WHEN LOWER(TRIM(status))
                        IN ('allocated', 'completed')
                        THEN 1 ELSE 0
                    END
                ) AS allocated_beds,

                SUM(
                    CASE
                        WHEN LOWER(TRIM(status))
                        IN ('pending', 'approved', 'allocated')
                        THEN 1 ELSE 0
                    END
                ) AS active_requests

            FROM bed_requests
            WHERE resident_id = :resident_id
        """, {'resident_id': resident_id})

        if rows:
            stats = {
                'total_requests': int(rows[0][0] or 0),
                'approved_requests': int(rows[0][1] or 0),
                'allocated_beds': int(rows[0][2] or 0),
                'active_requests': int(rows[0][3] or 0)
            }

    except Exception:
        pass

    return stats


def get_resident_allocation_status_rows(resident_id):

    try:
        rows = fetch_records("""
            SELECT
                br.id,
                b.bed_number,
                br.request_date,
                br.status
            FROM bed_requests br
            JOIN beds b ON br.bed_id = b.id
            WHERE br.resident_id = :resident_id
            ORDER BY br.request_date DESC, br.id DESC
        """, {'resident_id': resident_id})

        result = []

        for row in rows:
            status = row[3]

            result.append({
                'id': row[0],
                'request_id': f"REQ-{int(row[0]):03d}",
                'bed_number': row[1],
                'request_date': _format_date(row[2]),
                'status': status,
                'status_label': get_status_label(status),
                'status_class': get_status_class(status)
            })

        return result

    except Exception:
        return []


# --------------------------------------------------
# TASK 12: BROWSE BEDS
# --------------------------------------------------

def get_browse_bed_records(
    resident_id,
    search='',
    floor_filter='all',
    status_filter='active'
):

    query = """
        SELECT
            b.id,
            b.bed_number,
            b.room_number,
            b.floor,
            b.status,

            EXISTS (
                SELECT 1
                FROM bed_requests br
                WHERE br.resident_id = :resident_id
                AND br.bed_id = b.id
            ) AS already_requested

        FROM beds b
        WHERE 1 = 1
    """

    params = {'resident_id': resident_id}

    search = (search or '').strip()

    if search:
        query += """
            AND (
                b.bed_number LIKE :search
                OR b.room_number LIKE :search
            )
        """
        params['search'] = f'%{search}%'

    if floor_filter and floor_filter != 'all':
        query += ' AND b.floor = :floor_filter'
        params['floor_filter'] = floor_filter

    normalized_status = (status_filter or 'active').strip().lower()

    if normalized_status == 'active':
        query += """
            AND LOWER(TRIM(b.status))
            IN ('active', 'available')
        """

    elif normalized_status in ('inactive', 'occupied'):
        query += """
            AND LOWER(TRIM(b.status)) = :status_filter
        """
        params['status_filter'] = normalized_status

    query += ' ORDER BY b.id ASC'

    try:
        rows = fetch_records(query, params)

        result = []

        for row in rows:
            status = row[4]
            already_requested = bool(row[5])

            requestable = str(status or '').strip().lower() in (
                'active',
                'available'
            )

            result.append({
                'id': row[0],
                'bed_id': f"BED-{int(row[0]):03d}",
                'bed_number': row[1],
                'room_number': row[2],
                'floor': row[3],
                'status': status,
                'status_label': get_status_label(status),
                'status_class': get_status_class(status),
                'can_apply': requestable and not already_requested
            })

        return result

    except Exception:
        return []


# --------------------------------------------------
# TASK 12: BED REQUEST DROPDOWN
# --------------------------------------------------

def get_beds_for_request_select(resident_id):

    try:
        rows = fetch_records("""
            SELECT
                b.id,
                b.bed_number,
                b.room_number,
                b.floor
            FROM beds b
            WHERE LOWER(TRIM(b.status))
                IN ('active', 'available')

            AND NOT EXISTS (
                SELECT 1
                FROM bed_requests br
                WHERE br.resident_id = :resident_id
                AND br.bed_id = b.id
            )

            ORDER BY b.id ASC
        """, {'resident_id': resident_id})

        return [
            {
                'id': row[0],
                'bed_number': row[1],
                'room_number': row[2],
                'floor': row[3]
            }
            for row in rows
        ]

    except Exception:
        return []


# --------------------------------------------------
# TASK 12: VALIDATE BED REQUEST
# --------------------------------------------------

def validate_bed_request_form(
    resident_id,
    bed_id,
    request_reason
):

    errors = []

    if not str(bed_id or '').strip():
        errors.append('Please select a bed.')
        return errors

    if not (request_reason or '').strip():
        errors.append('Request reason is required.')

    if len((request_reason or '').strip()) > 1000:
        errors.append('Request reason must not exceed 1000 characters.')

    try:
        bed_rows = fetch_records("""
            SELECT id, status
            FROM beds
            WHERE id = :bed_id
            LIMIT 1
        """, {'bed_id': bed_id})

        if not bed_rows:
            errors.append('Selected bed not found.')
            return errors

        bed_status = str(bed_rows[0][1] or '').strip().lower()

        if bed_status not in ('active', 'available'):
            errors.append('This bed is not available for requests.')

        existing_rows = fetch_records("""
            SELECT id
            FROM bed_requests
            WHERE resident_id = :resident_id
            AND bed_id = :bed_id
            LIMIT 1
        """, {
            'resident_id': resident_id,
            'bed_id': bed_id
        })

        if existing_rows:
            errors.append('You have already requested this bed.')

    except Exception:
        errors.append('Unable to validate the bed request.')

    return errors


# --------------------------------------------------
# TASK 12: INSERT BED REQUEST
# --------------------------------------------------

def insert_bed_request(
    resident_id,
    bed_id,
    request_reason
):

    query = """
        INSERT INTO bed_requests (
            resident_id,
            bed_id,
            request_date,
            status,
            request_reason
        )
        VALUES (
            :resident_id,
            :bed_id,
            CURRENT_DATE,
            'Pending',
            :request_reason
        )
    """

    return insert_record(query, {
        'resident_id': resident_id,
        'bed_id': bed_id,
        'request_reason': request_reason.strip()
    })


# --------------------------------------------------
# TASK 12: MY REQUESTS
# --------------------------------------------------

def get_resident_bed_requests(resident_id):

    try:
        rows = fetch_records("""
            SELECT
                br.id,
                b.bed_number,
                b.room_number,
                br.request_reason,
                br.request_date,
                br.status
            FROM bed_requests br
            JOIN beds b ON br.bed_id = b.id
            WHERE br.resident_id = :resident_id
            ORDER BY br.request_date DESC, br.id DESC
        """, {'resident_id': resident_id})

        result = []

        for row in rows:
            status = row[5]

            result.append({
                'id': row[0],
                'request_id': f"REQ-{int(row[0]):03d}",
                'bed_number': row[1],
                'room_number': row[2],
                'request_reason': row[3],
                'request_date': _format_date(row[4]),
                'status': status,
                'status_label': get_status_label(status),
                'status_class': get_status_class(status)
            })

        return result

    except Exception:
        return []
