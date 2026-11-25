
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 11. BEDS
-- ==========================================

-- GENERAL WARD: 5 BEDS

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'General Ward'),
    'G-01', 'STANDARD'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'General Ward'),
    'G-02', 'STANDARD'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'General Ward'),
    'G-03', 'STANDARD'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'General Ward'),
    'G-04', 'STANDARD'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'General Ward'),
    'G-05', 'STANDARD'
);


-- ICU WARD: 5 BEDS

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'ICU Ward'),
    'ICU-01', 'ICU'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'ICU Ward'),
    'ICU-02', 'ICU'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'ICU Ward'),
    'ICU-03', 'ICU'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'ICU Ward'),
    'ICU-04', 'ICU'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'ICU Ward'),
    'ICU-05', 'ICU'
);


-- EMERGENCY WARD: 4 BEDS

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'Emergency Ward'),
    'E-01', 'EMERGENCY'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'Emergency Ward'),
    'E-02', 'EMERGENCY'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'Emergency Ward'),
    'E-03', 'EMERGENCY'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'Emergency Ward'),
    'E-04', 'EMERGENCY'
);


-- PRIVATE WARD: 3 BEDS

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'Private Ward'),
    'P-01', 'PRIVATE'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'Private Ward'),
    'P-02', 'PRIVATE'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'Private Ward'),
    'P-03', 'PRIVATE'
);


-- PEDIATRIC WARD: 3 BEDS

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'Pediatric Ward'),
    'PED-01', 'PEDIATRIC'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'Pediatric Ward'),
    'PED-02', 'PEDIATRIC'
);

INSERT INTO beds (ward_id, bed_number, bed_type)
VALUES (
    (SELECT ward_id FROM wards WHERE ward_name = 'Pediatric Ward'),
    'PED-03', 'PEDIATRIC'
);

COMMIT;


-- ==========================================
-- VERIFY BED RECORDS
-- ==========================================

SELECT
    b.bed_id,
    w.ward_name,
    b.bed_number,
    b.bed_type,
    b.bed_status
FROM beds b
JOIN wards w
ON b.ward_id = w.ward_id
ORDER BY w.ward_id, b.bed_number;
