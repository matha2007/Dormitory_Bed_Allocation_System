
from models import fetch_records


def get_warden_history_records(date_filter='', status_filter='all'):
    query = """
        SELECT
            br.id,
            br.request_date,
            br.allocation_date,
            br.completion_date,
            br.status,
            b.bed_number,
            u.name AS resident_name
        FROM bed_requests br
        JOIN beds b ON br.bed_id = b.id
        JOIN users u ON br.resident_id = u.id
        WHERE 1=1
    """

    params = {}

    if date_filter:
        query += """
            AND (
                br.request_date = :date_filter
                OR br.allocation_date = :date_filter
                OR br.completion_date = :date_filter
            )
        """
        params['date_filter'] = date_filter

    if status_filter and status_filter.lower() != 'all':
        query += " AND LOWER(br.status) = :status_filter"
        params['status_filter'] = status_filter.lower()

    query += " ORDER BY br.request_date DESC, br.id DESC"

    records = fetch_records(query, params)

    return [dict(record._mapping) for record in records]


def get_resident_history_records(
    resident_id,
    date_filter='',
    status_filter='all'
):
    query = """
        SELECT
            br.id,
            br.request_date,
            br.allocation_date,
            br.completion_date,
            br.status,
            b.bed_number
        FROM bed_requests br
        JOIN beds b ON br.bed_id = b.id
        WHERE br.resident_id = :resident_id
    """

    params = {'resident_id': resident_id}

    if date_filter:
        query += """
            AND (
                br.request_date = :date_filter
                OR br.allocation_date = :date_filter
                OR br.completion_date = :date_filter
            )
        """
        params['date_filter'] = date_filter

    if status_filter and status_filter.lower() != 'all':
        query += " AND LOWER(br.status) = :status_filter"
        params['status_filter'] = status_filter.lower()

    query += " ORDER BY br.request_date DESC, br.id DESC"

    records = fetch_records(query, params)

    return [dict(record._mapping) for record in records]
