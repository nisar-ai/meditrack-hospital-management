
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 10. WARDS
-- ==========================================

-- Ward 1: General Ward
INSERT INTO wards
(ward_name, ward_type, floor_no, total_beds)
VALUES
('General Ward', 'GENERAL', 1, 20);

-- Ward 2: Intensive Care Unit
INSERT INTO wards
(ward_name, ward_type, floor_no, total_beds)
VALUES
('ICU Ward', 'ICU', 2, 10);

-- Ward 3: Emergency Ward
INSERT INTO wards
(ward_name, ward_type, floor_no, total_beds)
VALUES
('Emergency Ward', 'EMERGENCY', 0, 15);

-- Ward 4: Private Ward
INSERT INTO wards
(ward_name, ward_type, floor_no, total_beds)
VALUES
('Private Ward', 'PRIVATE', 3, 12);

-- Ward 5: Pediatric Ward
INSERT INTO wards
(ward_name, ward_type, floor_no, total_beds)
VALUES
('Pediatric Ward', 'PEDIATRIC', 2, 10);

COMMIT;

-- ==========================================
-- VERIFY WARD RECORDS
-- ==========================================

SELECT
    ward_id,
    ward_name,
    ward_type,
    floor_no,
    total_beds,
    ward_status
FROM wards
ORDER BY ward_id;
