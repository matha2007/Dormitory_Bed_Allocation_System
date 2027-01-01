
from sqlalchemy import text

from models import db, fetch_records


# ==================================================
# GET ONE BED REQUEST
# ==================================================

def _get_request(request_id):

    records = fetch_records(
        """
        SELECT
            id,
            resident_id,
            bed_id,
            request_date,
            status
        FROM bed_requests
        WHERE id = :request_id
        """,
        {'request_id': request_id}
    )

    if not records:
        return None

    return dict(records[0]._mapping)


# ==================================================
# GET ALL WARDEN BED REQUESTS
# ==================================================

def get_warden_bed_requests():

    records = fetch_records(
        """
        SELECT
            br.id,
            br.resident_id,
            br.bed_id,
            br.request_date,
            br.request_reason AS reason,
            br.status,
            b.bed_number,
            b.room_number,
            u.name AS resident_name
        FROM bed_requests br
        JOIN beds b
            ON br.bed_id = b.id
        JOIN users u
            ON br.resident_id = u.id
        ORDER BY
            br.request_date DESC,
            br.id DESC
        """
    )

    return [
        dict(row._mapping)
        for row in records
    ]


# ==================================================
# GET APPROVED AND ALLOCATED REQUESTS
# ==================================================

def get_bed_allocation_requests():

    records = fetch_records(
        """
        SELECT
            br.id,
            br.resident_id,
            br.bed_id,
            br.request_date,
            br.allocation_date,
            br.status,
            b.bed_number,
            u.name AS resident_name
        FROM bed_requests br
        JOIN beds b
            ON br.bed_id = b.id
        JOIN users u
            ON br.resident_id = u.id
        WHERE LOWER(br.status)
            IN ('approved', 'allocated')
        ORDER BY
            br.request_date DESC,
            br.id DESC
        """
    )

    return [
        dict(row._mapping)
        for row in records
    ]


# ==================================================
# CHECK APPROVE / REJECT ELIGIBILITY
# ==================================================

def can_approve_or_reject_request(status):

    return (
        (status or '').strip().lower()
        in ('pending', 'under review')
    )


# ==================================================
# APPROVE BED REQUEST
# ==================================================

def approve_bed_request(request_id):

    try:

        record = db.session.execute(
            text("""
                SELECT id, status
                FROM bed_requests
                WHERE id = :request_id
                FOR UPDATE
            """),
            {'request_id': request_id}
        ).mappings().first()

        if not record:
            db.session.rollback()
            return False, 'not found'

        if not can_approve_or_reject_request(
            record['status']
        ):
            db.session.rollback()
            return False, 'invalid status'

        db.session.execute(
            text("""
                UPDATE bed_requests
                SET status = 'approved'
                WHERE id = :request_id
            """),
            {'request_id': request_id}
        )

        db.session.commit()

        return True, 'confirmed'

    except Exception:
        db.session.rollback()
        raise


# ==================================================
# REJECT BED REQUEST
# ==================================================

def reject_bed_request(request_id):

    try:

        record = db.session.execute(
            text("""
                SELECT id, status
                FROM bed_requests
                WHERE id = :request_id
                FOR UPDATE
            """),
            {'request_id': request_id}
        ).mappings().first()

        if not record:
            db.session.rollback()
            return False, 'not found'

        if not can_approve_or_reject_request(
            record['status']
        ):
            db.session.rollback()
            return False, 'invalid status'

        db.session.execute(
            text("""
                UPDATE bed_requests
                SET status = 'rejected'
                WHERE id = :request_id
            """),
            {'request_id': request_id}
        )

        db.session.commit()

        return True, 'rejected'

    except Exception:
        db.session.rollback()
        raise


# ==================================================
# ALLOCATE BED
# ==================================================

def allocate_bed_request(request_id):

    try:

        # Lock the request row.
        request_record = db.session.execute(
            text("""
                SELECT
                    id,
                    resident_id,
                    bed_id,
                    status
                FROM bed_requests
                WHERE id = :request_id
                FOR UPDATE
            """),
            {'request_id': request_id}
        ).mappings().first()

        if not request_record:
            db.session.rollback()
            return False, 'not found'

        if (
            str(request_record['status']).strip().lower()
            != 'approved'
        ):
            db.session.rollback()
            return False, 'invalid status'

        # Lock the bed row.
        bed = db.session.execute(
            text("""
                SELECT id, status
                FROM beds
                WHERE id = :bed_id
                FOR UPDATE
            """),
            {'bed_id': request_record['bed_id']}
        ).mappings().first()

        if not bed:
            db.session.rollback()
            return False, 'bed not found'

        # Only Active beds can be allocated.
        if (
            str(bed['status']).strip().lower()
            != 'active'
        ):
            db.session.rollback()
            return False, 'bed not available'

        # Check for an existing active allocation.
        active_history = db.session.execute(
            text("""
                SELECT id
                FROM allocation_history
                WHERE bed_id = :bed_id
                  AND LOWER(TRIM(status))
                      IN ('active', 'allocated')
                LIMIT 1
                FOR UPDATE
            """),
            {'bed_id': request_record['bed_id']}
        ).first()

        if active_history:
            db.session.rollback()
            return False, 'bed already allocated'

        # Update the bed request.
        db.session.execute(
            text("""
                UPDATE bed_requests
                SET
                    status = 'allocated',
                    allocation_date = CURDATE()
                WHERE id = :request_id
            """),
            {'request_id': request_id}
        )

        # Change bed status.
        db.session.execute(
            text("""
                UPDATE beds
                SET status = 'Occupied'
                WHERE id = :bed_id
            """),
            {'bed_id': request_record['bed_id']}
        )

        # Insert allocation history.
        db.session.execute(
            text("""
                INSERT INTO allocation_history (
                    resident_id,
                    bed_id,
                    allocation_date,
                    status
                )
                VALUES (
                    :resident_id,
                    :bed_id,
                    CURDATE(),
                    'allocated'
                )
            """),
            {
                'resident_id': request_record['resident_id'],
                'bed_id': request_record['bed_id']
            }
        )

        db.session.commit()

        return True, 'allocated'

    except Exception:
        db.session.rollback()
        raise


# ==================================================
# COMPLETE BED ALLOCATION
# ==================================================

def complete_bed_allocation(request_id):

    try:

        request_record = db.session.execute(
            text("""
                SELECT
                    id,
                    resident_id,
                    bed_id,
                    status
                FROM bed_requests
                WHERE id = :request_id
                FOR UPDATE
            """),
            {'request_id': request_id}
        ).mappings().first()

        if not request_record:
            db.session.rollback()
            return False, 'not found'

        if (
            str(request_record['status']).strip().lower()
            != 'allocated'
        ):
            db.session.rollback()
            return False, 'invalid status'

        # Confirm that the matching active history exists.
        history_record = db.session.execute(
            text("""
                SELECT id
                FROM allocation_history
                WHERE resident_id = :resident_id
                  AND bed_id = :bed_id
                  AND LOWER(TRIM(status))
                      IN ('active', 'allocated')
                ORDER BY id DESC
                LIMIT 1
                FOR UPDATE
            """),
            {
                'resident_id': request_record['resident_id'],
                'bed_id': request_record['bed_id']
            }
        ).first()

        if not history_record:
            db.session.rollback()
            return False, 'history not found'

        # Mark request as completed.
        db.session.execute(
            text("""
                UPDATE bed_requests
                SET
                    status = 'completed',
                    completion_date = CURDATE()
                WHERE id = :request_id
            """),
            {'request_id': request_id}
        )

        # Release the matching history record.
        db.session.execute(
            text("""
                UPDATE allocation_history
                SET status = 'released'
                WHERE id = :history_id
            """),
            {'history_id': history_record[0]}
        )

        # Make the bed Active again.
        db.session.execute(
            text("""
                UPDATE beds
                SET status = 'Active'
                WHERE id = :bed_id
            """),
            {'bed_id': request_record['bed_id']}
        )

        db.session.commit()

        return True, 'completed'

    except Exception:
        db.session.rollback()
        raise
