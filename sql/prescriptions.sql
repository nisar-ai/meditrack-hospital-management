
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 8. PRESCRIPTIONS
-- ==========================================

-- Prescription 1: Ali Ahmed
INSERT INTO prescriptions
(visit_id, patient_id, doctor_id, prescription_date, instructions)
VALUES
(
    (SELECT v.visit_id
     FROM visits v
     JOIN patients p ON v.patient_id = p.patient_id
     WHERE p.email = 'ali.ahmed@gmail.com'),
    (SELECT patient_id FROM patients
     WHERE email = 'ali.ahmed@gmail.com'),
    (SELECT doctor_id FROM doctors
     WHERE email = 'ayesha.khan@medtrack.demo'),
    DATE '2026-11-24',
    'Follow the prescribed schedule and attend the follow-up visit.'
);

-- Prescription 2: Ayesha Malik
INSERT INTO prescriptions
(visit_id, patient_id, doctor_id, prescription_date, instructions)
VALUES
(
    (SELECT v.visit_id
     FROM visits v
     JOIN patients p ON v.patient_id = p.patient_id
     WHERE p.email = 'ayesha.malik@gmail.com'),
    (SELECT patient_id FROM patients
     WHERE email = 'ayesha.malik@gmail.com'),
    (SELECT doctor_id FROM doctors
     WHERE email = 'hamza.ali@medtrack.demo'),
    DATE '2026-11-24',
    'Take medicines according to the prescribed schedule.'
);

-- Prescription 3: Usman Khan
INSERT INTO prescriptions
(visit_id, patient_id, doctor_id, prescription_date, instructions)
VALUES
(
    (SELECT v.visit_id
     FROM visits v
     JOIN patients p ON v.patient_id = p.patient_id
     WHERE p.email = 'usman.khan@gmail.com'),
    (SELECT patient_id FROM patients
     WHERE email = 'usman.khan@gmail.com'),
    (SELECT doctor_id FROM doctors
     WHERE email = 'sara.ahmed@medtrack.demo'),
    DATE '2026-11-24',
    'Follow the recommended physiotherapy plan.'
);

-- Prescription 4: Fatima Noor
INSERT INTO prescriptions
(visit_id, patient_id, doctor_id, prescription_date, instructions)
VALUES
(
    (SELECT v.visit_id
     FROM visits v
     JOIN patients p ON v.patient_id = p.patient_id
     WHERE p.email = 'fatima.noor@gmail.com'),
    (SELECT patient_id FROM patients
     WHERE email = 'fatima.noor@gmail.com'),
    (SELECT doctor_id FROM doctors
     WHERE email = 'fatima.noor@medtrack.demo'),
    DATE '2026-11-24',
    'Follow the treatment instructions and monitor symptoms.'
);

-- Prescription 5: Hamza Raza
INSERT INTO prescriptions
(visit_id, patient_id, doctor_id, prescription_date, instructions)
VALUES
(
    (SELECT v.visit_id
     FROM visits v
     JOIN patients p ON v.patient_id = p.patient_id
     WHERE p.email = 'hamza.raza@gmail.com'),
    (SELECT patient_id FROM patients
     WHERE email = 'hamza.raza@gmail.com'),
    (SELECT doctor_id FROM doctors
     WHERE email = 'usman.raza@medtrack.demo'),
    DATE '2026-11-25',
    'Follow the doctor's instructions and attend follow-up.'
);

COMMIT;

-- ==========================================
-- VERIFY PRESCRIPTIONS
-- ==========================================

SELECT
    pr.prescription_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    d.first_name || ' ' || d.last_name AS doctor_name,
    pr.prescription_date,
    pr.instructions
FROM prescriptions pr
JOIN patients p
    ON pr.patient_id = p.patient_id
JOIN doctors d
    ON pr.doctor_id = d.doctor_id
ORDER BY pr.prescription_id;
