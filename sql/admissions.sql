
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 12. ADMISSIONS
-- ==========================================

-- Admission 1: Ali Ahmed - General Ward
INSERT INTO admissions
(patient_id, bed_id, admitted_by, admission_date,
 admission_reason, admission_status)
VALUES
(
    (SELECT patient_id FROM patients
     WHERE email = 'ali.ahmed@gmail.com'),

    (SELECT b.bed_id FROM beds b
     JOIN wards w ON b.ward_id = w.ward_id
     WHERE w.ward_name = 'General Ward'
     AND b.bed_number = 'G-01'),

    (SELECT user_id FROM users
     WHERE username = 'reception1'),

    DATE '2026-11-24',
    'Observation for blood pressure monitoring',
    'ADMITTED'
);

-- Admission 2: Ayesha Malik - ICU Ward
INSERT INTO admissions
(patient_id, bed_id, admitted_by, admission_date,
 admission_reason, admission_status)
VALUES
(
    (SELECT patient_id FROM patients
     WHERE email = 'ayesha.malik@gmail.com'),

    (SELECT b.bed_id FROM beds b
     JOIN wards w ON b.ward_id = w.ward_id
     WHERE w.ward_name = 'ICU Ward'
     AND b.bed_number = 'ICU-01'),

    (SELECT user_id FROM users
     WHERE username = 'reception1'),

    DATE '2026-11-24',
    'Close medical observation',
    'ADMITTED'
);

-- Admission 3: Usman Khan - General Ward
INSERT INTO admissions
(patient_id, bed_id, admitted_by, admission_date,
 admission_reason, admission_status)
VALUES
(
    (SELECT patient_id FROM patients
     WHERE email = 'usman.khan@gmail.com'),

    (SELECT b.bed_id FROM beds b
     JOIN wards w ON b.ward_id = w.ward_id
     WHERE w.ward_name = 'General Ward'
     AND b.bed_number = 'G-02'),

    (SELECT user_id FROM users
     WHERE username = 'reception1'),

    DATE '2026-11-24',
    'Observation for joint inflammation',
    'ADMITTED'
);

-- Admission 4: Sara Javed - Private Ward
INSERT INTO admissions
(patient_id, bed_id, admitted_by, admission_date,
 admission_reason, admission_status)
VALUES
(
    (SELECT patient_id FROM patients
     WHERE email = 'sara.javed@gmail.com'),

    (SELECT b.bed_id FROM beds b
     JOIN wards w ON b.ward_id = w.ward_id
     WHERE w.ward_name = 'Private Ward'
     AND b.bed_number = 'P-01'),

    (SELECT user_id FROM users
     WHERE username = 'reception1'),

    DATE '2026-11-25',
    'Medical observation and monitoring',
    'ADMITTED'
);

-- Admission 5: Hamza Raza - Pediatric Ward
INSERT INTO admissions
(patient_id, bed_id, admitted_by, admission_date,
 admission_reason, admission_status)
VALUES
(
    (SELECT patient_id FROM patients
     WHERE email = 'hamza.raza@gmail.com'),

    (SELECT b.bed_id FROM beds b
     JOIN wards w ON b.ward_id = w.ward_id
     WHERE w.ward_name = 'Pediatric Ward'
     AND b.bed_number = 'PED-01'),

    (SELECT user_id FROM users
     WHERE username = 'reception1'),

    DATE '2026-11-25',
    'Pediatric medical observation',
    'ADMITTED'
);

COMMIT;

-- ==========================================
-- VERIFY ADMISSION RECORDS
-- ==========================================

SELECT
    a.admission_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    w.ward_name,
    b.bed_number,
    a.admission_date,
    a.admission_status
FROM admissions a
JOIN patients p
    ON a.patient_id = p.patient_id
JOIN beds b
    ON a.bed_id = b.bed_id
JOIN wards w
    ON b.ward_id = w.ward_id
ORDER BY a.admission_id;
