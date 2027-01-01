-- Optional sample data (run after schema.sql)

INSERT INTO beds (bed_number, room_number, floor, status)
SELECT * FROM (
    SELECT 'B101' AS bed_number, '101' AS room_number, '1' AS floor, 'Active' AS status
    UNION ALL SELECT 'B102', '101', '1', 'Occupied'
    UNION ALL SELECT 'B201', '201', '2', 'Active'
    UNION ALL SELECT 'B202', '201', '2', 'Inactive'
) AS sample
WHERE NOT EXISTS (SELECT 1 FROM beds);

INSERT INTO bed_requests (resident_id, bed_id, request_date, status)
SELECT u.id, b.id, '2026-09-15', 'Pending'
FROM users u, beds b
WHERE u.email = 'end_user@example.com'
  AND b.bed_number = 'B101'
  AND NOT EXISTS (
      SELECT 1 FROM bed_requests br
      WHERE br.resident_id = u.id AND br.bed_id = b.id
  );

INSERT INTO allocation_history (resident_id, bed_id, allocation_date, status)
SELECT u.id, b.id, '2026-09-10', 'Allocated'
FROM users u, beds b
WHERE u.email = 'end_user@example.com'
  AND b.bed_number = 'B102'
  AND NOT EXISTS (
      SELECT 1 FROM allocation_history ah
      WHERE ah.resident_id = u.id AND ah.bed_id = b.id
  );
