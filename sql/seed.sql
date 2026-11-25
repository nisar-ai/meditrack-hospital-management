
-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 1. DEPARTMENTS
-- ==========================================

INSERT INTO departments
(dept_name, floor_no, phone, location_description)
VALUES
('Cardiology', 2, '0611111111', 'Second Floor');

INSERT INTO departments
(dept_name, floor_no, phone, location_description)
VALUES
('Neurology', 3, '0611111112', 'Third Floor');

INSERT INTO departments
(dept_name, floor_no, phone, location_description)
VALUES
('Orthopedics', 1, '0611111113', 'First Floor');

INSERT INTO departments
(dept_name, floor_no, phone, location_description)
VALUES
('Pediatrics', 2, '0611111114', 'Second Floor');

INSERT INTO departments
(dept_name, floor_no, phone, location_description)
VALUES
('General Medicine', 1, '0611111115', 'First Floor');

COMMIT;


-- ==========================================
-- VERIFY DEPARTMENTS
-- ==========================================

SELECT * FROM departments;

-- ==========================================
-- 2. DOCTORS
-- ==========================================

INSERT INTO doctors
(dept_id, first_name, last_name, specialization, gender,
 phone, email, consultation_fee, years_experience)
VALUES
(
    (SELECT dept_id FROM departments WHERE dept_name = 'Cardiology'),
    'Ayesha', 'Khan', 'Cardiologist', 'FEMALE',
    '03001234567', 'ayesha.khan@medtrack.demo', 2500, 8
);

INSERT INTO doctors
(dept_id, first_name, last_name, specialization, gender,
 phone, email, consultation_fee, years_experience)
VALUES
(
    (SELECT dept_id FROM departments WHERE dept_name = 'Neurology'),
    'Hamza', 'Ali', 'Neurologist', 'MALE',
    '03001234568', 'hamza.ali@medtrack.demo', 3000, 10
);

INSERT INTO doctors
(dept_id, first_name, last_name, specialization, gender,
 phone, email, consultation_fee, years_experience)
VALUES
(
    (SELECT dept_id FROM departments WHERE dept_name = 'Orthopedics'),
    'Sara', 'Ahmed', 'Orthopedic Surgeon', 'FEMALE',
    '03001234569', 'sara.ahmed@medtrack.demo', 2200, 7
);

INSERT INTO doctors
(dept_id, first_name, last_name, specialization, gender,
 phone, email, consultation_fee, years_experience)
VALUES
(
    (SELECT dept_id FROM departments WHERE dept_name = 'Pediatrics'),
    'Usman', 'Raza', 'Pediatrician', 'MALE',
    '03001234570', 'usman.raza@medtrack.demo', 1800, 6
);

INSERT INTO doctors
(dept_id, first_name, last_name, specialization, gender,
 phone, email, consultation_fee, years_experience)
VALUES
(
    (SELECT dept_id FROM departments WHERE dept_name = 'General Medicine'),
    'Fatima', 'Noor', 'General Physician', 'FEMALE',
    '03001234571', 'fatima.noor@medtrack.demo', 1500, 5
);

COMMIT;

-- Verify inserted doctors
SELECT
    d.doctor_id,
    d.first_name || ' ' || d.last_name AS doctor_name,
    d.specialization,
    dep.dept_name,
    d.consultation_fee
FROM doctors d
JOIN departments dep
ON d.dept_id = dep.dept_id
ORDER BY d.doctor_id;
