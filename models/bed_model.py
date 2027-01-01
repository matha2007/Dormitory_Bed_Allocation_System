
from models import (
    fetch_records,
    insert_record,
    update_record,
    delete_record
)


# ==================================================
# BED STATUS OPTIONS
# ==================================================

BED_STATUS_OPTIONS = [
    'Active',
    'Inactive',
    'Occupied'
]

STATUS_FILTER_OPTIONS = [
    ('all', 'All Status'),
    ('active', 'Active'),
    ('inactive', 'Inactive'),
    ('occupied', 'Occupied')
]

_BED_COLUMNS = (
    'id',
    'bed_number',
    'room_number',
    'floor',
    'status'
)


# ==================================================
# VALIDATE BED FORM
# ==================================================

def validate_bed_form(
    bed_number,
    room_number,
    floor,
    status
):

    errors = []

    if not (bed_number or '').strip():
        errors.append('Bed number is required.')

    if not (room_number or '').strip():
        errors.append('Room number is required.')

    if not (floor or '').strip():
        errors.append('Floor is required.')

    if not (status or '').strip():
        errors.append('Status is required.')

    elif status not in BED_STATUS_OPTIONS:
        errors.append('Please select a valid status.')

    return errors


# ==================================================
# STATUS LABEL
# ==================================================

def get_status_label(status):

    value = str(status or '').strip()
    normalized = value.lower()

    if normalized in ('available', 'active'):
        return 'Active'

    if normalized in ('maintenance', 'inactive'):
        return 'Inactive'

    if normalized == 'occupied':
        return 'Occupied'

    return value.capitalize()


def get_status_class(status):

    return get_status_label(status).lower()


# ==================================================
# FORMAT BED RECORD
# ==================================================

def _bed_dict(row):

    bed = dict(zip(_BED_COLUMNS, row))

    bed['bed_id'] = f"BED-{int(bed['id']):03d}"

    bed['status_label'] = get_status_label(
        bed['status']
    )

    bed['status_class'] = get_status_class(
        bed['status']
    )

    return bed


# ==================================================
# GET BED BY NUMBER
# ==================================================

def get_bed_by_number(bed_number):

    query = """
        SELECT
            id,
            bed_number,
            room_number,
            floor,
            status
        FROM beds
        WHERE bed_number = :bed_number
        LIMIT 1
    """

    rows = fetch_records(
        query,
        {'bed_number': bed_number}
    )

    if rows:
        return dict(zip(_BED_COLUMNS, rows[0]))

    return None


# ==================================================
# INSERT BED
# ==================================================

def insert_bed_record(
    bed_number,
    room_number,
    floor,
    status
):

    query = """
        INSERT INTO beds (
            bed_number,
            room_number,
            floor,
            status
        )
        VALUES (
            :bed_number,
            :room_number,
            :floor,
            :status
        )
    """

    return insert_record(
        query,
        {
            'bed_number': bed_number,
            'room_number': room_number,
            'floor': floor,
            'status': status
        }
    )


# ==================================================
# TASK 9 - DISPLAY, SEARCH AND FILTER BEDS
# ==================================================

def get_bed_records(
    search='',
    floor_filter='all',
    status_filter='all'
):

    query = """
        SELECT
            id,
            bed_number,
            room_number,
            floor,
            status
        FROM beds
        WHERE 1 = 1
    """

    params = {}

    search = (search or '').strip()

    if search:

        query += """
            AND (
                bed_number LIKE :search
                OR room_number LIKE :search
            )
        """

        params['search'] = f'%{search}%'

    if floor_filter and floor_filter != 'all':

        query += """
            AND floor = :floor_filter
        """

        params['floor_filter'] = floor_filter

    normalized_status = (
        status_filter or 'all'
    ).strip().lower()

    if normalized_status != 'all':

        status_sql = """
            CASE
                WHEN LOWER(TRIM(status))
                    IN ('available', 'active')
                    THEN 'active'

                WHEN LOWER(TRIM(status))
                    IN ('maintenance', 'inactive')
                    THEN 'inactive'

                WHEN LOWER(TRIM(status)) = 'occupied'
                    THEN 'occupied'

                ELSE LOWER(TRIM(status))
            END
        """

        query += f' AND {status_sql} = :status_filter'

        params['status_filter'] = normalized_status

    query += ' ORDER BY id ASC'

    try:

        records = fetch_records(
            query,
            params
        )

        return [
            _bed_dict(row)
            for row in records
        ]

    except Exception:
        return []


# ==================================================
# GET DISTINCT FLOORS
# ==================================================

def get_distinct_floors():

    try:

        rows = fetch_records(
            """
            SELECT DISTINCT floor
            FROM beds
            WHERE floor IS NOT NULL
            ORDER BY floor ASC
            """
        )

        return sorted({
            str(row[0])
            for row in rows
            if row[0] is not None
        })

    except Exception:
        return []


# ==================================================
# TASK 10 - GET BED BY ID
# ==================================================

def get_bed_by_id(bed_id):

    try:

        rows = fetch_records(
            """
            SELECT
                id,
                bed_number,
                room_number,
                floor,
                status
            FROM beds
            WHERE id = :bed_id
            LIMIT 1
            """,
            {'bed_id': bed_id}
        )

        if not rows:
            return None

        bed = dict(
            zip(_BED_COLUMNS, rows[0])
        )

        bed['bed_id'] = (
            f"BED-{int(bed['id']):03d}"
        )

        bed['form_status'] = get_status_label(
            bed['status']
        )

        return bed

    except Exception:
        return None


# ==================================================
# TASK 10 - UPDATE BED
# ==================================================

def update_bed_record(
    bed_id,
    bed_number,
    room_number,
    floor,
    status
):

    query = """
        UPDATE beds
        SET
            bed_number = :bed_number,
            room_number = :room_number,
            floor = :floor,
            status = :status
        WHERE id = :bed_id
    """

    update_record(
        query,
        {
            'bed_id': bed_id,
            'bed_number': bed_number,
            'room_number': room_number,
            'floor': floor,
            'status': status
        }
    )

    return 1


# ==================================================
# TASK 10 - CHECK ACTIVE ALLOCATION
# ==================================================

def bed_has_active_allocation(bed_id):

    try:

        request_rows = fetch_records(
            """
            SELECT COUNT(*)
            FROM bed_requests
            WHERE bed_id = :bed_id
              AND LOWER(TRIM(status)) IN (
                  'pending',
                  'under review',
                  'approved',
                  'allocated'
              )
            """,
            {'bed_id': bed_id}
        )

        if (
            request_rows
            and int(request_rows[0][0]) > 0
        ):
            return True

        history_rows = fetch_records(
            """
            SELECT COUNT(*)
            FROM allocation_history
            WHERE bed_id = :bed_id
              AND LOWER(TRIM(status))
                  IN ('active', 'allocated')
            """,
            {'bed_id': bed_id}
        )

        return bool(
            history_rows
            and int(history_rows[0][0]) > 0
        )

    except Exception:

        # If the database check fails,
        # do not allow deletion.
        return True


# ==================================================
# TASK 10 - DELETE BED
# ==================================================

def delete_bed(bed_id):

    if bed_has_active_allocation(bed_id):
        return 0, 'blocked'

    rowcount = delete_record(
        """
        DELETE FROM beds
        WHERE id = :bed_id
        """,
        {'bed_id': bed_id}
    )

    return rowcount, 'deleted'
