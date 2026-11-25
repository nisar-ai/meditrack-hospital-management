
SET SQLBLANKLINES ON;

-- ==========================================
-- MEDTRACK SAMPLE DATA
-- 6. VISITS
-- ==========================================

-- Visit 1: Ali Ahmed
INSERT INTO visits
(appointment_id, patient_id, doctor_id, visit_date,
 symptoms, diagnosis, treatment_notes, follow_up_date)
VALUES
(
    (SELECT appointment_id FROM appointments
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ali.ahmed@gmail.com')
     AND appointment_date = DATE '2026-11-24'),
    (SELECT patient_id FROM patients WHERE email = 'ali.ahmed@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'ayesha.khan@medtrack.demo'),
    DATE '2026-11-24',
    'Chest discomfort and mild shortness of breath',
    'Mild hypertension',
    'Blood pressure monitoring and lifestyle improvement advised',
    DATE '2026-12-01'
);

-- Visit 2: Ayesha Malik
INSERT INTO visits
(appointment_id, patient_id, doctor_id, visit_date,
 symptoms, diagnosis, treatment_notes, follow_up_date)
VALUES
(
    (SELECT appointment_id FROM appointments
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'ayesha.malik@gmail.com')
     AND appointment_date = DATE '2026-11-24'),
    (SELECT patient_id FROM patients WHERE email = 'ayesha.malik@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'hamza.ali@medtrack.demo'),
    DATE '2026-11-24',
    'Frequent headaches and dizziness',
    'Migraine',
    'Rest, hydration and prescribed medication advised',
    DATE '2026-12-08'
);

-- Visit 3: Usman Khan
INSERT INTO visits
(appointment_id, patient_id, doctor_id, visit_date,
 symptoms, diagnosis, treatment_notes, follow_up_date)
VALUES
(
    (SELECT appointment_id FROM appointments
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'usman.khan@gmail.com')
     AND appointment_date = DATE '2026-11-24'),
    (SELECT patient_id FROM patients WHERE email = 'usman.khan@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'sara.ahmed@medtrack.demo'),
    DATE '2026-11-24',
    'Knee pain while walking',
    'Joint inflammation',
    'Rest and physiotherapy recommended',
    DATE '2026-12-05'
);

-- Visit 4: Fatima Noor
INSERT INTO visits
(appointment_id, patient_id, doctor_id, visit_date,
 symptoms, diagnosis, treatment_notes, follow_up_date)
VALUES
(
    (SELECT appointment_id FROM appointments
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'fatima.noor@gmail.com')
     AND appointment_date = DATE '2026-11-24'),
    (SELECT patient_id FROM patients WHERE email = 'fatima.noor@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'fatima.noor@medtrack.demo'),
    DATE '2026-11-24',
    'Fever and body pain',
    'Viral infection',
    'Fluids, rest and symptomatic treatment advised',
    DATE '2026-11-29'
);

-- Visit 5: Hamza Raza
INSERT INTO visits
(appointment_id, patient_id, doctor_id, visit_date,
 symptoms, diagnosis, treatment_notes, follow_up_date)
VALUES
(
    (SELECT appointment_id FROM appointments
     WHERE patient_id = (SELECT patient_id FROM patients
                         WHERE email = 'hamza.raza@gmail.com')
     AND appointment_date = DATE '2026-11-25'),
    (SELECT patient_id FROM patients WHERE email = 'hamza.raza@gmail.com'),
    (SELECT doctor_id FROM doctors WHERE email = 'usman.raza@medtrack.demo'),
    DATE '2026-11-25',
    'Mild cough and fever',
    'Upper respiratory infection',
    'Supportive care and monitoring advised',
    DATE '2026-12-02'
);

COMMIT;

-- ==========================================
-- VERIFY VISIT RECORDS
-- ==========================================

SELECT
    v.visit_id,
    p.first_name || ' ' || p.last_name AS patient_name,
    d.first_name || ' ' || d.last_name AS doctor_name,
    v.visit_date,
    v.diagnosis,
    v.follow_up_date
FROM visits v
JOIN patients p
    ON v.patient_id = p.patient_id
JOIN doctors d
    ON v.doctor_id = d.doctor_id
ORDER BY v.visit_id;
