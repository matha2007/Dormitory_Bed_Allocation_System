
from models import fetch_records


# Get Warden Dashboard statistics
# Returns total_beds, available_beds, pending_requests, active_allocations.
# Beds marked Available or Active (the Add Bed form uses Active) count as
# available. All four counts are 0 when a query fails.
def get_warden_dashboard_stats():

    try:
        query = """
            SELECT
                (SELECT COUNT(*) FROM beds) AS total_beds,

                (SELECT COUNT(*) FROM beds
                 WHERE LOWER(status) IN ('available', 'active'))
                 AS available_beds,

                (SELECT COUNT(*) FROM bed_requests
                 WHERE LOWER(status) = 'pending') AS pending_requests,

                (SELECT COUNT(*) FROM bed_requests
                 WHERE LOWER(status) IN ('approved', 'allocated'))
                 AS active_allocations
        """

        records = fetch_records(query)

        if records:
            row = records[0]

            return {
                'total_beds': int(row[0]),
                'available_beds': int(row[1]),
                'pending_requests': int(row[2]),
                'active_allocations': int(row[3])
            }

    except Exception:
        pass

    return {
        'total_beds': 0,
        'available_beds': 0,
        'pending_requests': 0,
        'active_allocations': 0
    }


# Get recent bed request records
# Ordered by request date (newest first), then by id (highest first).
# status_class is the lowercase status word (e.g. 'pending'); the template
# adds the 'status-' prefix.
def get_allocation_overview_rows(limit=5):

    query = """
        SELECT
            br.id,
            b.bed_number,
            u.name,
            br.request_date,
            br.status
        FROM bed_requests br
        JOIN beds b ON br.bed_id = b.id
        JOIN users u ON br.resident_id = u.id
        ORDER BY br.request_date DESC, br.id DESC
        LIMIT :limit
    """

    try:
        records = fetch_records(query, {'limit': limit})

        overview_rows = []

        for row in records:

            status = str(row[4])

            overview_rows.append({
                'request_id': f"REQ-{int(row[0]):03d}",
                'bed_number': row[1],
                'resident_name': row[2],
                'request_date': (
                    row[3].strftime('%Y-%m-%d')
                    if hasattr(row[3], 'strftime')
                    else str(row[3])
                ),
                'status': status,
                'status_label': status.capitalize(),
                'status_class': status.lower()
            })

        return overview_rows

    except Exception:
        return []
